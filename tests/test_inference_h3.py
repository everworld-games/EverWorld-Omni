"""CPU integration checks with random, tiny H3 components. No Hub access or pretrained weights."""

import json
import shutil
import wave

import diffusers as d
import numpy as np
from PIL import Image
import pytest
import torch
import transformers as t

from everworld_omni.pipeline import (
    DEFAULT_REPOS, TURBO_BASE_KNOTS, EverWorldOmniPipeline, ReferenceAsset, duration_to_num_frames, save_av_mp4,
)


@pytest.fixture(scope="module")
def tiny_packages(tmp_path_factory):
    root = tmp_path_factory.mktemp("h3")
    shared = root / "shared"
    tokens = ["<|endoftext|>", "<|vision_start|>", "<|vision_end|>", "<|image_pad|>", "<|video_pad|>", *"Rain"]
    tokenizer = t.Qwen2TokenizerFast(vocab={s: i for i, s in enumerate(tokens)})
    processor = t.Qwen3VLProcessor(
        t.Qwen2VLImageProcessor(patch_size=16, size={"shortest_edge": 1024, "longest_edge": 4096}),
        tokenizer, t.Qwen3VLVideoProcessor(),
    )
    # The conditioner reads hidden_states[50] before the final norm, so keep 51 very narrow layers.
    config = t.Qwen3VLConfig(
        vision_start_token_id=1, vision_end_token_id=2, image_token_id=3, video_token_id=4,
        text_config=dict(vocab_size=16, hidden_size=32, intermediate_size=48, num_hidden_layers=51,
                         num_attention_heads=2, num_key_value_heads=1, head_dim=16,
                         rope_parameters={"rope_type": "default", "mrope_section": [3, 3, 2]}),
        vision_config=dict(depth=2, hidden_size=32, out_hidden_size=32, intermediate_size=48,
                           num_heads=2, deepstack_visual_indexes=[0], num_position_embeddings=64),
    )
    components = {
        "text_encoder": t.Qwen3VLForConditionalGeneration(config),
        "processor": processor,
        "tokenizer": tokenizer,
        "vae": d.AutoencoderKLMiniMaxH3(
            block_out_channels=(4,) * 6, layers_per_block=1, norm_num_groups=1,
            decoder_num_layers=1, decoder_num_attention_heads=1, decoder_attention_head_dim=16,
        ),
        "audio_vae": d.AutoencoderKLMiniMaxH3Audio(
            encoder_dim=2, latent_dim=32, num_attention_heads=2, decoder_dim=32,
            decoder_rates=(10, 10, 8), decoder_kernel_sizes=(20, 20, 16),
            resblock_kernel_sizes=(3,), resblock_dilation_sizes=((1,),),
            latents_mean=[0.] * 32, latents_std=[1.] * 32,
        ),
    }
    for name, component in components.items():
        component.save_pretrained(shared / name)
    transformer = d.MiniMaxH3Transformer3DModel(
        num_attention_heads=2, attention_head_dim=16, hidden_size=32, num_layers=1, num_refiner_layers=1,
        ffn_dim=48, text_dim=32, freq_dim=16, time_embed_hidden_dim=32, time_embed_dim=16, rope_freq_dim=2,
    )
    for variant in ("base", "turbo"):
        package = root / variant
        turbo = variant == "turbo"
        transformer.save_pretrained(package / "transformer")
        for name, shift in (("scheduler", 12), ("audio_scheduler", 3)):
            d.MiniMaxH3Scheduler(shift=shift, stochastic_sampling=turbo, shift_provided_sigmas=turbo).save_pretrained(
                package / name
            )
        index = {"_class_name": "MiniMaxH3ModularPipeline", "_blocks_class_name": "MiniMaxH3Blocks"}
        for spec in d.MiniMaxH3Blocks().expected_components:
            if spec.default_creation_method != "from_pretrained":
                continue
            kind = [spec.type_hint.__module__.split(".")[0], spec.type_hint.__name__]
            index[spec.name] = [*kind, {
                "type_hint": kind, "subfolder": "transformer" if spec.name == "transformer_ref" else spec.name,
                # Published indexes refer to Hub repos even when the user has downloaded them locally.
                "pretrained_model_name_or_path": (
                    "MiniMaxAI/MiniMax-H3" if spec.name in components else DEFAULT_REPOS[variant]
                ),
            }]
        (package / "modular_model_index.json").write_text(json.dumps(index))
    return root


@pytest.fixture(scope="module", autouse=True)
def single_thread():
    previous = torch.get_num_threads()
    torch.set_num_threads(1)
    try:
        yield
    finally:
        torch.set_num_threads(previous)


@pytest.mark.parametrize("variant,steps", [("base", 50), ("turbo", 6)])
def test_real_h3_inference(tiny_packages, tmp_path, variant, steps):
    sdk = EverWorldOmniPipeline(
        variant=variant, device="cpu", dtype=torch.float32, model_id=str(tiny_packages / variant),
        base_components_id=str(tiny_packages / "shared"),
    ).load()
    pipe = sdk._pipe
    assert pipe.transformer is pipe.transformer_ref
    pipe.update_components(reference_image_short_edge=32)
    image = tmp_path / "frame.png"
    Image.new("RGB", (32, 32), "red").save(image)
    sound = tmp_path / "voice.wav"
    with wave.open(str(sound), "wb") as wav:
        wav.setparams((1, 2, 16000, 0, "NONE", ""))
        wav.writeframes(bytes(16000))

    calls, layer50, last_layout = [], [], {}

    def record_condition(module, args, output):
        layer50.append(output[0] if isinstance(output, tuple) else output)

    def record_step(module, args, kwargs):
        assert torch.equal(kwargs["encoder_hidden_states"], layer50[-1])
        calls.append((kwargs["hidden_states"].shape[1], kwargs["audio_hidden_states"].shape[1]))
        last_layout["position_ids"] = kwargs["position_ids"].detach().cpu()
        last_layout["video_indices"] = kwargs["video_indices"].detach().cpu()
        last_layout["text_indices"] = kwargs["text_indices"].detach().cpu()

    pipe.text_encoder.model.language_model.layers[49].register_forward_hook(record_condition)
    pipe.transformer.register_forward_pre_hook(record_step, with_kwargs=True)
    original_steps = (pipe.scheduler.step, pipe.audio_scheduler.step)

    def generate(mode, **inputs):
        calls.clear()
        layer50.clear()
        last_layout.clear()
        out = sdk.generate("Rain", duration_s=5, height=32, width=32, seed=42, **inputs)
        assert out.task_mode == mode and len(out.frames) == 124
        assert out.sampling_rate == 32000 and out.audio.shape == (2, 165600)
        assert len(layer50) == 1
        assert len(calls) == pipe.scheduler.step_index == pipe.audio_scheduler.step_index == steps
        assert original_steps == (pipe.scheduler.step, pipe.audio_scheduler.step)
        return out

    text = generate("T2VA")
    video_rows, audio_rows = calls[0]
    if variant == "turbo":
        for scheduler, shift in ((pipe.scheduler, 12), (pipe.audio_scheduler, 3)):
            knots = torch.tensor(TURBO_BASE_KNOTS)
            torch.testing.assert_close(scheduler.sigmas, shift * knots / (1 + (shift - 1) * knots))
    generate("I2VA", first_frame=image)
    assert calls[0] == (video_rows + 1, audio_rows)
    generate("FL2VA", first_frame=image, last_frame=image)
    assert calls[0] == (video_rows + 2, audio_rows)
    fl_pos, fl_vidx = last_layout["position_ids"], last_layout["video_indices"]
    fl_last_offset = float(fl_pos[fl_vidx[1], 0] - fl_pos[fl_vidx[0], 0])
    generate("REF2VA", references=[ReferenceAsset("image", str(image)), ReferenceAsset("audio", str(sound))])
    assert calls[0] == (video_rows + 1, audio_rows + 40)  # half a second, 40 Hz, stereo

    # Composed modes: simultaneous keyframes + multimodal references in one request.
    composed = generate(
        "COMPOSED2VA",
        first_frame=image,
        last_frame=image,
        references=[ReferenceAsset("image", str(image)), ReferenceAsset("audio", str(sound))],
    )
    assert calls[0] == (video_rows + 3, audio_rows + 40)  # 1 ref image + 2 keyframes + 0.5s stereo audio ref
    pos = last_layout["position_ids"]
    v_idx = last_layout["video_indices"]
    num_text = int(last_layout["text_indices"].numel())
    # ref image sits at t=num_text; first/last keyframes match official FL2VA anchor offsets relative to target_origin.
    assert float(pos[v_idx[0], 0]) == pytest.approx(float(num_text))
    assert float(pos[v_idx[1], 0]) == pytest.approx(float(pos[v_idx[3], 0]))
    assert float(pos[v_idx[2], 0] - pos[v_idx[1], 0]) == pytest.approx(fl_last_offset)

    # Keyframe + standalone audio reference (no separate visual ref required).
    generate("COMPOSED2VA", first_frame=image, references=[ReferenceAsset("audio", str(sound))])
    assert calls[0] == (video_rows + 1, audio_rows + 40)

    # Arbitrary interior mid-frame anchors (single & multi-anchor) with endpoints + references.
    generate(
        "COMPOSED2VA",
        first_frame=image,
        last_frame=image,
        mid_frames=[(31, str(image)), (93, str(image))],
        references=[ReferenceAsset("image", str(image)), ReferenceAsset("audio", str(sound))],
    )
    assert calls[0] == (video_rows + 5, audio_rows + 40)  # 1 ref + 2 endpoints + 2 mid-frames + 0.5s audio
    mpos = last_layout["position_ids"]
    mv = last_layout["video_indices"]
    m_origin = float(mpos[mv[1], 0])  # first keyframe sits at target_origin
    assert float(mpos[mv[0], 0]) == pytest.approx(float(last_layout["text_indices"].numel()))
    assert float(mpos[mv[3], 0]) == pytest.approx(m_origin + 31.0 * (5.0 / 3.0))
    assert float(mpos[mv[4], 0]) == pytest.approx(m_origin + 93.0 * (5.0 / 3.0))
    assert float(mpos[mv[5], 0]) == pytest.approx(m_origin)  # target video origin unaffected by mid-frames

    # Mid-frame anchor with keyframe-only interpolation (no references -> FL2VA mode routed via unified RoPE).
    generate("FL2VA", first_frame=image, last_frame=image, mid_frames=[(62, str(image))])
    assert calls[0] == (video_rows + 3, audio_rows)

    # Invalid mid-frame indices are rejected before model forward.
    for bad in ([(-1, str(image))], [(0, str(image))], [(123, str(image))], [(124, str(image))], [(31, str(image)), (31, str(image))], [(True, str(image))]):
        with pytest.raises(ValueError):
            sdk.generate("Rain", duration_s=5, height=32, width=32, first_frame=image, mid_frames=bad)

    if variant == "turbo":
        repeat = generate(
            "COMPOSED2VA",
            first_frame=image,
            last_frame=image,
            references=[ReferenceAsset("image", str(image)), ReferenceAsset("audio", str(sound))],
        )
        np.testing.assert_array_equal(composed.audio, repeat.audio)
        assert composed.frames == repeat.frames
    if shutil.which("ffmpeg"):
        mp4 = save_av_mp4(text.frames, text.audio, text.sampling_rate, tmp_path/f"{variant}.mp4")
        assert mp4.is_file() and mp4.stat().st_size > 0
        if d.utils.is_av_available():
            from diffusers.modular_pipelines.minimax_h3 import MiniMaxH3VideoReference
            decoded = MiniMaxH3VideoReference.from_file(mp4)
            assert len(decoded.frames) == len(text.frames) and decoded.has_audio
    sdk.unload()
    assert sdk._pipe is None


def test_offload_registers_transformer_once(tiny_packages, monkeypatch):
    registered = []

    def enable(manager, device):
        registered.extend(manager.components.values())

    monkeypatch.setattr(d.ComponentsManager, "enable_auto_cpu_offload", enable)
    pipe = EverWorldOmniPipeline(
        device="meta", enable_cpu_offload=True, dtype=torch.float32, model_id=str(tiny_packages / "base"),
        base_components_id=str(tiny_packages / "shared"),
    ).load()._pipe
    assert len(registered) == 4
    assert set(registered) == {pipe.transformer, pipe.text_encoder, pipe.vae, pipe.audio_vae}


def test_h3_duration_limits():
    assert [duration_to_num_frames(s) for s in (5, 10, 15)] == [124, 243, 345]
    for duration in (4, 15.1):
        with pytest.raises(ValueError, match="duration"):
            EverWorldOmniPipeline(device="cpu").generate("Rain", duration_s=duration)


@pytest.mark.skipif(not shutil.which("ffmpeg") or not d.utils.is_av_available(), reason="FFmpeg + PyAV required")
def test_ffmpeg_reference_roundtrip(tmp_path):
    from diffusers.modular_pipelines.minimax_h3 import MiniMaxH3VideoReference

    frames = [Image.new("RGB", (32, 32), "red")] * 24
    path = save_av_mp4(frames, np.zeros((2, 32000)), 32000, tmp_path / "out" / "clip.mp4")
    ref = MiniMaxH3VideoReference.from_file(path)
    assert ref.frames.shape == (24, 32, 32, 3) and ref.fps == 24
    assert ref.has_audio and ref.audio.shape[0] == 2 and ref.sample_rate == 32000
