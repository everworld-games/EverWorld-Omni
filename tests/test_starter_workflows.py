"""Check the distributed graphs, not just the default name in the model loader."""
import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_workflows as flows


def read(mode):
    return json.loads((ROOT / "comfyui/workflows" / f"everworld_omni_{mode}.json").read_text())


def test_five_distinct_workflows():
    assert len({read(mode)["id"] for mode in flows.PROMPTS}) == 5
    assert set(flows.PROMPTS) == {"t2va", "i2va", "fl2va", "ref2va", "compose2va"}


@pytest.mark.parametrize("mode", flows.PROMPTS)
def test_starter_graph(mode):
    graph = read(mode)
    assert graph == flows.build(mode)
    assert not graph.get("definitions", {}).get("subgraphs")
    nodes = {n["id"]: n for n in graph["nodes"]}
    assert len(nodes) == graph["last_node_id"]
    assert not {"LoraLoaderModelOnly", "LatentUpscaleModelLoader"} & {n["type"] for n in nodes.values()}
    edges = {link[0]: link for link in graph["links"]}
    assert len(edges) == graph["last_link_id"]
    for n in nodes.values():
        assert n["widgets_values"] == list(n["widgets_values_named"].values())
        assert len({p["name"] for p in n["inputs"]}) == len(n["inputs"])
        for slot, p in enumerate(n["inputs"]):
            if p["link"] is not None:
                assert edges[p["link"]][3:] == [n["id"], slot, p["type"]]
    for link, origin, output, target, slot, kind in edges.values():
        port = nodes[origin]["outputs"][output]
        assert port["type"] == kind and link in port["links"]
        assert nodes[target]["inputs"][slot]["link"] == link

    def upstream(node, key):
        link = next(i["link"] for i in node["inputs"] if i["name"] == key)
        return nodes[edges[link][1]]

    save, = [n for n in nodes.values() if n["type"] == "SaveVideo"]
    create = upstream(save, "video")
    assert create["widgets_values_named"]["fps"] == 24
    video, audio = upstream(create, "images"), upstream(create, "audio")
    sample = upstream(video, "samples")
    assert upstream(audio, "samples") is sample
    assert upstream(upstream(sample, "guider"), "model")["widgets_values_named"]["unet_name"] == flows.MODEL
    cond = upstream(sample, "latent_image")
    guider_cond = upstream(upstream(sample, "guider"), "conditioning")
    if mode == "compose2va":
        # MiniMaxH3ReferenceToVideo -> active first-frame AddGuide (frame_idx=0) -> bypassed last-frame AddGuide (frame_idx=-1) -> BasicGuider
        assert guider_cond["type"] == "MiniMaxH3AddGuide"
        assert guider_cond["mode"] == 4
        assert guider_cond["widgets_values_named"]["frame_idx"] == -1
        assert upstream(guider_cond, "latent") is cond
        assert upstream(guider_cond, "vae") is upstream(video, "vae")
        assert upstream(guider_cond, "image")["mode"] == 4

        first_guide = upstream(guider_cond, "positive")
        assert first_guide["type"] == "MiniMaxH3AddGuide"
        assert first_guide["mode"] == 0
        assert first_guide["widgets_values_named"]["frame_idx"] == 0
        assert upstream(first_guide, "positive") is cond
        assert upstream(first_guide, "latent") is cond
        assert upstream(first_guide, "vae") is upstream(video, "vae")
        first_img = upstream(first_guide, "image")
        assert first_img["type"] == "LoadImage" and first_img["mode"] == 0
        # ComfyUI ref_image_0 is <Picture 1> (MiniMaxH3AddGuide does NOT consume a <Picture> tag).
        prompt = cond["widgets_values_named"]["prompt"]
        assert "<Picture 1>" in prompt and "<Picture 2>" not in prompt
        # Voice reference LoadAudio is pre-wired bypassed (mode=4) to ref_audio_0.
        voice_node = upstream(cond, "ref_audios.ref_audio_0")
        assert voice_node["type"] == "LoadAudio" and voice_node["mode"] == 4
    else:
        assert guider_cond is cond

    assert cond["widgets_values_named"]["length"] % 17 == 5
    names = [p["name"] for p in cond["inputs"] if p["type"] == "IMAGE" and p["link"] is not None]
    assert names == {
        "t2va": [],
        "i2va": ["first_frame"],
        "fl2va": ["first_frame", "last_frame"],
        "ref2va": ["ref_images.ref_image_0", "ref_images.ref_image_1"],
        "compose2va": ["ref_images.ref_image_0"],
    }[mode]
    assert len({upstream(cond, n)["id"] for n in names}) == len(names)
    assert upstream(cond, "vae") is upstream(video, "vae")
    if mode in ("ref2va", "compose2va"):
        assert upstream(cond, "audio_vae") is upstream(audio, "vae")
    sigma, sampler = upstream(sample, "sigmas"), upstream(sample, "sampler")
    assert upstream(sigma, "switch") is upstream(sampler, "switch")
    assert upstream(sigma, "switch")["widgets_values"] == [False]
    assert upstream(sampler, "on_false")["widgets_values"] == ["lcm"]
    assert upstream(sampler, "on_true")["widgets_values"] == ["euler"]
    assert upstream(sigma, "on_true")["widgets_values"] == ["simple", 50, 1.0]
    grid = list(map(float, upstream(sigma, "on_false")["widgets_values"][0].split(",")))
    assert len(grid) == 7 and grid[-1] == 0
    assert [s / (12 - 11 * s) for s in grid] == pytest.approx([1., .75, .5, .25, .10, .04, 0.])
