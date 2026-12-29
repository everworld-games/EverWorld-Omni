# Community & Ecosystem

[Overview](../README.md) · [ComfyUI Guide](COMFYUI.md) · [LoRA Training](LORA_TRAINING.md) · [FAQ](FAQ.md)

## Channels

| Channel | Link | Best for |
|---|---|---|
| **GitHub Discussions** | [everworld-games/EverWorld-Omni/discussions](https://github.com/everworld-games/EverWorld-Omni/discussions) | Workflows, RTX 4070/4090/5090 benchmarks, LoRA recipes, Q&A, showcase threads |
| **GitHub Issues** | [everworld-games/EverWorld-Omni/issues](https://github.com/everworld-games/EverWorld-Omni/issues) | Bug reports, SDK/ComfyUI/GGUF/`vllm-omni` compatibility tracking |
| **Hugging Face Org** | [huggingface.co/EverWorld](https://huggingface.co/EverWorld) | Base, Turbo, and 19.68 GiB Pruned ComfyUI weights + evaluation datasets |
| **Online Demo Space** | [hugging-apps/everworld-omni-1-0](https://huggingface.co/spaces/hugging-apps/everworld-omni-1-0) | Zero-install hosted try-out before downloading local weights |
| **Project Page** | [everworld.games/omni](https://everworld.games/omni/) | Interactive audio-video comparisons and roadmap |

## Compatible MiniMax-H3 ComfyUI Ecosystem

Because EverWorld-Omni-1.0 preserves the exact `minimax_h3` transformer geometry and ComfyUI single-file contract (including AdaLN-curve pruned weights), creators can combine Omni directly with existing H3 community tools:

- **9 MiB live preview**: `Kijai/MiniMax-H3-TAE` (via `ComfyUI-KJNodes`)
- **Two-pass latent upscaling & 1080p/1440p refine**: `ComfyUI-MiniMaxH3_LatentUpscaler`, `ComfyUI-H3-ResCascade`
- **Multi-clip continuation & long video**: `ComfyUI-H3-Motion-Context`, `ComfyUI-H3-Continuum`
- **Low-VRAM shared text encoders**: `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors` (`Comfy-Org/MiniMax-H3`) or community GGUF builds of Qwen3-VL-32B
- **Important**: Do **not** stack external H3 Turbo LoRAs (LightX2V / PDD) onto `EverWorld-Omni-1.0-Turbo`—Omni Turbo is natively 6-step distilled.

## Community Works

We actively feature community-built quantizations (GGUF / NVFP4 / FP8 / INT8), consumer GPU benchmarks (RTX 4070 / 4090 / 5090), ComfyUI workflows, LoRAs, and short films built with EverWorld-Omni-1.0.

| Category | Project | Author | Notes |
|---|---|---|---|
| Workflows | Official 5-Mode ComfyUI Templates (`T2VA` / `I2VA` / `FL2VA` / `REF2VA` / `COMPOSE2VA`) | EverWorld Team | [`comfyui/workflows/`](../comfyui/workflows/) |
| GGUF / Edge | Official AdaLN-Pruned GGUF Quants (`sd.cpp` & `ComfyUI-GGUF`, 11.97–20.12 GiB) | EverWorld Team | [EverWorld/EverWorld-Omni-1.0-GGUF](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-GGUF) · [Guide](SERVING_AND_GGUF.md) |
| High-Throughput Serving | `vllm-omni` 5-Mode Integration & Minimal Patch (1×FP8 / 4×BF16 USP4) | EverWorld Team | [`patches/everworld_vllm_omni.patch`](../patches/everworld_vllm_omni.patch) · [Guide](SERVING_AND_GGUF.md) |
| LoRA Recipes | Starter LoRA configs (Ink Style · Character ID · Camera Motion) | EverWorld Team | [`configs/lora_examples/`](../configs/lora_examples/) |
| Hosted Demo | Interactive Gradio Space | Hugging Face / Community | [hugging-apps/everworld-omni-1-0](https://huggingface.co/spaces/hugging-apps/everworld-omni-1-0) |
| *Your work here* | *Submit via PR or GitHub Discussions* | *Community* | *GGUF/NVFP4 quants, 4090/5090 timings, LoRAs, custom nodes, demos* |

To add your project or consumer GPU measurement, open a Pull Request editing this table or post in [GitHub Discussions](https://github.com/everworld-games/EverWorld-Omni/discussions) with your GPU, RAM, checkpoint precision, resolution, duration, and timing.
