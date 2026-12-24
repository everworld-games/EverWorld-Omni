# LoRA Training Guide · EverWorld-Omni-1.0

[Overview](../README.md) · [ComfyUI Guide](COMFYUI.md) · [Community Works](COMMUNITY.md)

## Why train LoRAs on EverWorld-Omni-1.0?

EverWorld-Omni-1.0 uses the **exact `MiniMaxH3Transformer3DModel` architecture** (50 main blocks + 2 token-refiner blocks, 56 heads × 128 head dim, hidden size 5376), unified across all four modes.

1. **One LoRA works across all four modes**: A style, character, voice, or camera LoRA trained on Omni applies directly to T2VA, I2VA, FL2VA and REF2VA without training separate FL2VA and Ref2VA adapters.
2. **Existing MiniMax-H3 trainers work out of the box**: Any Diffusers/PEFT or ComfyUI-compatible MiniMax-H3 LoRA trainer can target `EverWorld/EverWorld-Omni-1.0` (Base) or `EverWorld/EverWorld-Omni-1.0-Turbo` (6-step) simply by pointing `--model-id` at the unified transformer.
3. **Dual export (Diffusers + ComfyUI)**: Our training script saves both a standard PEFT adapter (`peft/`) and a single-file ComfyUI LoRA (`*_comfyui.safetensors`) with QKV block-diagonal packing and SwiGLU `[gate, up]` alignment handled automatically.

## Pre-encoded latent format

Each `.pt` sample in `latent_dataset_dir` stores pre-encoded clean latents from the shared MiniMax-H3 encoders/VAEs:

```python
{
    "video_latents": torch.Tensor,    # [B, 24, T, H, W] BF16/FP32 clean video latent
    "audio_latents": torch.Tensor,    # [B, 32, 2, T_a]  BF16/FP32 clean stereo audio latent
    "text_embeddings": torch.Tensor,  # [B, L, 5120]     Qwen3-VL layer-50 pre-norm hidden states
}
```

## Starter recipes

Three ready-to-edit YAML recipes live in [`configs/lora_examples/`](../configs/lora_examples/):

| Recipe | File | Target | Rank / Alpha | Default Base |
|---|---|---|---:|---|
| Stylized Ink-Wash Cinematography | [`style_cinematic_ink.yaml`](../configs/lora_examples/style_cinematic_ink.yaml) | Attention + MLP | 16 / 16 | Base (50-step) |
| Character & Voice Identity | [`character_identity.yaml`](../configs/lora_examples/character_identity.yaml) | Attention (`to_q/k/v/out`) | 32 / 32 | Base (50-step) |
| Camera Choreography & Motion | [`camera_choreography.yaml`](../configs/lora_examples/camera_choreography.yaml) | Attention + `ff.net.2` | 16 / 16 | Turbo (6-step) |

## Running training

```bash
python -m pip install -e . peft pyyaml
python scripts/train_lora.py --config configs/lora_examples/style_cinematic_ink.yaml
```

## Converting an existing PEFT LoRA to ComfyUI format

```bash
python scripts/train_lora.py \
  --config configs/lora_examples/style_cinematic_ink.yaml \
  --export-only-peft ./outputs/lora_cinematic_ink/peft/adapter_model.safetensors \
  --out-comfy ./outputs/lora_cinematic_ink/omni_style_cinematic_ink_comfyui.safetensors
```

Place the exported `*_comfyui.safetensors` file in `ComfyUI/models/loras/` and load it with `LoraLoaderModelOnly`.

## Share your LoRA

Built a LoRA, quantization, or ComfyUI workflow on EverWorld-Omni-1.0? Open a thread in [GitHub Discussions](https://github.com/everworld-games/EverWorld-Omni/discussions) or submit a PR adding your work to the [Community Works](COMMUNITY.md) showcase.
