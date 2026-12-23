# Base inference notes

[Overview](../README.md) · [Package](WEIGHTS.md) · [Evaluation](MULTIREF.md)

## One model for four modes

The original [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) distribution uses FL2VA for text, first-frame and paired-keyframe generation, and Ref2VA for multimodal references. EverWorld-Omni uses the same 33B transformer instance in all four modes. The SDK routes both generation paths to `transformer/`.

For an installation covering all four modes, transformer tensors occupy 61.73 GiB in Omni, compared with 2 × 61.73 GiB in the original H3 distribution. This counts tensor storage only. It excludes encoders, VAEs, file headers and runtime memory.

## Inputs

The Base CLI accepts a finished prompt. Keep dialogue in its original language. Describe a sound next to the action that produces it. Give music its own section so the model can distinguish the score from events in the scene.

For T2VA, I2VA and FL2VA, a structured prompt has three sections in order.

1. `integrated_multimodal_description`
2. `overall_soundscape`
3. `non_diegetic_music`

REF2VA uses the six sections below. Order reference assets as they appear in the prompt. Each subject links to the corresponding picture, video or audio labels. A video with sound contributes both a picture sequence and an audio reference. Use `video:` for silent footage or `av:` to keep its sound.

```text
subject_definitions:
<Subject 1> is the potter shown in <Picture 1>.

summary:
[reference generation] <Subject 1> lowers a cup onto a workbench.

retention_analysis:
<Subject 1> fully_preserved — keep the apron and face from <Picture 1>.

detailed_description:
In one continuous shot, <Subject 1> sets a blue cup on the wooden bench.
A soft ceramic clink sounds as the base touches the wood.

overall_soundscape:
Rain on the workshop roof, with a single clink in the foreground.

non_diegetic_music:
N/A
```

A separately supplied prompt director may generate these fields. Its draft must contain exactly the expected nonempty strings. For speech, place each `{{LINE1}}`, `{{LINE2}}` and subsequent placeholder once in order inside the description. The renderer inserts the verbatim words with speaker and language tags. Without a director, send a finished prompt with no unresolved placeholders.

## Python

```python
import os
from pathlib import Path
from everworld_omni.pipeline import EverWorldOmniPipeline, save_av_mp4

pipe = EverWorldOmniPipeline(
    model_id=os.environ.get("OMNI_BASE", "EverWorld/EverWorld-Omni-1.0"),
    base_components_id=os.environ.get("H3_COMPONENTS", "MiniMaxAI/MiniMax-H3"),
)
result = pipe.generate(
    prompt="A blue cup lands with a light clink on the workbench. Rain taps the roof.",
    duration_s=10,
    num_inference_steps=50,
    seed=42,
)
save_av_mp4(result.frames, result.audio, result.sampling_rate, Path.home() / "omni-outputs" / "cup.mp4")
```

## Model and conversion

One transformer instance serves both `transformer` and `transformer_ref`. The video and audio Euler schedulers use shifts 12 and 3. Each step runs one denoiser forward pass.

- Read the unnormalized output after language decoder block 49, equivalent to `hidden_states[50]`. A truncated 50-layer encoder must bypass the final RMSNorm. The resulting tensor is BF16 with width 5120.
- For REF2VA evaluation, pad extreme aspect ratios into [0.4, 2.5], resize the reference image to a 2048 px short edge and round dimensions to multiples of 32. A 2048 px reference does not set the output resolution.
- The native checkpoint packs QKV by attention head. Reshape `[21504, 5376]` to `[56, 3, 128, 5376]`, select dimension 1, then flatten each projection to `[7168, 5376]`. Apply this to 50 main blocks and two token-refiner blocks.
- Swap the two packed halves of the SwiGLU input projection. Diffusers computes `rope.inv_freq` from the config. Splitting 52 sets of QKV and dropping that buffer maps 535 names to 638.
- The package stores 626 BF16 and 12 FP32 tensors. Preserve these precision exceptions when converting. See the [converter](../scripts/convert_native_to_diffusers.py).

## Scope of validation

The local package passed header, index and model-shape checks. CPU tests cover the CLI defaults, the model-loading contract with test doubles, mode selection and prompt formatting. The [benchmark](MULTIREF.md) measures the native run with prepared caption_v4 prompts. GPU parity, peak VRAM and inference latency for the converted SDK remain unverified.
