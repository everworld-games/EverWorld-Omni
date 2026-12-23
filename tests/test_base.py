"""No model download or accelerator is needed for these checks."""

from pathlib import Path
from types import SimpleNamespace

import numpy as np
from PIL import Image
import pytest
import torch

from everworld_omni import cli
from everworld_omni.pipeline import DEFAULT_REPOS, EverWorldOmniPipeline, ReferenceAsset


def test_remote_repo_default(monkeypatch):
    import diffusers

    calls = {}

    class FakeRemote:
        def __init__(self):
            self.transformer = object()
            self.transformer_ref = None

        def load_components(self, names, **kwargs):
            calls["names"] = set(names)

        def update_components(self, **updates):
            self.__dict__.update(updates)

        def to(self, device):
            assert device == "cpu"

    def fake_from_pretrained(path):
        calls["repo"] = path
        return FakeRemote()

    monkeypatch.setattr(diffusers.MiniMaxH3ModularPipeline, "from_pretrained", fake_from_pretrained)
    sdk = EverWorldOmniPipeline(device="cpu").load()
    assert DEFAULT_REPOS["base"] == "EverWorld/EverWorld-Omni-1.0"
    assert calls["repo"] == "EverWorld/EverWorld-Omni-1.0"
    assert calls["names"] == {
        "text_encoder", "processor", "tokenizer", "vae", "audio_vae",
        "scheduler", "audio_scheduler", "transformer",
    }
    assert sdk._pipe.transformer_ref is sdk._pipe.transformer


def test_local_package(monkeypatch, tmp_path):
    import diffusers

    model = tmp_path / "base"
    (model / "transformer").mkdir(parents=True)
    for key in ("scheduler", "audio_scheduler"):
        (model / key).mkdir()
        (model / key / "scheduler_config.json").write_text("{}")
    loaded = []

    class Fake:
        def load_components(self, names, **kwargs):
            assert set(names) == {"text_encoder", "processor", "tokenizer", "vae", "audio_vae",
                                  "scheduler", "audio_scheduler"}

        def update_components(self, **updates):
            self.__dict__.update(updates)

        def to(self, device):
            assert device == "cpu"

    def make_transformer(path, **kwargs):
        loaded.append(Path(path))
        return object()

    monkeypatch.setattr(diffusers.MiniMaxH3ModularPipeline, "from_pretrained", lambda path: Fake())
    monkeypatch.setattr(diffusers.MiniMaxH3Transformer3DModel, "from_pretrained", make_transformer)
    monkeypatch.setattr(diffusers.MiniMaxH3Scheduler, "from_pretrained", lambda path, subfolder: subfolder)
    sdk = EverWorldOmniPipeline(model_id=str(model), device="cpu").load().load()
    assert loaded == [model / "transformer"]
    assert sdk._pipe.transformer_ref is sdk._pipe.transformer
    assert sdk._pipe.audio_scheduler == "audio_scheduler"


@pytest.mark.parametrize("mode,keys", [
    ("T2VA", set()), ("I2VA", {"image"}), ("FL2VA", {"image", "last_image"}), ("REF2VA", {"references"})
])
def test_four_modes(mode, keys, tmp_path):
    inputs = {}
    if keys:
        image = tmp_path / "input.png"
        Image.new("RGB", (32, 32)).save(image)
        if mode == "REF2VA":
            inputs["references"] = [ReferenceAsset("image", str(image))]
        else:
            inputs["first_frame"] = image
            if mode == "FL2VA":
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


def test_cli_uses_base_without_director(monkeypatch, tmp_path):
    class Stub:
        def __init__(self, **opts):
            assert opts["variant"] == "base" and opts["prompt_director"] is None

        def generate(self, prompt, **opts):
            assert prompt == "Rain" and not opts["auto_direct"] and opts["num_inference_steps"] == 50
            return SimpleNamespace(frames=[], audio=None, sampling_rate=32000, task_mode="T2VA",
                                   num_inference_steps=50, variant="base")

    monkeypatch.setattr(cli, "EverWorldOmniPipeline", Stub)
    monkeypatch.setattr(cli, "save_av_mp4", lambda *args: None)
    monkeypatch.setattr("sys.argv", ["everworld-omni", "--prompt", "Rain", "--out", str(tmp_path / "a.mp4")])
    cli.main()
