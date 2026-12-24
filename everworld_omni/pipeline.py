"""Four generation modes sharing a single EverWorld-Omni-1.0 Base or Turbo transformer."""
from __future__ import annotations

import gc
import json
import shutil
import subprocess
import tempfile
import wave
from dataclasses import dataclass
from functools import partial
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


def check_ffmpeg() -> None:
    """Check the actual codecs before downloading weights or starting a render."""
    executable = shutil.which("ffmpeg")
    if not executable:
        raise RuntimeError("Install FFmpeg with libx264 and AAC and put it on PATH.")
    result = subprocess.run([executable, "-hide_banner", "-encoders"], capture_output=True, text=True)
    if result.returncode or not {"libx264", "aac"} <= set(result.stdout.split()):
        raise RuntimeError("This FFmpeg build needs both libx264 and AAC encoders to export MP4.")


def _bind_step_count(scheduler: Any) -> None:
    """H3 counts grid points including the terminal zero; the SDK counts denoiser calls."""
    set_grid = scheduler.set_timesteps

    def set_steps(num_inference_steps=None, device=None, sigmas=None):
        if sigmas is None and num_inference_steps is not None:
            num_inference_steps += 1
        return set_grid(num_inference_steps=num_inference_steps, device=device, sigmas=sigmas)

    scheduler.set_timesteps = set_steps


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
    if not 5.0 <= duration_s <= 15.0:
        raise ValueError("MiniMax-H3 requires a target duration between 5 and 15 seconds.")
    # H3 validates the aligned duration: 362 frames would exceed 15 seconds at 24 fps.
    n = round((round(duration_s * fps) - 5) / 17)
    return 17 * min(n, (15 * fps - 5) // 17) + 5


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
        self.model_id = str(model_id or DEFAULT_REPOS[v])
        for expected, repo in DEFAULT_REPOS.items():
            if self.model_id.rstrip("/").lower() == repo.lower() and v != expected:
                raise ValueError(f"{repo} requires --variant {expected}.")
        local = Path(self.model_id)
        if local.is_dir() and local.name == "transformer" and (local.parent/"modular_model_index.json").is_file():
            local = local.parent
            self.model_id = str(local)
        if local.is_dir():
            for name in ("scheduler", "audio_scheduler"):
                path = local / name / "scheduler_config.json"
                if path.is_file():
                    config = json.loads(path.read_text(encoding="utf-8"))
                    expected = "turbo" if config.get("stochastic_sampling") else "base"
                    if expected != v:
                        raise ValueError(f"{name} in this package requires --variant {expected}.")
        self.base_components_id = base_components_id
        self.dtype = dtype
        self.device = device
        self.enable_cpu_offload = enable_cpu_offload
        self.prompt_director = prompt_director
        self._pipe: Any = None
        self._offload_manager = None

    def unload(self) -> None:
        """Drop the current checkpoint before selecting another one in the local app."""
        if self._pipe is None:
            return
        if self._offload_manager is not None:
            self._offload_manager.disable_auto_cpu_offload()
            self._offload_manager = None
        self._pipe = None
        gc.collect()
        if torch.device(self.device).type == "cuda":
            torch.cuda.empty_cache()

    def load(self) -> "EverWorldOmniPipeline":
        """Load shared encoders/VAEs + ONE unified 33B transformer shared across FL2VA and REF2VA."""
        if self._pipe is not None:
            return self
        if torch.device(self.device).type == "cuda" and not torch.cuda.is_available():
            raise RuntimeError("No CUDA device is available. Check your PyTorch CUDA build and GPU visibility.")

        from diffusers import MiniMaxH3ModularPipeline, MiniMaxH3Scheduler, MiniMaxH3Transformer3DModel

        model_path = Path(self.model_id)
        shared_names = ["text_encoder", "tokenizer", "processor", "vae", "audio_vae"]
        required = [*shared_names, "scheduler", "audio_scheduler", "transformer"]
        if model_path.is_dir() and not (model_path / "modular_model_index.json").is_file():
            # Also support a bare transformer directory without an Omni pipeline index.
            pipe = MiniMaxH3ModularPipeline.from_pretrained(self.base_components_id)
            pipe.load_components(names=shared_names, dtype=self.dtype)

            tr_dir = model_path / "transformer" if (model_path / "transformer").is_dir() else model_path
            transformer = MiniMaxH3Transformer3DModel.from_pretrained(str(tr_dir), dtype=self.dtype)
            updates: Dict[str, Any] = {"transformer": transformer, "transformer_ref": transformer}

            # A bare Turbo export must never inherit H3's deterministic Base schedulers.
            for name, shift in (("scheduler", 12), ("audio_scheduler", 3)):
                if (model_path / name / "scheduler_config.json").is_file():
                    updates[name] = MiniMaxH3Scheduler.from_pretrained(str(model_path), subfolder=name)
                else:
                    updates[name] = MiniMaxH3Scheduler(
                        shift=shift, stochastic_sampling=self.variant == "turbo",
                        shift_provided_sigmas=self.variant == "turbo",
                    )
            pipe.update_components(**updates)
        else:
            # Both local and Hub packages own their transformer and both scheduler configs.
            pipe = MiniMaxH3ModularPipeline.from_pretrained(str(self.model_id))
            pipe.load_components(
                names=required,
                pretrained_model_name_or_path=dict.fromkeys(shared_names, str(self.base_components_id)),
                dtype=self.dtype,
            )
            if pipe.transformer is not None:
                pipe.update_components(transformer_ref=pipe.transformer)

        # ModularPipeline logs component loading failures and leaves the corresponding slots empty.
        missing = [name for name in required if getattr(pipe, name, None) is None]
        if missing:
            raise RuntimeError(f"Failed to load {', '.join(missing)}. Check --model-id and --base-components.")

        for scheduler, shift in ((pipe.scheduler, 12), (pipe.audio_scheduler, 3)):
            turbo = self.variant == "turbo"
            if (scheduler.shift != shift or scheduler.config.stochastic_sampling != turbo
                    or (turbo and not scheduler.config.shift_provided_sigmas)):
                raise ValueError(f"Scheduler configuration does not match --variant {self.variant}. Check --model-id.")
            _bind_step_count(scheduler)
            if turbo:
                _bind_turbo_schedule(scheduler)

        if self.enable_cpu_offload and torch.device(self.device).type != "cpu":
            from diffusers import ComponentsManager

            # Modular pipelines offload through a manager. Register the aliased transformer just once.
            manager = ComponentsManager()
            for name in ("text_encoder", "vae", "audio_vae", "transformer"):
                manager.add(name, getattr(pipe, name))
            manager.enable_auto_cpu_offload(device=self.device)
            self._offload_manager = manager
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
        if steps < 1 or not prompt.strip():
            raise ValueError("Provide a nonempty prompt and at least one step.")
        num_frames = duration_to_num_frames(duration_s)
        if refs and (first_frame or last_frame):
            raise ValueError("Use either references or keyframes in one request.")
        if last_frame and not first_frame:
            raise ValueError("FL2VA requires both a first frame and a last frame.")
        if (height is None) != (width is None) or any(
            n is not None and (n <= 0 or n % 32) for n in (height, width)
        ):
            raise ValueError("Pass height and width together as positive multiples of 32.")
        if refs and all(ref.kind.lower() == "audio" for ref in refs):
            raise ValueError("An audio reference needs an image or video reference as well.")
        for path in [first_frame, last_frame, *(ref.path for ref in refs)]:
            if path and not Path(path).is_file():
                raise FileNotFoundError(f"Input media not found: {path}")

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

        # H3 passes the generator to the initial noise draw but not to stochastic re-noising.
        # Restore both callables even if the request fails; don't retain a previous request's RNG.
        restore = []
        try:
            if self.variant == "turbo":
                for scheduler in (self._pipe.scheduler, self._pipe.audio_scheduler):
                    restore.append((scheduler, scheduler.step))
                    scheduler.step = partial(scheduler.step, generator=generator)
            state = self._pipe(**kwargs)
        finally:
            for scheduler, original in restore:
                scheduler.step = original
        videos = state.values["videos"]
        frames = videos[0] if isinstance(videos, list) and videos and isinstance(videos[0], list) else videos
        audio = state.values["audio"]
        if isinstance(audio, torch.Tensor):
            audio_np = audio.detach().float().cpu().numpy()
        else:
            audio_np = np.asarray(audio, dtype=np.float32)
        if audio_np.ndim == 3 and audio_np.shape[0] == 1:
            audio_np = audio_np[0]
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
