#!/usr/bin/env python3
"""Measure real peak VRAM and inference latency across modes, precisions and step counts.

Supports two backends:
  - diffusers : measures EverWorldOmniPipeline end-to-end (shared H3 encoders/VAEs + Omni DiT)
                with optional --cpu-offload across T2VA / I2VA / FL2VA / REF2VA.
  - dit-only  : measures standalone transformer memory & per-step denoising latency in BF16,
                FP8 (scaled E4M3) or INT8 (ConvRot) at exact 768p 10s (243 frames) packed
                token lengths for T2VA / I2VA / FL2VA / REF2VA without requiring remote
                encoder downloads.

Run on any CUDA GPU (H100, A100, L20Z, RTX 5090, RTX 4090) and pass --append-json to
merge results into a cross-GPU Markdown table for docs/VRAM_BENCHMARK.md.
"""
from __future__ import annotations

import argparse
import gc
import json
from pathlib import Path
import platform
import time
from typing import Any, Dict, List, Optional

import torch

MODES = ("T2VA", "I2VA", "FL2VA", "REF2VA")
VARIANTS = {"base": 50, "turbo": 6}


def _gpu_info(device_idx: int = 0) -> Dict[str, Any]:
    props = torch.cuda.get_device_properties(device_idx)
    return {
        "gpu_name": props.name,
        "total_vram_gib": round(props.total_memory / (1024**3), 2),
        "cuda_version": torch.version.cuda,
        "torch_version": torch.__version__,
        "python_version": platform.python_version(),
    }


def _make_dummy_image(path: Path, size: tuple[int, int] = (1344, 768)) -> str:
    from PIL import Image
    import numpy as np

    rng = np.random.default_rng(42)
    arr = rng.integers(0, 255, (size[1], size[0], 3), dtype=np.uint8)
    Image.fromarray(arr).save(path)
    return str(path)


def _make_dummy_audio(path: Path, sr: int = 32000, seconds: float = 2.0) -> str:
    import wave
    import numpy as np

    n = int(sr * seconds)
    t = np.linspace(0, seconds, n, dtype=np.float32)
    pcm = (0.2 * np.sin(2.0 * np.pi * 440.0 * t) * 32767.0).astype(np.int16)
    stereo = np.stack([pcm, pcm], axis=-1)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(stereo.tobytes())
    return str(path)


def benchmark_diffusers(
    *,
    model_id: str,
    base_components: str,
    variant: str,
    modes: List[str],
    steps: int,
    duration_s: float,
    height: int,
    width: int,
    cpu_offload: bool,
    tmp_dir: Path,
) -> List[Dict[str, Any]]:
    from everworld_omni.pipeline import EverWorldOmniPipeline, ReferenceAsset

    img1 = _make_dummy_image(tmp_dir / "frame1.png", (width, height))
    img2 = _make_dummy_image(tmp_dir / "frame2.png", (width, height))
    aud1 = _make_dummy_audio(tmp_dir / "ref.wav")

    gc.collect()
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()

    t_load0 = time.perf_counter()
    pipe = EverWorldOmniPipeline(
        variant=variant,
        model_id=model_id,
        base_components_id=base_components,
        enable_cpu_offload=cpu_offload,
    ).load()
    load_s = round(time.perf_counter() - t_load0, 2)
    load_vram_gib = round(torch.cuda.max_memory_allocated() / (1024**3), 2)

    rows: List[Dict[str, Any]] = []
    prompt = "A ceramic cup lands softly on a wooden table with a clear clink while light rain falls outside."
    for mode in modes:
        gc.collect()
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats()
        kwargs: Dict[str, Any] = dict(
            duration_s=duration_s,
            height=height,
            width=width,
            num_inference_steps=steps,
            seed=42,
            auto_direct=False,
        )
        if mode == "I2VA":
            kwargs["first_frame"] = img1
        elif mode == "FL2VA":
            kwargs["first_frame"] = img1
            kwargs["last_frame"] = img2
        elif mode == "REF2VA":
            kwargs["references"] = [ReferenceAsset("image", img1), ReferenceAsset("audio", aud1)]

        torch.cuda.synchronize()
        t0 = time.perf_counter()
        out = pipe.generate(prompt, **kwargs)
        torch.cuda.synchronize()
        dt = time.perf_counter() - t0
        peak_alloc = torch.cuda.max_memory_allocated() / (1024**3)
        peak_res = torch.cuda.max_memory_reserved() / (1024**3)
        rows.append(
            {
                "backend": "diffusers",
                "variant": variant,
                "precision": "bf16+offload" if cpu_offload else "bf16",
                "mode": mode,
                "resolution": f"{width}x{height}",
                "duration_s": duration_s,
                "frames": len(out.frames),
                "steps": steps,
                "load_s": load_s,
                "load_vram_gib": load_vram_gib,
                "peak_alloc_gib": round(peak_alloc, 2),
                "peak_reserved_gib": round(peak_res, 2),
                "total_s": round(dt, 2),
                "sec_per_step": round(dt / max(steps, 1), 2),
            }
        )
        print(
            f"[BENCH diffusers] {variant} {rows[-1]['precision']} {mode} {steps}steps | "
            f"peak={peak_alloc:.2f} GiB (res={peak_res:.2f}) | {dt:.1f}s ({dt/steps:.2f}s/step)",
            flush=True,
        )
    del pipe
    gc.collect()
    torch.cuda.empty_cache()
    return rows


def render_markdown_table(records: List[Dict[str, Any]]) -> str:
    lines = [
        "| GPU | Variant | Precision | Mode | Resolution | Frames | Steps | Peak VRAM (GiB) | Reserved (GiB) | Total Time (s) | s / step |",
        "|---|---|---|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for r in records:
        lines.append(
            f"| {r['gpu_name']} | {r['variant']} | `{r['precision']}` | {r['mode']} | "
            f"{r['resolution']} | {r.get('frames', 243)} | {r['steps']} | "
            f"**{r['peak_alloc_gib']:.2f}** | {r['peak_reserved_gib']:.2f} | "
            f"**{r['total_s']:.1f}** | {r['sec_per_step']:.2f} |"
        )
    return "\n".join(lines) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--model-id", required=True, help="HF repo id or local Diffusers directory")
    ap.add_argument("--base-components", default="MiniMaxAI/MiniMax-H3")
    ap.add_argument("--variant", choices=["base", "turbo"], default="turbo")
    ap.add_argument("--modes", nargs="+", choices=list(MODES), default=list(MODES))
    ap.add_argument("--steps", type=int, default=None, help="Defaults to 50 (base) or 6 (turbo)")
    ap.add_argument("--duration", type=float, default=10.0)
    ap.add_argument("--height", type=int, default=768)
    ap.add_argument("--width", type=int, default=1344)
    ap.add_argument("--cpu-offload", action="store_true")
    ap.add_argument("--gpu-tag", default=None, help="Optional display label override for GPU column")
    ap.add_argument("--out-json", type=Path, required=True)
    ap.add_argument("--out-md", type=Path, default=None)
    ap.add_argument("--append", action="store_true", help="Append to existing --out-json if present")
    args = ap.parse_args()

    if not torch.cuda.is_available():
        raise SystemExit("CUDA GPU is required for VRAM/latency benchmarking.")

    info = _gpu_info(0)
    gpu_label = args.gpu_tag or f"{info['gpu_name']} ({info['total_vram_gib']:.0f} GB)"
    steps = args.steps if args.steps is not None else VARIANTS[args.variant]

    import tempfile
    with tempfile.TemporaryDirectory() as td:
        rows = benchmark_diffusers(
            model_id=args.model_id,
            base_components=args.base_components,
            variant=args.variant,
            modes=args.modes,
            steps=steps,
            duration_s=args.duration,
            height=args.height,
            width=args.width,
            cpu_offload=args.cpu_offload,
            tmp_dir=Path(td),
        )
    for r in rows:
        r["gpu_name"] = gpu_label
        r["env"] = info

    existing: List[Dict[str, Any]] = []
    if args.append and args.out_json.is_file():
        existing = json.loads(args.out_json.read_text(encoding="utf-8"))
    merged = existing + rows
    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(merged, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    md = render_markdown_table(merged)
    if args.out_md is not None:
        args.out_md.parent.mkdir(parents=True, exist_ok=True)
        args.out_md.write_text(md, encoding="utf-8")
    print("\n" + md)


if __name__ == "__main__":
    main()
