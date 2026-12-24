"""Four generation modes sharing a single EverWorld-Omni-1.0 Base or Turbo transformer."""
from __future__ import annotations

import shutil
import subprocess
import tempfile
import wave
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Union

import numpy as np
import torch
from PIL import Image

from everworld_omni.prompt_director import (
    DirectorRequest,
    DirectorResult,
    LocalTransformersBackend,
    OpenAICompatibleBackend,
    PromptDirector,
    ReferenceAsset,
)

DEFAULT_REPOS: Dict[str, str] = {
    "base": "EverWorld/EverWorld-Omni-1.0",
    "turbo": "EverWorld/EverWorld-Omni-1.0-Turbo",
}

DEFAULT_STEPS: Dict[str, int] = {
    "base": 50,
    "turbo": 6,
}

# Six-step non-uniform noise knots (7 grid points -> 6 denoiser evaluations),
# shifted by each modality's scheduler (video shift 12, audio shift 3).
TURBO_BASE_KNOTS: tuple[float, ...] = (1.0, 0.75, 0.50, 0.25, 0.10, 0.04, 0.0)

BASE_COMPONENTS_REPO = "MiniMaxAI/MiniMax-H3"


def _bind_turbo_schedule(scheduler: Any) -> Any:
    """Bind the 6-step Turbo base knot grid when the pipeline calls set_timesteps(6)."""
    if scheduler is None or getattr(scheduler, "_everworld_turbo_bound", False):
        return scheduler
    orig_set_timesteps = getattr(scheduler, "set_timesteps", None)
    if orig_set_timesteps is None:
        return scheduler

    def _turbo_set_timesteps(
        num_inference_steps: Optional[int] = None,
        device: Any = None,
        sigmas: Any = None,
    ) -> Any:
        if sigmas is None and num_inference_steps == 6:
            return orig_set_timesteps(device=device, sigmas=list(TURBO_BASE_KNOTS))
        return orig_set_timesteps(num_inference_steps=num_inference_steps, device=device, sigmas=sigmas)

    scheduler.set_timesteps = _turbo_set_timesteps
    scheduler._everworld_turbo_bound = True
    return scheduler


@dataclass
class GenerationOutput:
    """Returned audio-video frames, stereo waveform, and directed prompt metadata."""

    frames: List[Image.Image]
    audio: np.ndarray  # shape (channels, samples) float32 in [-1, 1]
    sampling_rate: int
    task_mode: str
    variant: str
    num_inference_steps: int
    final_prompt: str
    director_result: Optional[DirectorResult] = None


def duration_to_num_frames(duration_s: float, fps: int = 24) -> int:
    """Snap target duration (seconds) to H3's exact `17 * n + 5` frame grid."""
    raw = max(22, int(round(duration_s * fps)))
    n = max(1, int(round((raw - 5) / 17.0)))
    return 17 * n + 5


def save_av_mp4(
    frames: Sequence[Image.Image],
    audio: np.ndarray,
    sampling_rate: int,
    out_path: Union[str, Path],
    fps: int = 24,
    ffmpeg_bin: Optional[str] = None,
) -> Path:
    """Mux RGB PIL frames + 32kHz stereo waveform into H.264 + AAC MP4."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg = ffmpeg_bin or shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("Saving synchronized MP4 requires `ffmpeg` on PATH.")

    arr = np.asarray(audio, dtype=np.float32)
    if arr.ndim == 1:
        arr = np.stack([arr, arr], axis=0)
    elif arr.ndim == 3:
        arr = arr[0]
    if arr.shape[0] > arr.shape[1] and arr.shape[1] <= 8:
        arr = arr.T
    pcm16 = (np.clip(arr, -1.0, 1.0).T * 32767.0).astype(np.int16)

    w, h = frames[0].size
    with tempfile.TemporaryDirectory() as tmpdir:
        wav_path = Path(tmpdir) / "audio.wav"
        with wave.open(str(wav_path), "wb") as wf:
            wf.setnchannels(pcm16.shape[1])
            wf.setsampwidth(2)
            wf.setframerate(int(sampling_rate))
            wf.writeframes(pcm16.tobytes())

        cmd = [
            ffmpeg, "-nostdin", "-loglevel", "error", "-y",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
            "-i", str(wav_path),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
            "-c:a", "aac", "-b:a", "192k",
            "-shortest", "-movflags", "+faststart",
            str(out),
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        assert proc.stdin is not None
        for im in frames:
            proc.stdin.write(im.convert("RGB").tobytes())
        proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"ffmpeg muxing failed with exit code {ret}")
    return out


class EverWorldOmniPipeline:
    """Load one transformer for keyframes, text and multimodal references."""

    def __init__(
        self,
        *,
        variant: str = "base",
        model_id: Optional[str] = None,
        base_components_id: str = BASE_COMPONENTS_REPO,
        dtype: torch.dtype = torch.bfloat16,
        device: str = "cuda",
        enable_cpu_offload: bool = False,
        prompt_director: Optional[PromptDirector] = None,
    ) -> None:
        v = variant.strip().lower()
        if v not in DEFAULT_REPOS:
            raise ValueError(f"variant must be one of {list(DEFAULT_REPOS)}, got {variant!r}")
        self.variant = v
        self.model_id = model_id or DEFAULT_REPOS[v]
        self.base_components_id = base_components_id
        self.dtype = dtype
        self.device = device
        self.enable_cpu_offload = enable_cpu_offload
        self.prompt_director = prompt_director
        self._pipe: Any = None

    def load(self) -> "EverWorldOmniPipeline":
        """Load shared encoders/VAEs + ONE unified 33B transformer shared across FL2VA and REF2VA."""
        if self._pipe is not None:
            return self

        from diffusers import MiniMaxH3ModularPipeline, MiniMaxH3Scheduler, MiniMaxH3Transformer3DModel

        model_path = Path(self.model_id)
        if model_path.is_dir():
            # Local directory loading: load base components from base_components_id and unified transformer locally
            pipe = MiniMaxH3ModularPipeline.from_pretrained(self.base_components_id)
            shared_names = [
                "text_encoder", "tokenizer", "processor", "vae", "audio_vae",
                "scheduler", "audio_scheduler",
            ]
            pipe.load_components(names=shared_names, torch_dtype=self.dtype)

            tr_dir = model_path / "transformer" if (model_path / "transformer").is_dir() else model_path
            transformer = MiniMaxH3Transformer3DModel.from_pretrained(str(tr_dir), torch_dtype=self.dtype)
            updates: Dict[str, Any] = {"transformer": transformer, "transformer_ref": transformer}

            if (model_path / "scheduler" / "scheduler_config.json").is_file():
                updates["scheduler"] = MiniMaxH3Scheduler.from_pretrained(str(model_path), subfolder="scheduler")
            if (model_path / "audio_scheduler" / "scheduler_config.json").is_file():
                updates["audio_scheduler"] = MiniMaxH3Scheduler.from_pretrained(
                    str(model_path), subfolder="audio_scheduler"
                )
            pipe.update_components(**updates)
        else:
            # Remote HF / ModelScope repo loading: load transformer ONCE and alias to transformer_ref
            pipe = MiniMaxH3ModularPipeline.from_pretrained(self.model_id)
            load_names = [
                "text_encoder", "tokenizer", "processor", "vae", "audio_vae",
                "scheduler", "audio_scheduler", "transformer",
            ]
            pipe.load_components(names=load_names, torch_dtype=self.dtype)
            pipe.update_components(transformer_ref=pipe.transformer)

        if self.variant == "turbo":
            for sched_name in ("scheduler", "audio_scheduler"):
                _bind_turbo_schedule(getattr(pipe, sched_name, None))

        if self.enable_cpu_offload:
            pipe.enable_model_cpu_offload()
        else:
            pipe.to(self.device)
        self._pipe = pipe
        return self

    def generate(
        self,
        prompt: str,
        *,
        duration_s: float = 10.0,
        height: Optional[int] = None,
        width: Optional[int] = None,
        first_frame: Optional[str] = None,
        last_frame: Optional[str] = None,
        references: Optional[Sequence[ReferenceAsset]] = None,
        subject_groups: Optional[Dict[int, List[int]]] = None,
        num_inference_steps: Optional[int] = None,
        seed: Optional[int] = 42,
        auto_direct: bool = True,
        unload_director_after_prompt: bool = True,
    ) -> GenerationOutput:
        """Run unified T2VA / I2VA / FL2VA / REF2VA audio-video generation."""
        refs = list(references or [])
        steps = num_inference_steps if num_inference_steps is not None else DEFAULT_STEPS[self.variant]
        if steps < 1 or duration_s <= 0 or not prompt.strip():
            raise ValueError("Provide a nonempty prompt, a positive duration and at least one step.")
        if refs and (first_frame or last_frame):
            raise ValueError("Use either references or keyframes in one request.")
        if last_frame and not first_frame:
            raise ValueError("FL2VA requires both a first frame and a last frame.")

        dir_result: Optional[DirectorResult] = None
        final_prompt = prompt
        if auto_direct and self.prompt_director is not None:
            dir_req = DirectorRequest(
                prompt=prompt,
                duration_s=duration_s,
                first_frame=first_frame,
                last_frame=last_frame,
                references=refs,
                subject_groups=subject_groups,
            )
            dir_result = self.prompt_director.direct(dir_req)
            final_prompt = dir_result.prompt
            task_mode = dir_result.task_mode
            if unload_director_after_prompt and isinstance(self.prompt_director.backend, LocalTransformersBackend):
                self.prompt_director.backend.unload()
        else:
            if refs:
                task_mode = "REF2VA"
            elif first_frame and last_frame:
                task_mode = "FL2VA"
            elif first_frame:
                task_mode = "I2VA"
            else:
                task_mode = "T2VA"

        self.load()
        from diffusers.modular_pipelines.minimax_h3 import (
            MiniMaxH3AudioReference,
            MiniMaxH3ImageReference,
            MiniMaxH3VideoReference,
        )

        num_frames = duration_to_num_frames(duration_s)
        generator = torch.Generator(device=self.device).manual_seed(int(seed)) if seed is not None else None

        kwargs: Dict[str, Any] = {
            "prompt": final_prompt,
            "num_frames": num_frames,
            "num_inference_steps": steps,
            "generator": generator,
            "output_type": "pil",
        }
        if height is not None:
            kwargs["height"] = int(height)
        if width is not None:
            kwargs["width"] = int(width)

        if task_mode == "REF2VA":
            h3_refs: List[Any] = []
            for asset in refs:
                kind = asset.kind.strip().lower()
                if kind == "image":
                    h3_refs.append(MiniMaxH3ImageReference(Image.open(asset.path).convert("RGB")))
                elif kind in {"video", "av"}:
                    ref = MiniMaxH3VideoReference.from_file(asset.path)
                    if kind == "video":
                        ref = MiniMaxH3VideoReference(frames=ref.frames, fps=ref.fps)
                    h3_refs.append(ref)
                elif kind == "audio":
                    h3_refs.append(MiniMaxH3AudioReference.from_file(asset.path))
                else:
                    raise ValueError(f"Unsupported reference kind: {asset.kind!r}")
            kwargs["references"] = h3_refs
        elif task_mode == "I2VA":
            kwargs["image"] = Image.open(first_frame).convert("RGB")
        elif task_mode == "FL2VA":
            kwargs["image"] = Image.open(first_frame).convert("RGB")
            kwargs["last_image"] = Image.open(last_frame).convert("RGB")

        state = self._pipe(**kwargs)
        videos = state.values["videos"]
        frames = videos[0] if isinstance(videos, list) and videos and isinstance(videos[0], list) else videos
        audio = state.values["audio"]
        if isinstance(audio, torch.Tensor):
            audio_np = audio.detach().float().cpu().numpy()
        else:
            audio_np = np.asarray(audio, dtype=np.float32)
        sr = int(state.values.get("sampling_rate", 32000))

        return GenerationOutput(
            frames=frames,
            audio=audio_np,
            sampling_rate=sr,
            task_mode=task_mode,
            variant=self.variant,
            num_inference_steps=steps,
            final_prompt=final_prompt,
            director_result=dir_result,
        )
