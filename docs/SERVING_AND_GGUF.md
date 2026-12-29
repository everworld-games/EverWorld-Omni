# End-Side GGUF (`stable-diffusion.cpp` / `ComfyUI-GGUF`) & High-Throughput Serving (`vllm-omni`)

[Overview](../README.md) · [中文主页](../README.zh-CN.md) · [ComfyUI Guide](COMFYUI.md) · [Weights](WEIGHTS.md) · [VRAM & Speed](VRAM_BENCHMARK.md) · [Community](COMMUNITY.md)

EverWorld-Omni-1.0 preserves the exact 50-block + 2-refiner `minimax_h3` architecture and unifies all five audio-video modes (`T2VA`, `I2VA`, `FL2VA`, `Ref2VA`, `Compose2VA`) into a single 33B transformer. Both **low-VRAM C/C++ inference (`stable-diffusion.cpp` + `ComfyUI-GGUF`)** and **high-throughput server deployment (`vllm-project/vllm-omni`)** have been verified end-to-end with synchronized 24 fps video and 32 kHz stereo audio.

---

## 1. End-Side / Low-VRAM: Official GGUF + `stable-diffusion.cpp` & `ComfyUI-GGUF`

- **Official Hugging Face GGUF Repository**: **[EverWorld/EverWorld-Omni-1.0-GGUF](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-GGUF)**
- **AdaLN-Pruned Single-Pass Quantization**: All 8 files are produced directly from official lossless BF16 weights via exact FP32 SVD AdaLN curve pruning (`adaln_t_table [1025, 12]`, off-grid `rel_L2 ≈ 2.3e-6`, cutting 13.0B redundant parameters) followed by single-pass GGUF quantization — **36%–39% smaller (saving 6–13 GiB)** than unpruned GGUFs with zero double-quantization loss.
- **Dual Compatibility (`sd.cpp` + `ComfyUI-GGUF`)**: All tensors use clean unprefixed ComfyUI naming with exact 1D/2D dimensions (fixing upstream `gguf.cpp` 4D-padded dims), verified for both `sd-cli --diffusion-model` and `ComfyUI-GGUF`'s `UnetLoaderGGUF`.

### Published Quantizations & Verified Measurements

Measured on a single NVIDIA H20 (96 GB) with `leejet/stable-diffusion.cpp` (`commit 400a530`, CUDA 13.2, `--backend te=cpu --offload-to-cpu --attn-type off,diffusion=flash`), `768 × 448 @ 24 fps` + `32 kHz` stereo audio, using shared `qwen3vl_32b_minimax_h3-Q4_K_M.gguf`, `minimax_h3_video_vae_fp16.safetensors`, and `minimax_h3_audio_vae_fp32.safetensors`.

| Variant | Quant | File | Size | Peak VRAM (56f / 124f) | End-to-End Time (56f / 124f) | Recommended GPU |
| --- | --- | --- | ---: | ---: | ---: | --- |
| **Turbo (6-step LCM)** | `Q4_K_M` | [`everworld_omni_1.0_turbo_pruned-Q4_K_M.gguf`](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-GGUF/resolve/main/everworld_omni_1.0_turbo_pruned-Q4_K_M.gguf) | **11.97 GiB** | **13.94 GiB** / **15.68 GiB** | 31.3 s / **68.5 s** | **16 GB+** (RTX 4080 / 5070 Ti / 5080) |
| **Turbo (6-step LCM)** | `Q5_K_M` | [`everworld_omni_1.0_turbo_pruned-Q5_K_M.gguf`](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-GGUF/resolve/main/everworld_omni_1.0_turbo_pruned-Q5_K_M.gguf) | **13.49 GiB** | **15.48 GiB** | 31.5 s | **16–24 GB** |
| **Turbo (6-step LCM)** | `Q6_K` | [`everworld_omni_1.0_turbo_pruned-Q6_K.gguf`](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-GGUF/resolve/main/everworld_omni_1.0_turbo_pruned-Q6_K.gguf) | **15.60 GiB** | **17.59 GiB** | 35.0 s | **24 GB** (RTX 3090 / 4090) |
| **Turbo (6-step LCM)** | `Q8_0` | [`everworld_omni_1.0_turbo_pruned-Q8_0.gguf`](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-GGUF/resolve/main/everworld_omni_1.0_turbo_pruned-Q8_0.gguf) | **20.12 GiB** | **22.12 GiB** | 34.6 s | **24–32 GB** (RTX 4090 / 5090) |
| **Base (50-step Euler)** | `Q4_K_M` | [`everworld_omni_1.0_pruned-Q4_K_M.gguf`](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-GGUF/resolve/main/everworld_omni_1.0_pruned-Q4_K_M.gguf) | **11.97 GiB** | **13.94 GiB** | 176.7 s | **16 GB+** |
| **Base (50-step Euler)** | `Q5_K_M` | [`everworld_omni_1.0_pruned-Q5_K_M.gguf`](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-GGUF/resolve/main/everworld_omni_1.0_pruned-Q5_K_M.gguf) | **13.49 GiB** | **15.48 GiB** | 179.8 s | **16–24 GB** |
| **Base (50-step Euler)** | `Q6_K` | [`everworld_omni_1.0_pruned-Q6_K.gguf`](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-GGUF/resolve/main/everworld_omni_1.0_pruned-Q6_K.gguf) | **15.60 GiB** | **17.59 GiB** | 207.4 s | **24 GB** |
| **Base (50-step Euler)** | `Q8_0` | [`everworld_omni_1.0_pruned-Q8_0.gguf`](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-GGUF/resolve/main/everworld_omni_1.0_pruned-Q8_0.gguf) | **20.12 GiB** | **22.12 GiB** | 163.2 s | **24–32 GB** |

All SHA-256 checksums are published in [`EverWorld/EverWorld-Omni-1.0-GGUF/SHA256SUMS`](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-GGUF/blob/main/SHA256SUMS).

### Verified `stable-diffusion.cpp` CLI Quickstart (6-Step Turbo)

```bash
# Build leejet/stable-diffusion.cpp with CUDA + WebM/Opus audio output
git clone https://github.com/leejet/stable-diffusion.cpp.git
cd stable-diffusion.cpp
cmake -B build -DSD_CUDA=ON -DSD_WEBM=ON -DSD_OPUS=ON -DSD_WEBP=ON
cmake --build build --config Release -j

# Run 6-step Turbo T2VA (124 frames = 5.17 s @ 24 fps + 32 kHz stereo audio)
./build/bin/sd-cli \
  -M vid_gen \
  --diffusion-model everworld_omni_1.0_turbo_pruned-Q4_K_M.gguf \
  --llm qwen3vl_32b_minimax_h3-Q4_K_M.gguf \
  --vae minimax_h3_video_vae_fp16.safetensors \
  --audio-vae minimax_h3_audio_vae_fp32.safetensors \
  -p "Steam curls from a ceramic teapot on a wooden table by a rainy window. A kettle whistles softly as steady rain taps against the glass, cinematic warm lighting, natural motion." \
  --sampling-method lcm \
  --sigmas "1.0,0.972972973,0.923076923,0.8,0.571428571,0.333333333,0.0" \
  --cfg-scale 1.0 \
  -W 768 -H 448 --fps 24 --video-frames 124 \
  --seed 42 --rng cpu \
  --backend te=cpu --offload-to-cpu --attn-type off,diffusion=flash \
  -o output_turbo.webm
```

For **Base (50-step Euler)**, swap to `everworld_omni_1.0_pruned-Q4_K_M.gguf`, omit `--sigmas`, and pass `--sampling-method euler --steps 50 --flow-shift 12`. For **I2VA / FL2VA / Ref2VA / Compose2VA**, follow `stable-diffusion.cpp`'s `docs/models/minimax_h3.md` and `dgl-templates/minimax_h3/minimax-h3-reference-guides.dgl`.

### Using in `ComfyUI-GGUF`

Place any `.gguf` file under `ComfyUI/models/unet/` (or `diffusion_models/`), replace `UNETLoader` with `UnetLoaderGGUF` in any of the [five official EverWorld-Omni ComfyUI workflows](../comfyui/workflows/), and keep all other nodes (`ManualSigmas`, `KSamplerSelect(lcm)`, `MiniMaxH3ReferenceToVideo`, `MiniMaxH3AddGuide`) unchanged.

---

## 2. High-Throughput Serving: `vllm-project/vllm-omni`

`vllm-omni` natively implements the `MiniMaxH3DiTModel` weight mapping for Diffusers `MiniMaxH3Transformer3DModel`: **all 638 / 638 keys** in both `EverWorld/EverWorld-Omni-1.0` (Base) and `EverWorld/EverWorld-Omni-1.0-Turbo` match cleanly with **zero weight conversion or re-upload**.

### Compatibility Summary

- **Zero-conversion BF16 Diffusers + Online FP8**: Supported directly on `vllm-omni` (`e345bb2` + `vllm==0.36.0`) after applying our minimal single-file patch [`patches/everworld_vllm_omni.patch`](../patches/everworld_vllm_omni.patch) (~40 lines in `pipeline_minimax_h3.py`):
  1. Auto-detects Diffusers `MiniMaxH3Transformer3DModel` from `transformer/config.json` (instead of restricting `diffusers_weights=True` to `FastVideo/` repos);
  2. Falls back to the single unified 33B DiT's `base_schedule` / `stochastic_sampling` when serving `ref2va` and `Compose2VA` (so you only load **one** 33B DiT instead of two);
  3. Activates `vllm-omni`'s built-in `RENOISE_SAMPLER` when `_minimax_h3.stochastic_sampling: true` is declared, matching Turbo's exact 6-step shifted re-noising math (`[1.0, 0.75, 0.5, 0.25, 0.1, 0.04, 0.0]`, video `shift=12.0`, audio `shift=3.0`).
- **All 5 Modes on One Server**: Verified end-to-end across `T2VA`, `I2VA`, `FL2VA`, `Ref2VA`, and `Compose2VA` (`task=ref2va` + `timeline_guides` + `quality=lossless`), both offline (`vllm_omni.Omni`) and online OpenAI-compatible HTTP serving (`/v1/videos` & `/v1/videos/sync`).
- **Unsupported Single-File Formats**: ComfyUI single-file `int8_convrot` / `fp8_scaled` (`comfy_quant`) and AdaLN-pruned (`adaln_t_table`) checkpoints are **not** supported by `vllm-omni`. Use the standard BF16 Diffusers checkpoints with `--quantization fp8` and `vllm-omni`'s built-in Exact AdaLN Cache / `--cache-config '{"minimax_h3_adaln_offload": true}'`.

### Verified H20 (96 GB) Serving Benchmarks

Measured on NVIDIA H20 96 GB (zero CPU offload, local NVMe weights, `vllm-omni e345bb2` + `vllm 0.36.0` + CUDA 13.2):

| Configuration | Variant | Mode & Resolution (5.17 s / 124f @ 24 fps + 32 kHz stereo) | Peak VRAM / GPU | End-to-End Latency |
| --- | --- | --- | ---: | ---: |
| **1×H20 (online FP8)** | Turbo (6 steps) | `T2VA` `1344×768` (offline / online `/v1/videos/sync`) | `75.5–76.1 GiB` | `140.5 s` / **`137.5 s`** |
| **1×H20 (online FP8)** | Turbo (6 steps) | `I2VA` / `FL2VA` / `Ref2VA` / `Compose2VA` `832×480` | `≤76.1 GiB` | **`36.9–40.1 s`** |
| **4×H20 (BF16, USP4)** | Turbo (6 steps) | `T2VA` `1344×768` (cold / **warm**) | `89.8 GiB` | `51.5 s` / **`43.1 s`** (3.2× faster, lossless BF16) |
| **4×H20 (BF16, USP4)** | Turbo (6 steps) | `Compose2VA` `1344×768` | `≤89.9 GiB` | **`49.0 s`** |
| **4×H20 (BF16, USP4)** | Turbo (6 steps) | 2× concurrent async `/v1/videos` `1344×768` | `≤89.9 GiB` | Job0 `43.1 s`, Job1 `85.9 s` (**~1.40 clips/min**) |
| **4×H20 (BF16, USP4)** | Base (50 steps) | `T2VA` `1344×768` (offline) | `86.5 GiB` | **`324.6 s`** (`6.29 s/step`) |

### Step-by-Step Setup & Serving Commands

1. **Apply the minimal patch on `vllm-omni`**:

```bash
git clone --depth 1 https://github.com/vllm-project/vllm-omni.git
cd vllm-omni
git apply /path/to/EverWorld-Omni/patches/everworld_vllm_omni.patch
VLLM_OMNI_TARGET_DEVICE=cuda pip install --no-build-isolation -e .
```

2. **Assemble a zero-copy `FL2VA/` partition directory** by symlinking `MiniMaxAI/MiniMax-H3`'s shared components (`text_encoder`, `tokenizer`, `processor`, `video_vae`, `audio_vae`) alongside `EverWorld/EverWorld-Omni-1.0-Turbo`'s `transformer/` directory, and write `FL2VA/model_index.json` (for Base 50-step, omit `base_schedule` and `stochastic_sampling`):

```json
{
  "_class_name": "MiniMaxH3Pipeline",
  "_diffusers_version": "0.36.0.dev0",
  "text_encoder": ["transformers", "MiniMaxH3Qwen3VLHFEncoder"],
  "tokenizer": ["transformers", "Qwen2TokenizerFast"],
  "video_vae": ["diffusers", "MiniMaxH3VideoVAE"],
  "audio_vae": ["diffusers", "MiniMaxH3AudioVAE"],
  "scheduler": null,
  "transformer": ["diffusers", "MiniMaxH3DiTModel"],
  "processor": ["transformers", "Qwen3VLProcessor"],
  "_minimax_h3": {
    "schema_version": 1,
    "partition": "fl2va",
    "tasks": ["t2va", "fl2va", "ref2va"],
    "task_aliases": {},
    "sigma_shift_scales": {"video": 12.0, "audio": 3.0},
    "base_schedule": [1.0, 0.75, 0.5, 0.25, 0.1, 0.04, 0.0],
    "stochastic_sampling": true
  }
}
```

3. **Launch `vllm serve --omni`**:

```bash
# Single 96 GB GPU (online FP8, zero CPU offload)
VLLM_WORKER_MULTIPROC_METHOD=spawn VLLM_OMNI_VIDEO_SYNC_TIMEOUT=1800 \
vllm serve /path/to/everworld_turbo/FL2VA \
  --omni --host 0.0.0.0 --port 8091 --trust-remote-code \
  --task-type fl2va --num-gpus 1 --quantization fp8 \
  --vae-parallel-mode tile --vae-use-tiling \
  --enforce-eager --diffusion-attention-backend FLASH_ATTN

# 4×96 GB GPUs (full BF16, USP4 + TextEncoder-TP4 + VAE-Patch-Parallel-4)
VLLM_WORKER_MULTIPROC_METHOD=spawn VLLM_OMNI_VIDEO_SYNC_TIMEOUT=1800 \
vllm serve /path/to/everworld_turbo/FL2VA \
  --omni --host 0.0.0.0 --port 8091 --trust-remote-code \
  --task-type fl2va --num-gpus 4 --usp 4 --ring 1 \
  --text-encoder-tp-size 4 --vae-patch-parallel-size 4 \
  --vae-parallel-mode tile --vae-use-tiling \
  --enforce-eager --diffusion-attention-backend FLASH_ATTN
```

4. **Call `/v1/videos/sync` (Compose2VA example)**:

> Note: In `vllm-omni`, `timeline_guides` anchors the opening frame without consuming a `<Picture>` ordinal (same convention as ComfyUI), so the first `input_references` image is **`Picture 1`**.

```bash
curl -sS -X POST http://127.0.0.1:8091/v1/videos/sync \
  -F 'prompt=Starting from the anchored opening frame, the character from Picture 1 walks into the scene.' \
  -F 'width=1344' -F 'height=768' -F 'fps=24' -F 'num_inference_steps=6' -F 'flow_shift=12' -F 'seed=42' \
  -F 'quality=lossless' \
  -F 'extra_params={"task":"ref2va","duration":5.0,"audio_flow_shift":3.0}' \
  -F 'timeline_guides=[{"frame_index":0,"image":{"upload_index":0}}]' \
  -F 'input_references=@guest.png;type=image/png' \
  -F 'guide_files=@opening.jpg;type=image/jpeg' \
  -o compose2va.mp4
```

For `T2VA`, pass `extra_params={"task":"t2va","duration":5.0,"aspect_ratio":"16:9","audio_flow_shift":3.0}` (explicit `aspect_ratio` is required by `vllm-omni` for `t2va`). For `I2VA` / `FL2VA`, pass `task="fl2va"` with `input_reference` / `frame_indices=[0,-1]`.
