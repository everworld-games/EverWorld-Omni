# Base and Turbo inference notes

[Overview](../README.md) · [Package](WEIGHTS.md) · [Evaluation](MULTIREF.md)

## One model for four modes

The original [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) distribution uses FL2VA for text, first-frame and paired-keyframe generation, and Ref2VA for multimodal references. EverWorld-Omni uses the same 33B transformer instance in all four modes. The SDK routes both generation paths to `transformer/`.

For an installation covering all four modes, transformer tensors occupy 61.73 GiB in Omni, compared with 2 × 61.73 GiB in the original H3 distribution. This counts tensor storage only. It excludes encoders, VAEs, file headers and runtime memory.

## Inputs

Both variants accept a finished prompt. Keep dialogue in its original language. Describe a sound next to the action that produces it. Give music its own section so the model can distinguish the score from events in the scene.

For a small first render, request `--duration 5 --width 768 --height 448`. Specify both dimensions as positive multiples of 32, or omit both. The SDK accepts targets of 5–15 s at 24 fps. It aligns them to the model’s frame grid: 5, 10 and 15 seconds give 124, 243 and 345 frames respectively. For standalone audio guidance, supply a keyframe, an image reference or a video reference. You may also combine keyframes (`first_frame` / `last_frame`, plus optional interior `mid_frames=[(frame_index, path), ...]` or `--mid-frame FRAME_INDEX:PATH`) with multimodal `references` in one request (`COMPOSED2VA`): endpoint keyframes occupy `<Picture 1>` (and `<Picture 2>` when `last_frame` is set), image references continue numbering after them, and interior `mid_frames` anchor directly onto the target 3D RoPE timeline at `target_origin + frame_index * (5/3)` without altering `<Picture>` numbering or reference clock. Composed and mid-frame conditioning work zero-shot on the unified 33B backbone; for dense combinations (e.g. paired keyframes plus multiple visual and audio references), 50-step Base is more stable than 6-step Turbo.

Best practices for `COMPOSED2VA` and multimodal speech:

- **Explicit `<d>[Language] ...</d>` speech tags**: wrap every spoken line as `<Subject i> (S1) says, <d>[English] ...</d>` inside `[Shot 1]` (or let `PromptDirector` expand it automatically). Plain quotation marks without `<d>` can cause the audio stream to read earlier prompt text aloud when combined with long visual references.
- **Audio before long Video references**: when combining a voice reference with a motion/video reference (`AudioRef` + `VideoRef`), place the `AudioRef` before the `VideoRef` in `references` (and keep full target-length audio rather than truncating below 3 s) to preserve higher speaker timbre similarity (`CAM++`).
- **Solid-backdrop cutout neutralization**: pure-black or pure-white studio cutout image references are automatically detected, tightly cropped around the subject, and neutralized onto studio mid-grey (`clean_solid_cutout_refs=True`, disable with `--no-clean-cutout-refs`) to prevent mid-shot blackout card pasting while leaving real-scene photos untouched.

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
    variant="base",
    model_id=os.environ.get("OMNI_BASE", "EverWorld/EverWorld-Omni-1.0"),
    base_components_id=os.environ.get("H3_COMPONENTS", "MiniMaxAI/MiniMax-H3"),
    enable_cpu_offload=True,
)
result = pipe.generate(
    prompt="A blue cup lands with a light clink on the workbench. Rain taps the roof.",
    duration_s=5, height=448, width=768,
    seed=42,
)
save_av_mp4(result.frames, result.audio, result.sampling_rate, Path.home() / "omni-outputs" / "cup.mp4")

# COMPOSED2VA: lock the opening keyframe (<Picture 1>) while introducing a reference subject (<Picture 2>) and voice (<Audio 1>)
from everworld_omni.prompt_director import ReferenceAsset

composed = pipe.generate(
    prompt=(
        "subject_definitions:\n"
        "<Picture 1> is the opening frame (0.00-second first frame) of the target video.\n"
        "<Subject 1> is the speaker shown in <Picture 2>. <Audio 1> is the voice of <Subject 1>.\n\n"
        "summary:\n[reference generation] Starting from <Picture 1>, <Subject 1> enters and speaks warmly.\n\n"
        "retention_analysis:\n<Subject 1> fully_preserved — match appearance from <Picture 2> and voice from <Audio 1>.\n\n"
        "detailed_description:\nNatural outdoor afternoon realism. [Shot 1] Starting from <Picture 1>, <Subject 1> walks into "
        "a clear medium close-up facing the camera and <Subject 1> (S1) says, <d>[English] What a lovely afternoon in the park.</d>\n\n"
        "overall_soundscape:\nClear foreground speech over quiet outdoor park ambience.\n\n"
        "non_diegetic_music:\nN/A"
    ),
    duration_s=5, height=448, width=768,
    first_frame="park_opening.jpg",
    references=[ReferenceAsset("image", "speaker.jpg"), ReferenceAsset("audio", "voice.wav")],
    seed=42,
    auto_direct=False,
)
save_av_mp4(composed.frames, composed.audio, composed.sampling_rate, Path.home() / "omni-outputs" / "composed.mp4")
```

## Model and conversion

One transformer instance serves both `transformer` and `transformer_ref`. Base uses 50 Euler steps. For the six-step model, use `variant="turbo"` with the Turbo repository or local Turbo package, not Base with a lower step count. Turbo uses stochastic re-noising on seven knots including the terminal zero. Both schedulers use shifts 12 (video) and 3 (audio). The SDK counts denoiser calls, not grid points.

- Read the unnormalized output after language decoder block 49, equivalent to `hidden_states[50]`. A truncated 50-layer encoder must bypass the final RMSNorm. The resulting tensor is BF16 with width 5120.
- For REF2VA evaluation, pad extreme aspect ratios into [0.4, 2.5], resize the reference image to a 2048 px short edge and round dimensions to multiples of 32. A 2048 px reference does not set the output resolution.
- The native checkpoint packs QKV by attention head. Reshape `[21504, 5376]` to `[56, 3, 128, 5376]`, select dimension 1, then flatten each projection to `[7168, 5376]`. Apply this to 50 main blocks and two token-refiner blocks.
- Swap the two packed halves of the SwiGLU input projection. Diffusers computes `rope.inv_freq` from the config. Splitting 52 sets of QKV and dropping that buffer maps 535 names to 638.
- The package stores 626 BF16 and 12 FP32 tensors. Preserve these precision exceptions when converting. See the [converter](../scripts/convert_native_to_diffusers.py).

## Scope of validation

Both released packages passed header, index and model-shape checks. The [CPU integration tests](../tests/test_inference_h3.py) load tiny random H3 components offline, exercise all four modes on each schedule, count denoiser calls, and check the MP4 with audio when FFmpeg is installed. Run them from the SDK checkout with `python -m pip install -e ".[dev]"` and `python -m pytest -q`. They do not test full 33B GPU quality or memory usage. The [Base](MULTIREF.md) and [Turbo](MULTIREF_TURBO.md) evaluations are native runs, not parity tests for the converted SDK or quantized workflows.
