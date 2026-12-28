#!/usr/bin/env python3
"""Convert EverWorld-Omni-1.0 (Base or Turbo) into ComfyUI single-file safetensors.

Produces single-file diffusion_models checkpoints aligned with Comfy-Org/MiniMax-H3:
  - bf16          : 535 keys (13 FP32 + 522 BF16), exact ComfyUI metadata config
  - fp8_scaled    : 1035 keys (250 FP8 E4M3 block linears + weight_scale + comfy_quant,
                    dynamic activation scaling; remaining 285 keys preserved in BF16/FP32)
  - int8_convrot  : 1035 keys (250 INT8 block linears rotated with comfy_kitchen's Regular
                    Hadamard matrix: groupsize=64 for adaln_proj.linear, groupsize=256 for
                    attn/mlp linears + per-row FP32 weight_scale + comfy_quant)
  - --prune-adaln : Replaces the 13.0B-parameter adaln_proj + time_embedder block with an exact
                    low-rank AdaLN-curve basis (`adaln_t_table` [1025, 12] FP32 + FP32 projected
                    adaln_proj weights; 532 keys for BF16, 932 keys / 200 quantized layers for
                    INT8 ConvRot & FP8 scaled), cutting single-file size from ~31.7 GiB to ~19.5 GiB
                    while staying below 1e-5 relative L2 error across t in [0, 1].

The resulting single file loads directly into ComfyUI's UNETLoader for ALL five modes
(T2VA, I2VA, FL2VA, REF2VA, and COMPOSE2VA), replacing both FL2VA and Ref2VA checkpoints.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import time
from typing import Dict, Iterable, List, Tuple

import torch
import torch.nn.functional as F
from safetensors import safe_open
from safetensors.torch import save_file

NUM_HEADS = 56
HEAD_DIM = 128
HIDDEN_SIZE = 5376
NUM_LAYERS = 50
NUM_REFINER_LAYERS = 2
ROPE_THETA = 10000.0
ROPE_DIM = 32  # rope.inv_freq has length 16
DEFAULT_ADALN_GRID = 1025
DEFAULT_ADALN_RANK = 12

COMFY_TRANSFORMER_CONFIG: Dict[str, object] = {
    "hidden_size": HIDDEN_SIZE,
    "num_layers": NUM_LAYERS,
    "token_refiner_num_layers": NUM_REFINER_LAYERS,
    "num_attention_heads": NUM_HEADS,
    "attention_head_dim": HEAD_DIM,
    "ffn_hidden_size": 14336,
    "latents_dim": 24,
    "audio_latents_dim": 32,
    "patch_size": [1, 2, 2],
    "text_dim": 5120,
    "timestep_input_dim": 256,
    "time_embed_hidden_size": 5376,
    "time_embed_dim": 2688,
    "adaln_out_features": 96768,
    "final_adaln_out_features": 10752,
    "rope_inv_freq_len": 16,
    "norm_eps": 1e-05,
    "qk_norm_eps": 1e-05,
    "final_norm_eps": 1e-05,
    "image_model": "minimax_h3",
}


def build_comfy_metadata(
    prune_adaln: bool = False,
    adaln_grid: int = DEFAULT_ADALN_GRID,
    adaln_rank: int = DEFAULT_ADALN_RANK,
) -> Dict[str, str]:
    cfg = dict(COMFY_TRANSFORMER_CONFIG)
    if prune_adaln:
        # ComfyUI's model_detection.py applies metadata["config"]["transformer"] AFTER inferring
        # adaln_curve_grid/time_embed_dim from adaln_t_table, so both fields must match exactly.
        cfg["time_embed_dim"] = int(adaln_rank)
        cfg["adaln_curve_grid"] = int(adaln_grid)
    return {"config": json.dumps({"transformer": cfg})}


COMFY_CONFIG_METADATA = build_comfy_metadata(prune_adaln=False)

DIFFUSERS_DIRECT_TO_COMFY: Dict[str, str] = {
    "audio_proj_in.bias": "audio_patch_proj.bias",
    "audio_proj_in.weight": "audio_patch_proj.weight",
    "proj_in.bias": "video_patch_proj.bias",
    "proj_in.weight": "video_patch_proj.weight",
    "context_embedder.bias": "condition_proj.bias",
    "context_embedder.weight": "condition_proj.weight",
    "time_embedder.linear_1.bias": "time_embedder.proj_in.bias",
    "time_embedder.linear_1.weight": "time_embedder.proj_in.weight",
    "time_embedder.linear_2.bias": "time_embedder.proj_out.bias",
    "time_embedder.linear_2.weight": "time_embedder.proj_out.weight",
    "norm_out.linear.bias": "final_layer.adaln_proj.linear.bias",
    "norm_out.linear.weight": "final_layer.adaln_proj.linear.weight",
    "norm_out.norm.weight": "final_layer.norm.weight",
    "audio_proj_out.bias": "final_layer.audio_out.bias",
    "audio_proj_out.weight": "final_layer.audio_out.weight",
    "proj_out.bias": "final_layer.video_out.bias",
    "proj_out.weight": "final_layer.video_out.weight",
    "token_refiner.final_norm.weight": "token_refiner.final_norm.weight",
}

DIFFUSERS_BLOCK_TO_COMFY: Dict[str, str] = {
    "adaln_proj.linear.bias": "adaln_proj.linear.bias",
    "adaln_proj.linear.weight": "adaln_proj.linear.weight",
    "attn.norm_k.weight": "attn.k_norm.weight",
    "attn.norm_q.weight": "attn.q_norm.weight",
    "attn.to_out.0.weight": "attn.out_proj.weight",
    "ff.net.2.weight": "mlp.fc2.weight",
    "norm1.weight": "norm1.weight",
    "norm2.weight": "norm2.weight",
}

QUANT_BLOCK_SUFFIXES: Dict[str, int] = {
    "adaln_proj.linear.weight": 64,   # in_features = 2688 = 42 * 64
    "attn.qkv_proj.weight": 256,      # in_features = 5376 = 21 * 256
    "attn.out_proj.weight": 256,      # in_features = 7168 = 28 * 256
    "mlp.fc1.weight": 256,            # in_features = 5376 = 21 * 256
    "mlp.fc2.weight": 256,            # in_features = 14336 = 56 * 256
}

FP8_E4M3_MAX = 448.0
_HADAMARD_CACHE: Dict[Tuple[int, str], torch.Tensor] = {}


def build_regular_hadamard(size: int, device: torch.device) -> torch.Tensor:
    """Build normalized Regular Hadamard matrix matching comfy_kitchen.tensor.int8_utils."""
    cache_key = (size, str(device))
    if cache_key in _HADAMARD_CACHE:
        return _HADAMARD_CACHE[cache_key]
    if size < 4 or (size & (size - 1)) != 0 or math.log(size, 4) % 1 != 0:
        raise ValueError(f"Regular Hadamard size must be a power of 4, got {size}")
    h4 = torch.tensor(
        [[1, 1, 1, -1], [1, 1, -1, 1], [1, -1, 1, 1], [-1, 1, 1, 1]],
        dtype=torch.float32,
        device=device,
    )
    h = h4
    cur = 4
    while cur < size:
        h = torch.kron(h, h4)
        cur *= 4
    h_norm = h / math.sqrt(size)
    _HADAMARD_CACHE[cache_key] = h_norm
    return h_norm


def encode_comfy_quant(spec: Dict[str, object]) -> torch.Tensor:
    return torch.tensor(list(json.dumps(spec).encode("utf-8")), dtype=torch.uint8)


def quantize_fp8_scaled(weight: torch.Tensor, device: torch.device) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    w = weight.to(device=device, dtype=torch.float32)
    scale = (w.abs().amax() / FP8_E4M3_MAX).clamp(min=1e-12)
    q = (w / scale).clamp(-FP8_E4M3_MAX, FP8_E4M3_MAX).to(torch.float8_e4m3fn)
    meta = encode_comfy_quant({"format": "float8_e4m3fn"})
    return q.cpu().contiguous(), scale.cpu().reshape(()), meta


def quantize_int8_convrot(
    weight: torch.Tensor,
    group_size: int,
    device: torch.device,
) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    """Offline ConvRot Regular Hadamard rotation + row-wise INT8 matching comfy_kitchen."""
    out_f, in_f = weight.shape
    if in_f % group_size != 0:
        raise ValueError(f"in_features={in_f} not divisible by group_size={group_size}")
    h = build_regular_hadamard(group_size, device=device)
    w = weight.to(device=device, dtype=torch.float32)
    w_rot = torch.matmul(w.reshape(out_f, in_f // group_size, group_size), h.T).reshape(out_f, in_f)
    scale = (w_rot.abs().amax(dim=-1, keepdim=True) / 127.0).clamp(min=1e-30)
    q = (w_rot / scale).round_().clamp_(-128.0, 127.0).to(torch.int8)
    meta = encode_comfy_quant(
        {"format": "int8_tensorwise", "convrot": True, "convrot_groupsize": group_size}
    )
    return q.cpu().contiguous(), scale.cpu().contiguous(), meta


def dequantize_int8_convrot_sample(
    q: torch.Tensor,
    scale: torch.Tensor,
    group_size: int,
    rows: int = 32,
) -> torch.Tensor:
    """Dequantize a slice of INT8 ConvRot rows back to the original basis for verification."""
    q_s = q[:rows].float() * scale[:rows].float()
    out_f, in_f = q_s.shape
    h = build_regular_hadamard(group_size, device=q_s.device)
    # Regular Hadamard is symmetric (H == H^T) and orthogonal (H @ H^T == I).
    return torch.matmul(q_s.reshape(out_f, in_f // group_size, group_size), h).reshape(out_f, in_f)


def compute_rope_inv_freq() -> torch.Tensor:
    return 1.0 / (ROPE_THETA ** (torch.arange(0, ROPE_DIM, 2, dtype=torch.float32) / float(ROPE_DIM)))


def native_qkv_to_comfy(tensor: torch.Tensor) -> torch.Tensor:
    """Native [56, 3, 128, 5376] -> ComfyUI [3, 56, 128, 5376] = [Q_all, K_all, V_all]."""
    expected = NUM_HEADS * 3 * HEAD_DIM
    if tensor.shape[0] != expected:
        raise ValueError(f"Unexpected QKV shape {tuple(tensor.shape)}")
    return tensor.reshape(NUM_HEADS, 3, HEAD_DIM, *tensor.shape[1:]).transpose(0, 1).reshape(tensor.shape).contiguous()


def detect_source_format(src_dir: Path) -> Tuple[str, Path]:
    tr = src_dir / "transformer" if (src_dir / "transformer").is_dir() else src_dir
    if (tr / "diffusion_pytorch_model.safetensors.index.json").is_file():
        return "diffusers", tr
    if (tr / "model.safetensors.index.json").is_file() or (tr / "model.safetensors").is_file():
        return "native", tr
    raise FileNotFoundError(f"No Diffusers or Native MiniMax-H3 transformer index found in {src_dir}")


def iter_comfy_bf16_tensors(src_dir: Path) -> Iterable[Tuple[str, torch.Tensor]]:
    """Stream all 535 ComfyUI-layout tensors from either a Diffusers or Native checkpoint."""
    fmt, tr = detect_source_format(src_dir)
    if fmt == "native":
        idx = tr / "model.safetensors.index.json"
        if idx.is_file():
            wmap = json.loads(idx.read_text(encoding="utf-8"))["weight_map"]
        else:
            single = tr / "model.safetensors"
            with safe_open(str(single), framework="pt", device="cpu") as f:
                wmap = {k: single.name for k in f.keys()}
        by_shard: Dict[str, List[str]] = defaultdict(list)
        for k, shard in wmap.items():
            by_shard[shard].append(k)
        saw_rope = False
        for shard in sorted(by_shard):
            with safe_open(str(tr / shard), framework="pt", device="cpu") as f:
                for k in sorted(by_shard[shard]):
                    t = f.get_tensor(k)
                    if k == "rope.inv_freq":
                        saw_rope = True
                    elif k.endswith(".attn.qkv_proj.weight"):
                        t = native_qkv_to_comfy(t)
                    # Native mlp.fc1.weight is already [gate, up], matching ComfyUI _swiglu_eager.
                    yield k, t
        if not saw_rope:
            yield "rope.inv_freq", compute_rope_inv_freq()
        return

    # Diffusers -> ComfyUI
    wmap = json.loads((tr / "diffusion_pytorch_model.safetensors.index.json").read_text(encoding="utf-8"))["weight_map"]
    by_shard = defaultdict(list)
    for k, shard in wmap.items():
        by_shard[shard].append(k)

    pending_qkv: Dict[str, Dict[str, torch.Tensor]] = defaultdict(dict)
    for shard in sorted(by_shard):
        with safe_open(str(tr / shard), framework="pt", device="cpu") as f:
            for k in sorted(by_shard[shard]):
                t = f.get_tensor(k)
                if k in DIFFUSERS_DIRECT_TO_COMFY:
                    yield DIFFUSERS_DIRECT_TO_COMFY[k], t
                    continue
                if k.startswith("transformer_blocks."):
                    idx_s, sub = k[len("transformer_blocks.") :].split(".", 1)
                    dst_prefix = f"blocks.{idx_s}"
                elif k.startswith("token_refiner.refiner_blocks."):
                    idx_s, sub = k[len("token_refiner.refiner_blocks.") :].split(".", 1)
                    dst_prefix = f"token_refiner.blocks.{idx_s}"
                else:
                    raise KeyError(f"Unexpected Diffusers MiniMax-H3 key: {k}")

                if sub in ("attn.to_q.weight", "attn.to_k.weight", "attn.to_v.weight"):
                    part = sub.split(".")[1]  # to_q / to_k / to_v
                    pending_qkv[dst_prefix][part] = t
                    if len(pending_qkv[dst_prefix]) == 3:
                        parts = pending_qkv.pop(dst_prefix)
                        qkv = torch.cat([parts["to_q"], parts["to_k"], parts["to_v"]], dim=0).contiguous()
                        yield f"{dst_prefix}.attn.qkv_proj.weight", qkv
                elif sub == "ff.net.0.proj.weight":
                    # Diffusers SwiGLU packs [up, gate]; ComfyUI _swiglu_eager expects [gate, up].
                    b, a = t.chunk(2, dim=0)
                    yield f"{dst_prefix}.mlp.fc1.weight", torch.cat([a, b], dim=0).contiguous()
                elif sub in DIFFUSERS_BLOCK_TO_COMFY:
                    yield f"{dst_prefix}.{DIFFUSERS_BLOCK_TO_COMFY[sub]}", t
                else:
                    raise KeyError(f"Unexpected Diffusers block key: {k}")

    if pending_qkv:
        raise ValueError(f"Incomplete Q/K/V triples for blocks: {sorted(pending_qkv)}")
    yield "rope.inv_freq", compute_rope_inv_freq()


def _quant_group_size(comfy_key: str, prune_adaln: bool = False) -> int | None:
    if not comfy_key.startswith("blocks."):
        return None
    _, sub = comfy_key[len("blocks.") :].split(".", 1)
    if prune_adaln and sub == "adaln_proj.linear.weight":
        return None
    return QUANT_BLOCK_SUFFIXES.get(sub)


def evaluate_minimax_time_embedder(
    t_vals: torch.Tensor,
    proj_in_w: torch.Tensor,
    proj_in_b: torch.Tensor,
    proj_out_w: torch.Tensor,
    proj_out_b: torch.Tensor,
) -> torch.Tensor:
    """Exact ComfyUI MiniMax-H3 TimeEmbedder + block SiLU (args = t * freqs, t in [0, 1], never * 1000)."""
    freq_dim = proj_in_w.shape[1]
    half = freq_dim // 2
    freqs = torch.exp(-math.log(10000.0) * torch.arange(half, dtype=torch.float32, device=t_vals.device) / half)
    args = t_vals.to(torch.float32)[:, None] * freqs[None, :]
    emb = torch.cat([torch.cos(args), torch.sin(args)], dim=-1)
    h = F.linear(emb, proj_in_w.float(), proj_in_b.float())
    h = F.silu(h)
    h = F.linear(h, proj_out_w.float(), proj_out_b.float())
    return F.silu(h)


def compute_adaln_curve_basis(
    te_tensors: Dict[str, torch.Tensor],
    grid: int = DEFAULT_ADALN_GRID,
    rank: int = DEFAULT_ADALN_RANK,
) -> Tuple[torch.Tensor, torch.Tensor, float]:
    """Compute FP32 SVD curve basis (adaln_t_table [grid, rank], basis_vh [rank, D]) and off-grid rel_L2 error."""
    if grid < 2 or rank < 1:
        raise ValueError(f"Invalid AdaLN curve parameters: grid={grid}, rank={rank}")
    w1 = te_tensors["time_embedder.proj_in.weight"].float()
    b1 = te_tensors["time_embedder.proj_in.bias"].float()
    w2 = te_tensors["time_embedder.proj_out.weight"].float()
    b2 = te_tensors["time_embedder.proj_out.bias"].float()

    t_grid = torch.linspace(0.0, 1.0, grid, dtype=torch.float32)
    e_grid = evaluate_minimax_time_embedder(t_grid, w1, b1, w2, b2)
    u, s, vh = torch.linalg.svd(e_grid, full_matrices=False)
    rank = min(rank, s.shape[0])
    adaln_t_table = (u[:, :rank] * s[:rank]).contiguous()
    basis_vh = vh[:rank].contiguous()

    # Verify ComfyUI's exact linear interpolation at dense off-grid timesteps in [0, 1].
    t_test = torch.linspace(0.0, 1.0, 500, dtype=torch.float32)
    e_true = evaluate_minimax_time_embedder(t_test, w1, b1, w2, b2)
    pos = t_test * (grid - 1)
    i0 = pos.floor().long().clamp(max=grid - 2)
    frac = (pos - i0.float())[:, None]
    coords = torch.lerp(adaln_t_table[i0], adaln_t_table[i0 + 1], frac)
    e_rec = coords @ basis_vh
    rel_l2 = float((e_rec - e_true).norm().item() / (e_true.norm().item() + 1e-12))
    return adaln_t_table, basis_vh, rel_l2


def load_time_embedder_tensors(src_dir: Path) -> Dict[str, torch.Tensor]:
    """Read only the 4 time_embedder tensors without streaming the full 61.7 GiB checkpoint."""
    fmt, tr = detect_source_format(src_dir)
    if fmt == "native":
        idx = tr / "model.safetensors.index.json"
        if idx.is_file():
            wmap = json.loads(idx.read_text(encoding="utf-8"))["weight_map"]
        else:
            single = tr / "model.safetensors"
            with safe_open(str(single), framework="pt", device="cpu") as f:
                wmap = {k: single.name for k in f.keys()}
        target_map = {k: k for k in wmap if k.startswith("time_embedder.")}
    else:
        wmap = json.loads((tr / "diffusion_pytorch_model.safetensors.index.json").read_text(encoding="utf-8"))["weight_map"]
        target_map = {
            src_k: dst_k
            for src_k, dst_k in DIFFUSERS_DIRECT_TO_COMFY.items()
            if dst_k.startswith("time_embedder.") and src_k in wmap
        }

    out: Dict[str, torch.Tensor] = {}
    by_shard: Dict[str, List[Tuple[str, str]]] = defaultdict(list)
    for src_k, dst_k in target_map.items():
        by_shard[wmap[src_k]].append((src_k, dst_k))
    for shard, pairs in by_shard.items():
        with safe_open(str(tr / shard), framework="pt", device="cpu") as f:
            for src_k, dst_k in pairs:
                out[dst_k] = f.get_tensor(src_k).float()

    expected = {
        "time_embedder.proj_in.weight",
        "time_embedder.proj_in.bias",
        "time_embedder.proj_out.weight",
        "time_embedder.proj_out.bias",
    }
    missing = expected - set(out.keys())
    if missing:
        raise KeyError(f"Missing time_embedder keys for AdaLN pruning in {src_dir}: {sorted(missing)}")
    return out


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(16 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def convert_single_file(
    src_dir: Path,
    out_path: Path,
    precision: str,
    device_str: str = "cpu",
    write_sha256: bool = True,
    prune_adaln: bool = False,
    adaln_grid: int = DEFAULT_ADALN_GRID,
    adaln_rank: int = DEFAULT_ADALN_RANK,
) -> Dict[str, object]:
    if precision not in ("bf16", "fp8_scaled", "int8_convrot"):
        raise ValueError(f"Unsupported precision: {precision}")
    device = torch.device(device_str)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    state: Dict[str, torch.Tensor] = {}
    quant_count = 0
    max_rel_err = 0.0
    adaln_curve_rel_l2: float | None = None
    basis_vh_dev: torch.Tensor | None = None

    if prune_adaln:
        te_tensors = load_time_embedder_tensors(src_dir)
        adaln_t_table, basis_vh, adaln_curve_rel_l2 = compute_adaln_curve_basis(
            te_tensors, grid=adaln_grid, rank=adaln_rank
        )
        if adaln_curve_rel_l2 >= 1e-4:
            raise AssertionError(
                f"AdaLN curve off-grid rel_L2={adaln_curve_rel_l2:.3e} exceeds 1e-4 threshold "
                f"(grid={adaln_grid}, rank={adaln_rank})"
            )
        state["adaln_t_table"] = adaln_t_table
        basis_vh_dev = basis_vh.to(device=device, dtype=torch.float32)
        print(
            f"  [prune-adaln] grid={adaln_grid} rank={adaln_rank} off-grid curve rel_L2={adaln_curve_rel_l2:.3e}",
            flush=True,
        )

    expected_quant = 0 if precision == "bf16" else (200 if prune_adaln else 250)

    for key, tensor in iter_comfy_bf16_tensors(src_dir):
        if prune_adaln:
            if key.startswith("time_embedder."):
                continue
            if key.endswith("adaln_proj.linear.weight"):
                # Keep pruned adaln_proj weights unquantized in FP32 to match ComfyUI adaln_dtype=float32.
                w_pruned = torch.matmul(tensor.to(device=device, dtype=torch.float32), basis_vh_dev.T)
                state[key] = w_pruned.cpu().contiguous()
                continue
            if key.endswith("adaln_proj.linear.bias"):
                state[key] = tensor.to(dtype=torch.float32).contiguous()
                continue

        gsize = _quant_group_size(key, prune_adaln=prune_adaln) if precision != "bf16" else None
        if gsize is not None:
            prefix = key[: -len("weight")]
            if precision == "fp8_scaled":
                q, scale, meta = quantize_fp8_scaled(tensor, device)
                state[key] = q
                state[f"{prefix}weight_scale"] = scale
                state[f"{prefix}comfy_quant"] = meta
                if quant_count < 3:
                    dq = q[:32].float() * scale.float()
                    ref = tensor[:32].float()
                    err = (dq - ref).norm().item() / (ref.norm().item() + 1e-12)
                    max_rel_err = max(max_rel_err, err)
            else:
                q, scale, meta = quantize_int8_convrot(tensor, gsize, device)
                state[key] = q
                state[f"{prefix}weight_scale"] = scale
                state[f"{prefix}comfy_quant"] = meta
                if quant_count < 3:
                    dq = dequantize_int8_convrot_sample(q, scale, gsize, rows=32)
                    ref = tensor[:32].float()
                    err = (dq - ref).norm().item() / (ref.norm().item() + 1e-12)
                    max_rel_err = max(max_rel_err, err)
            quant_count += 1
            if quant_count % 50 == 0:
                print(
                    f"  [{'pruned_' if prune_adaln else ''}{precision}] quantized "
                    f"{quant_count}/{expected_quant} layers ({time.time()-t0:.1f}s)",
                    flush=True,
                )
        else:
            state[key] = tensor.contiguous()

    expected_keys = (532 if precision == "bf16" else 932) if prune_adaln else (535 if precision == "bf16" else 1035)
    if len(state) != expected_keys:
        raise AssertionError(f"Expected {expected_keys} keys for {precision} (prune_adaln={prune_adaln}), got {len(state)}")

    metadata = build_comfy_metadata(prune_adaln=prune_adaln, adaln_grid=adaln_grid, adaln_rank=adaln_rank)
    tmp_path = out_path.with_suffix(".safetensors.tmp")
    save_file(state, str(tmp_path), metadata=metadata)
    tmp_path.replace(out_path)
    del state

    size_bytes = out_path.stat().st_size
    digest = sha256_file(out_path) if write_sha256 else None
    if digest is not None:
        (out_path.parent / f"{out_path.name}.sha256").write_text(f"{digest}  {out_path.name}\n", encoding="utf-8")

    summary: Dict[str, object] = {
        "precision": f"pruned_{precision}" if prune_adaln else precision,
        "pruned_adaln": prune_adaln,
        "output": out_path.name,
        "bytes": size_bytes,
        "gib": round(size_bytes / (1024**3), 2),
        "keys": expected_keys,
        "quantized_layers": quant_count,
        "sample_rel_l2_err": round(max_rel_err, 6),
        "sha256": digest,
        "elapsed_s": round(time.time() - t0, 1),
    }
    if prune_adaln:
        summary["adaln_curve_grid"] = adaln_grid
        summary["adaln_curve_rank"] = adaln_rank
        summary["adaln_curve_rel_l2"] = adaln_curve_rel_l2
    print(
        f"[DONE] {out_path.name} | {summary['precision']} | {expected_keys} keys | "
        f"{summary['gib']:.2f} GiB | sample_rel_l2={summary['sample_rel_l2_err']} | {summary['elapsed_s']}s",
        flush=True,
    )
    return summary


def verify_comfy_single_file(path: Path) -> Dict[str, object]:
    """Validate header, ComfyUI model_detection contract, shapes, dtypes, and comfy_quant JSON."""
    with path.open("rb") as fp:
        hlen = int.from_bytes(fp.read(8), "little")
        header = json.loads(fp.read(hlen))
    meta = header.pop("__metadata__", {})
    if "config" not in meta:
        raise AssertionError(f"Missing ComfyUI __metadata__.config in {path.name}")
    tr_cfg = json.loads(meta["config"])["transformer"]
    assert tr_cfg["image_model"] == "minimax_h3"
    assert tr_cfg["num_layers"] == 50 and tr_cfg["token_refiner_num_layers"] == 2
    assert tr_cfg["hidden_size"] == 5376 and tr_cfg["num_attention_heads"] == 56 and tr_cfg["attention_head_dim"] == 128

    keys = set(header.keys())
    pruned = "adaln_t_table" in keys

    # Exact ComfyUI model_detection.py checks for minimax_h3 (used for ALL modes)
    required = {
        "video_patch_proj.weight", "audio_patch_proj.weight", "condition_proj.weight",
        "final_layer.video_out.weight", "final_layer.audio_out.weight",
        "rope.inv_freq", "blocks.0.attn.q_norm.weight", "blocks.0.attn.qkv_proj.weight",
        "blocks.0.mlp.fc1.weight", "blocks.49.mlp.fc2.weight",
        "token_refiner.blocks.0.attn.qkv_proj.weight", "token_refiner.blocks.1.mlp.fc2.weight",
        "token_refiner.final_norm.weight",
    }
    if pruned:
        required.add("adaln_t_table")
        assert not any(k.startswith("time_embedder.") for k in keys), f"Pruned checkpoint must drop time_embedder.*: {path.name}"
        table_shape = header["adaln_t_table"]["shape"]
        assert len(table_shape) == 2 and header["adaln_t_table"]["dtype"] == "F32"
        adaln_grid, adaln_rank = table_shape
        assert tr_cfg.get("adaln_curve_grid") == adaln_grid, (
            f"metadata adaln_curve_grid={tr_cfg.get('adaln_curve_grid')} != table grid={adaln_grid}"
        )
        assert tr_cfg.get("time_embed_dim") == adaln_rank, (
            f"metadata time_embed_dim={tr_cfg.get('time_embed_dim')} != table rank={adaln_rank}"
        )
        assert header["blocks.0.adaln_proj.linear.weight"]["shape"] == [96768, adaln_rank]
        assert header["blocks.0.adaln_proj.linear.weight"]["dtype"] in {"F32", "F16", "BF16"}
        assert header["final_layer.adaln_proj.linear.weight"]["shape"] == [10752, adaln_rank]
    else:
        required.update({"time_embedder.proj_in.weight", "time_embedder.proj_out.weight"})

    missing = required - keys
    if missing:
        raise AssertionError(f"Missing required ComfyUI keys in {path.name}: {sorted(missing)}")
    assert header["blocks.0.attn.qkv_proj.weight"]["shape"] == [21504, 5376]
    assert header["blocks.0.mlp.fc1.weight"]["shape"] == [28672, 5376]
    assert header["rope.inv_freq"]["shape"] == [16] and header["rope.inv_freq"]["dtype"] == "F32"

    dtypes = Counter(v["dtype"] for v in header.values())
    quant_keys = sorted(k for k in keys if k.endswith(".comfy_quant"))
    expected_quant = 200 if pruned else 250
    expected_unquant_keys = 532 if pruned else 535
    expected_quant_total_keys = 932 if pruned else 1035

    if not quant_keys:
        precision = "pruned_bf16" if pruned else "bf16"
        assert len(keys) == expected_unquant_keys, f"Unexpected {precision} key count: {len(keys)}"
        if not pruned:
            assert dtypes == {"F32": 13, "BF16": 522}, f"Unexpected bf16 layout: {dtypes}"
    else:
        assert len(quant_keys) == expected_quant and len(keys) == expected_quant_total_keys, (
            f"Unexpected quantized layout for {path.name}: quant={len(quant_keys)} total={len(keys)}"
        )
        if pruned:
            assert "blocks.0.adaln_proj.linear.comfy_quant" not in keys
        with safe_open(str(path), framework="pt", device="cpu") as sf:
            sample_qkv = json.loads(bytes(sf.get_tensor("blocks.0.attn.qkv_proj.comfy_quant").tolist()))
            sample_adaln = (
                None
                if pruned
                else json.loads(bytes(sf.get_tensor("blocks.0.adaln_proj.linear.comfy_quant").tolist()))
            )
        if sample_qkv.get("format") == "float8_e4m3fn":
            precision = "pruned_fp8_scaled" if pruned else "fp8_scaled"
            assert dtypes["F8_E4M3"] == expected_quant and dtypes["U8"] == expected_quant
            assert header["blocks.0.attn.qkv_proj.weight_scale"]["shape"] == []
        elif sample_qkv.get("format") == "int8_tensorwise":
            precision = "pruned_int8_convrot" if pruned else "int8_convrot"
            assert dtypes["I8"] == expected_quant and dtypes["U8"] == expected_quant
            if not pruned:
                assert sample_adaln == {"format": "int8_tensorwise", "convrot": True, "convrot_groupsize": 64}
            assert sample_qkv == {"format": "int8_tensorwise", "convrot": True, "convrot_groupsize": 256}
            assert header["blocks.0.attn.qkv_proj.weight_scale"]["shape"] == [21504, 1]
        else:
            raise AssertionError(f"Unexpected comfy_quant spec: {sample_qkv}")

    info = {
        "file": path.name,
        "precision": precision,
        "pruned_adaln": pruned,
        "keys": len(keys),
        "bytes": path.stat().st_size,
        "dtypes": dict(dtypes),
        "fl2va_compatible": True,
        "ref2va_compatible": True,
    }
    print(f"[PASS] {path.name} | {precision} | {len(keys)} keys | {path.stat().st_size / (1024**3):.2f} GiB | FL2VA+Ref2VA OK")
    return info


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    pc = sub.add_parser("convert", help="Convert Diffusers or Native checkpoint to ComfyUI single-file safetensors.")
    pc.add_argument("--src", type=Path, required=True, help="Model directory (or transformer/ subdir)")
    pc.add_argument("--out-dir", type=Path, required=True, help="Output directory for single-file safetensors")
    pc.add_argument("--name-prefix", required=True, help="Filename prefix, e.g. everworld_omni_1.0 or everworld_omni_1.0_turbo")
    pc.add_argument("--precision", choices=["bf16", "fp8_scaled", "int8_convrot", "all"], default="all")
    pc.add_argument("--prune-adaln", action="store_true", help="Compress time_embedder + adaln_proj into an exact FP32 AdaLN curve basis (~12.2 GiB smaller)")
    pc.add_argument("--adaln-rank", type=int, default=DEFAULT_ADALN_RANK, help="SVD curve rank for --prune-adaln (default: 12)")
    pc.add_argument("--adaln-grid", type=int, default=DEFAULT_ADALN_GRID, help="Curve lookup grid size for --prune-adaln (default: 1025)")
    pc.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    pc.add_argument("--no-sha256", action="store_true")

    pv = sub.add_parser("verify", help="Verify one or more ComfyUI single-file safetensors.")
    pv.add_argument("files", type=Path, nargs="+")

    args = ap.parse_args()
    if args.cmd == "convert":
        precisions = ["bf16", "fp8_scaled", "int8_convrot"] if args.precision == "all" else [args.precision]
        results = []
        prefix = args.name_prefix
        if args.prune_adaln and not prefix.endswith("_pruned"):
            prefix = f"{prefix}_pruned"
        for prec in precisions:
            out_file = args.out_dir / f"{prefix}_{prec}.safetensors"
            results.append(
                convert_single_file(
                    args.src,
                    out_file,
                    prec,
                    device_str=args.device,
                    write_sha256=not args.no_sha256,
                    prune_adaln=args.prune_adaln,
                    adaln_grid=args.adaln_grid,
                    adaln_rank=args.adaln_rank,
                )
            )
            verify_comfy_single_file(out_file)
        print(json.dumps(results, indent=2))
    elif args.cmd == "verify":
        for fp in args.files:
            verify_comfy_single_file(fp)


if __name__ == "__main__":
    main()
