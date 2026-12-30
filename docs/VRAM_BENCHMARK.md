# VRAM & Latency Benchmarks

[Overview](../README.md) · [ComfyUI Guide](COMFYUI.md) · [Weights](WEIGHTS.md) · [FAQ](FAQ.md)

## v1.0.1 ComfyUI Pruned vs. Unpruned Footprint (Measured in ComfyUI Core)

Measured directly in ComfyUI core (`comfy.sd.load_diffusion_model` -> `MiniMaxH3Model` on NVIDIA H800, PyTorch 2.10 + `comfy-kitchen`) verifying both T2VA and `MiniMaxH3ReferenceToVideo -> MiniMaxH3AddGuide` Compose2VA forward passes:

| Checkpoint | File Size | Resident GPU VRAM | Peak Forward VRAM (smoke) | Quantized Layers | AdaLN Precision (`rel_L2`) | Notes |
|:---|---:|---:|---:|---:|---:|:---|
| **`everworld_omni_1.0_turbo_pruned_int8_convrot.safetensors`** | **19.68 GiB** | **19.64 GiB** | **19.68 GiB** | 200 (INT8 ConvRot) | **FP32 (`2.27 × 10⁻⁶`)** | **Default Recommended (Turbo)** · `-12.02 GiB (-37.9%)` vs. unpruned INT8; fits 100% in 32 GB RTX 5090 VRAM |
| `everworld_omni_1.0_turbo_pruned_fp8_scaled.safetensors` | **19.67 GiB** | **19.66 GiB** | **19.67 GiB** | 200 (FP8 E4M3) | **FP32 (`2.27 × 10⁻⁶`)** | Non-cu130 fallback (Turbo) · `-12.00 GiB (-37.9%)` vs. unpruned FP8 |
| **`everworld_omni_1.0_pruned_int8_convrot.safetensors`** | **19.68 GiB** | **19.64 GiB** | **19.68 GiB** | 200 (INT8 ConvRot) | **FP32 (`2.41 × 10⁻⁶`)** | **Recommended 50-step Base** · `-12.02 GiB (-37.9%)` vs. unpruned INT8; fits 100% in 32 GB RTX 5090 VRAM |
| `everworld_omni_1.0_pruned_fp8_scaled.safetensors` | **19.67 GiB** | **19.66 GiB** | **19.67 GiB** | 200 (FP8 E4M3) | **FP32 (`2.41 × 10⁻⁶`)** | Non-cu130 fallback (50-step Base) · `-12.00 GiB (-37.9%)` vs. unpruned FP8 |
| `everworld_omni_1.0_turbo_int8_convrot.safetensors` (unpruned) | 31.70 GiB | ~31.7 GiB | — | 250 (INT8 ConvRot) | INT8 (`~1e-2`) | Original v1.0 release |
| `everworld_omni_1.0_turbo_bf16.safetensors` (unpruned) | 61.73 GiB | ~61.7 GiB | 68–70 GiB (768P 243f) | 0 (BF16) | BF16 (`1.8 × 10⁻³`) | Full-precision reference |

**Why AdaLN pruning is lossless (and cleaner than unpruned INT8):** On both `EverWorld-Omni-1.0-Turbo` and `EverWorld-Omni-1.0` Base, the `adaln_t_table` `[1025, 12]` FP32 basis reproduces all 50 blocks' AdaLN modulation vectors across `t ∈ [0, 1]` to `rel_L2 = 2.27e-6` (Turbo) / `2.41e-6` (Base) (~750–1,500× tighter than BF16 rounding) while leaving all 200 attention/MLP weights identical to unpruned INT8/FP8.

## Ref2VA generation time · 300 matched clips

**R5 step 60 EMA generated clips 7.24× faster than 50-step Base** in this MultiRef-Compass B1–B3 run. Each output is 10.125 seconds long, with 243 frames at 1344 × 768, 24 fps and 32 kHz stereo sound.

| Cases | Pairs | Base · 50 steps | Turbo · 6 steps | Speedup |
|:---|---:|---:|---:|---:|
| Board 1 | 100 | 829.85 s | 114.76 s | 7.23× |
| Board 2 | 100 | 844.19 s | 120.28 s | 7.02× |
| Board 3 | 100 | 759.01 s | 101.20 s | 7.50× |
| **All** | **300** | **811.02 s** | **112.08 s** | **7.24×** |

- **Timing.** Each run used two GPUs per clip (tensor parallelism 2). The native generation timer starts after loading cached conditioning and covers denoising, audio/video decoding and transfer to the host. Model loading, input encoding, queue time and MP4 writing are excluded.
- **Matching.** The two runs used identical cases, seeds, cached inputs and output settings. They ran separately with different worker counts. The results describe mean time per clip in these runs. They do not predict batch throughput or end-to-end latency on a single consumer GPU.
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

File size does not equal total peak memory once activations, text encoder, and VAEs are added. The BF16 transformer alone is 61.73 GiB and SDK `--cpu-offload` moves whole components rather than individual transformer blocks.

| Target GPU | VRAM | Recommended Package | Starting Settings & Notes |
|---|---:|---|---|
| H100 / H800 / A100 / L20Z | 80 GB | Diffusers BF16 or ComfyUI Pruned Turbo INT8 | Full 1344 × 768, 243 frames fits comfortably in VRAM. |
| **RTX 5090 / A6000** | **32–48 GB** | **[ComfyUI Pruned Turbo INT8 (19.68 GiB)](COMFYUI.md)** | Entire pruned DiT fits resident in 32 GB VRAM (`19.64 GiB`) with >12 GB left for activations; use `qwen3vl_32b_minimax_h3_nvfp4_awq` + INT8 video VAE. |
| **RTX 4090 / 3090 / 4080** | **16–24 GB** | **[ComfyUI Pruned Turbo INT8 (19.68 GiB)](COMFYUI.md)** with block offload | `-12.02 GiB` less host↔GPU offload traffic than unpruned INT8; start at `768 × 448`, `124` frames (~5 s), `32–64 GB` system RAM. |
| **12–16 GB GPUs** | **12–16 GB** | **Upcoming Wave 1.5 Pruned GGUF (`Q8_0` / `Q6_K` / `Q4_K_M`)** | Unlocks `ComfyUI-GGUF`, `stable-diffusion.cpp`, and `WanGP`. Track progress in [Issue #5](https://github.com/everworld-games/EverWorld-Omni/issues/5). |

**Community RTX 4070 / 4090 / 5090 Benchmark Call:** We welcome verified consumer-GPU timings via our pinned [GitHub Discussions](https://github.com/everworld-games/EverWorld-Omni/discussions) thread—include GPU, system RAM, checkpoint filename, resolution, frame count, and wall-clock time so we can publish verified community rows here.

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
