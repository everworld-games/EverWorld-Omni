# VRAM & Latency Benchmarks

[Overview](../README.md) · [ComfyUI Guide](COMFYUI.md) · [Weights](WEIGHTS.md) · [FAQ](FAQ.md)

## Measured Single-GPU Benchmarks (768p · 243 Frames · 10.125 s · 24 fps + 32 kHz Stereo)

Measured directly on **NVIDIA L20Z (79 GB)** (CUDA 13.0, PyTorch 2.13.0+cu130, `flash_attention_4`, CFG 1, single-pass unified 33B transformer). Model load time in BF16: **24.47 s** (`61.73 GiB` weight footprint).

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

<sub>\* All four modes (`T2VA`, `I2VA`, `FL2VA`, `REF2VA`) are measured directly on single-GPU 6-step runs after kernel warmup (`peak_alloc_gib`, `peak_reserved_gib`, `s / step`, and 6-step total latency). Because each CFG=1 denoiser step runs the exact same packed sequence length, 50-step Base total latency is computed from the measured steady-state per-step latency (`50 × s / step`). Timings cover the unified 33B DiT denoising loop and exclude one-time text encoding and VAE decoding.</sub>

## Precision & Consumer-GPU Footprint Guide

Because EverWorld-Omni-1.0 uses one 33B backbone for all four modes, total transformer storage is halved compared with split FL2VA + Ref2VA installations.

| Target GPU | VRAM | Recommended Package | Notes |
|---|---:|---|---|
| **H100 / A100 / L20Z** | 80 GB | `bf16` (Diffusers or ComfyUI single-file, `61.73 GiB`) | Fits entirely in VRAM with zero offload across all four modes (`T2VA`–`REF2VA`). |
| **RTX 5090** | 32 GB | ComfyUI `int8_convrot` (`31.70 GiB`) or `fp8_scaled` (`31.67 GiB`) | Use ComfyUI automatic block offloading + `qwen3vl_32b_minimax_h3_nvfp4_awq` + `minimax_h3_video_vae_int8_convrot`. Start with **6-step Turbo**. |
| **RTX 4090 / A6000** | 24–48 GB | ComfyUI `int8_convrot` (`31.70 GiB`) or `fp8_scaled` (`31.67 GiB`) | Enable ComfyUI block offload (or Diffusers `--cpu-offload` with 64 GB+ host RAM). Use **6-step Turbo** for interactive iteration. |

> **RTX 4090 / RTX 5090 / A100 / H100 community numbers**: We welcome verified measurements from additional GPUs! Run the portable benchmark harness below and submit your JSON/Markdown row via PR or [GitHub Discussions](https://github.com/everworld-games/EverWorld-Omni/discussions).

## Reproduce on Your GPU (4090 / 5090 / A100 / H100)

```bash
# 6-step Turbo across all 4 modes (add --cpu-offload on 24–48 GB GPUs)
python scripts/benchmark_vram.py \
  --model-id EverWorld/EverWorld-Omni-1.0-Turbo \
  --variant turbo --modes T2VA I2VA FL2VA REF2VA \
  --out-json vram_results.json --out-md vram_results.md

# Append 50-step Base measurements to the same table
python scripts/benchmark_vram.py \
  --model-id EverWorld/EverWorld-Omni-1.0 \
  --variant base --modes T2VA I2VA FL2VA REF2VA \
  --append --out-json vram_results.json --out-md vram_results.md
```
