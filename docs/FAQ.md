# Frequently Asked Questions (FAQ)

[Overview](../README.md) · [ComfyUI Guide](COMFYUI.md) · [VRAM & Speed](VRAM_BENCHMARK.md) · [Community](COMMUNITY.md)

## Licensing, Territory & Commercial Use

### How is EverWorld-Omni-1.0 licensed across code vs. weights?
EverWorld-Omni-1.0 uses a clear **three-tier boundary**:

1. **Code, SDK, ComfyUI workflows & pruning/conversion tools (Global · Apache-2.0)**: Everything in this GitHub repository (`everworld_omni`, CLI, Gradio Studio, all 5 ComfyUI workflow JSONs, `scripts/convert_to_comfyui.py`, `scripts/train_lora.py`) is licensed under **[Apache-2.0](../LICENSE)** with **no territorial restriction worldwide**.
2. **EverWorld-Omni-1.0 / Turbo weights (Upstream H3 derivative · MiniMax H3 Community License Agreement)**: Because Omni 1.0 is fine-tuned from `MiniMaxAI/MiniMax-H3`, the weights inherit the **[MiniMax H3 Community License Agreement](https://huggingface.co/EverWorld/EverWorld-Omni-1.0/blob/main/LICENSE)** (see [NOTICE](../NOTICE)). Under that upstream agreement, the Applicable Territory **excludes the European Union (EU), the United Kingdom (UK), the Republic of Korea, and the United States of America (USA)**. This restriction comes from the upstream MiniMax-H3 licence rather than an EverWorld-specific block.
3. **Paths for creators in the EU, UK, Republic of Korea, and USA**:
   - **Commercial / cross-territory weight licensing**: Organizations or creators needing weight usage outside the Applicable Territory (or above the USD $20M annual revenue threshold) can request a commercial licence directly from **MiniMax** or through an authorized distributor (such as **Comfy**).
   - **Hosted try-out**: Explore the [Hugging Face Demo Space](https://huggingface.co/spaces/hugging-apps/everworld-omni-1-0) and [Evaluation Explorer](https://huggingface.co/spaces/EverWorld/EverWorld-Omni-1.0-Evaluation-Explorer) without downloading local weights.
   - **Roadmap commitment**: We track global weight accessibility as an active Roadmap item—evaluating both upstream territorial licensing pathways and territory-free (e.g. Apache-2.0) base architectures for future releases.

### Can I use EverWorld-Omni-1.0 in a commercial product?
- **Within the Applicable Territory**: Under the MiniMax H3 Community License Agreement, users whose commercial product or service generates **less than USD $20 million in annual revenue** may use the weights commercially without a separate commercial licence, **provided** you prominently display **"MiniMax H3"** in your user interface and comply with the Acceptable Use Policy and attribution notice.
- **Above USD $20M or outside the Applicable Territory**: Obtain a separate commercial licence from MiniMax (or an authorized distributor such as Comfy).
- *Note: This summary is for developer convenience only and is not legal advice; please review the full MiniMax H3 Community License Agreement text in the model repository with your legal counsel before commercial deployment.*

### Which regions are excluded from downloading the weights?
Under the MiniMax H3 Community License Agreement, the Applicable Territory **excludes the European Union (EU), the United Kingdom (UK), the Republic of Korea, and the United States of America (USA)**. The Hub repositories are public. Public access is not permission to use the weights outside the applicable territory. Review the [weight licence](https://huggingface.co/EverWorld/EverWorld-Omni-1.0/blob/main/LICENSE) before downloading.

### Is EverWorld-Omni-1.0 fine-tuned from MiniMax-H3?
Yes. EverWorld-Omni-1.0 is explicitly fine-tuned from `MiniMaxAI/MiniMax-H3` and shares its text encoder, tokenizer, processor, video VAE, and audio VAE. Our unified 33B transformer replaces both FL2VA and Ref2VA with a single checkpoint and stays 100% architecture-compatible with core ComfyUI nodes and third-party H3 plugins.

## Hardware, Low-VRAM & Pruned Weights

### Can an RTX 4090 (24 GB), RTX 5090 (32 GB), or 16 GB consumer GPU run Omni?
- **SDK BF16**: The BF16 transformer alone is **61.73 GiB**. SDK `--cpu-offload` moves whole components, not transformer layers, so it does not fit 24–32 GB cards.
- **ComfyUI v1.0.1 Pruned Weights (~19.68 GiB — Recommended)**: Use **`everworld_omni_1.0_turbo_pruned_int8_convrot.safetensors`** (6-step Turbo, PyTorch cu130) or **`everworld_omni_1.0_pruned_int8_convrot.safetensors`** (50-step Base, PyTorch cu130)—or their `*_pruned_fp8_scaled.safetensors` fallbacks—with ComfyUI block offloading and quantized shared components (`qwen3vl_32b_minimax_h3_nvfp4_awq` + `minimax_h3_video_vae_int8_convrot`). Compared to the unpruned 31.70 GiB INT8 file, the AdaLN-curve pruned file drops **~12.02 GiB** in disk and offload footprint with `< 1e-5` relative L2 AdaLN error (actually higher AdaLN precision than BF16 rounding, because the compact `adaln_proj` stays unquantized FP32). Start at `768 × 448` and `124` frames (~5 s).
- **12–16 GB GPUs & `stable-diffusion.cpp` / GGUF**: Pruned GGUF (`Q8_0` / `Q6_K` / `Q4_K_M`) built on the same AdaLN-pruned weights is scheduled next (see [Issue #5](https://github.com/everworld-games/EverWorld-Omni/issues/5)).

### Does AdaLN-curve pruning hurt video or audio quality?
No. In MiniMax-H3, the 50 `adaln_proj` matrices (13.0B parameters) only project a smooth 1D time-embedding curve over `t in [0, 1]`. Replacing `time_embedder` + 50 full-width `adaln_proj` layers with a `1025 × 12` FP32 `adaln_t_table` and FP32 projected `adaln_proj` matrices reproduces the exact AdaLN outputs to `~2.3 × 10⁻⁶` relative L2 error across all timesteps—well below BF16 rounding (`~1.8 × 10⁻³`)—while keeping the 200 attention/MLP layers identical to the unpruned INT8/FP8 weights.

### What is the difference between Base (50-step) and Turbo (6-step)?
**6-step Turbo (R5 step 60 EMA)** averaged **4.5406/5** across nine judge metrics on 300 MultiRef-Compass cases. It led Base in video technical quality, audio technical quality and lip sync. **50-step Base** averaged **4.5414/5** and led on entity fidelity and binding correctness. The intervals for the other eight metrics included zero. [All 13 metrics](MULTIREF_TURBO.md)

### How much faster is Turbo?
In the matched Ref2VA runs, average generation time fell from **811.0 s to 112.1 s** per clip, a **7.24× speedup**. Each run used two GPUs per clip and cached conditioning. The timer includes decoding and excludes loading, input encoding and file output. [Measurement details](VRAM_BENCHMARK.md)

## ComfyUI Setup & Compose2VA

### Do I need to download MiniMax-H3 encoders and VAEs again?
No. If you already have the shared components from `Comfy-Org/MiniMax-H3` (`text_encoders/` and `vae/`), simply drop one **19.68 GiB pruned Omni Turbo** file into `ComfyUI/models/diffusion_models/` and load any of the five workflows from [`comfyui/workflows/`](../comfyui/workflows/).

### Should I add LightX2V / PDD Turbo LoRAs on top of Omni Turbo?
**No — do NOT stack external acceleration LoRAs (LightX2V, PDD, etc.) on EverWorld-Omni-1.0-Turbo.** Omni Turbo is natively distilled for 6-step LCM re-noising; stacking a third-party Turbo LoRA causes double-acceleration and visual instability. Leave **Use Base schedule = off** and run with no external speed LoRA.

### Is there a standalone Compose2VA ComfyUI workflow JSON?
Yes. Download [`everworld_omni_compose2va.json`](../comfyui/workflows/everworld_omni_compose2va.json) directly—it wires `MiniMaxH3ReferenceToVideo` into `MiniMaxH3AddGuide (frame_idx=0)` on a single pruned Omni checkpoint, and includes pre-placed muted (`mode: 4`) nodes for optional **Last frame** (`frame_idx=-1`) and **Voice reference** (`<Audio 1>`) that you can enable with `Ctrl+B`.

**Important `<Picture N>` indexing rule in ComfyUI vs. CLI:**
- In **ComfyUI**, `MiniMaxH3AddGuide` anchors the opening/closing frame in latent space only and does **not** allocate a `<Picture i>` tag—so `ref_image_0` is **`<Picture 1>`**.
- In the **SDK / CLI**, `--first-frame` occupies `<Picture 1>`, so the first `--ref image:...` is `<Picture 2>`.

### Are third-party MiniMax-H3 ComfyUI plugins compatible with Omni?
Yes. Because Omni preserves the exact 50-block + 2-refiner `minimax_h3` schema, existing H3 ecosystem nodes—including `Kijai/MiniMax-H3-TAE` (9 MiB preview), `ComfyUI-MiniMaxH3_LatentUpscaler`, `ComfyUI-H3-ResCascade` (1080p/1440p refine), and `ComfyUI-H3-Motion-Context` (clip continuation)—work directly with Omni checkpoints.

### How do I avoid downloading hundreds of gigabytes?
For ComfyUI, download **one** pruned Turbo file (~19.68 GiB), not the whole repository. For the SDK, follow the [filtered download commands](WEIGHTS.md#offline) and reuse H3 components. Never fetch both original H3 transformers for Omni. For HTTP 429 on Hugging Face, wait for `Retry-After` and resume in the same directory (`hf auth login` is optional); mainland China users can also use our ModelScope mirror when synced.
