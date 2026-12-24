# Frequently Asked Questions (FAQ)

[Overview](../README.md) · [ComfyUI Guide](COMFYUI.md) · [VRAM & Speed](VRAM_BENCHMARK.md) · [Community](COMMUNITY.md)

## Licensing & Commercial Use

### Can I use EverWorld-Omni-1.0 in a commercial product?
- **Code & SDK (`everworld_omni`, CLI, Gradio app, scripts)**: Licensed under **Apache-2.0**.
- **Model weights (`EverWorld-Omni-1.0` and `EverWorld-Omni-1.0-Turbo`)**: Derivatives of `MiniMaxAI/MiniMax-H3`, distributed under the **MiniMax H3 Community License Agreement** (see [LICENSE](../LICENSE) and [NOTICE](../NOTICE)).
  - Under the MiniMax H3 Community License Agreement, users located in the **Applicable Territory** whose commercial product or service generates **less than USD $20 million in annual revenue** may use the weights commercially without a separate commercial licence, **provided** you prominently display **"MiniMax H3"** in your user interface and comply with the Acceptable Use Policy and attribution notice.
  - Organizations exceeding that threshold or requiring distribution outside the Applicable Territory must obtain a separate commercial licence from MiniMax (or through an authorized distributor such as Comfy).
  - *Note: This summary is for developer convenience only and is not legal advice; please review the full MiniMax H3 Community License Agreement text in the model repository with your legal counsel before commercial deployment.*

### Which regions are excluded from downloading the weights?
Under the MiniMax H3 Community License Agreement, the Applicable Territory **excludes the European Union (EU), the United Kingdom (UK), the Republic of Korea, and the United States of America (USA)**. By requesting access to the gated Hugging Face weight repositories, you confirm that you are located within the Applicable Territory and agree to the licence terms. Users in excluded regions may read the Apache-2.0 code and evaluation reports, or access H3-ecosystem models only through MiniMax's officially authorized commercial channels.

### Is EverWorld-Omni-1.0 fine-tuned from MiniMax-H3?
Yes. EverWorld-Omni-1.0 is explicitly fine-tuned from `MiniMaxAI/MiniMax-H3` and shares its text encoder, tokenizer, processor, video VAE, and audio VAE. Our unified 33B transformer replaces both FL2VA and Ref2VA with a single checkpoint.

## Hardware & VRAM

### Can an RTX 4090 (24 GB) or RTX 5090 (32 GB) run Omni?
- **Full BF16 without offload (61.73 GiB transformer alone)** requires an **80 GB GPU** (H100, A100 80 GB, or L20Z 80 GB).
- **Consumer GPUs (24–32 GB, e.g. RTX 4090 / 5090)**: Use the **ComfyUI single-file quantized weights** (`int8_convrot` or `fp8_scaled`, ~33.6 GB) together with ComfyUI's automatic block offloading and quantized shared components (`qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors` + `minimax_h3_video_vae_int8_convrot.safetensors`), or run the Diffusers SDK with `--cpu-offload` (requires 64 GB+ system RAM).
- For fast iteration on consumer hardware, start with **EverWorld-Omni-1.0-Turbo (6 steps)** at 768p / 5–10s. See [VRAM & Speed Benchmarks](VRAM_BENCHMARK.md) for measured numbers and the self-benchmarking script.

### What is the difference between Base (50-step) and Turbo (6-step)?
- **EverWorld-Omni-1.0 (50-step Base)**: 50 Euler steps (video shift 12, audio shift 3). Strongest on anatomy/physics (`AQ`) and complex temporal ordering (`TO`).
- **EverWorld-Omni-1.0-Turbo (6-step)**: 6 shifted stochastic renoise steps. Across all 300 matched MultiRef-Compass B1–B3 cases, 6-step Turbo matches or surpasses 50-step Base on visual technical quality (`VTQ`), lip sync (`SLS`), and sound source correctness (`SC`), while trailing slightly on anatomy/physics (`AQ`) and temporal ordering (`TO`). See [Turbo MultiRef-Compass Results](MULTIREF_TURBO.md).

## ComfyUI Setup

### Do I need to download MiniMax-H3 encoders and VAEs again?
No. If you already have the shared components from `Comfy-Org/MiniMax-H3` (`text_encoders/` and `vae/`), simply put one EverWorld-Omni single-file checkpoint in `ComfyUI/models/diffusion_models/` and load any workflow from [`comfyui/workflows/`](../comfyui/workflows/).

### Why does one Omni file work in both FL2VA and Ref2VA slots?
Omni is trained jointly across T2VA, I2VA, FL2VA and REF2VA with one 33B transformer and exports the exact 535-key `minimax_h3` schema recognized by ComfyUI's `UNETLoader` for both `MiniMaxH3ImageToVideo` and `MiniMaxH3ReferenceToVideo` nodes.

### How can users in China download the weights faster?
Use our **ModelScope mirror** (see [Weights](WEIGHTS.md)) or set `HF_ENDPOINT` when using `hf download`.
