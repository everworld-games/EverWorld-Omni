# ComfyUI Guide · Single-File Weights & Four Workflows

[Overview](../README.md) · [Weights](WEIGHTS.md) · [VRAM & Speed](VRAM_BENCHMARK.md) · [FAQ](FAQ.md)

## One checkpoint replaces both FL2VA and Ref2VA

In the original MiniMax-H3 ComfyUI setup, text/keyframe workflows load `minimax_h3_fl2va_*.safetensors` and multimodal-reference workflows load `minimax_h3_ref2va_*.safetensors`. **EverWorld-Omni-1.0 unifies all four modes into a single file**, cutting diffusion-model disk usage in half.

If you already run MiniMax-H3 in ComfyUI, **keep your existing H3 text encoder and both VAEs**. Add one Omni file in `ComfyUI/models/diffusion_models/`. You don't need the Diffusers package, an additional H3 diffusion model, a LoRA or an upscaler. The disk comparison above covers generator weights only, not GPU memory.

**First render** · [90-second introduction](https://everworld.games/en/omni/#film) · [中文发布片](https://everworld.games/zh/omni/#film)

1. Update ComfyUI and its frontend to a release with the core MiniMax-H3, Manual Sigmas and Switch nodes. [Download Turbo INT8](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/diffusion_models/everworld_omni_1.0_turbo_int8_convrot.safetensors) (31.70 GiB). New to H3? Also download [the shared files](#shared-components). Review the [weight licence](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/blob/main/LICENSE) before downloading; the EU, UK, Republic of Korea and USA are excluded.
2. Restart or refresh ComfyUI. Drag the [text-to-video JSON](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/workflows/everworld_omni_t2va.json?download=true) onto the canvas. Check all four loaders. Set **Use Base schedule** to **off** for Turbo. Queue the supplied prompt at 768 × 448 and 124 frames (about five seconds). Find your result under `output/video/`.
3. For another mode, import its JSON below, retain the **same** generator, and replace each `example.png` input. The first and last frames have separate inputs. For references, the two default inputs correspond to `<Picture 1>` and `<Picture 2>` in order. Replace the example prompt as well.

**中文快速上手**：已有 H3 的用户只需补一个 Omni 单文件；首次使用还需要文本编码器、视频 VAE、音频 VAE，按下方默认组合共需约 49.5 GiB 磁盘空间，另留缓存空间。先拖入[文生视频 JSON](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/workflows/everworld_omni_t2va.json?download=true)，确认加载器选中 Turbo INT8，**Use Base schedule 关闭**，直接试跑默认短片。换用 Base 时要同时更换权重并打开此开关。首尾帧和参考工作流需替换示例图片；无需外接加速 LoRA。

## Single-file weights

Download via the direct links or use the [Hugging Face CLI](https://huggingface.co/docs/huggingface_hub/guides/cli). The default files total **about 49.5 GiB** for a fresh setup (31.70 GiB for Turbo INT8 plus 17.79 GiB for the encoder and VAEs). Allow additional disk space for caching. [All files and SHA-256 checksums](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/blob/main/SHA256SUMS).

```bash
# Run from the ComfyUI directory. Do not download all six checkpoints.
hf download EverWorld/EverWorld-Omni-1.0-ComfyUI \
  diffusion_models/everworld_omni_1.0_turbo_int8_convrot.safetensors \
  --local-dir models
hf download EverWorld/EverWorld-Omni-1.0-ComfyUI \
  --include 'workflows/*.json' --local-dir "$HOME/Omni"
```

### Choose one file

| Version | INT8 ConvRot | FP8 scaled | BF16 |
|---|---|---|---|
| Turbo · 6 steps | [31.70 GiB](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/diffusion_models/everworld_omni_1.0_turbo_int8_convrot.safetensors) | [31.67 GiB](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/diffusion_models/everworld_omni_1.0_turbo_fp8_scaled.safetensors) | [61.73 GiB](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/diffusion_models/everworld_omni_1.0_turbo_bf16.safetensors) |
| Base · 50 steps | [31.70 GiB](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/diffusion_models/everworld_omni_1.0_int8_convrot.safetensors) | [31.67 GiB](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/diffusion_models/everworld_omni_1.0_fp8_scaled.safetensors) | [61.73 GiB](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/diffusion_models/everworld_omni_1.0_bf16.safetensors) |

These are file sizes, not VRAM requirements. A 24 GB card cannot hold even the INT8 generator in full. Enable model offloading and ensure sufficient system memory. No particular consumer GPU is guaranteed.

## Four core-node starter workflows

Drop any of the four JSON files from [`comfyui/workflows/`](../comfyui/workflows/) straight onto the ComfyUI canvas:

| Download JSON | Inputs | Replaced H3 slot |
|---|---|---|
| [T2VA](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/workflows/everworld_omni_t2va.json?download=true) | Prompt only · start here | FL2VA |
| [I2VA](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/workflows/everworld_omni_i2va.json?download=true) | First frame | FL2VA |
| [FL2VA](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/workflows/everworld_omni_fl2va.json?download=true) | Separate first and last frames | FL2VA |
| [REF2VA](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/workflows/everworld_omni_ref2va.json?download=true) | Two images in the starter graph: subject and setting | Ref2VA |

**Composed2VA (keyframes + references together):** Because the same single Omni file handles both `FL2VA` and `Ref2VA` conditioning in one 33B transformer, you can also chain ComfyUI's core `MiniMaxH3AddGuide` node onto the conditioning output of `MiniMaxH3ReferenceToVideo` to anchor a first frame, last frame or guide clip alongside multimodal references on the same checkpoint.

### Shared components

Run this from ComfyUI only if you do **not** already have compatible H3 components:

```bash
hf download Comfy-Org/MiniMax-H3 \
  text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors \
  vae/minimax_h3_video_vae_int8_convrot.safetensors \
  vae/minimax_h3_audio_vae_fp32.safetensors --local-dir models
```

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

## Selecting the right schedule

- **Turbo**: select a file with `_turbo_` in its name. **Use Base schedule = off** selects both the non-uniform six-interval grid and the core `lcm` sampler for re-noising. This is a sampler name, not an adapter. Leave the manual sigmas as shipped.
- **Base**: select a Base file, then turn **Use Base schedule = on** for the 50-step Euler branch. The switch changes the schedule **only**, never the file. Both branches use CFG 1. Do not add Lightning or another external accelerator.
- **Missing model or invalid value**: reselect files in the diffusion model, text encoder and two VAE loaders. If a shared quantization isn't supported, choose another compatible H3 encoder/VAE in its loader. For missing node types, update the core and frontend together. Replace older templates instead of pasting them into the new graph.
- **Download throttled**: if the Hub returns HTTP 429, respect `Retry-After`, then continue with `hf download` in the same directory. `hf auth login` is optional for public files.

Validation scope: [ComfyUI core](https://github.com/Comfy-Org/ComfyUI/commit/d51e0b502e359624dcd56175097055a8d8080158) prompt validation, real sampler step counts with a test denoiser, and file-header/shape checks. This is not a full GPU render or a test of every frontend version. The [published evaluation](MULTIREF_TURBO.md) uses native model runs, not these quantized workflows.
