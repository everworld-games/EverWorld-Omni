# VRAM & Latency Benchmarks

[Overview](../README.md) · [ComfyUI Guide](COMFYUI.md) · [Weights](WEIGHTS.md) · [FAQ](FAQ.md)

## Transformer-only benchmark · 768p · 243 or 260 frames

**NVIDIA L20Z (79 GB)** (CUDA 13.0, PyTorch 2.13.0+cu130, `flash_attention_4`, CFG 1). The BF16 generator loaded in **24.47 s** (`61.73 GiB` of weights). The 6-step rows measure the warmed-up denoising loop, **not** the entire SDK or ComfyUI workflow. Text encoding and VAE decoding are excluded.

| GPU | Variant | Precision | Mode | Resolution | Frames | Steps | Peak VRAM (GiB) | Total (s) | s / step |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| NVIDIA L20Z (79 GB) | Turbo (6-step) | `bf16` | T2VA | 1344x768 | 243 | 6 | **68.39** | **161.1** | 26.86 |
| NVIDIA L20Z (79 GB) | Base (50-step) | `bf16` | T2VA | 1344x768 | 243 | 50 | **68.39** | **1342.8** * | 26.86 |
| NVIDIA L20Z (79 GB) | Turbo (6-step) | `bf16` | I2VA | 1344x768 | 243 | 6 | **68.50** | **165.7** | 27.61 |
| NVIDIA L20Z (79 GB) | Base (50-step) | `bf16` | I2VA | 1344x768 | 243 | 50 | **68.50** | **1380.6** * | 27.61 |
| NVIDIA L20Z (79 GB) | Turbo (6-step) | `bf16` | FL2VA | 1344x768 | 260 | 6 | **69.25** | **200.6** | 33.43 |
| NVIDIA L20Z (79 GB) | Base (50-step) | `bf16` | FL2VA | 1344x768 | 260 | 50 | **69.25** | **1671.5** * | 33.43 |
| NVIDIA L20Z (79 GB) | Turbo (6-step) | `bf16` | REF2VA | 1344x768 | 260 | 6 | **70.24** | **250.0** | 41.67 |
| NVIDIA L20Z (79 GB) | Base (50-step) | `bf16` | REF2VA | 1344x768 | 260 | 50 | **70.24** | **2083.5** * | 41.67 |

**\* All Base rows are estimates.** The reported peak and per-step time are from the matching Turbo run; Base total time is `50 × measured time per step`. These are not independent 50-step measurements. See the [measurement records](../pages/data/vram_benchmark.json).

## Precision & Consumer-GPU Footprint Guide

File size does not predict peak memory. The BF16 transformer alone is 61.73 GiB. The SDK's `--cpu-offload` moves whole components, not individual transformer layers. It **cannot** make that transformer fit a 24, 32 or 48 GB GPU. The following are starting configurations, not measured compatibility claims.

| Target GPU | VRAM | Recommended Package | Notes |
|---|---:|---|---|
| H100 / A100 / L20Z | 80 GB | BF16 with model offloading | Keep enough host memory for shared components. Activation costs increase with reference count, clip length and resolution. |
| RTX 4090 / 5090 / A6000 | 24–48 GB | [ComfyUI Turbo INT8 or FP8](COMFYUI.md) with block offloading | Use the quantized shared components and try 768 × 448, 124 frames. Driver support and available system memory matter. No 4090 or 5090 result is reported here. |

We welcome verified measurements from additional GPUs via [GitHub Discussions](https://github.com/everworld-games/EverWorld-Omni/discussions). Include the backend, checkpoint, precision, GPU, RAM, offload settings, duration and resolution.

## Measure the BF16 SDK on a high-memory GPU

This script times `generate()` including conditioning and decoding, with model loading reported separately. It does not run ComfyUI, benchmark quantized weights or reproduce the transformer-only table above. Start with a short text-only sample, then expand to other modes.

```bash
# Short Turbo smoke test
python scripts/benchmark_vram.py \
  --model-id EverWorld/EverWorld-Omni-1.0-Turbo \
  --variant turbo --modes T2VA --cpu-offload --duration 5 --width 768 --height 448 \
  --out-json vram_results.json --out-md vram_results.md

# Optional: append a Base measurement at the same size (requires the separate Base weights)
python scripts/benchmark_vram.py \
  --model-id EverWorld/EverWorld-Omni-1.0 \
  --variant base --modes T2VA --cpu-offload --duration 5 --width 768 --height 448 \
  --append --out-json vram_results.json --out-md vram_results.md
```
