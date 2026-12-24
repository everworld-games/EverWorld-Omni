# ComfyUI Guide · Single-File Weights & Four Workflows

[Overview](../README.md) · [Weights](WEIGHTS.md) · [VRAM & Speed](VRAM_BENCHMARK.md) · [FAQ](FAQ.md)

## One checkpoint replaces both FL2VA and Ref2VA

In the original MiniMax-H3 ComfyUI setup, text/keyframe workflows load `minimax_h3_fl2va_*.safetensors` and multimodal-reference workflows load `minimax_h3_ref2va_*.safetensors`. **EverWorld-Omni-1.0 unifies all four modes into a single file**, cutting diffusion-model disk usage in half.

If you already run MiniMax-H3 in ComfyUI, **keep your existing text encoder and VAEs** — you only need to drop one Omni file into `ComfyUI/models/diffusion_models/`.

## Single-file weights

Pre-converted single-file checkpoints are hosted directly on Hugging Face at **[`EverWorld/EverWorld-Omni-1.0-ComfyUI`](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI)**. All filenames and quantization metadata follow the `Comfy-Org/MiniMax-H3` convention.

```bash
hf auth login
# Example: download the recommended 6-step Turbo INT8 ConvRot file (31.70 GiB)
hf download EverWorld/EverWorld-Omni-1.0-ComfyUI \
  diffusion_models/everworld_omni_1.0_turbo_int8_convrot.safetensors \
  --local-dir /path/to/ComfyUI/models
```

### EverWorld-Omni-1.0-Turbo (6-step, recommended)

| File | Precision | Size | Recommended GPU | Notes |
|---|---|---:|---|---|
| `everworld_omni_1.0_turbo_int8_convrot.safetensors` | INT8 ConvRot | 31.70 GiB | 24 GB+ (with offload) / 48 GB+ | Matches `comfy-kitchen` Regular Hadamard INT8 (`groupsize=64/256`, ~1.2% rel L2) |
| `everworld_omni_1.0_turbo_fp8_scaled.safetensors` | FP8 E4M3 Scaled | 31.67 GiB | RTX 4090 / 5090 / H100 | Per-tensor scaled FP8 weights with dynamic activation scaling (~2.7% rel L2) |
| `everworld_omni_1.0_turbo_bf16.safetensors` | BF16 (full) | 61.73 GiB | 80 GB (H100 / A100 / L20Z) | Full native precision (535 keys: 13 FP32 + 522 BF16) |

### EverWorld-Omni-1.0 (50-step Base)

| File | Precision | Size | Recommended GPU | Notes |
|---|---|---:|---|---|
| `everworld_omni_1.0_int8_convrot.safetensors` | INT8 ConvRot | 31.70 GiB | 24 GB+ (with offload) / 48 GB+ | Full-quality 50-step Base in INT8 ConvRot |
| `everworld_omni_1.0_fp8_scaled.safetensors` | FP8 E4M3 Scaled | 31.67 GiB | RTX 4090 / 5090 / H100 | Full-quality 50-step Base in FP8 E4M3 |
| `everworld_omni_1.0_bf16.safetensors` | BF16 (full) | 61.73 GiB | 80 GB (H100 / A100 / L20Z) | Full native precision (535 keys) |

## Four verified workflow templates

Drop any of the four JSON files from [`comfyui/workflows/`](../comfyui/workflows/) straight onto the ComfyUI canvas:

| Mode | Workflow JSON | Replaced H3 slot | Default checkpoint |
|---|---|---|---|
| **T2VA** (Text → Audio-Video) | [`everworld_omni_t2va.json`](../comfyui/workflows/everworld_omni_t2va.json) | FL2VA | `everworld_omni_1.0_turbo_int8_convrot.safetensors` |
| **I2VA** (First Frame → Audio-Video) | [`everworld_omni_i2va.json`](../comfyui/workflows/everworld_omni_i2va.json) | FL2VA | `everworld_omni_1.0_turbo_int8_convrot.safetensors` |
| **FL2VA** (First + Last Frame → Audio-Video) | [`everworld_omni_fl2va.json`](../comfyui/workflows/everworld_omni_fl2va.json) | FL2VA | `everworld_omni_1.0_turbo_int8_convrot.safetensors` |
| **REF2VA** (Multimodal Reference → Audio-Video) | [`everworld_omni_ref2va.json`](../comfyui/workflows/everworld_omni_ref2va.json) | Ref2VA | `everworld_omni_1.0_turbo_int8_convrot.safetensors` |

### Shared MiniMax-H3 files (from `Comfy-Org/MiniMax-H3`)

- `ComfyUI/models/text_encoders/`: `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors` (lowest VRAM), `qwen3vl_32b_minimax_h3_int8_convrot.safetensors`, or `qwen3vl_32b_minimax_h3_bf16.safetensors`
- `ComfyUI/models/vae/`: `minimax_h3_video_vae_int8_convrot.safetensors` (or `minimax_h3_video_vae_fp16.safetensors`) and `minimax_h3_audio_vae_fp32.safetensors`

## Converting Diffusers weights yourself

You can reproduce all three single-file formats directly from any local Diffusers download:

```bash
python scripts/convert_to_comfyui.py convert \
  --src /path/to/EverWorld-Omni-1.0-Turbo \
  --out-dir /path/to/ComfyUI/models/diffusion_models \
  --name-prefix everworld_omni_1.0_turbo \
  --precision all

python scripts/convert_to_comfyui.py verify \
  /path/to/ComfyUI/models/diffusion_models/everworld_omni_1.0_turbo_*.safetensors
```

## Notes on existing MiniMax-H3 few-step LoRAs

- With **EverWorld-Omni-1.0-Turbo**, keep external Turbo LoRAs **disabled** (`Enable Lightning LoRA = False`) and run **6 steps** directly.
- With **EverWorld-Omni-1.0 (50-step Base)**, you can run 50 steps natively or optionally test community MiniMax-H3 8-step LoRAs (`minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors`) since Omni keeps the exact MiniMax-H3 attention and MLP dimensions.
