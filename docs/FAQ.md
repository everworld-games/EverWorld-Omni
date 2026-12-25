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
**6-step Turbo (R5 step 60 EMA)** averaged **4.5406/5** across nine judge metrics on 300 MultiRef-Compass cases. It led Base in video technical quality, audio technical quality and lip sync. **50-step Base** averaged **4.5414/5** and led on entity fidelity and binding correctness. The intervals for the other eight metrics included zero. [All 13 metrics](MULTIREF_TURBO.md)

### How much faster is Turbo?

In the matched Ref2VA runs, average generation time fell from **811.0 s to 112.1 s** per clip, a **7.24× speedup**. Each run used two GPUs per clip and cached conditioning. The timer includes decoding and excludes loading, input encoding and file output. [Measurement details](VRAM_BENCHMARK.md)

## ComfyUI Setup

### Do I need to download MiniMax-H3 encoders and VAEs again?
No. If you already have the shared components from `Comfy-Org/MiniMax-H3` (`text_encoders/` and `vae/`), simply put one EverWorld-Omni single-file checkpoint in `ComfyUI/models/diffusion_models/` and load any workflow from [`comfyui/workflows/`](../comfyui/workflows/).

### Why does one Omni file work in both FL2VA and Ref2VA slots?
Omni is trained jointly across T2VA, I2VA, FL2VA and REF2VA with one 33B transformer and exports the exact 535-key `minimax_h3` schema recognized by ComfyUI's `UNETLoader` for both `MiniMaxH3ImageToVideo` and `MiniMaxH3ReferenceToVideo` nodes.

### Can I combine keyframes (first/last frame) with multimodal references in one request?
Yes. Because EverWorld-Omni-1.0 unifies keyframes and references inside a single 33B transformer and one packed 3D RoPE sequence, **keyframes and references are not mutually exclusive**. In the SDK, CLI and Gradio Studio, passing `first_frame` (and optionally `last_frame`) together with `references` automatically runs `COMPOSED2VA` — including `first_frame` paired with a standalone `audio` voice reference. In ComfyUI, you can chain the core `MiniMaxH3AddGuide` node after `MiniMaxH3ReferenceToVideo` on the same single Omni checkpoint. Both 50-step Base and 6-step Turbo support zero-shot `COMPOSED2VA`; for dense multi-reference + paired-keyframe combinations, 50-step Base is recommended.

### How do I avoid downloading hundreds of gigabytes?
For ComfyUI, download **one** file, not the repository. For the SDK, follow the [filtered download commands](WEIGHTS.md#offline) and reuse H3 components. Never fetch both original H3 transformers for Omni. For HTTP 429, wait for the server's retry interval and repeat the same command; `hf auth login` is optional. The mirror upload utility is not a download link.
