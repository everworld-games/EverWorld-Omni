# ComfyUI Guide · Single-File Pruned Weights & Five Workflows

[Overview](../README.md) · [Weights](WEIGHTS.md) · [VRAM & Speed](VRAM_BENCHMARK.md) · [Community](COMMUNITY.md) · [FAQ](FAQ.md)

## One 19.68 GiB file replaces both FL2VA and Ref2VA — and unlocks Compose2VA

In the original MiniMax-H3 ComfyUI setup, text/keyframe workflows load `minimax_h3_fl2va_*.safetensors` and multimodal-reference workflows load `minimax_h3_ref2va_*.safetensors`. **EverWorld-Omni-1.0 unifies all five modes (T2VA, I2VA, FL2VA, Ref2VA, and Compose2VA) into a single checkpoint.**

In **v1.0.1**, we ship **AdaLN-curve pruned checkpoints for both 6-step Turbo and 50-step Base (`19.68 GiB` INT8 ConvRot / `19.67 GiB` FP8 scaled)**—cutting **12.02 GiB (-37.9%)** off the unpruned 31.70 GiB file by replacing the 13.0B-parameter `adaln_proj` + `time_embedder` block with an exact FP32 `adaln_t_table` (`[1025, 12]`, measured off-grid `rel_L2 = 2.27e-6` on Turbo / `2.41e-6` on Base, cleaner than BF16 rounding `~1.8e-3`). In real ComfyUI core (`MiniMaxH3Model`), the entire pruned model loads in **~2.8–3.2 s** using **`19.64–19.66 GiB`** resident GPU VRAM—fitting completely in VRAM on a 32 GB RTX 5090 with headroom and cutting block-offload traffic by >12 GB on 24 GB RTX 4090 cards.

If you already run MiniMax-H3 in ComfyUI, **keep your existing H3 text encoder and both VAEs**. Add one pruned Omni file in `ComfyUI/models/diffusion_models/`. You do **not** need Diffusers, an extra H3 checkpoint, or any external Turbo LoRA.

**First render** · [Online Demo Space (no install)](https://huggingface.co/spaces/hugging-apps/everworld-omni-1-0) · [90-second introduction](https://everworld.games/en/omni/#film) · [中文发布片](https://everworld.games/zh/omni/#film)

1. Update ComfyUI and its frontend to a release with core MiniMax-H3 (`use_adaln_curves`, `MiniMaxH3AddGuide`), Manual Sigmas, and Switch nodes. Download **[Pruned Turbo INT8 (19.68 GiB, recommended for PyTorch cu130)](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/diffusion_models/everworld_omni_1.0_turbo_pruned_int8_convrot.safetensors)** or **[Pruned Turbo FP8 (19.67 GiB, fallback)](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/diffusion_models/everworld_omni_1.0_turbo_pruned_fp8_scaled.safetensors)**. New to H3? Also download [the shared files](#shared-components). Review the [weight licence](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/blob/main/LICENSE) before downloading; the EU, UK, Republic of Korea and USA are excluded (the workflow JSONs and code in this repo are global Apache-2.0).
2. Restart or refresh ComfyUI. Drag the **[T2VA JSON](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/workflows/everworld_omni_t2va.json?download=true)** or standalone **[Compose2VA JSON](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/workflows/everworld_omni_compose2va.json?download=true)** onto the canvas. Check all four loaders. Keep **Use Base schedule = off** for 6-step Turbo. Queue at `768 × 448` and `124` frames (~5 s). Find outputs under `output/video/`.
3. **Important — do NOT stack external LightX2V / PDD Turbo LoRAs**: EverWorld-Omni-1.0-Turbo is natively distilled for 6-step `lcm` re-noising. Adding a third-party H3 speed LoRA double-accelerates the trajectory and degrades visual stability.

**中文快速上手**：已有 H3 的创作者只需补 1 份 **19.68 GiB 剪枝版 Turbo INT8** 单文件；全新安装加编码器与双 VAE 合计约 **37.5 GiB**（较原版 49.5 GiB 直降 12 GiB）。拖入 [Compose2VA 独立 JSON](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/workflows/everworld_omni_compose2va.json?download=true) 或 [T2VA JSON](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/workflows/everworld_omni_t2va.json?download=true)，确认 **Use Base schedule 关闭**，切勿叠加第三方 LightX2V / PDD 加速 LoRA。

## Single-file weights

Download via direct links or the [Hugging Face CLI](https://huggingface.co/docs/huggingface_hub/guides/cli). The default v1.0.1 pruned Turbo setup totals **about 37.5 GiB** on disk for a fresh install (`19.68 GiB` pruned Turbo INT8 + `17.79 GiB` shared encoder & VAEs). [All files and SHA-256 checksums](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/blob/main/SHA256SUMS).

```bash
# Run from the ComfyUI directory. Download ONE file, not the whole repository.
hf download EverWorld/EverWorld-Omni-1.0-ComfyUI \
  diffusion_models/everworld_omni_1.0_turbo_pruned_int8_convrot.safetensors \
  --local-dir models
hf download EverWorld/EverWorld-Omni-1.0-ComfyUI \
  --include 'workflows/*.json' --local-dir "$HOME/Omni"
```

### Recommended v1.0.1 Pruned Weights (Default · 24–32 GB GPUs)

| Version | INT8 ConvRot (Recommended · PyTorch cu130) | FP8 scaled (Fallback · non-cu130) | Quality Tier |
|---|---|---|---|
| **Turbo · 6 steps (AdaLN-pruned)** | **[19.68 GiB](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/diffusion_models/everworld_omni_1.0_turbo_pruned_int8_convrot.safetensors)** | [19.67 GiB](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/diffusion_models/everworld_omni_1.0_turbo_pruned_fp8_scaled.safetensors) | Full 8-bit quality (`adaln_proj` stays unquantized FP32, `rel_L2 = 2.27e-6`) |
| **Base · 50 steps (AdaLN-pruned)** | **[19.68 GiB](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/diffusion_models/everworld_omni_1.0_pruned_int8_convrot.safetensors)** | [19.67 GiB](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/diffusion_models/everworld_omni_1.0_pruned_fp8_scaled.safetensors) | Full 8-bit quality (`adaln_proj` stays unquantized FP32, `rel_L2 = 2.41e-6`, no Turbo distillation) |

When loading a **Base · 50 steps** pruned file in any starter workflow, set **Use Base schedule = on** (50 Euler steps, CFG 1) and do not stack external acceleration LoRAs. To reproduce or customize pruning locally, see [Converting and Pruning Yourself](#converting-and-pruning-yourself).

<details>
<summary>Original unpruned single-file checkpoints (Base &amp; Turbo · 31.67–61.73 GiB)</summary>

| Version | INT8 ConvRot | FP8 scaled | BF16 |
|---|---|---|---|
| Turbo · 6 steps (unpruned) | [31.70 GiB](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/diffusion_models/everworld_omni_1.0_turbo_int8_convrot.safetensors) | [31.67 GiB](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/diffusion_models/everworld_omni_1.0_turbo_fp8_scaled.safetensors) | [61.73 GiB](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/diffusion_models/everworld_omni_1.0_turbo_bf16.safetensors) |
| Base · 50 steps (unpruned) | [31.70 GiB](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/diffusion_models/everworld_omni_1.0_int8_convrot.safetensors) | [31.67 GiB](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/diffusion_models/everworld_omni_1.0_fp8_scaled.safetensors) | [61.73 GiB](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/diffusion_models/everworld_omni_1.0_bf16.safetensors) |

</details>

## Five core-node starter workflows

Drop any of the five JSON files from [`comfyui/workflows/`](../comfyui/workflows/) straight onto the ComfyUI canvas (100% `comfy-core`, zero custom nodes required):

| Download JSON | Inputs | Replaced H3 slot |
|---|---|---|
| **[COMPOSE2VA](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/workflows/everworld_omni_compose2va.json?download=true)** | First frame (`MiniMaxH3AddGuide`, `frame_idx=0`) + character reference (`<Picture 1>`), plus pre-wired muted (`Ctrl+B`) Last frame & Voice audio | **FL2VA + Ref2VA together** |
| [T2VA](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/workflows/everworld_omni_t2va.json?download=true) | Prompt only · quickest smoke test | FL2VA |
| [I2VA](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/workflows/everworld_omni_i2va.json?download=true) | First frame | FL2VA |
| [FL2VA](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/workflows/everworld_omni_fl2va.json?download=true) | Separate first and last frames | FL2VA |
| [REF2VA](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/workflows/everworld_omni_ref2va.json?download=true) | Two reference images (`<Picture 1>`, `<Picture 2>`) | Ref2VA |

### Important ComfyUI vs. CLI `<Picture N>` Rule for Compose2VA

- In **ComfyUI** (`everworld_omni_compose2va.json`), `MiniMaxH3AddGuide` anchors `First frame` (`frame_idx=0`) and optional `Last frame` (`frame_idx=-1`) directly in VAE latent space and **does not allocate a `<Picture i>` token**. Therefore, the first character/subject image connected to `MiniMaxH3ReferenceToVideo` (`ref_image_0`) is **`<Picture 1>`**.
- In the **SDK / CLI**, `--first-frame` consumes `<Picture 1>`, so the first `--ref image:...` becomes `<Picture 2>`.
- In `everworld_omni_compose2va.json`, the optional **Last frame** (`frame_idx=-1`) and **Voice reference** (`<Audio 1>`) nodes are pre-wired on the canvas in bypassed state (`mode: 4`). Select them and press **`Ctrl+B`** to enable without searching node menus.

## 16–24 GB Consumer-GPU Recipe & Compatible H3 Plugins

### Low-VRAM Golden Stack (RTX 4090 / 5090 / 16–24 GB GPUs)

1. **Diffusion model**: `everworld_omni_1.0_turbo_pruned_int8_convrot.safetensors` (`19.68 GiB`; loads at **`19.64 GiB`** resident VRAM in ComfyUI—fits completely in VRAM on 32 GB RTX 5090, and runs cleanly with block offloading + 32–64 GB system RAM on 16–24 GB GPUs).
2. **Text encoder**: `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors` (lowest official VRAM, works on non-Blackwell GPUs too) or community GGUF Qwen3-VL-32B encoders.
3. **VAEs + live preview**: `minimax_h3_video_vae_int8_convrot.safetensors` + `minimax_h3_audio_vae_fp32.safetensors`, optionally paired with `Kijai/MiniMax-H3-TAE` (9 MiB tiny live preview in `ComfyUI-KJNodes`).
4. **Starting resolution**: `768 × 448`, `124` frames (~5 s), `ref_image_size = match`, `Use Base schedule = off` (6 steps).

### Zero-Change Compatible MiniMax-H3 Plugins

Because Omni preserves the exact 50-block + 2-refiner `minimax_h3` schema, you can pair Omni directly with popular community H3 nodes:
- **Live previews**: `Kijai/MiniMax-H3-TAE` (`ComfyUI-KJNodes`)
- **Two-pass latent upscale & 1080p/1440p refinement**: `ComfyUI-MiniMaxH3_LatentUpscaler`, `ComfyUI-H3-ResCascade`
- **Multi-clip long-video continuation**: `ComfyUI-H3-Motion-Context`, `ComfyUI-H3-Continuum`
- **Avoid**: External H3 speed LoRAs (`LightX2V` / `PDD`) on Omni Turbo—Omni Turbo is already 6-step distilled.

### Shared components

Run this from ComfyUI only if you do **not** already have compatible H3 components:

```bash
hf download Comfy-Org/MiniMax-H3 \
  text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors \
  vae/minimax_h3_video_vae_int8_convrot.safetensors \
  vae/minimax_h3_audio_vae_fp32.safetensors --local-dir models
```

<a id="compose2va-director-prompt"></a>

## Compose2VA Director Prompt Template (Use with Any LLM Before PE-1.0)

While `EverWorld-Omni-PE-1.0` is in training, paste this system prompt into any local Qwen / Claude / GPT model to expand a short idea into a structured Compose2VA prompt for ComfyUI:

```text
You are a concise audio-video shot director for EverWorld-Omni-1.0 Compose2VA in ComfyUI.
Rules:
1. The opening frame is already anchored by MiniMaxH3AddGuide (frame_idx=0) — describe how the camera moves out of it without calling it <Picture 1>.
2. Refer to ref_image_0 as <Picture 1>, ref_image_1 as <Picture 2>, and optional ref_audio_0 as <Audio 1>.
3. Output one cohesive 3–5 sentence paragraph covering: (a) continuous camera choreography, (b) character entrance/action/expression bound explicitly to <Picture i>, (c) lighting & physical motion, and (d) synchronized 32 kHz stereo sound (dialogue in quotes, foley footsteps/cloth/props, room ambience). Keep under 120 words.
```

<a id="converting-and-pruning-yourself"></a>

## Converting and Pruning Yourself

Reproduce both pruned (~19.68 GiB) and unpruned single-file formats directly from any local Diffusers or Native download:

```bash
# Produce AdaLN-curve pruned INT8 ConvRot + FP8 scaled (works for both Turbo and Base)
python scripts/convert_to_comfyui.py convert \
  --src /path/to/EverWorld-Omni-1.0-Turbo \
  --out-dir /path/to/ComfyUI/models/diffusion_models \
  --name-prefix everworld_omni_1.0_turbo \
  --prune-adaln --precision int8_convrot

python scripts/convert_to_comfyui.py verify \
  /path/to/ComfyUI/models/diffusion_models/everworld_omni_1.0_turbo_pruned_*.safetensors
```

## Selecting the right schedule & troubleshooting

- **Turbo**: select a `_turbo_` file (recommended: `everworld_omni_1.0_turbo_pruned_int8_convrot.safetensors`). **Use Base schedule = off** selects the six-interval shifted grid and core `lcm` sampler. Leave manual sigmas unchanged and do **not** add an external Turbo LoRA.
- **Base**: select a Base file (recommended: `everworld_omni_1.0_pruned_int8_convrot.safetensors`), then turn **Use Base schedule = on** for 50 Euler steps. Both branches use CFG 1.
- **Missing model or invalid node**: update ComfyUI core and frontend together so `use_adaln_curves` and `MiniMaxH3AddGuide` are available, then reselect model files in the four loaders.
- **Download throttled (HTTP 429)**: wait for `Retry-After` and resume `hf download` in the same directory (`hf auth login` is optional).

Validation scope: [ComfyUI core](https://github.com/Comfy-Org/ComfyUI) `UNETLoader` (`MiniMaxH3Model`, `use_adaln_curves=True`, `adaln_t_table=[1025, 12]`, `200 QuantizedTensor`), real `MiniMaxH3ReferenceToVideo -> MiniMaxH3AddGuide` Compose2VA forward verification on GPU (`19.64–19.68 GiB` peak VRAM), `pytest` graph integrity checks, and header/SHA-256 verification. The [published MultiRef-Compass evaluation](MULTIREF_TURBO.md) measures native BF16 checkpoints before quantization.
