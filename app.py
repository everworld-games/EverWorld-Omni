#!/usr/bin/env python3
"""Local Gradio interface for EverWorld-Omni-1.0 (50-step Base and 6-step Turbo)."""
from __future__ import annotations

import argparse
import uuid
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import gradio as gr

from everworld_omni.pipeline import DEFAULT_REPOS, EverWorldOmniPipeline, check_ffmpeg, save_av_mp4
from everworld_omni.prompt_director import (
    LocalTransformersBackend,
    OpenAICompatibleBackend,
    PromptDirector,
    ReferenceAsset,
)


def build_app(
    *,
    base_model_id: str,
    turbo_model_id: str,
    base_components_id: str,
    director_model: Optional[str],
    output_dir: Path,
    director_backend_kind: str,
    cpu_offload: bool,
    default_variant: str = "base",
) -> gr.Blocks:
    director = None
    if director_model:
        backend = (OpenAICompatibleBackend(model=director_model) if director_backend_kind == "api"
                   else LocalTransformersBackend(model_id=director_model))
        director = PromptDirector(backend)
    pipes: Dict[str, EverWorldOmniPipeline] = {
        "base": EverWorldOmniPipeline(
            variant="base", model_id=base_model_id, base_components_id=base_components_id,
            enable_cpu_offload=cpu_offload, prompt_director=director,
        ),
        "turbo": EverWorldOmniPipeline(
            variant="turbo", model_id=turbo_model_id, base_components_id=base_components_id,
            enable_cpu_offload=cpu_offload, prompt_director=director,
        ),
    }

    def run_generation(
        variant: str,
        prompt: str,
        duration_s: float,
        seed: int,
        use_director: bool,
        first_frame: Optional[str],
        last_frame: Optional[str],
        mid_frame_index: Optional[float],
        mid_frame_image: Optional[str],
        ref_images: Optional[List[str]],
        ref_audio: Optional[str],
        clean_cutout_refs: bool,
    ) -> Tuple[str, str, str]:
        refs: List[ReferenceAsset] = []
        if ref_audio:
            refs.append(ReferenceAsset("audio", str(ref_audio)))
        for img in ref_images or []:
            path = img[0] if isinstance(img, (list, tuple)) else img
            if path:
                refs.append(ReferenceAsset("image", str(path)))
        mid_frames = (
            [(int(mid_frame_index), str(mid_frame_image))]
            if mid_frame_image and mid_frame_index is not None and int(mid_frame_index) > 0
            else None
        )

        key = "turbo" if variant == "turbo" else "base"
        pipes["base" if key == "turbo" else "turbo"].unload()
        t0 = time.time()
        res = pipes[key].generate(
            prompt,
            duration_s=float(duration_s),
            first_frame=first_frame,
            last_frame=last_frame,
            mid_frames=mid_frames,
            references=refs if refs else None,
            seed=int(seed),
            auto_direct=bool(use_director),
            clean_solid_cutout_refs=bool(clean_cutout_refs),
        )
        out_mp4 = output_dir / f"{key}_{res.task_mode}_{uuid.uuid4().hex}.mp4"
        save_av_mp4(res.frames, res.audio, res.sampling_rate, out_mp4)
        label = "Turbo" if key == "turbo" else "Base"
        status = (
            f"Done in {time.time() - t0:.1f}s | {label} ({res.num_inference_steps} steps) | "
            f"Mode: {res.task_mode} | Frames: {len(res.frames)} @ 24fps + 32kHz Stereo"
        )
        # Only expose this result, not the user's whole --output-dir, to Gradio.
        return out_video.move_resource_to_block_cache(str(out_mp4)), res.final_prompt, status

    with gr.Blocks(title="EverWorld-Omni-1.0 Studio") as demo:
        gr.Markdown(
            "# EverWorld-Omni-1.0 Studio\n"
            "**50-step Base & 6-step Turbo** · Use text, keyframes, multimodal references, or combine keyframes with references. Include the sound you want to hear."
        )
        with gr.Row():
            with gr.Column(scale=5):
                variant_choice = gr.Radio(
                    choices=[("Base (50 steps)", "base"), ("Turbo (6 steps)", "turbo")],
                    value=default_variant,
                    label="Model Variant",
                )
                prompt = gr.Textbox(
                    lines=4,
                    label="Prompt (Chinese or English)",
                    placeholder="A ceramic cup touches the table with a light clink. Rain taps the window.",
                )
                with gr.Row():
                    duration_s = gr.Slider(5.0, 15.0, value=5.0, step=1.0, label="Target duration (s)")
                    seed = gr.Number(value=42, precision=0, label="Seed")
                    use_director = gr.Checkbox(value=False, visible=bool(director), label="Use configured prompt director")

                with gr.Accordion("Keyframes & Mid-Frame Anchors (I2VA / FL2VA / COMPOSED2VA)", open=False):
                    with gr.Row():
                        first_frame = gr.Image(type="filepath", label="First Frame")
                        last_frame = gr.Image(type="filepath", label="Last Frame (Optional)")
                    with gr.Row():
                        mid_frame_index = gr.Number(value=62, precision=0, label="Mid-Frame Index (optional, 0-based @ 24fps)")
                        mid_frame_image = gr.Image(type="filepath", label="Mid-Frame Anchor Image (Optional)")

                with gr.Accordion("Multimodal References (REF2VA / COMPOSED2VA)", open=True):
                    ref_images = gr.Gallery(label="Reference images in prompt order", type="filepath", columns=3)
                    ref_audio = gr.Audio(type="filepath", label="Reference audio (requires a keyframe or visual reference)")
                    clean_cutout_refs = gr.Checkbox(
                        value=True,
                        label="Auto-clean pure black/white studio cutout reference backdrops",
                    )

                btn = gr.Button("Generate Audio-Video", variant="primary")

            with gr.Column(scale=6):
                out_video = gr.Video(label="Generated Synchronized Audio-Video")
                status_box = gr.Textbox(label="Run Status", interactive=False)
                with gr.Accordion("Generation prompt", open=False):
                    expanded_prompt = gr.Textbox(lines=14, label="Prompt sent to H3", interactive=False)

        btn.click(
            run_generation,
            inputs=[
                variant_choice,
                prompt,
                duration_s,
                seed,
                use_director,
                first_frame,
                last_frame,
                mid_frame_index,
                mid_frame_image,
                ref_images,
                ref_audio,
                clean_cutout_refs,
            ],
            outputs=[out_video, expanded_prompt, status_box],
            concurrency_limit=1,
        )
    return demo


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-model", default=DEFAULT_REPOS["base"])
    ap.add_argument("--turbo-model", default=DEFAULT_REPOS["turbo"])
    ap.add_argument("--variant", choices=["base", "turbo"], default="base")
    ap.add_argument("--output-dir", type=Path, required=True, help="Directory for generated MP4 files")
    ap.add_argument("--base-components", default="MiniMaxAI/MiniMax-H3")
    ap.add_argument("--director-model", help="Optional prompt rewriting model")
    ap.add_argument("--director-backend", choices=["local", "api"], default="local")
    ap.add_argument("--cpu-offload", action="store_true")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=7860)
    args = ap.parse_args()

    check_ffmpeg()
    demo = build_app(
        base_model_id=args.base_model,
        turbo_model_id=args.turbo_model,
        output_dir=args.output_dir,
        base_components_id=args.base_components,
        director_model=args.director_model,
        director_backend_kind=args.director_backend,
        cpu_offload=args.cpu_offload,
        default_variant=args.variant,
    )
    demo.launch(server_name=args.host, server_port=args.port)


if __name__ == "__main__":
    main()
