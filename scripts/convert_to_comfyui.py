#!/usr/bin/env python3
"""Convert EverWorld-Omni-1.0 (Base or Turbo) into ComfyUI single-file safetensors.

Produces single-file diffusion_models checkpoints aligned with Comfy-Org/MiniMax-H3:
  - bf16          : 535 keys (13 FP32 + 522 BF16), exact ComfyUI metadata config
  - fp8_scaled    : 1035 keys (250 FP8 E4M3 block linears + weight_scale + comfy_quant,
                    dynamic activation scaling; remaining 285 keys preserved in BF16/FP32)
  - int8_convrot  : 1035 keys (250 INT8 block linears rotated with comfy_kitchen's Regular
                    Hadamard matrix: groupsize=64 for adaln_proj.linear, groupsize=256 for
                    attn/mlp linears + per-row FP32 weight_scale + comfy_quant)

The resulting single file loads directly into ComfyUI's UNETLoader for ALL four modes
(T2VA, I2VA, FL2VA and REF2VA), replacing both FL2VA and Ref2VA checkpoints with one file.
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
from safetensors import safe_open
from safetensors.torch import save_file

NUM_HEADS = 56
HEAD_DIM = 128
HIDDEN_SIZE = 5376
NUM_LAYERS = 50
NUM_REFINER_LAYERS = 2
ROPE_THETA = 10000.0
ROPE_DIM = 32  # rope.inv_freq has length 16

COMFY_CONFIG_METADATA = {
    "config": json.dumps(
        {
            "transformer": {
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
        }
    )
}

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


def _quant_group_size(comfy_key: str) -> int | None:
    if not comfy_key.startswith("blocks."):
        return None
    _, sub = comfy_key[len("blocks.") :].split(".", 1)
    return QUANT_BLOCK_SUFFIXES.get(sub)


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
) -> Dict[str, object]:
    if precision not in ("bf16", "fp8_scaled", "int8_convrot"):
        raise ValueError(f"Unsupported precision: {precision}")
    device = torch.device(device_str)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    state: Dict[str, torch.Tensor] = {}
    quant_count = 0
    max_rel_err = 0.0

    for key, tensor in iter_comfy_bf16_tensors(src_dir):
        gsize = _quant_group_size(key) if precision != "bf16" else None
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
                print(f"  [{precision}] quantized {quant_count}/250 layers ({time.time()-t0:.1f}s)", flush=True)
        else:
            state[key] = tensor.contiguous()

    expected_keys = 535 if precision == "bf16" else 1035
    if len(state) != expected_keys:
        raise AssertionError(f"Expected {expected_keys} keys for {precision}, got {len(state)}")

    tmp_path = out_path.with_suffix(".safetensors.tmp")
    save_file(state, str(tmp_path), metadata=COMFY_CONFIG_METADATA)
    tmp_path.replace(out_path)
    del state

    size_bytes = out_path.stat().st_size
    digest = sha256_file(out_path) if write_sha256 else None
    if digest is not None:
        (out_path.parent / f"{out_path.name}.sha256").write_text(f"{digest}  {out_path.name}\n", encoding="utf-8")

    summary = {
        "precision": precision,
        "output": out_path.name,
        "bytes": size_bytes,
        "gib": round(size_bytes / (1024**3), 2),
        "keys": expected_keys,
        "quantized_layers": quant_count,
        "sample_rel_l2_err": round(max_rel_err, 6),
        "sha256": digest,
        "elapsed_s": round(time.time() - t0, 1),
    }
    print(
        f"[DONE] {out_path.name} | {precision} | {expected_keys} keys | "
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
    # Exact ComfyUI model_detection.py checks for minimax_h3 (used for BOTH FL2VA and Ref2VA slots)
    required = {
        "video_patch_proj.weight", "audio_patch_proj.weight", "condition_proj.weight",
        "final_layer.video_out.weight", "final_layer.audio_out.weight",
        "time_embedder.proj_in.weight", "time_embedder.proj_out.weight",
        "rope.inv_freq", "blocks.0.attn.q_norm.weight", "blocks.0.attn.qkv_proj.weight",
        "blocks.0.mlp.fc1.weight", "blocks.49.mlp.fc2.weight",
        "token_refiner.blocks.0.attn.qkv_proj.weight", "token_refiner.blocks.1.mlp.fc2.weight",
        "token_refiner.final_norm.weight",
    }
    missing = required - keys
    if missing:
        raise AssertionError(f"Missing required ComfyUI keys in {path.name}: {sorted(missing)}")
    assert header["blocks.0.attn.qkv_proj.weight"]["shape"] == [21504, 5376]
    assert header["blocks.0.mlp.fc1.weight"]["shape"] == [28672, 5376]
    assert header["rope.inv_freq"]["shape"] == [16] and header["rope.inv_freq"]["dtype"] == "F32"

    dtypes = Counter(v["dtype"] for v in header.values())
    quant_keys = sorted(k for k in keys if k.endswith(".comfy_quant"))
    if not quant_keys:
        precision = "bf16"
        assert len(keys) == 535 and dtypes == {"F32": 13, "BF16": 522}, f"Unexpected bf16 layout: {dtypes}"
    else:
        assert len(quant_keys) == 250 and len(keys) == 1035
        with safe_open(str(path), framework="pt", device="cpu") as sf:
            sample_adaln = json.loads(bytes(sf.get_tensor("blocks.0.adaln_proj.linear.comfy_quant").tolist()))
            sample_qkv = json.loads(bytes(sf.get_tensor("blocks.0.attn.qkv_proj.comfy_quant").tolist()))
        if sample_qkv.get("format") == "float8_e4m3fn":
            precision = "fp8_scaled"
            assert dtypes["F8_E4M3"] == 250 and dtypes["U8"] == 250
            assert header["blocks.0.attn.qkv_proj.weight_scale"]["shape"] == []
        elif sample_qkv.get("format") == "int8_tensorwise":
            precision = "int8_convrot"
            assert dtypes["I8"] == 250 and dtypes["U8"] == 250
            assert sample_adaln == {"format": "int8_tensorwise", "convrot": True, "convrot_groupsize": 64}
            assert sample_qkv == {"format": "int8_tensorwise", "convrot": True, "convrot_groupsize": 256}
            assert header["blocks.0.attn.qkv_proj.weight_scale"]["shape"] == [21504, 1]
        else:
            raise AssertionError(f"Unexpected comfy_quant spec: {sample_qkv}")

    info = {
        "file": path.name,
        "precision": precision,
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
    pc.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    pc.add_argument("--no-sha256", action="store_true")

    pv = sub.add_parser("verify", help="Verify one or more ComfyUI single-file safetensors.")
    pv.add_argument("files", type=Path, nargs="+")

    args = ap.parse_args()
    if args.cmd == "convert":
        precisions = ["bf16", "fp8_scaled", "int8_convrot"] if args.precision == "all" else [args.precision]
        results = []
        for prec in precisions:
            out_file = args.out_dir / f"{args.name_prefix}_{prec}.safetensors"
            results.append(convert_single_file(args.src, out_file, prec, device_str=args.device, write_sha256=not args.no_sha256))
            verify_comfy_single_file(out_file)
        print(json.dumps(results, indent=2))
    elif args.cmd == "verify":
        for fp in args.files:
            verify_comfy_single_file(fp)


if __name__ == "__main__":
    main()
