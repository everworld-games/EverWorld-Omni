"""No model download or accelerator is needed for these checks."""

from pathlib import Path
from types import SimpleNamespace

import numpy as np
from PIL import Image
import pytest
import torch

from everworld_omni import cli
from everworld_omni.pipeline import DEFAULT_REPOS, EverWorldOmniPipeline, ReferenceAsset


@pytest.mark.parametrize("components", ["MiniMaxAI/MiniMax-H3", "custom/H3", "/local/h3"])
def test_remote_repo_default(monkeypatch, components):
    import diffusers

    calls = {}

    class FakeRemote:
        def load_components(self, names, **kwargs):
            calls["names"] = set(names)
            calls["sources"] = kwargs["pretrained_model_name_or_path"]
            self.__dict__.update(dict.fromkeys(names, object()))
            self.scheduler = diffusers.MiniMaxH3Scheduler(shift=12)
            self.audio_scheduler = diffusers.MiniMaxH3Scheduler(shift=3)

        def update_components(self, **updates):
            self.__dict__.update(updates)

        def to(self, device):
            assert device == "cpu"

    def fake_from_pretrained(path):
        calls["repo"] = path
        return FakeRemote()

    monkeypatch.setattr(diffusers.MiniMaxH3ModularPipeline, "from_pretrained", fake_from_pretrained)
    sdk = EverWorldOmniPipeline(device="cpu", base_components_id=components).load()
    assert DEFAULT_REPOS["base"] == "EverWorld/EverWorld-Omni-1.0"
    assert calls["repo"] == "EverWorld/EverWorld-Omni-1.0"
    assert calls["names"] == {
        "text_encoder", "processor", "tokenizer", "vae", "audio_vae",
        "scheduler", "audio_scheduler", "transformer",
    }
    assert calls["sources"] == dict.fromkeys(["text_encoder", "processor", "tokenizer", "vae", "audio_vae"], components)
    assert sdk._pipe.transformer_ref is sdk._pipe.transformer


def test_local_package(monkeypatch, tmp_path):
    import diffusers

    model = tmp_path / "base"
    (model / "transformer").mkdir(parents=True)
    for key, shift in (("scheduler", 12), ("audio_scheduler", 3)):
        diffusers.MiniMaxH3Scheduler(shift=shift).save_pretrained(model / key)
    loaded = []

    class Fake:
        def load_components(self, names, **kwargs):
            assert set(names) == {"text_encoder", "processor", "tokenizer", "vae", "audio_vae"}
            self.__dict__.update(dict.fromkeys(names, object()))

        def update_components(self, **updates):
            self.__dict__.update(updates)

        def to(self, device):
            assert device == "cpu"

    def make_transformer(path, **kwargs):
        loaded.append(Path(path))
        return object()

    monkeypatch.setattr(diffusers.MiniMaxH3ModularPipeline, "from_pretrained", lambda path: Fake())
    monkeypatch.setattr(diffusers.MiniMaxH3Transformer3DModel, "from_pretrained", make_transformer)
    sdk = EverWorldOmniPipeline(model_id=str(model), device="cpu").load().load()
    assert loaded == [model / "transformer"]
    assert sdk._pipe.transformer_ref is sdk._pipe.transformer
    assert sdk._pipe.audio_scheduler.shift == 3
    with pytest.raises(ValueError, match="--variant base"):
        EverWorldOmniPipeline(variant="turbo", model_id=str(model), device="cpu")
    turbo = EverWorldOmniPipeline(variant="turbo", model_id=str(model/"transformer"), device="cpu").load()
    assert turbo._pipe.scheduler.config.stochastic_sampling
    assert turbo._pipe.audio_scheduler.config.shift_provided_sigmas


def test_invalid_requests_fail_before_download(tmp_path):
    for variant, wrong in (("turbo", "base"), ("base", "turbo")):
        with pytest.raises(ValueError, match=f"--variant {wrong}"):
            EverWorldOmniPipeline(variant=variant, model_id=DEFAULT_REPOS[wrong])
    sdk = EverWorldOmniPipeline(device="cpu")
    with pytest.raises(ValueError, match="multiples of 32"):
        sdk.generate("Rain", height=448, width=767)
    with pytest.raises(ValueError, match="audio reference"):
        sdk.generate("Rain", references=[ReferenceAsset("audio", "sample.wav")])
    with pytest.raises(FileNotFoundError, match="Input media"):
        sdk.generate("Rain", first_frame=tmp_path/"missing.png")
    assert sdk._pipe is None


def test_missing_ffmpeg_stops_cli_before_download(monkeypatch):
    monkeypatch.setattr("sys.argv", ["everworld-omni", "--prompt", "Rain", "--out", "a.mp4"])
    monkeypatch.setattr("shutil.which", lambda _: None)
    with pytest.raises(SystemExit) as exc:
        cli.main()
    assert exc.value.code == 2


@pytest.mark.parametrize("mode,keys", [
    ("T2VA", set()),
    ("I2VA", {"image"}),
    ("FL2VA", {"image", "last_image"}),
    ("REF2VA", {"references"}),
    ("COMPOSED2VA", {"image", "references"}),
])
def test_four_modes(mode, keys, tmp_path):
    inputs = {}
    if keys:
        image = tmp_path / "input.png"
        Image.new("RGB", (32, 32)).save(image)
        if "references" in keys:
            inputs["references"] = [ReferenceAsset("image", str(image))]
        if "image" in keys:
            inputs["first_frame"] = image
        if "last_image" in keys:
            inputs["last_frame"] = image

    def run(**kwargs):
        assert kwargs["num_inference_steps"] == 50
        assert kwargs["num_frames"] == 243
        assert kwargs["prompt"] == "Rain"
        assert keys == set(kwargs) & {"image", "last_image", "references"}
        return SimpleNamespace(values={"videos": [[Image.new("RGB", (32, 32))]],
                                       "audio": torch.zeros(2, 100), "sampling_rate": 32000})

    pipe = EverWorldOmniPipeline(device="cpu")
    pipe._pipe = run
    result = pipe.generate("Rain", **inputs)
    assert result.task_mode == mode and result.variant == "base"
    assert result.sampling_rate == 32000 and result.audio.dtype == np.float32


def test_first_frame_with_audio_only_reference(tmp_path):
    import wave

    image = tmp_path / "first.png"
    Image.new("RGB", (32, 32)).save(image)
    sound = tmp_path / "voice.wav"
    with wave.open(str(sound), "wb") as wav:
        wav.setparams((1, 2, 16000, 0, "NONE", ""))
        wav.writeframes(bytes(16000))

    seen = {}

    def run(**kwargs):
        seen.update(kwargs)
        return SimpleNamespace(values={"videos": [[Image.new("RGB", (32, 32))]],
                                       "audio": torch.zeros(2, 100), "sampling_rate": 32000})

    pipe = EverWorldOmniPipeline(device="cpu")
    pipe._pipe = run
    result = pipe.generate("Rain", first_frame=str(image), references=[ReferenceAsset("audio", str(sound))])
    assert result.task_mode == "COMPOSED2VA"
    assert "image" in seen and len(seen["references"]) == 1 and seen["references"][0].kind == "audio"


def test_cli_uses_base_without_director(monkeypatch, tmp_path):
    class Stub:
        def __init__(self, **opts):
            assert opts["variant"] == "base" and opts["prompt_director"] is None

        def generate(self, prompt, **opts):
            assert prompt == "Rain" and not opts["auto_direct"] and opts["num_inference_steps"] == 50
            return SimpleNamespace(frames=[], audio=None, sampling_rate=32000, task_mode="T2VA",
                                   num_inference_steps=50, variant="base")

    monkeypatch.setattr(cli, "EverWorldOmniPipeline", Stub)
    monkeypatch.setattr(cli, "check_ffmpeg", lambda: None)
    monkeypatch.setattr(cli, "save_av_mp4", lambda *args: None)
    monkeypatch.setattr("sys.argv", ["everworld-omni", "--prompt", "Rain", "--out", str(tmp_path / "a.mp4")])
    cli.main()


def test_cli_parse_mid_frames():
    assert cli.parse_mid_frames(None) == []
    assert cli.parse_mid_frames(["31:a.png", "93:/tmp/b.jpg"]) == [(31, "a.png"), (93, "/tmp/b.jpg")]
    for bad in (["31"], ["abc:a.png"], ["31:"]):
        with pytest.raises(ValueError):
            cli.parse_mid_frames(bad)


def test_clean_solid_cutout_image_neutralizes_cutouts_and_preserves_scenes():
    from everworld_omni.pipeline import clean_solid_cutout_image

    # 1) Pure-black cutout with small centered subject -> cropped + neutral mid-grey backdrop
    black = np.zeros((256, 256, 3), dtype=np.uint8)
    black[100:156, 100:156] = (180, 160, 140)
    cleaned_b = clean_solid_cutout_image(Image.fromarray(black))
    cb = np.asarray(cleaned_b)
    assert cleaned_b.size[0] < 120 and cleaned_b.size[1] < 120
    assert abs(float(cb[0, 0].mean()) - 128.0) < 3.0
    assert float(cb[cb.shape[0] // 2, cb.shape[1] // 2, 0]) > 170.0

    # 2) Pure-white cutout -> cropped + neutral mid-grey backdrop
    white = np.full((256, 256, 3), 255, dtype=np.uint8)
    white[96:160, 96:160] = (60, 90, 120)
    cleaned_w = clean_solid_cutout_image(Image.fromarray(white))
    cw = np.asarray(cleaned_w)
    assert cleaned_w.size[0] < 130 and abs(float(cw[0, 0].mean()) - 128.0) < 3.0

    # 3) Natural textured scene -> bit-for-bit untouched
    rng = np.random.default_rng(7)
    scene = rng.integers(40, 200, size=(128, 160, 3), dtype=np.uint8)
    cleaned_s = clean_solid_cutout_image(Image.fromarray(scene))
    assert cleaned_s.size == (160, 128)
    assert np.array_equal(np.asarray(cleaned_s), scene)

