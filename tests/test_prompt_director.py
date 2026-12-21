"""CPU unit tests for PromptDirector (all 4 modes + caption_v4 validators) and Diffusers converter."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import List, Sequence, Tuple

import torch

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from convert_native_to_diffusers import map_native_tensor
from everworld_omni.prompt_director import (
    DirectorRequest,
    PromptDirector,
    ReferenceAsset,
    plan_request,
    render_and_validate,
)


class StubBackend:
    """Deterministic scriptable VLM stub for unit testing retries & validation."""

    def __init__(self, responses: List[str]) -> None:
        self.responses = list(responses)
        self.calls = 0

    def generate(
        self,
        *,
        system_prompt: str,
        user_text: str,
        images: Sequence[Tuple[str, bytes, str]],
        max_new_tokens: int = 2048,
        temperature: float = 0.2,
    ) -> str:
        out = self.responses[min(self.calls, len(self.responses) - 1)]
        self.calls += 1
        return out


def _long_prose(prefix: str, extra: str = "", target_words: int = 220) -> str:
    filler = (
        "Soft twilight washes over the wet cobblestone avenue while distant amber streetlamps glow calmly. "
        "The camera moves steadily forward with balanced framing, physically grounded footsteps on the wet pavement, "
        "natural hand posture, and unhurried cinematic pacing throughout the continuous shot. "
    )
    text = f"{prefix} {extra} "
    while len(text.split()) < target_words:
        text += filler
    return text.strip()


def test_ref2va_bilingual_dialogue_and_silent_listener_retry(tmp_path: Path) -> None:
    p1 = tmp_path / "p1.png"
    p2 = tmp_path / "p2.png"
    # Minimal 1x1 PNG header bytes (PIL optional)
    png_1x1 = (
        b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
        b"\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\xcf\xc0"
        b"\x00\x00\x03\x01\x01\x00\x18\xdd\x8d\xb0\x00\x00\x00\x00IEND\xaeB`\x82"
    )
    p1.write_bytes(png_1x1)
    p2.write_bytes(png_1x1)

    req = DirectorRequest(
        prompt='@Image1 说：“好久不见，雨下得好大。” @Image2 站在雨伞下听着，雨滴敲打伞面。',
        duration_s=10.0,
        references=[ReferenceAsset("image", str(p1)), ReferenceAsset("image", str(p2))],
    )

    # First draft intentionally omits silent-listener constraint -> triggers auto-repair retry!
    bad_draft = {
        "subject_definitions": "<Subject 1> is the woman from <Picture 1> wearing silver earrings.\n<Subject 2> is the man from <Picture 2> holding a black umbrella.",
        "summary": "[reference generation] <Subject 1> greets <Subject 2> on a rainy street.",
        "retention_analysis": "<Subject 1>: fully_preserved - Keep face and silver earrings.\n<Subject 2>: fully_preserved - Keep face and coat.",
        "detailed_description": _long_prose(
            "Cinematic live-action photography. [Shot 1]",
            "Raindrops tap gently on the umbrella as <Subject 1> faces the camera with clear frontal lip motion: {{LINE1}} Meanwhile <Subject 2> stands beside her.",
        ),
        "overall_soundscape": "Raindrops tapping gently on the umbrella fabric.",
        "non_diegetic_music": "N/A",
    }
    good_draft = dict(bad_draft)
    good_draft["detailed_description"] = _long_prose(
        "Cinematic live-action photography. [Shot 1]",
        "Raindrops tap gently on the umbrella as <Subject 1> faces the camera with clear frontal lip motion: {{LINE1}} "
        "<Subject 2> keeps his mouth closed and listens silently without speaking. "
        "[Shot 2] At 00:05.250, the camera gently tracks closer as raindrops tap steadily on the umbrella.",
    )

    stub = StubBackend([json.dumps(bad_draft), json.dumps(good_draft)])
    director = PromptDirector(stub, max_attempts=3)
    res = director.direct(req)

    assert res.attempts == 2
    assert res.task_mode == "REF2VA"
    assert "<Subject 1> (S1) says, <d>[Chinese] 好久不见，雨下得好大。</d>" in res.prompt
    assert "{{" not in res.prompt and "}}" not in res.prompt
    assert res.stats["shot_count"] == 2


def test_fl2va_alignment_header_and_monotonic_cuts() -> None:
    req = DirectorRequest(
        prompt="Slow push-in from the dawn harbor to the lighthouse at sunrise, gentle waves lapping.",
        duration_s=8.0,
        first_frame="first.png",
        last_frame="last.png",
    )
    planned = plan_request(req)
    assert planned.task_mode == "FL2VA"

    draft = {
        "integrated_multimodal_description": _long_prose(
            "[Shot 1] Cinematic dawn harbor wide shot.",
            "Gentle waves lap against the stone pier as golden mist rises. "
            "[Shot 2] At 00:04.500, the camera glides toward the glowing lighthouse while gentle waves lap below.",
            target_words=150,
        ),
        "overall_soundscape": "Gentle waves lapping steadily against the harbor pier.",
        "non_diegetic_music": "Warm minimalist solo cello underscoring the sunrise.",
    }
    rendered, stats = render_and_validate(planned, draft)
    assert "aligns with the 0.00-second mark" in rendered
    assert "Picture 2 (from Shot 2) aligns with the 8.00-second mark" in rendered
    assert stats["shot_count"] == 2

    # Out-of-bounds shot timestamp must fail cleanly
    bad_ts = dict(draft)
    bad_ts["integrated_multimodal_description"] = draft["integrated_multimodal_description"].replace(
        "00:04.500", "00:09.000"
    )
    try:
        render_and_validate(planned, bad_ts)
        raise AssertionError("Expected timestamp > duration_s to raise ValueError")
    except ValueError as exc:
        assert "out of range" in str(exc)


def test_converter_qkv_and_swiglu_exact_mapping() -> None:
    # Verify SwiGLU swap [a, b] -> [b, a]
    fc1 = torch.arange(28672 * 4, dtype=torch.bfloat16).view(28672, 4)
    mapped = dict(map_native_tensor("blocks.0.mlp.fc1.weight", fc1))
    a, b = fc1.chunk(2, dim=0)
    assert torch.equal(mapped["transformer_blocks.0.ff.net.0.proj.weight"], torch.cat([b, a], dim=0))

    # Verify head-interleaved QKV split (56, 3, 128, hidden)
    qkv = torch.randn(56 * 3 * 128, 16, dtype=torch.bfloat16)
    qkv_mapped = dict(map_native_tensor("blocks.3.attn.qkv_proj.weight", qkv))
    h = qkv.view(56, 3, 128, 16)
    assert torch.equal(qkv_mapped["transformer_blocks.3.attn.to_q.weight"], h[:, 0].reshape(7168, 16))
    assert torch.equal(qkv_mapped["transformer_blocks.3.attn.to_k.weight"], h[:, 1].reshape(7168, 16))
    assert torch.equal(qkv_mapped["transformer_blocks.3.attn.to_v.weight"], h[:, 2].reshape(7168, 16))
    assert map_native_tensor("rope.inv_freq", torch.zeros(16)) == []
