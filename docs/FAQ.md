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
Under the MiniMax H3 Community License Agreement, the Applicable Territory **excludes the European Union (EU), the United Kingdom (UK), the Republic of Korea, and the United States of America (USA)**. The Hub repositories are public. Public access is not permission to use the weights outside the applicable territory. Review the [weight licence](https://huggingface.co/EverWorld/EverWorld-Omni-1.0/blob/main/LICENSE) before downloading.

### Is EverWorld-Omni-1.0 fine-tuned from MiniMax-H3?
Yes. EverWorld-Omni-1.0 is explicitly fine-tuned from `MiniMaxAI/MiniMax-H3` and shares its text encoder, tokenizer, processor, video VAE, and audio VAE. Our unified 33B transformer replaces both FL2VA and Ref2VA with a single checkpoint.

## Hardware & VRAM

### Can an RTX 4090 (24 GB) or RTX 5090 (32 GB) run Omni?
The BF16 transformer alone is **61.73 GiB**, before the text encoder, VAEs, activations and runtime. SDK model offload is not layer-by-layer offload, so it does not guarantee a fit on 24–32 GB cards.

For lower VRAM, try the [ComfyUI Turbo INT8 starter](COMFYUI.md) with block offloading and quantized shared components. Start with 768 × 448 and 124 frames. Available system RAM, driver, precision support and clip size matter. See [VRAM & Speed](VRAM_BENCHMARK.md) for the measured hardware; file size is not a VRAM guarantee.

### What is the difference between Base (50-step) and Turbo (6-step)?
- **EverWorld-Omni-1.0 (50-step Base)**: 50 Euler steps (video shift 12, audio shift 3). Strongest on anatomy/physics (`AQ`) and complex temporal ordering (`TO`).
- **EverWorld-Omni-1.0-Turbo (6-step)**: 6 shifted stochastic renoise steps. Across all 300 matched MultiRef-Compass B1–B3 cases, 6-step Turbo matches or surpasses 50-step Base on visual technical quality (`VTQ`), lip sync (`SLS`), and sound source correctness (`SC`), while trailing slightly on anatomy/physics (`AQ`) and temporal ordering (`TO`). See [Turbo MultiRef-Compass Results](MULTIREF_TURBO.md).

## ComfyUI Setup

### Do I need to download MiniMax-H3 encoders and VAEs again?
No. If you already have the shared components from `Comfy-Org/MiniMax-H3` (`text_encoders/` and `vae/`), simply put one EverWorld-Omni single-file checkpoint in `ComfyUI/models/diffusion_models/` and load any workflow from [`comfyui/workflows/`](../comfyui/workflows/).

### Why does one Omni file work in both FL2VA and Ref2VA slots?
Omni is trained jointly across T2VA, I2VA, FL2VA and REF2VA with one 33B transformer and exports the exact 535-key `minimax_h3` schema recognized by ComfyUI's `UNETLoader` for both `MiniMaxH3ImageToVideo` and `MiniMaxH3ReferenceToVideo` nodes.

### How do I avoid downloading hundreds of gigabytes?
For ComfyUI, download **one** file, not the repository. For the SDK, follow the [filtered download commands](WEIGHTS.md#offline) and reuse H3 components. Never fetch both original H3 transformers for Omni. For HTTP 429, wait for the server's retry interval and repeat the same command; `hf auth login` is optional. The mirror upload utility is not a download link.
