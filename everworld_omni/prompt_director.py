"""General-purpose Auto-Prompt Director (caption_v4 engine) for EverWorld-Omni & MiniMax-H3.

Three-stage architecture:
  1. Deterministic pre-planner: auto-detects task mode (T2VA / I2VA / FL2VA / REF2VA),
     numbers multimodal references (<Picture N>, <Video N>, <Audio N>), and extracts
     verbatim quoted dialogue into {{LINEk}} placeholders with speaker/language locks.
  2. Pluggable VLM Director backend:
       - LocalTransformersBackend with a user-supplied model
       - OpenAICompatibleBackend (vLLM, SGLang, Ollama, OpenAI, DeepSeek, Gemini OpenAI API)
  3. Deterministic post-renderer & strict validator enforcing H3 structural compliance,
     caption_v4 audio-action inline binding, multi-subject silent-listener constraints,
     monotonic shot timestamps within duration, and exact verbatim dialogue re-insertion.
"""
from __future__ import annotations

import base64
import io
import json
import os
import re
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Protocol, Sequence, Tuple

REF_FIELDS: Tuple[str, ...] = (
    "subject_definitions",
    "summary",
    "retention_analysis",
    "detailed_description",
    "overall_soundscape",
    "non_diegetic_music",
)

BASE_FIELDS: Tuple[str, ...] = (
    "integrated_multimodal_description",
    "overall_soundscape",
    "non_diegetic_music",
)

# Language detection by Unicode script for verbatim dialogue lines
SCRIPT_LANGUAGES: List[Tuple[re.Pattern[str], str]] = [
    (re.compile(r"[\u3040-\u30ff]"), "Japanese"),
    (re.compile(r"[\uac00-\ud7af]"), "Korean"),
    (re.compile(r"[\u4e00-\u9fff]"), "Chinese"),
    (re.compile(r"[\u0600-\u06ff]"), "Arabic"),
    (re.compile(r"[\u0900-\u097f]"), "Hindi"),
    (re.compile(r"[\u0400-\u04ff]"), "Russian"),
    (re.compile(r"[\u0e00-\u0e7f]"), "Thai"),
]

# Speaker-attributed verbatim speech in user prompt (EN + ZH forms)
ATTRIBUTED_SPEECH_RE = re.compile(
    r"(?:@(?:Image|Picture)\s*(\d+)|<Subject\s*(\d+)>)\s*"
    r"(?:says|asks|replies|whispers|shouts|calls out|speaks|说|说道|问|回答|喊道|低声说)\s*[,:：]?\s*"
    r'(?:"([^"\n]+)"|“([^”\n]+)”|「([^」\n]+)」)',
    re.I,
)

# Unattributed quoted speech fallback
QUOTED_SPEECH_RE = re.compile(r'(?:"([^"\n]{2,})"|“([^”\n]{2,})”|「([^」\n]{2,})」)')

SHOT_TS_RE = re.compile(r"\[Shot\s+(\d+)\]\s*At\s+(\d{2}):(\d{2})\.(\d{3}),")
RESIDUAL_BAD_TAG_RE = re.compile(
    r"@(?:Image|Picture|Video|Audio)\s*\d+|</?(?:speech|lyrics|sfx|text|music)>|\(S\d+\)"
)

SILENT_LISTENER_RE = re.compile(
    r"\b(?:mouth\s+(?:remains\s+|stays\s+)?closed|lips\s+(?:remain\s+|stay\s+)?closed|"
    r"keeps?\s+(?:his|her|their)\s+mouth\s+closed|silently|without\s+speaking|"
    r"does\s+not\s+speak|remains?\s+silent|stays?\s+silent|quietly\s+listens?|"
    r"listens?\s+(?:quietly|silently|attentively\s+without\s+speaking))\b",
    re.I,
)

AUDIO_STOPWORDS = frozenset(
    {
        "the", "and", "for", "with", "that", "this", "from", "into", "over", "under", "through",
        "throughout", "scene", "sound", "sounds", "soundscape", "audio", "track", "background",
        "ambient", "ambience", "environment", "environmental", "continuous", "gentle", "soft",
        "subtle", "quiet", "clear", "natural", "light", "faint", "overall", "features", "consists",
        "accompanies", "accompanying", "action", "sequence", "video", "voice", "speech", "spoken",
        "subject", "character", "while", "during", "around", "near", "provides", "providing",
        "fills", "filling", "remains", "heard", "audible", "delivery", "setting", "space", "room",
        "tone", "minimal", "distinct", "rhythmic", "steady", "brief", "short", "moment", "none",
    }
)

SYSTEM_REF2VA_V4 = """You are EverWorld-Prompt Director, an expert multimodal audio-video scriptwriter for EverWorld-Omni / MiniMax-H3.
Transform the user's request (in any language) and reference media into ONE strictly valid JSON object with EXACTLY these six nonempty English string keys (use "N/A" ONLY for absent non-diegetic music or completely silent non-speech soundscape):
subject_definitions, summary, retention_analysis, detailed_description, overall_soundscape, non_diegetic_music.

MANDATORY CAPTION_V4 UNIVERSAL QUALITY RULES:
1. STRICT FAITHFULNESS & ZERO HALLUCINATION:
   - Use ONLY supplied subjects, media labels (<Picture N>, <Video N>, <Audio N>), actions, sounds, and scene intent. Never invent unrequested plot twists, outfit swaps, extra speakers, or unrequested background music.
   - NEVER output raw @Image/@Picture/@Video/@Audio tags, (S1)/(S2) speaker tags, <d> tags, or <sfx>/<speech> XML tags. Use ONLY the provided <Subject N>, <Picture N>/<Video N>/<Audio N>, and {{LINEk}} placeholders.
   - summary MUST start with "[reference generation] " (or "[reference generation + ...]" when appropriate) and cite every <Subject N>.
   - In subject_definitions and retention_analysis, write EXACTLY ONE line per <Subject N> in ascending numeric order, explicitly citing every mapped media label in subject_definitions and using one of fully_preserved / partially_preserved / attribute_transfer / weak_reference in retention_analysis.
2. INLINE TIMELINE AUDIO & ACTION BINDING:
   - Weave every requested non-speech ambient sound or action SFX directly into the matching action sentence(s) inside detailed_description at the exact moment it occurs, in addition to summarizing it in overall_soundscape.
   - Bind motion-driven sounds (footsteps, impacts, clinks, rustling) strictly to visible motion intervals; state that footsteps/impact sounds cease when stationary.
   - Keep ambient sounds natural and restrained so spoken dialogue remains crisp and intelligible.
   - Pure instrumental background score with no visible on-screen instrument belongs strictly in non_diegetic_music.
3. MULTI-SUBJECT SPEAKER ANCHORING & FRONTAL LIP VISIBILITY:
   - Place each {{LINE1}}, {{LINE2}}, ... placeholder EXACTLY ONCE in detailed_description in the exact given order. Each placeholder expands into a complete clause "<Subject i> (Sk) says, <d>[Lang] ...</d>"; do NOT repeat "<Subject i> says" before it and do NOT add trailing punctuation immediately after it.
   - Around each {{LINEk}}, clearly anchor the speaking <Subject i>'s visual identity (position/clothing) and steady, unobstructed front or near-front facial/mouth visibility; avoid cutting away mid-utterance.
   - Whenever 2 or more Subjects appear AND there is spoken dialogue, explicitly state in the adjacent sentence that every other visible person keeps their mouth closed and listens silently without speaking.
4. REFERENCE VISUAL ACCESSORY & OBJECT AUDIT:
   - Carefully inspect every supplied reference image and preserve all prominent distinctive traits and accessories (glasses, hats, headphones, jewelry, scarves, patterns, exact object colors and shapes) in subject_definitions and at least once in detailed_description.
   - When the user explicitly asks to change clothing or an object, keep unreplaced identity traits/accessories intact and state the preserved vs replaced split clearly in retention_analysis.
5. GROUNDED PHYSICAL CONTACT & SMOOTH PACING:
   - Describe physically grounded hand-object contact, stable gravity, natural anatomy, and smooth unhurried motion tailored to the target duration.
   - Write 280-520 words for detailed_description. Begin with a concise visual style overview followed by [Shot 1] (no timestamp on [Shot 1]). Any subsequent cut MUST use "[Shot N] At 00:SS.mmm," with strictly increasing timestamps strictly less than the target duration.

Output valid JSON only, with no markdown fences or commentary."""

SYSTEM_BASE_V4 = """You are EverWorld-Prompt Director, an expert multimodal audio-video scriptwriter for EverWorld-Omni / MiniMax-H3 (T2VA / I2VA / FL2VA).
Transform the user's request (in any language) and any provided first/last keyframe image(s) into ONE strictly valid JSON object with EXACTLY these three nonempty English string keys (use "N/A" ONLY for absent non-diegetic music or completely silent non-speech soundscape):
integrated_multimodal_description, overall_soundscape, non_diegetic_music.

MANDATORY UNIVERSAL QUALITY RULES:
1. STRICT FAITHFULNESS: Follow the user's scene, subjects, camera direction, and keyframe image(s) faithfully without hallucinating contradictions. If a first frame or last frame is provided, visually match its exact lighting, framing, subject appearance, clothing, and background at 0.00s (and at the final second for FL2VA).
2. STRUCTURED SHOT TIMELINE: Start integrated_multimodal_description with "[Shot 1] " followed by a concise visual style statement and concrete visual-audio choreography. Any subsequent cut MUST use "[Shot N] At 00:SS.mmm," with strictly increasing timestamps strictly less than the target duration. Keep length between 180 and 450 words.
3. INLINE AUDIO & VERBATIM DIALOGUE:
   - Weave ambient sounds and action-driven sound effects directly into the matching action sentences at the moment they occur, and summarize them concisely in overall_soundscape.
   - Place each {{LINE1}}, {{LINE2}}, ... placeholder EXACTLY ONCE in integrated_multimodal_description in the exact given order; do NOT write <d> tags, (S1) tags, or repeat "says" right before a placeholder.
   - Around spoken dialogue, anchor the speaker's visual identity and clear frontal lip visibility; when multiple people are visible, state that non-speaking listeners keep their mouths closed silently.
   - Pure background score belongs strictly in non_diegetic_music.
4. PHYSICAL GROUNDING: Ensure stable gravity, realistic hand-object contact, smooth camera motion, and natural pacing matching the target duration.

Output valid JSON only, with no markdown fences or commentary."""


@dataclass
class ReferenceAsset:
    """One multimodal conditioning asset for REF2VA."""

    kind: str  # "image" | "video" | "audio" | "av"
    path: str
    subject_id: Optional[int] = None
    note: str = ""


@dataclass
class DirectorRequest:
    """User-facing minimalist multimodal generation request."""

    prompt: str
    duration_s: float = 10.0
    task_mode: Optional[str] = None  # auto-detected when None: T2VA | I2VA | FL2VA | REF2VA
    first_frame: Optional[str] = None
    last_frame: Optional[str] = None
    references: List[ReferenceAsset] = field(default_factory=list)
    subject_groups: Optional[Dict[int, List[int]]] = None  # optional explicit {subject_id: [1-based asset indices]}


@dataclass
class PlannedRequest:
    """Deterministic pre-planned contract before calling the VLM backend."""

    task_mode: str
    duration_s: float
    prompt_with_placeholders: str
    media_labels: List[List[str]]
    subject_bindings: Dict[int, List[str]]
    speech_lines: List[str]
    image_inputs: List[Tuple[str, str]]  # list of (label, file_path)
    user_message: str
    system_prompt: str


@dataclass
class DirectorResult:
    """Validated final H3 prompt ready for pre_norm encoding & DiT generation."""

    task_mode: str
    duration_s: float
    prompt: str
    draft: Dict[str, str]
    stats: Dict[str, Any]
    attempts: int


class VLMBackend(Protocol):
    """Protocol implemented by local and API VLM backends."""

    def generate(
        self,
        *,
        system_prompt: str,
        user_text: str,
        images: Sequence[Tuple[str, bytes, str]],
        max_new_tokens: int = 2048,
        temperature: float = 0.2,
    ) -> str: ...


def detect_language(text: str) -> str:
    """Detect speech language from Unicode script with English default."""
    for pattern, lang in SCRIPT_LANGUAGES:
        if pattern.search(text):
            return lang
    return "English"


def infer_task_mode(req: DirectorRequest) -> str:
    """Infer official H3 task mode from provided inputs when not explicitly specified."""
    if req.task_mode:
        mode = req.task_mode.strip().upper()
        if mode not in {"T2VA", "I2VA", "FL2VA", "REF2VA", "COMPOSED2VA"}:
            raise ValueError(f"Unsupported task_mode: {req.task_mode!r}")
        return mode
    if req.references and (req.first_frame or req.last_frame):
        return "COMPOSED2VA"
    if req.references:
        return "REF2VA"
    if req.first_frame and req.last_frame:
        return "FL2VA"
    if req.first_frame:
        return "I2VA"
    return "T2VA"


def assign_media_labels(
    references: Sequence[ReferenceAsset],
    *,
    picture_offset: int = 0,
) -> List[List[str]]:
    """Assign source-order H3 labels: <Picture N>, <Video N>, <Audio N>."""
    counts = {"Picture": int(picture_offset), "Video": 0, "Audio": 0}
    kind_map = {
        "image": ("Picture",),
        "video": ("Video",),
        "audio": ("Audio",),
        "av": ("Video", "Audio"),
    }
    labels: List[List[str]] = []
    for asset in references:
        k = asset.kind.strip().lower()
        if k not in kind_map:
            raise ValueError(f"Unsupported reference asset kind: {asset.kind!r}")
        asset_labels: List[str] = []
        for tag in kind_map[k]:
            counts[tag] += 1
            asset_labels.append(f"<{tag} {counts[tag]}>")
        labels.append(asset_labels)
    return labels


def _build_subject_bindings(
    req: DirectorRequest,
    media_labels: List[List[str]],
) -> Tuple[Dict[int, List[str]], Dict[int, int]]:
    """Map 1-based asset indices to <Subject N> groups and image-index -> subject_id lookup."""
    if req.subject_groups:
        bindings: Dict[int, List[str]] = {}
        img_to_subj: Dict[int, int] = {}
        for sid in sorted(req.subject_groups):
            lbls: List[str] = []
            for asset_idx in req.subject_groups[sid]:
                if not (1 <= asset_idx <= len(media_labels)):
                    raise ValueError(f"subject_groups index out of range: {asset_idx}")
                lbls.extend(media_labels[asset_idx - 1])
                img_to_subj[asset_idx] = sid
            bindings[sid] = lbls
        return bindings, img_to_subj

    # Respect per-asset subject_id when supplied; otherwise 1:1 ascending subjects
    explicit = [a.subject_id for a in req.references]
    if any(s is not None for s in explicit):
        bindings = {}
        img_to_subj = {}
        next_sid = max((s for s in explicit if s is not None), default=0) + 1
        for idx, (asset, lbls) in enumerate(zip(req.references, media_labels), 1):
            sid = asset.subject_id if asset.subject_id is not None else next_sid
            if asset.subject_id is None:
                next_sid += 1
            bindings.setdefault(sid, []).extend(lbls)
            img_to_subj[idx] = sid
        return dict(sorted(bindings.items())), img_to_subj

    # Auto-detect simple "@Image1 and @Image2 show the same person" grouping
    low = req.prompt.lower()
    if len(media_labels) >= 2 and "show the same person" in low:
        if len(media_labels) == 3 and "and @image3 show" in low:
            mapping = {1: 1, 2: 1, 3: 1}
        else:
            mapping = {1: 1, 2: 1}
            for idx in range(3, len(media_labels) + 1):
                mapping[idx] = idx - 1
        bindings = {}
        for idx, lbls in enumerate(media_labels, 1):
            sid = mapping[idx]
            bindings.setdefault(sid, []).extend(lbls)
        return dict(sorted(bindings.items())), mapping

    bindings = {idx: list(lbls) for idx, lbls in enumerate(media_labels, 1)}
    img_to_subj = {idx: idx for idx in range(1, len(media_labels) + 1)}
    return bindings, img_to_subj


def _extract_verbatim_speech(
    prompt: str,
    mode: str,
    img_to_subj: Dict[int, int],
) -> Tuple[str, List[str]]:
    """Extract verbatim quoted dialogue into deterministic {{LINEk}} placeholders."""
    speech_lines: List[str] = []
    speaker_order: Dict[str, int] = {}

    def _register(speaker_label: str, raw_quote: str) -> str:
        text = raw_quote.strip()
        lang = detect_language(text)
        order = speaker_order.setdefault(speaker_label, len(speaker_order) + 1)
        if mode in {"REF2VA", "COMPOSED2VA"}:
            clause = f"{speaker_label} (S{order}) says, <d>[{lang}] {text}</d>"
        else:
            clause = f"(S{order}) says, <d>[{lang}] {text}</d>"
        speech_lines.append(clause)
        return f"{{{{LINE{len(speech_lines)}}}}}"

    def _sub_attr(m: re.Match[str]) -> str:
        img_id, subj_id = m.group(1), m.group(2)
        quote = m.group(3) or m.group(4) or m.group(5) or ""
        if subj_id:
            sid = int(subj_id)
        else:
            sid = img_to_subj.get(int(img_id), int(img_id))
        speaker_label = f"<Subject {sid}>" if mode in {"REF2VA", "COMPOSED2VA"} else f"Speaker {sid}"
        return _register(speaker_label, quote)

    replaced = ATTRIBUTED_SPEECH_RE.sub(_sub_attr, prompt)

    # Only extract remaining quotes if none were attributed and prompt cues speech
    if not speech_lines and re.search(r"(?:says|speaks|asks|whispers|shouts|dialogue|说|道|问|喊|台词)", replaced, re.I):
        def _sub_plain(m: re.Match[str]) -> str:
            quote = m.group(1) or m.group(2) or m.group(3) or ""
            speaker_label = "<Subject 1>" if mode in {"REF2VA", "COMPOSED2VA"} else "Speaker 1"
            return _register(speaker_label, quote)

        replaced = QUOTED_SPEECH_RE.sub(_sub_plain, replaced)

    return replaced, speech_lines


def plan_request(req: DirectorRequest) -> PlannedRequest:
    """Deterministically plan task mode, media labels, subject bindings, and dialogue locks."""
    if not req.prompt or not req.prompt.strip():
        raise ValueError("Prompt must be nonempty.")
    if not (2.0 <= req.duration_s <= 15.5):
        raise ValueError(f"duration_s must be within [2.0, 15.5] for EverWorld-Omni-1.0, got {req.duration_s}")

    mode = infer_task_mode(req)
    is_ref_like = mode in {"REF2VA", "COMPOSED2VA"}
    kf_count = (int(bool(req.first_frame)) + int(bool(req.last_frame))) if mode == "COMPOSED2VA" else 0
    media_labels = assign_media_labels(req.references, picture_offset=kf_count) if is_ref_like else []
    subject_bindings, img_to_subj = (
        _build_subject_bindings(req, media_labels) if is_ref_like else ({}, {})
    )
    prompt_clean, speech_lines = _extract_verbatim_speech(req.prompt.strip(), mode, img_to_subj)

    image_inputs: List[Tuple[str, str]] = []
    if is_ref_like:
        keyframe_notes: List[str] = []
        if mode == "COMPOSED2VA":
            if req.first_frame:
                image_inputs.append(("First Frame (<Picture 1> at 0.00s)", req.first_frame))
                keyframe_notes.append("<Picture 1> is the locked 0.00s opening keyframe.")
            if req.last_frame:
                kf_idx = 2 if req.first_frame else 1
                image_inputs.append((f"Last Frame (<Picture {kf_idx}> at {req.duration_s:.2f}s)", req.last_frame))
                keyframe_notes.append(f"<Picture {kf_idx}> is the locked {req.duration_s:.2f}s ending keyframe.")
        for asset, lbls in zip(req.references, media_labels):
            if asset.kind.strip().lower() == "image":
                image_inputs.append((lbls[0], asset.path))
        binding_lines = [
            f"<Subject {sid}> from " + " and ".join(lbls)
            for sid, lbls in subject_bindings.items()
        ]
        user_parts = [
            f"Target duration: {req.duration_s:.2f} seconds (24 fps, synchronized 32kHz stereo audio).",
        ]
        if keyframe_notes:
            user_parts.append("Keyframe anchors:\n" + "\n".join(keyframe_notes))
        user_parts.extend([
            "Subject-to-media binding:\n" + "\n".join(binding_lines),
            f"User request:\n{prompt_clean}",
        ])
        for idx, line in enumerate(speech_lines, 1):
            spk = line.split(" (")[0]
            lang = line.split("[", 1)[1].split("]", 1)[0]
            user_parts.append(f"LINE{idx} corresponds to {spk} speaking in {lang}.")
        if len(subject_bindings) >= 2 and speech_lines:
            user_parts.append(
                "Multi-subject dialogue reminder: anchor the speaking subject's visual identity and steady "
                "frontal mouth motion around each line, and explicitly state that every other visible person "
                "keeps their mouth closed and listens silently."
            )
        system_prompt = SYSTEM_REF2VA_V4
    else:
        if mode == "I2VA" and req.first_frame:
            image_inputs.append(("First Frame (<Picture 1> at 0.00s)", req.first_frame))
        elif mode == "FL2VA":
            if req.first_frame:
                image_inputs.append(("First Frame (<Picture 1> at 0.00s)", req.first_frame))
            if req.last_frame:
                image_inputs.append((f"Last Frame (<Picture 2> at {req.duration_s:.2f}s)", req.last_frame))
        user_parts = [
            f"Task mode: {mode}. Target duration: {req.duration_s:.2f} seconds (24 fps, 32kHz stereo audio).",
            f"User request:\n{prompt_clean}",
        ]
        for idx, line in enumerate(speech_lines, 1):
            lang = line.split("[", 1)[1].split("]", 1)[0]
            user_parts.append(f"LINE{idx} is spoken dialogue in {lang}.")
        system_prompt = SYSTEM_BASE_V4

    return PlannedRequest(
        task_mode=mode,
        duration_s=req.duration_s,
        prompt_with_placeholders=prompt_clean,
        media_labels=media_labels,
        subject_bindings=subject_bindings,
        speech_lines=speech_lines,
        image_inputs=image_inputs,
        user_message="\n\n".join(user_parts),
        system_prompt=system_prompt,
    )


def _strip_json_fences(raw_text: str) -> str:
    text = raw_text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    # Extract outermost JSON object if extra prose leaked
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        return text[start : end + 1]
    return text


def _validate_shot_timeline(body: str, duration_s: float) -> int:
    """Ensure [Shot 1] exists without timestamp and later cuts are strictly monotonic within duration."""
    if "[Shot 1]" not in body:
        raise ValueError("missing [Shot 1]")
    if re.search(r"\[Shot\s+1\]\s*At\s+\d{2}:\d{2}\.\d{3}", body):
        raise ValueError("[Shot 1] must not carry a timestamp")
    prev_ms = 0
    prev_idx = 1
    cuts = 1
    for m in SHOT_TS_RE.finditer(body):
        shot_idx = int(m.group(1))
        ms = (int(m.group(2)) * 60 + int(m.group(3))) * 1000 + int(m.group(4))
        if shot_idx != prev_idx + 1:
            raise ValueError(f"non-sequential shot index: expected [Shot {prev_idx + 1}], got [Shot {shot_idx}]")
        if ms <= prev_ms or ms >= int(round(duration_s * 1000)):
            raise ValueError(f"shot timestamp out of range or non-increasing: {m.group(0)}")
        prev_ms = ms
        prev_idx = shot_idx
        cuts += 1
    return cuts


def _check_inline_soundscape(body: str, soundscape: str) -> bool:
    """Verify non-N/A soundscape keywords also appear inline inside the visual action prose."""
    if soundscape.strip().upper() in {"N/A", "NONE", ""}:
        return True
    tokens = [
        w.lower()
        for w in re.findall(r"[a-zA-Z]{4,}", soundscape)
        if w.lower() not in AUDIO_STOPWORDS
    ]
    if not tokens:
        return True
    body_low = body.lower()
    return any(tok in body_low or tok[:4] in body_low for tok in tokens)


def render_and_validate(
    planned: PlannedRequest,
    draft: Dict[str, Any],
    *,
    strict_word_budget: bool = True,
) -> Tuple[str, Dict[str, Any]]:
    """Deterministically reinsert verbatim speech and enforce all H3 + caption_v4 hard contracts."""
    is_ref_like = planned.task_mode in {"REF2VA", "COMPOSED2VA"}
    fields = REF_FIELDS if is_ref_like else BASE_FIELDS
    if not isinstance(draft, dict) or set(draft.keys()) != set(fields):
        raise ValueError(f"json keys mismatch: expected {list(fields)}, got {sorted(draft.keys()) if isinstance(draft, dict) else type(draft).__name__}")

    cleaned: Dict[str, str] = {}
    for k in fields:
        val = draft[k]
        if not isinstance(val, str) or not val.strip():
            raise ValueError(f"empty or non-string field: {k}")
        s = val.strip()
        if s.startswith(f"{k}:"):
            s = s[len(k) + 1 :].strip()
        if "<d>" in s or "</d>" in s:
            raise ValueError("speech <d> tag must not be emitted directly by VLM")
        cleaned[k] = s

    joined_pre = "\n".join(cleaned.values())
    if RESIDUAL_BAD_TAG_RE.search(joined_pre):
        raise ValueError("unbound label (@Image, XML tag, or raw speaker tag)")

    body_key = "detailed_description" if is_ref_like else "integrated_multimodal_description"
    body = cleaned[body_key]

    # Exact placeholder order and count check
    expected_placeholders = [f"{{{{LINE{i}}}}}" for i in range(1, len(planned.speech_lines) + 1)]
    found_placeholders = re.findall(r"\{\{LINE\d+\}\}", body)
    if found_placeholders != expected_placeholders:
        raise ValueError(f"line placeholder order mismatch: expected {expected_placeholders}, got {found_placeholders}")

    # Timeline & word budget check (measured before dialogue expansion)
    shot_count = _validate_shot_timeline(body, planned.duration_s)
    word_count = len(body.split())
    if strict_word_budget:
        min_w = 180 if is_ref_like else 120
        max_w = 620
        if not (min_w <= word_count <= max_w):
            raise ValueError(f"word_budget out of range [{min_w}, {max_w}]: got {word_count}")

    # Soundscape inline binding audit (caption_v4 rule #2)
    if not _check_inline_soundscape(body, cleaned["overall_soundscape"]):
        raise ValueError("v4_soundscape_not_inline")

    # Mode-specific checks
    if is_ref_like:
        if not cleaned["summary"].startswith("["):
            raise ValueError("summary must start with bracketed task prefix like [reference generation]")
        expected_media = {lbl for grp in planned.media_labels for lbl in grp}
        found_media = set(re.findall(r"<(?:Picture|Video|Audio)\s+\d+>", cleaned["subject_definitions"]))
        if planned.task_mode == "COMPOSED2VA":
            kf_labels = {
                lbl
                for tag, _ in planned.image_inputs
                for lbl in re.findall(r"<Picture\s+\d+>", tag)
                if "Frame" in tag
            }
            if not (expected_media <= found_media <= (expected_media | kf_labels)):
                raise ValueError(
                    f"media label mismatch in subject_definitions: expected {sorted(expected_media)} "
                    f"(optional keyframes {sorted(kf_labels)}), got {sorted(found_media)}"
                )
        elif found_media != expected_media:
            raise ValueError(f"media label mismatch in subject_definitions: expected {sorted(expected_media)}, got {sorted(found_media)}")
        expected_subjs = {str(sid) for sid in planned.subject_bindings}
        found_subjs = set(re.findall(r"<Subject\s+(\d+)>", joined_pre))
        if found_subjs != expected_subjs:
            raise ValueError(f"subject mapping mismatch: expected {sorted(expected_subjs)}, got {sorted(found_subjs)}")
        for sid, lbls in planned.subject_bindings.items():
            if f"<Subject {sid}>" not in cleaned["retention_analysis"]:
                raise ValueError(f"missing <Subject {sid}> in retention_analysis")
            seg = re.split(r"<Subject\s+\d+>", cleaned["subject_definitions"].split(f"<Subject {sid}>", 1)[1])[0]
            if any(lbl not in seg for lbl in lbls):
                raise ValueError(f"subject_definitions missing mapped media for <Subject {sid}>")
        if len(planned.subject_bindings) >= 2 and planned.speech_lines:
            if not SILENT_LISTENER_RE.search(body):
                raise ValueError("v4_missing_silent_listener")

    # Reinsert verbatim dialogue lines cleanly
    for ph, clause in zip(expected_placeholders, planned.speech_lines):
        body = body.replace(ph, clause)
    body = re.sub(r"(<Subject \d+>) (?:says|replies),? (?=\1 \(S\d+\) says,)", "", body)
    body = body.replace("</d>.", "</d>").replace("</d>。", "</d>")
    cleaned[body_key] = body

    # Format final H3 prompt string
    sections: List[str] = []
    if is_ref_like:
        sections = [f"{k}:\n{cleaned[k]}" for k in REF_FIELDS]
    else:
        if planned.task_mode == "I2VA":
            sections.append(
                "For the target video, at 0.00 seconds into the target video, <Picture 1> (from [Shot 1]) is fully referenced."
            )
        elif planned.task_mode == "FL2VA":
            sections.append(
                "How the reference pictures align with the target video — "
                "Picture 1 (from Shot 1) aligns with the 0.00-second mark of the target video; "
                f"Picture 2 (from Shot {shot_count}) aligns with the {planned.duration_s:.2f}-second mark of the target video."
            )
        sections.extend(f"{k}: {cleaned[k]}" for k in BASE_FIELDS)

    final_prompt = "\n\n".join(sections)
    if "{{" in final_prompt or "}}" in final_prompt:
        raise ValueError("residual placeholder braces in rendered prompt")
    if len(re.findall(r"<d>", final_prompt)) != len(planned.speech_lines):
        raise ValueError("rendered dialogue count mismatch")

    stats = {
        "task_mode": planned.task_mode,
        "shot_count": shot_count,
        "word_count": word_count,
        "total_words": len(final_prompt.split()),
        "speech_lines": len(planned.speech_lines),
        "num_subjects": len(planned.subject_bindings),
    }
    return final_prompt, stats


def _load_resized_image_bytes(path: str, max_edge: int = 512) -> Tuple[bytes, str]:
    p = Path(path)
    raw = p.read_bytes()
    try:
        from PIL import Image

        with Image.open(io.BytesIO(raw)) as im:
            im = im.convert("RGB")
            w, h = im.size
            if max(w, h) > max_edge:
                scale = max_edge / float(max(w, h))
                im = im.resize((max(1, int(round(w * scale))), max(1, int(round(h * scale)))), Image.LANCZOS)
            buf = io.BytesIO()
            im.save(buf, format="JPEG", quality=88)
            return buf.getvalue(), "image/jpeg"
    except ImportError:
        mime = "image/png" if raw.startswith(b"\x89PNG") else "image/jpeg"
        return raw, mime


class OpenAICompatibleBackend:
    """Zero-dependency OpenAI-compatible VLM backend (vLLM, SGLang, Ollama, OpenAI, Gemini, DeepSeek)."""

    def __init__(
        self,
        model: str,
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
        timeout_s: float = 120.0,
    ) -> None:
        self.model = model
        self.base_url = (base_url or os.environ.get("OPENAI_BASE_URL") or "http://127.0.0.1:8000/v1").rstrip("/")
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY") or "EMPTY"
        self.timeout_s = timeout_s

    def generate(
        self,
        *,
        system_prompt: str,
        user_text: str,
        images: Sequence[Tuple[str, bytes, str]],
        max_new_tokens: int = 2048,
        temperature: float = 0.2,
    ) -> str:
        content: List[Dict[str, Any]] = []
        for label, data, mime in images:
            b64 = base64.b64encode(data).decode("ascii")
            content.append({"type": "text", "text": label})
            content.append({"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}})
        content.append({"type": "text", "text": user_text})

        payload = {
            "model": self.model,
            "temperature": temperature,
            "max_tokens": max_new_tokens,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": content},
            ],
        }
        req = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout_s) as resp:
                body = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:400]
            raise RuntimeError(f"VLM API HTTP {exc.code}: {detail}") from exc
        return body["choices"][0]["message"]["content"]


class LocalTransformersBackend:
    """Local HuggingFace Transformers VLM backend (EverWorld-Omni-PE-1.0 once released, or any compatible VLM)."""

    def __init__(
        self,
        model_id: str,
        device_map: str = "auto",
        torch_dtype: str = "bfloat16",
    ) -> None:
        self.model_id = model_id
        self.device_map = device_map
        self.torch_dtype = torch_dtype
        self._model: Any = None
        self._processor: Any = None

    def _ensure_loaded(self) -> None:
        if self._model is not None:
            return
        import torch
        from transformers import AutoModelForImageTextToText, AutoProcessor

        dtype = getattr(torch, self.torch_dtype)
        self._processor = AutoProcessor.from_pretrained(self.model_id)
        self._model = AutoModelForImageTextToText.from_pretrained(
            self.model_id,
            torch_dtype=dtype,
            device_map=self.device_map,
        ).eval()

    def unload(self) -> None:
        """Free GPU memory before loading the 33B DiT on single-GPU setups."""
        import gc
        import torch

        self._model = None
        self._processor = None
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    def generate(
        self,
        *,
        system_prompt: str,
        user_text: str,
        images: Sequence[Tuple[str, bytes, str]],
        max_new_tokens: int = 2048,
        temperature: float = 0.2,
    ) -> str:
        import torch
        from PIL import Image

        self._ensure_loaded()
        pil_images = []
        user_content: List[Dict[str, Any]] = []
        for label, data, _ in images:
            im = Image.open(io.BytesIO(data)).convert("RGB")
            pil_images.append(im)
            user_content.append({"type": "text", "text": label})
            user_content.append({"type": "image", "image": im})
        user_content.append({"type": "text", "text": user_text})

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ]
        prompt_text = self._processor.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        inputs = self._processor(
            text=[prompt_text],
            images=pil_images if pil_images else None,
            padding=True,
            return_tensors="pt",
        ).to(self._model.device)

        gen_kwargs: Dict[str, Any] = {"max_new_tokens": max_new_tokens}
        if temperature > 0:
            gen_kwargs.update(do_sample=True, temperature=temperature, top_p=0.9)
        else:
            gen_kwargs.update(do_sample=False)

        with torch.inference_mode():
            output_ids = self._model.generate(**inputs, **gen_kwargs)
        trimmed = output_ids[:, inputs["input_ids"].shape[1] :]
        return self._processor.batch_decode(trimmed, skip_special_tokens=True)[0]


class PromptDirector:
    """High-level Auto-Prompt Director combining deterministic pre/post rules with a VLM backend."""

    def __init__(
        self,
        backend: VLMBackend,
        *,
        max_attempts: int = 4,
        max_image_edge: int = 512,
        strict_word_budget: bool = True,
    ) -> None:
        self.backend = backend
        self.max_attempts = max_attempts
        self.max_image_edge = max_image_edge
        self.strict_word_budget = strict_word_budget

    def direct(self, req: DirectorRequest) -> DirectorResult:
        planned = plan_request(req)
        encoded_images = [
            (label, *_load_resized_image_bytes(path, max_edge=self.max_image_edge))
            for label, path in planned.image_inputs
        ]

        last_err = ""
        for attempt in range(1, self.max_attempts + 1):
            user_text = planned.user_message
            if last_err:
                user_text += (
                    f"\n\nFix this exact validation error from your previous draft: {last_err}. "
                    f"Output ONLY the corrected JSON object (attempt {attempt})."
                )
            raw_text = self.backend.generate(
                system_prompt=planned.system_prompt,
                user_text=user_text,
                images=encoded_images,
                temperature=0.15 if attempt == 1 else 0.3,
            )
            try:
                draft = json.loads(_strip_json_fences(raw_text))
                final_prompt, stats = render_and_validate(
                    planned, draft, strict_word_budget=self.strict_word_budget
                )
                return DirectorResult(
                    task_mode=planned.task_mode,
                    duration_s=planned.duration_s,
                    prompt=final_prompt,
                    draft={k: str(v) for k, v in draft.items()},
                    stats=stats,
                    attempts=attempt,
                )
            except (json.JSONDecodeError, ValueError, KeyError, TypeError) as exc:
                last_err = str(exc)

        raise RuntimeError(f"PromptDirector failed after {self.max_attempts} attempts: {last_err}")
