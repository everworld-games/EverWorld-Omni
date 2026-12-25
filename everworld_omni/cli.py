#!/usr/bin/env python3
"""Command-line inference for EverWorld-Omni-1.0 (Base and 6-step Turbo)."""
from __future__ import annotations

import argparse
import time
from pathlib import Path
from typing import List, Optional

from everworld_omni.pipeline import DEFAULT_STEPS, EverWorldOmniPipeline, check_ffmpeg, save_av_mp4
from everworld_omni.prompt_director import (
    LocalTransformersBackend,
    OpenAICompatibleBackend,
    PromptDirector,
    ReferenceAsset,
)


def parse_references(items: Optional[List[str]]) -> List[ReferenceAsset]:
    """Parse --ref entries of form `path` (auto-detected by extension) or `kind:path`."""
    if not items:
        return []
    out: List[ReferenceAsset] = []
    for raw in items:
        if ":" in raw and raw.split(":", 1)[0].lower() in {"image", "video", "audio", "av"}:
            kind, path = raw.split(":", 1)
        else:
            path = raw
            ext = Path(path).suffix.lower()
            if ext in {".wav", ".mp3", ".flac", ".m4a", ".ogg"}:
                kind = "audio"
            elif ext in {".mp4", ".mov", ".mkv", ".webm"}:
                kind = "av"
            else:
                kind = "image"
        out.append(ReferenceAsset(kind=kind.lower(), path=path))
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description="EverWorld-Omni-1.0 Unified Audio-Video Generator")
    ap.add_argument("--variant", choices=["base", "turbo"], default="base", help="50-step Base or 6-step Turbo")
    ap.add_argument("--model-id", default=None, help="Override HF repo id or local directory")
    ap.add_argument("--base-components", default="MiniMaxAI/MiniMax-H3", help="Base encoders/VAEs repo or local dir")
    ap.add_argument("--prompt", required=True, help="Short natural prompt (English or Chinese) or pre-authored H3 prompt")
    ap.add_argument("--duration", type=float, default=10.0, help="Target duration in seconds (5-15s, aligned to the H3 frame grid)")
    ap.add_argument("--height", type=int, default=None)
    ap.add_argument("--width", type=int, default=None)
    ap.add_argument("--first-frame", default=None, help="First keyframe image (I2VA, FL2VA, or combined with --ref)")
    ap.add_argument("--last-frame", default=None, help="Last keyframe image (FL2VA, or combined with --ref)")
    ap.add_argument("--ref", action="append", default=None, help="Reference media path (repeatable; can be combined with --first-frame/--last-frame; prefix image:/video:/av:/audio: if needed)")
    ap.add_argument("--steps", type=int, default=None, help="Number of inference steps (default: 50 for base, 6 for turbo)")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", type=Path, required=True, help="Output MP4 file path")
    ap.add_argument("--cpu-offload", action="store_true", help="Enable Diffusers model CPU offload for smaller GPUs")

    # Auto-Prompt Director options
    ap.add_argument("--no-director", action="store_true", help="Pass --prompt verbatim (the default)")
    ap.add_argument("--director-backend", choices=["local", "api"], default="local")
    ap.add_argument("--director-model", help="Opt in to prompt rewriting with a separately provided model")
    ap.add_argument("--director-api-base", default=None)
    ap.add_argument("--director-api-key", default=None)
    ap.add_argument("--save-prompt", type=Path, default=None, help="Optional file to save expanded H3 prompt")

    args = ap.parse_args()
    try:
        check_ffmpeg()
    except RuntimeError as exc:
        ap.error(str(exc))

    director: Optional[PromptDirector] = None
    if args.director_model and not args.no_director:
        if args.director_backend == "local":
            backend = LocalTransformersBackend(model_id=args.director_model)
        else:
            backend = OpenAICompatibleBackend(
                model=args.director_model,
                base_url=args.director_api_base,
                api_key=args.director_api_key,
            )
        director = PromptDirector(backend)

    pipe = EverWorldOmniPipeline(
        variant=args.variant,
        model_id=args.model_id,
        base_components_id=args.base_components,
        enable_cpu_offload=args.cpu_offload,
        prompt_director=director,
    )

    steps = args.steps if args.steps is not None else DEFAULT_STEPS[args.variant]

    t0 = time.time()
    result = pipe.generate(
        args.prompt,
        duration_s=args.duration,
        height=args.height,
        width=args.width,
        first_frame=args.first_frame,
        last_frame=args.last_frame,
        references=parse_references(args.ref),
        num_inference_steps=steps,
        seed=args.seed,
        auto_direct=director is not None,
    )
    save_av_mp4(result.frames, result.audio, result.sampling_rate, args.out)
    if args.save_prompt:
        args.save_prompt.parent.mkdir(parents=True, exist_ok=True)
        args.save_prompt.write_text(result.final_prompt + "\n", encoding="utf-8")

    print(
        f"[EverWorld-Omni] Saved {args.out} | mode={result.task_mode} variant={result.variant} "
        f"steps={result.num_inference_steps} frames={len(result.frames)} elapsed={time.time()-t0:.1f}s"
    )


if __name__ == "__main__":
    main()
