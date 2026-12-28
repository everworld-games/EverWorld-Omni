"""Rebuild the five core-node starter workflows, offline, with one loader and no hidden overrides."""
from __future__ import annotations

import json
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

OUT = Path(__file__).resolve().parents[1] / "comfyui/workflows"
MODEL = "everworld_omni_1.0_turbo_pruned_int8_convrot.safetensors"
TEXT = "qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors"
VIDEO = "minimax_h3_video_vae_int8_convrot.safetensors"
AUDIO = "minimax_h3_audio_vae_fp32.safetensors"
HUB = "EverWorld/EverWorld-Omni-1.0-ComfyUI"
SHARED = "Comfy-Org/MiniMax-H3"
KNOTS = (1., .75, .50, .25, .10, .04, 0.)
PROMPTS = {
    "t2va": "Steam curls from a ceramic teapot. A kettle whistles softly as rain taps the window.",
    "i2va": "Animate the first frame with a slow camera push. Keep the scene consistent. A soft breeze is audible.",
    "fl2va": "Move smoothly from the first image to the last with a continuous camera motion and a rising string chord.",
    "ref2va": "The subject in <Picture 1> walks through the setting in <Picture 2>. Soft footsteps echo in the distance.",
    "compose2va": (
        "Starting from the anchored opening frame, the camera slowly pulls back as the character from <Picture 1> "
        "steps into view and greets them naturally. Warm indoor room tone and crisp footsteps."
    ),
}


def build(mode):
    nodes, links = [], []

    def node(kind, title, xy, size, outputs=(), widgets=None, model=None, node_mode=0):
        idx = len(nodes) + 1
        props = {"Node name for S&R": kind, "cnr_id": "comfy-core"}
        if model:
            repo, folder, filename = model
            props["models"] = [{
                "name": filename,
                "directory": folder,
                "url": f"https://huggingface.co/{repo}/resolve/main/{folder}/{filename}",
            }]
        widgets = widgets or {}
        n = {
            "id": idx,
            "type": kind,
            "title": title,
            "pos": list(xy),
            "size": list(size),
            "flags": {},
            "order": idx - 1,
            "mode": node_mode,
            "properties": props,
            "inputs": [],
            "outputs": [{"name": t, "type": t, "links": []} for t in outputs],
            "widgets_values": list(widgets.values()),
            "widgets_values_named": widgets,
        }
        nodes.append(n)
        return n

    def wire(dst, name, src, slot=0, widget=False):
        output = src["outputs"][slot]
        number = len(links) + 1
        links.append([number, src["id"], slot, dst["id"], len(dst["inputs"]), output["type"]])
        output["links"].append(number)
        field = {"name": name, "type": output["type"], "link": number}
        if widget:
            field["widget"] = {"name": name}
        dst["inputs"].append(field)

    def empty(dst, name, kind):
        dst["inputs"].append({"name": name, "type": kind, "link": None, "shape": 7})

    compose = mode == "compose2va"
    ref = mode in ("ref2va", "compose2va")
    if compose:
        note = (
            "## Omni 1.0 · COMPOSE2VA (First frame + Reference)\n"
            "1. Uses **one 19.68 GiB pruned Turbo INT8 file** (`everworld_omni_1.0_turbo_pruned_int8_convrot.safetensors`). "
            "Do **NOT** stack external LightX2V/PDD Turbo LoRAs.\n"
            "2. **ComfyUI `<Picture N>` rule**: `First frame` is anchored via `MiniMaxH3AddGuide (frame_idx=0)` and does "
            "**not** consume a `<Picture>` slot, so `ref_image_0` is **`<Picture 1>`** (unlike CLI where `--first-frame` is `<Picture 1>`).\n"
            "3. Optional **Last frame** (`frame_idx=-1`) and **Voice ref** (`<Audio 1>`) are pre-placed muted (`mode: 4`). "
            "Select them and press `Ctrl+B` to enable.\n"
            "4. **Use Base schedule**: off for Turbo (6 steps), on for Base (50 steps). Change BOTH model and switch together.\n\n"
            "[ComfyUI Guide & 16-24 GB Recipe](https://github.com/everworld-games/EverWorld-Omni/blob/main/docs/COMFYUI.md)"
        )
    else:
        note = (
            f"## Omni 1.0 · {mode.upper()}\n"
            "1. Select **one** Omni file (default: 19.68 GiB pruned Turbo INT8) and your H3 encoder and VAEs. "
            "Do **NOT** stack external LightX2V/PDD Turbo LoRAs.\n"
            "2. **Use Base schedule**: off for Turbo (6 steps), on for Base (50 steps). "
            "Change BOTH the model and this switch when changing versions.\n"
            "3. Replace the prompt and any example images. Length is frames at 24 fps: "
            "124 = about 5 s, 243 = about 10 s. Start small.\n\n"
            "[ComfyUI Guide & 16-24 GB Recipe](https://github.com/everworld-games/EverWorld-Omni/blob/main/docs/COMFYUI.md)"
        )
    node("MarkdownNote", "Start here", (0, 0), (500, 320 if compose else 280), widgets={"text": note})
    loader = node("UNETLoader", "Omni · select one diffusion model", (0, 360), (500, 108), ("MODEL",),
                  {"unet_name": MODEL, "weight_dtype": "default"}, (HUB, "diffusion_models", MODEL))
    clip = node("CLIPLoader", "H3 · text encoder", (0, 535), (500, 130), ("CLIP",),
                {"clip_name": TEXT, "type": "minimax", "device": "default"}, (SHARED, "text_encoders", TEXT))
    video = node("VAELoader", "H3 · video VAE", (0, 730), (500, 76), ("VAE",),
                 {"vae_name": VIDEO}, (SHARED, "vae", VIDEO))
    audio = node("VAELoader", "H3 · audio VAE", (0, 870), (500, 76), ("VAE",),
                 {"vae_name": AUDIO}, (SHARED, "vae", AUDIO))
    config = node("PrimitiveBoolean", "Use Base schedule · OFF = Turbo 6 / ON = Base 50",
                  (560, 0), (500, 80), ("BOOLEAN",), {"value": False})

    images = []
    labels = {
        "t2va": (),
        "i2va": ("First frame",),
        "fl2va": ("First frame", "Last frame"),
        "ref2va": ("Picture 1 · subject", "Picture 2 · setting"),
        "compose2va": ("Picture 1 · character / subject",),
    }
    for i, title in enumerate(labels[mode]):
        images.append(node("LoadImage", title, (560 + 260 * i, 670), (245, 300), ("IMAGE", "MASK"),
                           {"image": "example.png", "upload": "image"}))

    first_guide_img = None
    last_guide_img = None
    voice_audio = None
    if compose:
        first_guide_img = node("LoadImage", "First frame · frame_idx=0", (820, 670), (245, 300), ("IMAGE", "MASK"),
                               {"image": "example.png", "upload": "image"})
        # Pre-placed bypassed (mode=4) optional controls so creators can press Ctrl+B without searching menus.
        last_guide_img = node("LoadImage", "Optional last frame · Ctrl+B", (1080, 1020), (245, 300), ("IMAGE", "MASK"),
                              {"image": "example.png", "upload": "image"}, node_mode=4)
        voice_audio = node("LoadAudio", "Optional voice ref · <Audio 1> · Ctrl+B", (560, 1020), (283, 136), ("AUDIO",),
                           {"audio": "example.wav", "audioUI": None, "upload": None}, node_mode=4)

    settings = dict(prompt=PROMPTS[mode], width=768, height=448, length=124)
    if ref:
        settings["ref_image_size"] = "match"
    cond = node("MiniMaxH3ReferenceToVideo" if ref else "MiniMaxH3ImageToVideo",
                f"{mode.upper()} · prompt and output size", (560, 150), (500, 450),
                ("CONDITIONING", "LATENT"), settings)
    wire(cond, "clip", clip)
    wire(cond, "vae", video)
    if ref:
        wire(cond, "audio_vae", audio)
        for name, key, kind in (
            ("ref_images", "ref_image", "IMAGE"),
            ("ref_videos", "ref_video", "IMAGE"),
            ("ref_video_audios", "ref_video_audio", "AUDIO"),
            ("ref_audios", "ref_audio", "AUDIO"),
        ):
            empty(cond, name, "COMFY_AUTOGROW_V3")
            items = images if name == "ref_images" else ([voice_audio] if (compose and name == "ref_audios") else [])
            for i, source in enumerate(items):
                wire(cond, f"{name}.{key}_{i}", source)
            empty(cond, f"{name}.{key}_{len(items)}", kind)
    else:
        for i, name in enumerate(("first_frame", "last_frame")):
            if i < len(images):
                wire(cond, name, images[i])
            else:
                empty(cond, name, "IMAGE")

    cond_for_guider = cond
    if compose:
        guide_first = node("MiniMaxH3AddGuide", "Anchor first frame · frame_idx=0",
                           (1120, 799), (438, 170), ("CONDITIONING",), {"frame_idx": 0})
        wire(guide_first, "positive", cond, 0)
        wire(guide_first, "vae", video)
        empty(guide_first, "audio_vae", "VAE")
        wire(guide_first, "latent", cond, 1)
        wire(guide_first, "image", first_guide_img)
        empty(guide_first, "audio", "AUDIO")

        guide_last = node("MiniMaxH3AddGuide", "Optional last frame · frame_idx=-1 · Ctrl+B",
                          (1620, 799), (245, 170), ("CONDITIONING",), {"frame_idx": -1}, node_mode=4)
        wire(guide_last, "positive", guide_first, 0)
        wire(guide_last, "vae", video)
        empty(guide_last, "audio_vae", "VAE")
        wire(guide_last, "latent", cond, 1)
        wire(guide_last, "image", last_guide_img)
        empty(guide_last, "audio", "AUDIO")
        cond_for_guider = guide_last

    # ModelSamplingAV maps the video clock back to the audio shift (3).
    # ManualSigmas takes the shifted video grid, not the raw training knots.
    grid = ", ".join(f"{12 * b / (1 + 11 * b):.9f}" for b in KNOTS)
    fast = node("ManualSigmas", "Turbo · six shifted intervals", (1120, 0), (438, 76),
                ("SIGMAS",), {"sigmas": grid})
    base = node("BasicScheduler", "Base · 50 steps", (1120, 140), (438, 120),
                ("SIGMAS",), {"scheduler": "simple", "steps": 50, "denoise": 1.0})
    wire(base, "model", loader)
    fast_sampler = node("KSamplerSelect", "Turbo · re-noise", (1120, 335), (438, 78),
                        ("SAMPLER",), {"sampler_name": "lcm"})
    base_sampler = node("KSamplerSelect", "Base · Euler", (1120, 475), (438, 78),
                        ("SAMPLER",), {"sampler_name": "euler"})

    def select(kind, y, fast_input, base_input):
        switch = node("ComfySwitchNode", f"Select {kind}", (1620, y), (245, 112), (kind,), {"switch": False})
        wire(switch, "switch", config, widget=True)
        wire(switch, "on_false", fast_input)
        wire(switch, "on_true", base_input)
        return switch

    sigmas = select("SIGMAS", 60, fast, base)
    sampler = select("SAMPLER", 380, fast_sampler, base_sampler)
    noise = node("RandomNoise", "Seed", (1120, 630), (438, 90), ("NOISE",),
                 {"noise_seed": 42, "control_after_generate": "fixed"})
    guider = node("BasicGuider", "Omni · CFG 1", (1620, 560) if compose else (1120, 799),
                  (245 if compose else 438, 90), ("GUIDER",))
    wire(guider, "model", loader)
    wire(guider, "conditioning", cond_for_guider, 0)
    sample = node("SamplerCustomAdvanced", "Sample picture and sound", (1930, 370), (330, 247),
                  ("LATENT", "LATENT"))
    sample["outputs"][0]["name"], sample["outputs"][1]["name"] = "output", "denoised_output"
    for k, src in (("noise", noise), ("guider", guider), ("sampler", sampler), ("sigmas", sigmas)):
        wire(sample, k, src)
    wire(sample, "latent_image", cond, 1)
    frames = node("VAEDecode", "Decode video", (2330, 293), (246, 85), ("IMAGE",))
    sound = node("VAEDecodeAudio", "Decode audio", (2330, 524), (246, 85), ("AUDIO",))
    for decoder, vae in ((frames, video), (sound, audio)):
        wire(decoder, "samples", sample)
        wire(decoder, "vae", vae)
    output = node("CreateVideo", "Video + stereo", (2630, 277), (327, 202), ("VIDEO",),
                  dict(fps=24, bit_depth=8, color_space="sRGB", chroma_subsampling="auto", codec="none"))
    wire(output, "images", frames)
    wire(output, "audio", sound)
    save = node("SaveVideo", "Save Omni video", (2630, 563), (327, 330), ("VIDEO",),
                {"filename_prefix": "video/EverWorld_Omni_" + mode.upper(), "format": "auto",
                 "format.codec": "auto", "codec": "auto"})
    wire(save, "video", output)
    compatible = [
        f"everworld_omni_1.0_turbo_pruned_{precision}.safetensors"
        for precision in ("int8_convrot", "fp8_scaled")
    ] + [
        f"everworld_omni_1.0{suffix}_{precision}.safetensors"
        for suffix in ("_turbo", "")
        for precision in ("int8_convrot", "fp8_scaled", "bf16")
    ]
    meta = {
        "model": "EverWorld-Omni-1.0",
        "mode": mode.upper(),
        "replaced_h3_slot": "FL2VA+Ref2VA" if compose else ("Ref2VA" if ref else "FL2VA"),
        "default_checkpoint": MODEL,
        "compatible_checkpoints": compatible,
    }
    return {
        "id": str(uuid5(NAMESPACE_URL, HUB + "/" + mode)),
        "revision": 1,
        "last_node_id": len(nodes),
        "last_link_id": len(links),
        "nodes": nodes,
        "links": links,
        "groups": [],
        "config": {},
        "extra": {"everworld_omni": meta},
        "version": 0.4,
    }


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for mode in PROMPTS:
        graph = build(mode)
        path = OUT / f"everworld_omni_{mode}.json"
        path.write_text(json.dumps(graph, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(path.name, len(graph["nodes"]), "nodes", len(graph["links"]), "links")


if __name__ == "__main__":
    main()
