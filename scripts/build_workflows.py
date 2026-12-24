"""Rebuild the four core-node starter workflows, offline, with one loader and no hidden overrides."""
from __future__ import annotations

import json
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

OUT = Path(__file__).resolve().parents[1]/"comfyui/workflows"
MODEL = "everworld_omni_1.0_turbo_int8_convrot.safetensors"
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
}


def build(mode):
    nodes, links = [], []

    def node(kind, title, xy, size, outputs=(), widgets=None, model=None):
        idx = len(nodes)+1
        props = {"Node name for S&R": kind, "cnr_id": "comfy-core"}
        if model:
            repo, folder, filename = model
            props["models"] = [{"name": filename, "directory": folder,
                                "url": f"https://huggingface.co/{repo}/resolve/main/{folder}/{filename}"}]
        widgets = widgets or {}
        n = {"id": idx, "type": kind, "title": title, "pos": list(xy), "size": list(size),
             "flags": {}, "order": idx-1, "mode": 0, "properties": props, "inputs": [],
             "outputs": [{"name": t, "type": t, "links": []} for t in outputs],
             "widgets_values": list(widgets.values()), "widgets_values_named": widgets}
        nodes.append(n)
        return n

    def wire(dst, name, src, slot=0, widget=False):
        output = src["outputs"][slot]
        number = len(links)+1
        links.append([number, src["id"], slot, dst["id"], len(dst["inputs"]), output["type"]])
        output["links"].append(number)
        field = {"name": name, "type": output["type"], "link": number}
        if widget:
            field["widget"] = {"name": name}
        dst["inputs"].append(field)

    def empty(dst, name, kind):
        dst["inputs"].append({"name": name, "type": kind, "link": None, "shape": 7})

    ref = mode == "ref2va"
    note = (
        f"## Omni 1.0 · {mode.upper()}\n"
        "1. Select **one** Omni file and your H3 encoder and VAEs. No external LoRA or upscaler.\n"
        "2. **Use Base schedule**: off for Turbo (6 steps), on for Base (50 steps). "
        "Change BOTH the model and this switch when changing versions.\n"
        "3. Replace the prompt and any example images. Length is frames at 24 fps: "
        "124 = about 5 s, 243 = about 10 s. Start small.\n\n"
        "[Guide](https://github.com/everworld-games/EverWorld-Omni/blob/main/docs/COMFYUI.md)"
    )
    node("MarkdownNote", "Start here", (0, 0), (500, 280), widgets={"text": note})
    loader = node("UNETLoader", "Omni · select one diffusion model", (0, 350), (500, 108), ("MODEL",),
                  {"unet_name": MODEL, "weight_dtype": "default"}, (HUB, "diffusion_models", MODEL))
    clip = node("CLIPLoader", "H3 · text encoder", (0, 525), (500, 130), ("CLIP",),
                {"clip_name": TEXT, "type": "minimax", "device": "default"}, (SHARED, "text_encoders", TEXT))
    video = node("VAELoader", "H3 · video VAE", (0, 720), (500, 76), ("VAE",),
                 {"vae_name": VIDEO}, (SHARED, "vae", VIDEO))
    audio = node("VAELoader", "H3 · audio VAE", (0, 860), (500, 76), ("VAE",),
                 {"vae_name": AUDIO}, (SHARED, "vae", AUDIO))
    config = node("PrimitiveBoolean", "Use Base schedule · OFF = Turbo 6 / ON = Base 50",
                  (560, 0), (500, 80), ("BOOLEAN",), {"value": False})
    images = []
    labels = {"t2va": (), "i2va": ("First frame",), "fl2va": ("First frame", "Last frame"),
              "ref2va": ("Picture 1 · subject", "Picture 2 · setting")}
    for i, title in enumerate(labels[mode]):
        images.append(node("LoadImage", title, (560+260*i, 670), (245, 300), ("IMAGE", "MASK"),
                           {"image": "example.png", "upload": "image"}))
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
        for name, key, kind in (("ref_images", "ref_image", "IMAGE"), ("ref_videos", "ref_video", "IMAGE"),
                                ("ref_video_audios", "ref_video_audio", "AUDIO"), ("ref_audios", "ref_audio", "AUDIO")):
            empty(cond, name, "COMFY_AUTOGROW_V3")
            items = images if name == "ref_images" else []
            for i, source in enumerate(items):
                wire(cond, f"{name}.{key}_{i}", source)
            empty(cond, f"{name}.{key}_{len(items)}", kind)
    else:
        for i, name in enumerate(("first_frame", "last_frame")):
            if i < len(images):
                wire(cond, name, images[i])
            else:
                empty(cond, name, "IMAGE")

    # ModelSamplingAV maps the video clock back to the audio shift (3).
    # ManualSigmas takes the shifted video grid, not the raw training knots.
    grid = ", ".join(f"{12*b/(1+11*b):.9f}" for b in KNOTS)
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
    guider = node("BasicGuider", "Omni · CFG 1", (1120, 799), (438, 90), ("GUIDER",))
    wire(guider, "model", loader)
    wire(guider, "conditioning", cond)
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
                {"filename_prefix": "video/EverWorld_Omni_"+mode.upper(), "format": "auto",
                 "format.codec": "auto", "codec": "auto"})
    wire(save, "video", output)
    meta = {"model": "EverWorld-Omni-1.0", "mode": mode.upper(), "replaced_h3_slot": "Ref2VA" if ref else "FL2VA",
            "default_checkpoint": MODEL, "compatible_checkpoints": [
                f"everworld_omni_1.0{suffix}_{precision}.safetensors" for suffix in ("_turbo", "")
                for precision in ("int8_convrot", "fp8_scaled", "bf16")]}
    return {"id": str(uuid5(NAMESPACE_URL, HUB+"/"+mode)), "revision": 1,
            "last_node_id": len(nodes), "last_link_id": len(links), "nodes": nodes, "links": links,
            "groups": [], "config": {}, "extra": {"everworld_omni": meta}, "version": 0.4}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for mode in PROMPTS:
        graph = build(mode)
        path = OUT/f"everworld_omni_{mode}.json"
        path.write_text(json.dumps(graph, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
        print(path.name, len(graph["nodes"]), "nodes", len(graph["links"]), "links")


if __name__ == "__main__":
    main()
