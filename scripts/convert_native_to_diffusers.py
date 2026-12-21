#!/usr/bin/env python3
"""Map 535 native H3 tensor names to 638 Diffusers tensors, one shard at a time."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from collections import defaultdict
from pathlib import Path
from typing import Dict, Iterable, List, Tuple

import torch
from safetensors import safe_open
from safetensors.torch import save_file

DIRECT_MAP: Dict[str, str] = {
    "audio_patch_proj.bias": "audio_proj_in.bias",
    "audio_patch_proj.weight": "audio_proj_in.weight",
    "video_patch_proj.bias": "proj_in.bias",
    "video_patch_proj.weight": "proj_in.weight",
    "condition_proj.bias": "context_embedder.bias",
    "condition_proj.weight": "context_embedder.weight",
    "time_embedder.proj_in.bias": "time_embedder.linear_1.bias",
    "time_embedder.proj_in.weight": "time_embedder.linear_1.weight",
    "time_embedder.proj_out.bias": "time_embedder.linear_2.bias",
    "time_embedder.proj_out.weight": "time_embedder.linear_2.weight",
    "final_layer.adaln_proj.linear.bias": "norm_out.linear.bias",
    "final_layer.adaln_proj.linear.weight": "norm_out.linear.weight",
    "final_layer.norm.weight": "norm_out.norm.weight",
    "final_layer.audio_out.bias": "audio_proj_out.bias",
    "final_layer.audio_out.weight": "audio_proj_out.weight",
    "final_layer.video_out.bias": "proj_out.bias",
    "final_layer.video_out.weight": "proj_out.weight",
    "token_refiner.final_norm.weight": "token_refiner.final_norm.weight",
}

SKIP_KEYS = {"rope.inv_freq"}

DIFFUSERS_CONFIG = {
    "_class_name": "MiniMaxH3Transformer3DModel",
    "_diffusers_version": "0.36.0.dev0",
    "num_attention_heads": 56,
    "attention_head_dim": 128,
    "hidden_size": 5376,
    "num_layers": 50,
    "num_refiner_layers": 2,
    "ffn_dim": 14336,
    "in_channels": 24,
    "audio_in_channels": 32,
    "patch_size": [1, 2, 2],
    "text_dim": 5120,
    "freq_dim": 256,
    "time_embed_hidden_dim": 5376,
    "time_embed_dim": 2688,
    "rope_freq_dim": 16,
    "rope_theta": 10000.0,
    "norm_eps": 1e-05,
    "qk_norm_eps": 1e-05,
    "final_norm_eps": 1e-05,
}


def map_native_tensor(
    key: str,
    tensor: torch.Tensor,
    num_heads: int = 56,
    head_dim: int = 128,
) -> List[Tuple[str, torch.Tensor]]:
    """Map one native MiniMaxH3DiTModel tensor to 0, 1, or 3 Diffusers tensors."""
    if key in SKIP_KEYS:
        return []
    if key in DIRECT_MAP:
        return [(DIRECT_MAP[key], tensor)]

    # Block prefix normalization
    if key.startswith("blocks."):
        rest = key[len("blocks.") :]
        idx, sub = rest.split(".", 1)
        dst_prefix = f"transformer_blocks.{idx}"
    elif key.startswith("token_refiner.blocks."):
        rest = key[len("token_refiner.blocks.") :]
        idx, sub = rest.split(".", 1)
        dst_prefix = f"token_refiner.refiner_blocks.{idx}"
    else:
        raise KeyError(f"Unexpected native MiniMax-H3 key: {key}")

    if sub == "attn.qkv_proj.weight":
        # Native layout is head-interleaved: (num_heads, 3, head_dim, hidden_size)
        hidden = tensor.shape[1]
        expected_rows = num_heads * 3 * head_dim
        if tensor.shape[0] != expected_rows:
            raise ValueError(f"Unexpected qkv shape for {key}: {tuple(tensor.shape)}")
        h = tensor.view(num_heads, 3, head_dim, hidden)
        q = h[:, 0].reshape(num_heads * head_dim, hidden).contiguous()
        k = h[:, 1].reshape(num_heads * head_dim, hidden).contiguous()
        v = h[:, 2].reshape(num_heads * head_dim, hidden).contiguous()
        return [
            (f"{dst_prefix}.attn.to_q.weight", q),
            (f"{dst_prefix}.attn.to_k.weight", k),
            (f"{dst_prefix}.attn.to_v.weight", v),
        ]

    if sub == "mlp.fc1.weight":
        # Native SwiGLU packs [a, b]; Diffusers packs [b, a]
        a, b = tensor.chunk(2, dim=0)
        return [(f"{dst_prefix}.ff.net.0.proj.weight", torch.cat([b, a], dim=0).contiguous())]

    block_direct = {
        "adaln_proj.linear.bias": "adaln_proj.linear.bias",
        "adaln_proj.linear.weight": "adaln_proj.linear.weight",
        "attn.k_norm.weight": "attn.norm_k.weight",
        "attn.q_norm.weight": "attn.norm_q.weight",
        "attn.out_proj.weight": "attn.to_out.0.weight",
        "mlp.fc2.weight": "ff.net.2.weight",
        "norm1.weight": "norm1.weight",
        "norm2.weight": "norm2.weight",
    }
    if sub not in block_direct:
        raise KeyError(f"Unexpected block sub-key in {key}: {sub}")
    return [(f"{dst_prefix}.{block_direct[sub]}", tensor)]


def load_native_weight_map(src_dir: Path) -> Dict[str, str]:
    idx_path = src_dir / "model.safetensors.index.json"
    if idx_path.is_file():
        return json.loads(idx_path.read_text(encoding="utf-8"))["weight_map"]
    single = src_dir / "model.safetensors"
    if single.is_file():
        with safe_open(str(single), framework="pt", device="cpu") as f:
            return {k: single.name for k in f.keys()}
    raise FileNotFoundError(f"No model.safetensors[.index.json] found in {src_dir}")


def verify_against_reference(native_dir: Path, ref_diffusers_dir: Path) -> None:
    """Verify bit-exactness across ALL 638 tensors against official Diffusers weights."""
    nat_map = load_native_weight_map(native_dir)
    ref_map = json.loads(
        (ref_diffusers_dir / "diffusion_pytorch_model.safetensors.index.json").read_text(encoding="utf-8")
    )["weight_map"]

    by_shard: Dict[str, List[str]] = defaultdict(list)
    for k, shard in nat_map.items():
        by_shard[shard].append(k)

    # Open reference shards lazily with small cache
    ref_files = {}
    checked = set()
    t0 = time.time()
    try:
        for shard_name in sorted(by_shard):
            with safe_open(str(native_dir / shard_name), framework="pt", device="cpu") as nf:
                for nk in by_shard[shard_name]:
                    nt = nf.get_tensor(nk)
                    for dk, dt_conv in map_native_tensor(nk, nt):
                        if dk not in ref_map:
                            raise AssertionError(f"Extra mapped key not in reference: {dk}")
                        rshard = ref_map[dk]
                        if rshard not in ref_files:
                            ref_files[rshard] = safe_open(str(ref_diffusers_dir / rshard), framework="pt", device="cpu")
                        dt_ref = ref_files[rshard].get_tensor(dk)
                        if dt_conv.dtype != dt_ref.dtype or dt_conv.shape != dt_ref.shape:
                            raise AssertionError(
                                f"Shape/dtype mismatch for {dk}: conv=({tuple(dt_conv.shape)},{dt_conv.dtype}) "
                                f"ref=({tuple(dt_ref.shape)},{dt_ref.dtype})"
                            )
                        if not torch.equal(dt_conv, dt_ref):
                            max_diff = (dt_conv.float() - dt_ref.float()).abs().max().item()
                            raise AssertionError(f"Bit mismatch on {dk}: max_diff={max_diff}")
                        checked.add(dk)
    finally:
        ref_files.clear()

    missing = set(ref_map.keys()) - checked
    if missing:
        raise AssertionError(f"Missing {len(missing)} keys vs reference: {sorted(missing)[:10]}")
    print(f"[PASS] Verified bit-exact equality on ALL {len(checked)}/{len(ref_map)} tensors in {time.time()-t0:.1f}s!")


def convert_streaming(
    src_dir: Path,
    dst_dir: Path,
    max_shard_bytes: int = 4_800_000_000,
    write_sha256: bool = True,
) -> Dict[str, object]:
    """Convert native safetensors shards to Diffusers sharded safetensors with exact config and index."""
    dst_dir.mkdir(parents=True, exist_ok=True)
    # Remove stale shards if re-running
    for old in dst_dir.glob("diffusion_pytorch_model*.safetensors"):
        old.unlink()

    nat_map = load_native_weight_map(src_dir)
    # Group by native shard so each native file is read exactly once
    by_shard: Dict[str, List[str]] = defaultdict(list)
    for k, shard in nat_map.items():
        by_shard[shard].append(k)

    # First pass: convert into temporary numbered shards, then rename to exact N-of-M
    temp_shards: List[Tuple[Path, List[str], int]] = []
    buf: Dict[str, torch.Tensor] = {}
    buf_bytes = 0
    total_bytes = 0
    total_tensors = 0
    t0 = time.time()

    def flush() -> None:
        nonlocal buf, buf_bytes
        if not buf:
            return
        idx = len(temp_shards) + 1
        tmp_path = dst_dir / f".tmp-shard-{idx:05d}.safetensors"
        save_file(buf, str(tmp_path), metadata={"format": "pt"})
        temp_shards.append((tmp_path, list(buf.keys()), buf_bytes))
        print(f"  wrote temp shard {idx:02d}: {len(buf)} tensors, {buf_bytes/1e9:.2f} GB ({time.time()-t0:.1f}s)", flush=True)
        buf = {}
        buf_bytes = 0

    for shard_name in sorted(by_shard):
        with safe_open(str(src_dir / shard_name), framework="pt", device="cpu") as nf:
            for nk in sorted(by_shard[shard_name]):
                nt = nf.get_tensor(nk)
                for dk, dt in map_native_tensor(nk, nt):
                    nbytes = dt.numel() * dt.element_size()
                    if buf and buf_bytes + nbytes > max_shard_bytes:
                        flush()
                    buf[dk] = dt
                    buf_bytes += nbytes
                    total_bytes += nbytes
                    total_tensors += 1
    flush()

    num_shards = len(temp_shards)
    weight_map: Dict[str, str] = {}
    sha_lines: List[str] = []
    for i, (tmp_path, keys, _) in enumerate(temp_shards, 1):
        final_name = f"diffusion_pytorch_model-{i:05d}-of-{num_shards:05d}.safetensors"
        final_path = dst_dir / final_name
        tmp_path.rename(final_path)
        for k in keys:
            weight_map[k] = final_name
        if write_sha256:
            h = hashlib.sha256()
            with final_path.open("rb") as f:
                for chunk in iter(lambda: f.read(16 * 1024 * 1024), b""):
                    h.update(chunk)
            sha_lines.append(f"{h.hexdigest()}  {final_name}")

    # Deterministic key ordering in index
    sorted_wm = {k: weight_map[k] for k in sorted(weight_map)}
    index_obj = {
        "metadata": {"total_size": total_bytes},
        "weight_map": sorted_wm,
    }
    (dst_dir / "diffusion_pytorch_model.safetensors.index.json").write_text(
        json.dumps(index_obj, indent=2) + "\n", encoding="utf-8"
    )
    (dst_dir / "config.json").write_text(
        json.dumps(DIFFUSERS_CONFIG, indent=2) + "\n", encoding="utf-8"
    )
    if write_sha256:
        (dst_dir / "SHA256SUMS").write_text("\n".join(sha_lines) + "\n", encoding="utf-8")

    summary = {
        "source": str(src_dir),
        "destination": str(dst_dir),
        "total_tensors": total_tensors,
        "num_shards": num_shards,
        "total_bytes": total_bytes,
        "elapsed_s": round(time.time() - t0, 2),
    }
    print(f"[DONE] Converted {total_tensors} tensors into {num_shards} shards ({total_bytes/1e9:.2f} GB) in {summary['elapsed_s']}s")
    return summary


def main() -> None:
    ap = argparse.ArgumentParser(description="Convert native MiniMax-H3 transformer weights to Diffusers format.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    pv = sub.add_parser("verify", help="Verify converter bit-exactness against official Diffusers weights.")
    pv.add_argument("--native", type=Path, required=True)
    pv.add_argument("--reference-diffusers", type=Path, required=True)

    pc = sub.add_parser("convert", help="Convert native MiniMax-H3 transformer to Diffusers sharded safetensors.")
    pc.add_argument("--src", type=Path, required=True)
    pc.add_argument("--dst", type=Path, required=True)
    pc.add_argument("--max-shard-gb", type=float, default=4.8)
    pc.add_argument("--no-sha256", action="store_true")

    args = ap.parse_args()
    if args.cmd == "verify":
        verify_against_reference(args.native, args.reference_diffusers)
    elif args.cmd == "convert":
        convert_streaming(
            args.src,
            args.dst,
            max_shard_bytes=int(args.max_shard_gb * 1e9),
            write_sha256=not args.no_sha256,
        )


if __name__ == "__main__":
    main()
