"""Unified T2VA / I2VA / FL2VA / REF2VA / COMPOSED2VA pipeline sharing one EverWorld-Omni-1.0 transformer."""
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
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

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


def clean_solid_cutout_image(im: Image.Image, *, pad_ratio: float = 0.14) -> Image.Image:
    """Tight-crop and neutralize extreme uniform pure-black/white cutout backdrops to studio mid-grey.

    Real-scene photos and non-extreme backdrops pass through untouched; only border-connected pure-black
    (luma <= 18) or pure-white (luma >= 237) cutouts occupying >= 35% of the frame are cleaned so the video
    VAE/DiT does not copy-paste an empty black/white card mid-shot.
    """
    from collections import deque

    rgb = im.convert("RGB")
    arr = np.asarray(rgb, dtype=np.uint8)
    h, w, _ = arr.shape
    bw = max(2, min(6, h // 40, w // 40))
    border = np.concatenate(
        [
            arr[:bw, :, :].reshape(-1, 3),
            arr[-bw:, :, :].reshape(-1, 3),
            arr[:, :bw, :].reshape(-1, 3),
            arr[:, -bw:, :].reshape(-1, 3),
        ],
        axis=0,
    ).astype(np.float32)
    bg_color = np.median(border, axis=0)
    border_uniform = float((np.abs(border - bg_color).max(axis=1) <= 16.0).mean())
    bg_luma = float(bg_color.mean())
    if not (((bg_luma <= 18.0) or (bg_luma >= 237.0)) and border_uniform >= 0.85):
        return rgb

    ds = max(1, max(h, w) // 512)
    small = arr[::ds, ::ds, :].astype(np.float32)
    sh, sw, _ = small.shape
    cand = np.abs(small - bg_color.reshape(1, 1, 3)).max(axis=-1) <= 22.0
    vis = np.zeros((sh, sw), dtype=bool)
    q: deque[Tuple[int, int]] = deque()
    for x in range(sw):
        if cand[0, x] and not vis[0, x]:
            vis[0, x] = True
            q.append((0, x))
        if cand[sh - 1, x] and not vis[sh - 1, x]:
            vis[sh - 1, x] = True
            q.append((sh - 1, x))
    for y in range(sh):
        if cand[y, 0] and not vis[y, 0]:
            vis[y, 0] = True
            q.append((y, 0))
        if cand[y, sw - 1] and not vis[y, sw - 1]:
            vis[y, sw - 1] = True
            q.append((y, sw - 1))
    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < sh and 0 <= nx < sw and not vis[ny, nx] and cand[ny, nx]:
                vis[ny, nx] = True
                q.append((ny, nx))
    if float(vis.mean()) < 0.35 or vis.all():
        return rgb

    bg_alpha = np.asarray(
        Image.fromarray((vis.astype(np.uint8) * 255), mode="L").resize((w, h), Image.Resampling.BILINEAR),
        dtype=np.float32,
    ) / 255.0
    ys, xs = np.where(bg_alpha < 0.5)
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    py = int(round((y1 - y0) * pad_ratio))
    px = int(round((x1 - x0) * pad_ratio))
    cy0, cy1 = max(0, y0 - py), min(h, y1 + py)
    cx0, cx1 = max(0, x0 - px), min(w, x1 + px)

    out_arr = arr.astype(np.float32) * (1.0 - bg_alpha[..., None]) + 128.0 * bg_alpha[..., None]
    return Image.fromarray(np.clip(np.round(out_arr), 0, 255).astype(np.uint8)).crop((cx0, cy0, cx1, cy1))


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

    def _run_composed(
        self,
        *,
        prompt: str,
        num_frames: int,
        steps: int,
        height: Optional[int],
        width: Optional[int],
        first_frame: Optional[str],
        last_frame: Optional[str],
        mid_frames: Sequence[Tuple[int, str]],
        h3_refs: List[Any],
        generator: Optional[torch.Generator],
    ) -> Any:
        """Run simultaneous keyframe (including arbitrary mid-frame) + multimodal-reference conditioning."""
        from diffusers.modular_pipelines.modular_pipeline import PipelineState
        from diffusers.modular_pipelines.minimax_h3 import (
            MiniMaxH3ImageReference,
            MiniMaxH3VideoReference,
            MiniMaxH3AudioReference,
        )
        from diffusers.modular_pipelines.minimax_h3.before_denoise import (
            _ROPE_FRAME_RESCALE,
            _ROPE_FRAMES_PER_LATENT,
            _fill_audio_positions,
            _frame_position_grid,
            _temporal_position_grid,
            MiniMaxH3PrepareConditionLatentsStep,
            MiniMaxH3PrepareLatentsStep,
            MiniMaxH3Ref2VAPrepareLatentsStep,
            MiniMaxH3SetTimestepsStep,
        )
        from diffusers.modular_pipelines.minimax_h3.before_encoder import (
            MiniMaxH3Ref2VASetupStep,
            MiniMaxH3ResizeStep,
        )
        from diffusers.modular_pipelines.minimax_h3.decoders import (
            MiniMaxH3AfterDenoiseStep,
            MiniMaxH3AudioDecodeStep,
            MiniMaxH3VideoDecodeStep,
        )
        from diffusers.modular_pipelines.minimax_h3.denoise import MiniMaxH3DenoiseStep
        from diffusers.modular_pipelines.minimax_h3.encoders import (
            MiniMaxH3KeyframeVaeEncoderStep,
            MiniMaxH3Ref2VAReferenceEncoderStep,
            MiniMaxH3Ref2VATextEncoderStep,
        )
        from diffusers.modular_pipelines.minimax_h3.modular_pipeline import (
            align_num_frames,
            audio_latent_num_frames,
            resolve_canvas_size,
            video_latent_num_frames,
        )
        from diffusers.utils.torch_utils import maybe_adjust_dtype_for_device

        pipe = self._pipe
        device = pipe._execution_device
        multiple = pipe.canvas_multiple
        sorted_mids = sorted(((int(fi), str(p)) for fi, p in mid_frames), key=lambda x: x[0])

        # 1. Validate reference modality counts (audio-only is permitted here because keyframes/mid-frames anchor canvas).
        kinds = [entry.kind for entry in h3_refs]
        for kind, limit in (("image", 9), ("video", 3), ("audio", 3)):
            if kinds.count(kind) > limit:
                raise ValueError(f"MiniMax-H3 accepts at most {limit} {kind} references, got {kinds.count(kind)}.")
        if len(kinds) > 12:
            raise ValueError(f"MiniMax-H3 accepts at most 12 references in total, got {len(kinds)}.")

        # 2. Resolve target canvas & resize endpoint keyframes using Diffusers' exact H3 keyframe rules.
        state = PipelineState()
        state.set("prompt", prompt)
        state.set("height", int(height) if height is not None else None)
        state.set("width", int(width) if width is not None else None)
        state.set("num_frames", int(num_frames))
        state.set("num_inference_steps", int(steps))
        state.set("generator", generator)
        state.set("output_type", "pil")

        ref_short_edge = int(getattr(pipe.config, "reference_image_short_edge", 2048))
        canvas_short_edge = int(getattr(pipe.config, "canvas_short_edge", 768))
        canvas_max_pixels = int(getattr(pipe.config, "canvas_max_pixels", 768 * 1344))

        if first_frame is not None:
            state.set("image", Image.open(first_frame).convert("RGB"))
            state.set("last_image", Image.open(last_frame).convert("RGB") if last_frame else None)
            pipe, state = MiniMaxH3ResizeStep()(pipe, state)
            resolved_h = int(state.values["height"])
            resolved_w = int(state.values["width"])
            endpoint_keyframes = list(state.values["keyframes"])
            endpoint_anchors = list(state.values["keyframe_anchors"])
        else:
            if height is not None and width is not None:
                resolved_h, resolved_w = int(height), int(width)
            else:
                mw, mh = Image.open(sorted_mids[0][1]).convert("RGB").size
                resolved_h, resolved_w = resolve_canvas_size(mw, mh, multiple, canvas_short_edge, canvas_max_pixels)
            state.set("height", resolved_h)
            state.set("width", resolved_w)
            endpoint_keyframes = []
            endpoint_anchors = []

        aligned_frames = align_num_frames(num_frames, pipe.vae_frames_per_chunk, pipe.vae_latents_per_chunk)
        state.set("num_frames", aligned_frames)

        # Aspect-preserving cover-crop mid-frame anchors onto (resolved_w, resolved_h), matching last_frame behavior.
        mid_images: List[Image.Image] = []
        for _fi, mpath in sorted_mids:
            mim = Image.open(mpath).convert("RGB")
            if mim.size != (resolved_w, resolved_h):
                scale = max(resolved_w / mim.size[0], resolved_h / mim.size[1])
                rw, rh = max(resolved_w, round(mim.size[0] * scale)), max(resolved_h, round(mim.size[1] * scale))
                left, top = max(0, (rw - resolved_w) // 2), max(0, (rh - resolved_h) // 2)
                mim = mim.resize((rw, rh), Image.Resampling.LANCZOS).crop((left, top, left + resolved_w, top + resolved_h))
            mid_images.append(mim)

        # 3. Normalize references onto H3 rates & resolutions (respecting pipeline config for ref short edge).
        normalized_refs: List[Any] = []
        for entry in h3_refs:
            waveform = None
            if entry.has_audio:
                sr = entry.sample_rate if entry.sample_rate is not None else pipe.audio_sampling_rate
                waveform = MiniMaxH3Ref2VASetupStep._normalize_audio_condition(
                    entry.audio, sr, pipe.audio_sampling_rate, max_duration=aligned_frames / pipe.fps
                )
            if entry.kind == "image":
                img = entry.image.convert("RGB") if isinstance(entry.image, Image.Image) else entry.image
                rw, rh = img.size
                if rw > 4 * rh or rh > 4 * rw:
                    raise ValueError(f"A reference image must be within 1:4 and 4:1, got {rw}x{rh}.")
                scale = ref_short_edge / min(rw, rh)
                th = max(multiple, round(rh * scale / multiple) * multiple)
                tw = max(multiple, round(rw * scale / multiple) * multiple)
                if img.size != (tw, th):
                    img = pipe.image_processor.resize(img, height=th, width=tw)
                normalized_refs.append(MiniMaxH3ImageReference(image=img))
            elif entry.kind == "video":
                normalized_refs.append(
                    MiniMaxH3VideoReference(
                        frames=MiniMaxH3Ref2VASetupStep._normalize_video_condition(
                            entry.frames,
                            float(entry.fps),
                            aligned_frames,
                            multiple,
                            canvas_short_edge,
                            canvas_max_pixels,
                            float(pipe.fps),
                        ),
                        fps=float(pipe.fps),
                        audio=waveform,
                        sample_rate=None if waveform is None else pipe.audio_sampling_rate,
                    )
                )
            else:
                normalized_refs.append(MiniMaxH3AudioReference(audio=waveform, sample_rate=pipe.audio_sampling_rate))
        state.set("normalized_references", normalized_refs)

        # 4. Qwen3-VL presentation: endpoint keyframes as <Picture 1..K>, followed by references.
        #    Mid-frame anchors stay out of Qwen3-VL so <Picture> numbering and prompt embeddings are invariant.
        pres_state = PipelineState()
        pres_state.set("prompt", prompt)
        pres_state.set(
            "normalized_references",
            [MiniMaxH3ImageReference(image=kf) for kf in endpoint_keyframes] + normalized_refs,
        )
        pipe, pres_state = MiniMaxH3Ref2VATextEncoderStep()(pipe, pres_state)
        state.set("prompt_embeds", pres_state.values["prompt_embeds"])
        state.set("text_token_tags", pres_state.values["text_token_tags"])

        # 5. Encode independent references and all keyframes (endpoints + mid-frames) into VAE conditioning latents.
        if normalized_refs:
            pipe, state = MiniMaxH3Ref2VAReferenceEncoderStep()(pipe, state)
            ref_v_latents = list(state.values["condition_latents"])
            ref_a_latents = list(state.values["audio_condition_latents"])
        else:
            ref_v_latents, ref_a_latents = [], []

        all_kf_images = endpoint_keyframes + mid_images
        anchor_specs: List[Any] = endpoint_anchors + [fi for fi, _ in sorted_mids]
        state.set("keyframes", all_kf_images)
        pipe, state = MiniMaxH3KeyframeVaeEncoderStep()(pipe, state)
        kf_v_latents = list(state.values["condition_latents"])
        state.set("condition_latents", ref_v_latents + kf_v_latents)
        state.set("audio_condition_latents", ref_a_latents)

        # 6. Build unified [text | ref blocks | keyframe/mid-anchor blocks | target audio | target video] RoPE layout.
        _, patch_h, patch_w = pipe.patch_size
        ratio = pipe.vae_spatial_compression_ratio
        num_latent_frames = video_latent_num_frames(aligned_frames, pipe.vae_frames_per_chunk, pipe.vae_latents_per_chunk)
        latent_h, latent_w = resolved_h // ratio, resolved_w // ratio
        num_audio_latents = audio_latent_num_frames(aligned_frames)

        text_token_tags = state.values["text_token_tags"]
        num_text = int(text_token_tags.shape[0])
        target_frame_grid, target_width_grid = _frame_position_grid(latent_h, latent_w, patch_h, patch_w)
        rows_per_target_frame = int(target_frame_grid.shape[0])

        visual_geom = iter(tuple(int(d) for d in z.shape[2:5]) for z in ref_v_latents)
        audio_counts = iter(int(rows.shape[0]) for rows in ref_a_latents)
        num_ref_v_rows = sum(
            int(z.shape[2]) * (int(z.shape[3]) // patch_h) * (int(z.shape[4]) // patch_w) for z in ref_v_latents
        )
        num_ref_a_rows = sum(int(rows.shape[0]) for rows in ref_a_latents)
        num_kf_rows = len(anchor_specs) * rows_per_target_frame
        num_target_a_rows = num_audio_latents * pipe.audio_channels
        num_target_v_rows = num_latent_frames * rows_per_target_frame
        seq_len = num_text + num_ref_v_rows + num_ref_a_rows + num_kf_rows + num_target_a_rows + num_target_v_rows

        position_ids = torch.zeros(seq_len, 3, dtype=torch.float64)
        position_ids[:num_text, 0] = torch.arange(num_text, dtype=torch.float64)

        v_idx_parts: List[torch.Tensor] = []
        a_idx_parts: List[torch.Tensor] = []
        cursor = num_text
        rotary_time = float(num_text)

        for ref in normalized_refs:
            if ref.kind == "image":
                vt, rh, rw = next(visual_geom)
                n_rows = vt * (rh // patch_h) * (rw // patch_w)
                sl = slice(cursor, cursor + n_rows)
                cursor = sl.stop
                v_idx_parts.append(torch.arange(sl.start, sl.stop))
                fg, _ = _frame_position_grid(rh, rw, patch_h, patch_w)
                position_ids[sl, 0] = rotary_time
                position_ids[sl, 1:] = fg
                rotary_time += 1.0
            elif ref.kind == "audio":
                a_rows = next(audio_counts)
                a_lat = a_rows // pipe.audio_channels
                sl = slice(cursor, cursor + a_rows)
                cursor = sl.stop
                a_idx_parts.append(torch.arange(sl.start, sl.stop))
                _fill_audio_positions(position_ids, sl, a_lat, rotary_time, target_width_grid, pipe.audio_channels)
                rotary_time += float(a_lat)
            elif ref.kind == "video":
                a_rows = next(audio_counts) if ref.has_audio else 0
                a_lat = a_rows // pipe.audio_channels
                vt, rh, rw = next(visual_geom)
                v_rows = vt * (rh // patch_h) * (rw // patch_w)
                a_sl = slice(cursor, cursor + a_rows)
                v_sl = slice(a_sl.stop, a_sl.stop + v_rows)
                cursor = v_sl.stop
                if a_rows:
                    a_idx_parts.append(torch.arange(a_sl.start, a_sl.stop))
                v_idx_parts.append(torch.arange(v_sl.start, v_sl.stop))
                fg, wg = _frame_position_grid(rh, rw, patch_h, patch_w)
                if a_rows:
                    _fill_audio_positions(position_ids, a_sl, a_lat, rotary_time, wg, pipe.audio_channels)
                ft = _temporal_position_grid(vt, rotary_time)
                position_ids[v_sl, 0] = ft.repeat_interleave(fg.shape[0])
                position_ids[v_sl, 1:] = fg.repeat(vt, 1)
                video_span = sum(
                    _ROPE_FRAME_RESCALE * _ROPE_FRAMES_PER_LATENT[i % len(_ROPE_FRAMES_PER_LATENT)]
                    for i in range(vt)
                )
                rotary_time += max(float(a_lat), video_span)

        target_origin = rotary_time
        spans_np = np.ones(num_latent_frames, dtype=np.float64) * _ROPE_FRAME_RESCALE
        for off in range(len(_ROPE_FRAMES_PER_LATENT)):
            spans_np[off :: len(_ROPE_FRAMES_PER_LATENT)] *= _ROPE_FRAMES_PER_LATENT[off]
        last_offset = float(spans_np.sum()) - _ROPE_FRAME_RESCALE

        for anchor in anchor_specs:
            if anchor == "first":
                anchor_t = target_origin
            elif anchor == "last":
                anchor_t = target_origin + last_offset
            else:
                anchor_t = target_origin + float(anchor) * _ROPE_FRAME_RESCALE
            sl = slice(cursor, cursor + rows_per_target_frame)
            cursor = sl.stop
            v_idx_parts.append(torch.arange(sl.start, sl.stop))
            position_ids[sl, 0] = anchor_t
            position_ids[sl, 1:] = target_frame_grid

        audio_start = cursor
        video_start = audio_start + num_target_a_rows
        _fill_audio_positions(
            position_ids, slice(audio_start, video_start), num_audio_latents,
            target_origin, target_width_grid, pipe.audio_channels,
        )
        ft = _temporal_position_grid(num_latent_frames, target_origin)
        position_ids[video_start:, 0] = ft.repeat_interleave(rows_per_target_frame)
        position_ids[video_start:, 1:] = target_frame_grid.repeat(num_latent_frames, 1)

        video_indices = torch.cat(v_idx_parts + [torch.arange(video_start, seq_len)])
        audio_indices = torch.cat(a_idx_parts + [torch.arange(audio_start, video_start)])
        text_indices = torch.arange(num_text)
        token_tags = torch.empty(seq_len, dtype=torch.long)
        token_tags[text_indices] = text_token_tags.to(torch.long)
        token_tags[audio_indices] = pipe.audio_tag
        token_tags[video_indices] = pipe.video_tag

        pos_dtype = maybe_adjust_dtype_for_device(position_ids.dtype, device)
        state.set("num_latent_frames", num_latent_frames)
        state.set("latent_height", latent_h)
        state.set("latent_width", latent_w)
        state.set("num_audio_latents", num_audio_latents)
        state.set("num_condition_video_rows", num_ref_v_rows + num_kf_rows)
        state.set("num_condition_audio_rows", num_ref_a_rows)
        state.set("position_ids", position_ids.to(device, pos_dtype), kwargs_type="denoiser_input_fields")
        state.set("token_tags", token_tags.to(device), kwargs_type="denoiser_input_fields")
        state.set("video_indices", video_indices.to(device), kwargs_type="denoiser_input_fields")
        state.set("audio_indices", audio_indices.to(device), kwargs_type="denoiser_input_fields")
        state.set("text_indices", text_indices.to(device), kwargs_type="denoiser_input_fields")

        # 7. Noise, schedule, denoise, unpack, and decode via official Diffusers H3 blocks.
        for block in (
            MiniMaxH3PrepareConditionLatentsStep(),
            MiniMaxH3PrepareLatentsStep(),
            MiniMaxH3Ref2VAPrepareLatentsStep(),
            MiniMaxH3SetTimestepsStep(),
            MiniMaxH3DenoiseStep(),
            MiniMaxH3AfterDenoiseStep(),
            MiniMaxH3VideoDecodeStep(),
            MiniMaxH3AudioDecodeStep(),
        ):
            pipe, state = block(pipe, state)
        return state

    def generate(
        self,
        prompt: str,
        *,
        duration_s: float = 10.0,
        height: Optional[int] = None,
        width: Optional[int] = None,
        first_frame: Optional[str] = None,
        last_frame: Optional[str] = None,
        mid_frames: Optional[Sequence[Tuple[int, Union[str, Path]]]] = None,
        references: Optional[Sequence[ReferenceAsset]] = None,
        subject_groups: Optional[Dict[int, List[int]]] = None,
        num_inference_steps: Optional[int] = None,
        seed: Optional[int] = 42,
        auto_direct: bool = True,
        unload_director_after_prompt: bool = True,
        clean_solid_cutout_refs: bool = True,
    ) -> GenerationOutput:
        """Run unified T2VA / I2VA / FL2VA / REF2VA / COMPOSED2VA audio-video generation."""
        refs = list(references or [])
        steps = num_inference_steps if num_inference_steps is not None else DEFAULT_STEPS[self.variant]
        if steps < 1 or not prompt.strip():
            raise ValueError("Provide a nonempty prompt and at least one step.")
        num_frames = duration_to_num_frames(duration_s)
        if last_frame and not first_frame:
            raise ValueError("FL2VA requires both a first frame and a last frame.")
        if (height is None) != (width is None) or any(
            n is not None and (n <= 0 or n % 32) for n in (height, width)
        ):
            raise ValueError("Pass height and width together as positive multiples of 32.")

        parsed_mids: List[Tuple[int, str]] = []
        seen_mids = set()
        for entry in mid_frames or ():
            if not isinstance(entry, (tuple, list)) or len(entry) != 2:
                raise ValueError(f"Each mid_frames item must be a (frame_index, image_path) pair, got {entry!r}.")
            fi, mpath = entry
            if isinstance(fi, bool) or not isinstance(fi, int):
                raise ValueError(f"mid_frames frame_index must be an int (not bool), got {fi!r}.")
            if fi == 0 or fi == num_frames - 1:
                raise ValueError(
                    f"Use first_frame / last_frame for endpoints 0 and {num_frames - 1}; mid_frames expects interior frames (0 < frame_index < {num_frames - 1})."
                )
            if fi < 0 or fi >= num_frames:
                raise ValueError(f"mid_frames frame_index {fi} out of bounds (0 < frame_index < {num_frames - 1}).")
            if fi in seen_mids:
                raise ValueError(f"Duplicate mid_frames frame_index {fi}.")
            seen_mids.add(fi)
            parsed_mids.append((fi, str(mpath)))
        parsed_mids.sort(key=lambda x: x[0])

        has_any_keyframe = bool(first_frame or last_frame or parsed_mids)
        if refs and not has_any_keyframe and all(ref.kind.lower() == "audio" for ref in refs):
            raise ValueError("An audio reference needs a keyframe, image reference, or video reference as well.")
        for path in [first_frame, last_frame, *(p for _, p in parsed_mids), *(ref.path for ref in refs)]:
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
            task_mode = "COMPOSED2VA" if (refs and has_any_keyframe) else dir_result.task_mode
            if unload_director_after_prompt and isinstance(self.prompt_director.backend, LocalTransformersBackend):
                self.prompt_director.backend.unload()
        else:
            if refs and has_any_keyframe:
                task_mode = "COMPOSED2VA"
            elif refs:
                task_mode = "REF2VA"
            elif (first_frame and last_frame) or parsed_mids:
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

        h3_refs: List[Any] = []
        if task_mode in {"REF2VA", "COMPOSED2VA"}:
            for asset in refs:
                kind = asset.kind.strip().lower()
                if kind == "image":
                    ref_img = Image.open(asset.path).convert("RGB")
                    if clean_solid_cutout_refs:
                        ref_img = clean_solid_cutout_image(ref_img)
                    h3_refs.append(MiniMaxH3ImageReference(ref_img))
                elif kind in {"video", "av"}:
                    ref = MiniMaxH3VideoReference.from_file(asset.path)
                    if kind == "video":
                        ref = MiniMaxH3VideoReference(frames=ref.frames, fps=ref.fps)
                    h3_refs.append(ref)
                elif kind == "audio":
                    try:
                        h3_refs.append(MiniMaxH3AudioReference.from_file(asset.path))
                    except ImportError:
                        ff = shutil.which("ffmpeg")
                        if ff:
                            raw = subprocess.check_output([
                                ff, "-v", "error", "-i", asset.path,
                                "-ac", "2", "-ar", "32000", "-f", "f32le", "-",
                            ])
                            wav_arr = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).T.copy()
                            h3_refs.append(MiniMaxH3AudioReference(audio=torch.from_numpy(wav_arr), sample_rate=32000))
                        elif Path(asset.path).suffix.lower() == ".wav":
                            with wave.open(asset.path, "rb") as wf:
                                sr, ch, sw = wf.getframerate(), wf.getnchannels(), wf.getsampwidth()
                                pcm = wf.readframes(wf.getnframes())
                            if sw != 2:
                                raise RuntimeError(f"Unsupported WAV sample width {sw} without PyAV/ffmpeg")
                            wav_arr = (np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0).reshape(-1, ch).T.copy()
                            h3_refs.append(MiniMaxH3AudioReference(audio=torch.from_numpy(wav_arr), sample_rate=sr))
                        else:
                            raise RuntimeError("Audio reference decoding requires PyAV (`av`) or `ffmpeg` on PATH.")
                else:
                    raise ValueError(f"Unsupported reference kind: {asset.kind!r}")
            kwargs["references"] = h3_refs
        if task_mode in {"I2VA", "FL2VA", "COMPOSED2VA"} and first_frame:
            kwargs["image"] = Image.open(first_frame).convert("RGB")
        if task_mode in {"FL2VA", "COMPOSED2VA"} and last_frame:
            kwargs["last_image"] = Image.open(last_frame).convert("RGB")

        # H3 passes the generator to the initial noise draw but not to stochastic re-noising.
        # Restore both callables even if the request fails; don't retain a previous request's RNG.
        restore = []
        try:
            if self.variant == "turbo":
                for scheduler in (self._pipe.scheduler, self._pipe.audio_scheduler):
                    restore.append((scheduler, scheduler.step))
                    scheduler.step = partial(scheduler.step, generator=generator)
            if (task_mode == "COMPOSED2VA" or parsed_mids) and hasattr(self._pipe, "transformer"):
                state = self._run_composed(
                    prompt=final_prompt,
                    num_frames=num_frames,
                    steps=steps,
                    height=height,
                    width=width,
                    first_frame=str(first_frame) if first_frame else None,
                    last_frame=str(last_frame) if last_frame else None,
                    mid_frames=parsed_mids,
                    h3_refs=h3_refs,
                    generator=generator,
                )
            else:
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
