# VRAM & Latency Benchmarks

[Overview](../README.md) · [ComfyUI Guide](COMFYUI.md) · [Weights](WEIGHTS.md) · [FAQ](FAQ.md)

## Ref2VA generation time · 300 matched clips

**R5 step 60 EMA generated clips 7.24× faster than 50-step Base** in this MultiRef-Compass B1–B3 run. Each output is 10.125 seconds long, with 243 frames at 1344 × 768, 24 fps and 32 kHz stereo sound.

| Cases | Pairs | Base · 50 steps | Turbo · 6 steps | Speedup |
|:---|---:|---:|---:|---:|
| Board 1 | 100 | 829.85 s | 114.76 s | 7.23× |
| Board 2 | 100 | 844.19 s | 120.28 s | 7.02× |
| Board 3 | 100 | 759.01 s | 101.20 s | 7.50× |
| **All** | **300** | **811.02 s** | **112.08 s** | **7.24×** |

- **Timing.** Each run used two GPUs per clip (tensor parallelism 2). The native generation timer starts after loading cached conditioning and covers denoising, audio/video decoding and transfer to the host. Model loading, input encoding, queue time and MP4 writing are excluded.
- **Matching.** The two runs used identical cases, seeds, cached inputs and output settings. They ran separately with different worker counts. The results describe mean time per clip in these runs. They do not predict batch throughput or end-to-end latency on a single GPU.
- **Calculation.** Divide the mean Base time by the mean Turbo time before rounding. Generation time fell by **86.18%**. Denoising steps fell by **88%**.

[Timing data](../pages/data/multiref_latency.json) · [Quality across 13 metrics](MULTIREF_TURBO.md)

## Separate single-GPU test · L20Z

**NVIDIA L20Z (79 GB)** (CUDA 13.0, PyTorch 2.13.0+cu130, `flash_attention_4`, CFG 1). The BF16 generator loaded in **24.47 s** (`61.73 GiB` of weights). This earlier test ran the six-step schedule on the Base backbone. It timed only the warmed-up transformer loop and excluded text encoding and VAE decoding. It did not benchmark the R5 checkpoint.

| GPU | Variant | Precision | Mode | Resolution | Frames | Steps | Peak VRAM (GiB) | Total (s) | s / step |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| NVIDIA L20Z (79 GB) | Base backbone (6-step schedule) | `bf16` | T2VA | 1344x768 | 243 | 6 | **68.39** | **161.1** | 26.86 |
| NVIDIA L20Z (79 GB) | Base (50-step) | `bf16` | T2VA | 1344x768 | 243 | 50 | **68.39** | **1342.8** * | 26.86 |
| NVIDIA L20Z (79 GB) | Base backbone (6-step schedule) | `bf16` | I2VA | 1344x768 | 243 | 6 | **68.50** | **165.7** | 27.61 |
| NVIDIA L20Z (79 GB) | Base (50-step) | `bf16` | I2VA | 1344x768 | 243 | 50 | **68.50** | **1380.6** * | 27.61 |
| NVIDIA L20Z (79 GB) | Base backbone (6-step schedule) | `bf16` | FL2VA | 1344x768 | 260 | 6 | **69.25** | **200.6** | 33.43 |
| NVIDIA L20Z (79 GB) | Base (50-step) | `bf16` | FL2VA | 1344x768 | 260 | 50 | **69.25** | **1671.5** * | 33.43 |
| NVIDIA L20Z (79 GB) | Base backbone (6-step schedule) | `bf16` | REF2VA | 1344x768 | 260 | 6 | **70.24** | **250.0** | 41.67 |
| NVIDIA L20Z (79 GB) | Base (50-step) | `bf16` | REF2VA | 1344x768 | 260 | 50 | **70.24** | **2083.5** * | 41.67 |

**\* All 50-step rows are estimates.** They reuse the peak allocation and per-step time from the matching six-step loop. Total time is `50 × measured time per step`. [Measurement records](../pages/data/vram_benchmark.json)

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
