<h2 align="center"><img src="https://github.com/user-attachments/assets/1eb05efa-4805-4b86-a899-7e7af19b984d" width="40" height="40" align="absmiddle" alt="EverWorld Omni">&nbsp;&nbsp;EverWorld-Omni-1.0</h2>

**Unlocked Compose2VA · Set any frame. Cast any scene. Zero weight update required.** Combine first/last keyframes, **arbitrary interior mid-frame anchors (`--mid-frame`)**, **automatic solid-cutout background neutralization**, and image/video/audio references — all on the **existing released 33B Base & Turbo weights**. One unified model generates 24 fps video and 32 kHz stereo sound together.

<p align="center">
  <a href="#compose2va-unlock">Unlocked Compose2VA & Demos</a> ·
  <a href="#compose2va-benchmark">8-Model Comparison</a> ·
  <a href="#quickstart">Install the SDK</a> ·
  <a href="https://huggingface.co/EverWorld/EverWorld-Omni-1.0">Base</a> · <a href="https://huggingface.co/EverWorld/EverWorld-Omni-1.0-Turbo">Turbo</a> ·
  <a href="https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI#try-compose2va">ComfyUI</a> ·
  <a href="https://everworld.games/en/omni/">Website</a> ·
  <a href="https://github.com/everworld-games/EverWorld-Omni/issues">Feedback</a> ·
  <a href="README.zh-CN.md">中文</a>
</p>

https://github.com/user-attachments/assets/947b3912-a095-4384-8982-e758b5c081fc

<p align="center">
  <a href="https://everworld.games/media/omni-film-v3/omni.en.mp4">English MP4</a> ·
  <a href="https://everworld.games/media/omni-film-v3/omni.zh.mp4">中文 MP4</a> ·
  <a href="docs/FILM.md">Credits</a>
</p>

<a id="compose2va-unlock"></a>

## Update (2026-12-27) · Full Compose2VA Unlocked on Existing Weights

We have unlocked **full visual + audio multi-condition Compose2VA** directly in the SDK, CLI, and Gradio Studio — **no model weight re-download or retraining needed** (just `git pull && pip install -e .` on the released 33B Base and Turbo weights):

1. **First + Last Keyframes + Multimodal References together** — lock the scene with keyframes while casting characters, props, motion videos, and standalone voice audio in one pass.
2. **Arbitrary Interior Mid-Frame Anchoring (`--mid-frame FRAME_INDEX:PATH`)** — pin 1–2 interior beats at exact 24 fps pixel frames via 3D RoPE without shifting `<Picture>` indices (**0.0-frame error**, **18/18** single-anchor and **12/12** dual-anchor hits, **#1 / #2 across 8 open-source models**).
3. **Automatic Solid-Cutout Background Neutralization (`clean_solid_cutout_refs=True`, on by default)** — tight-crops pure-black/white studio cutout images onto studio mid-grey so subjects blend into the scene instead of pasting a black card mid-shot (**`1/6 -> 0/6`** blackout across both Base and Turbo; real-scene photos pass through untouched).

> **Try it & tell us what you build!** Run the commands below on your existing weights and share showcases, edge cases, or suggestions in [GitHub Issues](https://github.com/everworld-games/EverWorld-Omni/issues) or [Hugging Face Discussions](https://huggingface.co/EverWorld/EverWorld-Omni-1.0/discussions).

### Best Compose2VA Showcases (Original 32 kHz Stereo Audio)

| Showcase | Conditions Combined | Highlight Result | Watch HD MP4 (Website) | Preview MP4 (HF) |
|:---|:---|:---|:---:|:---:|
| **Dual Mid-Frame · White Miata** | `f0` + `f31` + `f93` + `f123` + voice narration | 0-frame error · 35.96 / 39.18 dB endpoints · 32.89 / 38.45 dB mid-anchors | [HD MP4](https://everworld.games/media/omni-compose2va/miata_dual_midframe.mp4) | [HF MP4](https://huggingface.co/EverWorld/EverWorld-Omni-1.0/resolve/main/assets/compose2va/miata_dual_midframe.mp4) |
| **Dual Mid-Frame · Studio Hosts** | `f0` + `f31` + `f93` + `f123` + voice narration | Both interior cloche poses locked cleanly on frame with synced speech | [HD MP4](https://everworld.games/media/omni-compose2va/cloche_dual_midframe.mp4) | [HF MP4](https://huggingface.co/EverWorld/EverWorld-Omni-1.0/resolve/main/assets/compose2va/cloche_dual_midframe.mp4) |
| **Cutout Fix · Park + Black-BG Cat** | First + last park frames + pure-black cat cutout | Automatic cutout neutralization eliminates blackout (`1/6 -> 0/6`) | [HD MP4](https://everworld.games/media/omni-compose2va/park_cat_cutout_clean.mp4) | [HF MP4](https://huggingface.co/EverWorld/EverWorld-Omni-1.0/resolve/main/assets/compose2va/park_cat_cutout_clean.mp4) |
| **5-Condition Stress · Park Scene** | First + last + pink-turban man + cat cutout + voice | Complete scene lock across all 124 frames where H3 Ref2VA blacks out | [HD MP4](https://everworld.games/media/omni-compose2va/park_5cond_stress.mp4) | [HF MP4](https://huggingface.co/EverWorld/EverWorld-Omni-1.0/resolve/main/assets/compose2va/park_5cond_stress.mp4) |
| **3-Modality · Ruins + Motion + Voice** | First frame + squat-jump motion video + coach voice | `0.000` WER & `0.748` CAM++ with `<d>` dialogue tag + audio-first ref order | [HD MP4](https://everworld.games/media/omni-compose2va/ruins_3modality_coach.mp4) | [HF MP4](https://huggingface.co/EverWorld/EverWorld-Omni-1.0/resolve/main/assets/compose2va/ruins_3modality_coach.mp4) |

![Arbitrary mid-frame anchoring shift grid on Miata](https://huggingface.co/EverWorld/EverWorld-Omni-1.0/resolve/main/assets/compose2va/grid_midshift_miata.jpg)
*Arbitrary mid-frame anchoring (`m1_miata`): changing only the `--mid-frame` index (`31 -> 62 -> 93` and dual `31 + 93`) shifts the Miata's arrival to the exact target frame with 0-frame error while keeping `f0` and `f123` locked.*

![Solid-cutout background neutralization before vs after](https://huggingface.co/EverWorld/EverWorld-Omni-1.0/resolve/main/assets/compose2va/grid_cutout_neutralization.jpg)
*Solid-cutout neutralization (`b01`, seed 42): raw black-bg cutout (row 1) pastes a black card mid-shot; built-in SDK neutralization (row 3) removes blackout across all 6/6 seeds.*

![8-model 5-condition Compose2VA comparison](https://huggingface.co/EverWorld/EverWorld-Omni-1.0/resolve/main/assets/compose2va/grid_compare8_5cond.jpg)
*8-model 5-condition comparison (`b18`): EverWorld-Omni Base (row 1) locks the sunlit park and both subjects cleanly across all 124 frames, whereas MiniMax-H3 Ref2VA (row 4) suffers full-frame blackout at `f62`.*

<a id="compose2va-benchmark"></a>

### 8-Model Open-Source Compose2VA & Mid-Frame Comparison (688 Matched Runs)

Controlled comparison at `1344×768`, 124 frames (24 fps), `CFG=1` with identical per-seed target noise across 8 open-source H3-family checkpoints (240 mid-frame runs + 448 20-group Compose2VA runs):

| Model | Unified 33B? | Mid-Anchor PSNR (0-frame err) | 20-Group First / Last PSNR | Scene-Lock Outer PSNR | 8-Group Voice CAM++ | EN WER / ZH CER |
|:---|:---:|---:|---:|---:|---:|---:|
| **EverWorld-Omni-1.0 Base** (50 steps) | **1 ckpt · No LoRA** | **33.77 dB (#1)** | 25.91 / 22.19 | **15.12 dB** | 0.692 | 0.214 (`0.000` w/ `<d>`) / 0.079 |
| **EverWorld-Omni-1.0 Turbo** (6 steps) | **1 ckpt · No LoRA** | **33.60 dB (#2)** | **26.05 / 22.42 (#1)** | 14.16 dB | 0.701 | **0.000 / 0.000 (#1)** |
| MiniMax-H3 FL2VA (50 steps) | 2 ckpts split | 33.26 dB | 25.37 / 21.83 | 14.81 dB | 0.558 | 0.000 / 0.000 |
| MiniMax-H3 Ref2VA (50 steps) | 2 ckpts split | 32.92 dB | 24.56 / 22.09 | 11.98 dB (drift/blackout) | 0.709 | 0.237 / 0.079 (prompt bleed) |
| Pika H3 Flex FL2VA (6 steps) | 2 ckpts + 2 LoRAs | 32.68 dB | 25.80 / 22.18 | 15.61 dB | 0.471 | 0.000 / 0.000 |
| Pika H3 Flex Ref2VA (6 steps) | 2 ckpts + 2 LoRAs | 32.48 dB | 25.48 / 22.13 | 14.57 dB | 0.730 | 0.232 / 0.105 (prompt bleed) |
| HyperFlow-H3 FL2VA (8 steps) | 2 ckpts + 2 LoRAs | 32.45 dB | 25.42 / 22.03 | 15.39 dB | 0.500 | 0.000 / 0.000 |
| HyperFlow-H3 Ref2VA (8 steps) | 2 ckpts + 2 LoRAs | 31.42 dB | 24.20 / 21.66 | 13.60 dB | 0.679 | 0.141 / 0.105 |

**Clear advantage over open-source baselines:** Every baseline splits keyframes (`FL2VA`) and references (`Ref2VA`) across two 33B models (plus extra LoRAs for Pika/HyperFlow), forcing a trade-off between weak voice fidelity (`FL2VA` CAM++ 0.47–0.56) or scene drift / blackout / prompt-bleeding speech (`Ref2VA` outer PSNR 11.98 dB, WER 0.14–0.24). **EverWorld-Omni-1.0 unifies all modes in a single 33B checkpoint**, ranking **#1/#2 on mid-frame anchoring**, eliminating cutout blackout (`0/6`), and achieving `0.000` WER / `0.748` CAM++ on 3-modality stress.

```bash
# Try full Compose2VA with mid-frame anchors + cutout neutralization + voice audio (no new weights needed)
everworld-omni --variant base --cpu-offload \
  --first-frame start.png --mid-frame 31:beat1.png --mid-frame 93:beat2.png --last-frame end.png \
  --ref audio:voice.wav --ref image:character_cutout.png \
  --prompt "<Picture 1> opens the shot as <Picture 3> steps into the scene and says, <d>[English] Keep your balance steady.</d>" \
  --seed 42 --duration 5 --width 1344 --height 768 --out compose2va_demo.mp4
```

<a id="compose2va"></a>

## Try Compose2VA with the two portraits

**Two portraits, one shot.** Use her close-up as the opening frame and a separate photo to cast the man who steps into view as the camera pulls back.

[First frame](https://huggingface.co/datasets/zxhhhhhh/MultiRef-Compass/resolve/fd20c0ce439399d8dd0e2fbd6fff9ab0cdda9b7d/images/board2/MultiOmni-board2-002/image_1.jpg) · [Character reference](https://huggingface.co/datasets/zxhhhhhh/MultiRef-Compass/resolve/fd20c0ce439399d8dd0e2fbd6fff9ab0cdda9b7d/images/board1/MultiOmni-board1-001/image_1.png) · [Full prompt](https://huggingface.co/EverWorld/EverWorld-Omni-1.0/resolve/main/assets/compose2va/portraits.txt) · [Generated still · 6-step Turbo](https://huggingface.co/EverWorld/EverWorld-Omni-1.0/resolve/main/assets/compose2va/portraits.webp)

Input images adapted from [MultiRef-Compass](https://huggingface.co/datasets/zxhhhhhh/MultiRef-Compass) (2-002, 1-001; [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)).

After [installing the latest SDK](#quickstart), run this in an empty directory. The first frame is `<Picture 1>` and the guest is `<Picture 2>`. Passing `--first-frame` and `--ref` together selects `COMPOSED2VA` automatically.

```bash
images=https://huggingface.co/datasets/zxhhhhhh/MultiRef-Compass/resolve/fd20c0ce439399d8dd0e2fbd6fff9ab0cdda9b7d/images
curl -fL "$images/board2/MultiOmni-board2-002/image_1.jpg" -o opening.jpg
curl -fL "$images/board1/MultiOmni-board1-001/image_1.png" -o guest.png
curl -fL "https://huggingface.co/EverWorld/EverWorld-Omni-1.0/resolve/main/assets/compose2va/portraits.txt" -o portraits.txt
everworld-omni --variant turbo --cpu-offload \
  --first-frame opening.jpg --ref image:guest.png \
  --prompt "$(cat portraits.txt)" --seed 42 --duration 5 \
  --width 1344 --height 768 --out portraits.mp4
```

The inputs and seed match the Turbo still; results can vary by runtime. Add `--last-frame end.png` to set the ending too: the last frame becomes `<Picture 2>` and the guest moves to `<Picture 3>` in your prompt. For a portrait and a voice reference alone, use `--first-frame portrait.png --ref audio:voice.wav` with audio you have permission to use.

**ComfyUI** · Add `MiniMaxH3AddGuide` after `MiniMaxH3ReferenceToVideo` in the Ref2VA starter graph. [Graph instructions](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI#try-compose2va) · [Setup guide](docs/COMFYUI.md)

<a id="abstract"></a>

## Abstract

**EverWorld-Omni-1.0** is our first step in scaling video generation toward an open, real-time interactive world model. We fine-tuned a single 33B transformer from MiniMax-H3 to generate 24 fps video and synchronized 32 kHz stereo audio from text, keyframes or multimodal references. **Compose2VA** (`COMPOSED2VA` in the SDK) lets the same model use keyframes and independent references together in one request — including first-frame animation with standalone voice audio conditioning. The benchmarks below evaluate reference generation, not Compose2VA.

In our [MultiRef-Compass](#multiref) B1–B3 comparison, 50-step Base ranked **first among four open models and third overall** across 8 models. It outscored MiniMax-H3 Ref2VA on **9 of 13 metrics** across 300 matched cases.

We independently evaluated three models at **768P** on all **813 [OmniVBench](#omnivbench) cases** using the official scoring rules. Base scored **71.79** overall, **1.36 points** ahead of MiniMax-H3 under the same conditions, and led five of seven task families.

**Six-step Turbo** scored **70.52** overall, retaining **98.2%** of the 50-step Base score. Its video quality score of **44.52** was the highest of the three.

<details>
<summary><b>Contents</b></summary>

- [Compose2VA](#compose2va) · [Abstract](#abstract) · [News](#news) · [Model highlights](#highlights)
- [Models and weights](#weights) · [Architecture](#h3-comparison) · [MultiRef-Compass](#multiref) · [OmniVBench](#omnivbench) · [Synchronized audio](#audio)
- [Quick start](#quickstart) · [ComfyUI](docs/COMFYUI.md) · [VRAM and speed](docs/VRAM_BENCHMARK.md) · [Showcase](#showcase)
- [Roadmap](#roadmap) · [Open-source plan](#plan) · [Community](#community) · [Acknowledgements](#acknowledgements) · [Star history](#star-history) · [Territory and licence](#scope-and-license)

</details>

<a id="news"></a>

## News

- **2026-12-27** · [Unlocked full Compose2VA](#compose2va-unlock) on the existing released 33B Base & Turbo weights (no weight re-download): added arbitrary interior mid-frame anchoring (`--mid-frame`), automatic solid-cutout background neutralization (`1/6 -> 0/6` blackout), Gradio Studio controls, five HD demo showcases, and an 8-model open-source comparison (688 matched runs). Try it and share feedback!
- **2026-12-25** · [Compose2VA](#compose2va) combines `first_frame` / `last_frame` keyframes with image, video and audio references (including keyframe + standalone audio voice reference) in the SDK, CLI and Gradio Studio on the same 33B Base and Turbo weights. Try the two-portrait shot with the original images and prompt.
- **2026-12-25** · Published the [Synchronized Audio report](docs/AUDIO.md) covering all six MultiRef-Compass audio metrics (Base & Turbo), VA20 I2VA audio evaluation, audio prompting and roadmap.
- **2026-12-25** · Published the [OmniVBench 768P report](docs/OMNIVBENCH.md) covering 813 cases, seven families and 18 tasks.
- **2026-12-25** · [Turbo R5](docs/MULTIREF_TURBO.md) finished within 0.0008 points of Base on the nine-metric judge average across 300 matched cases.

<details>
<summary>Earlier releases</summary>

- **2026-12-24** · Released [six-step Turbo](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-Turbo), [ComfyUI weights and four workflows](docs/COMFYUI.md), [VRAM measurements](docs/VRAM_BENCHMARK.md) and [LoRA recipes](docs/LORA_TRAINING.md).
- **2026-12-23** · Released the inference SDK and [50-step Base weights](https://huggingface.co/EverWorld/EverWorld-Omni-1.0).
- **2026-12-21** · Launched the [EverWorld-Omni project page](https://everworld.games/en/omni/).
- **2026-12-09** · EverWorld 1.0 (1.5B) led overall and in interaction among six models up to 2B on [WBench Navi](https://everworld.games/en/#wbench).

</details>

<a id="highlights"></a>

## Model highlights

- **[Compose2VA](#compose2va) combines keyframes and references.** Set the opening frame or both endpoints. Add a cast photo, motion clip or standalone voice reference in the same request.
- **Four core modes, one model.** Start from text, animate a still, connect keyframes, or combine image, video and audio references. [Compare architectures](#h3-comparison)
- **Synchronized 32 kHz stereo sound.** Generate dialogue, action sounds and ambience alongside the picture; Base leads the field on sound-source correctness (`SC` **4.9798**) and speech accuracy (`SCA` **4.8861**), while 6-step Turbo leads both Base and H3 on audio quality (`ATQ` **7.4923**) and lip sync (`SLS` **4.2895**). [Audio report](docs/AUDIO.md) · [Watch examples](#showcase)
- **Six-step generation.** Turbo delivered a **7.24× speedup** over Base across 300 matched Ref2VA cases on two GPUs with cached inputs. [See timing details](docs/VRAM_BENCHMARK.md)


<a id="weights"></a>

## Models and weights

For a first render, start with [6-step Turbo in ComfyUI](docs/COMFYUI.md). Existing H3 users keep their encoder and both VAEs and need just one Omni file to replace FL2VA and Ref2VA. On a fresh install, plan for about 49.5 GiB on disk for Turbo INT8 and the three shared files, or 134 GiB for a Diffusers checkpoint and its [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) components. Allow extra cache space. These are not VRAM estimates.

| Model | Parameters | Input → Output | Status |
|:---|:---|:---|:---|
| **[EverWorld-Omni-1.0](https://huggingface.co/EverWorld/EverWorld-Omni-1.0)**<br><sub>50-step Base · unified backbone</sub> | 33B dense<br><sub>15 shards · 61.73 GiB</sub> | Compose2VA + text / first frame / keyframe pair / references<br>→ 24 fps video + 32 kHz stereo | **Weights public**<br><sub>Open download</sub> |
| **[EverWorld-Omni-1.0-Turbo](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-Turbo)**<br><sub>6 steps · R5 step 60 EMA</sub> | 33B dense<br><sub>15 shards · 61.73 GiB</sub> | Compose2VA and all four core modes<br>→ 6-step renoise sampling, no extra LoRA | **Available**<br><sub>[300-case report](docs/MULTIREF_TURBO.md)</sub> |
| **[EverWorld-Omni-1.0-ComfyUI](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI)**<br><sub>ComfyUI single-file · `bf16` / `fp8_scaled` / `int8_convrot`</sub> | Base & Turbo<br><sub>31.67 / 31.70 / 61.73 GiB</sub> | One file for FL2VA, Ref2VA &amp; Compose2VA<br>→ 4 starter workflow JSONs included | **Weights public**<br><sub>See [ComfyUI Guide](docs/COMFYUI.md)</sub> |
| **EverWorld-Omni-PE-1.0**<br><sub>prompt engineering model · optional front end</sub> | 35B-A3B MoE<br><sub>3B active per token</sub> | Short instruction (EN/ZH) + image / video / audio<br>→ Director-IR shared by Base and Turbo | Training in progress<br><sub>Any compatible VLM can rewrite prompts today</sub> |

For automatic downloads, go straight to the [quickstart](#quickstart). The optional commands below run from the SDK checkout after installation and skip showcase media. Offline inference also requires the [shared components](docs/WEIGHTS.md#offline) and `--variant turbo --model-id "$OMNI_TURBO"`. For HTTP 429, wait for the indicated time and resume in the same directory. You can also sign in with `hf auth login`.

```bash
export OMNI_TURBO="$HOME/models/EverWorld-Omni-1.0-Turbo"
hf download EverWorld/EverWorld-Omni-1.0-Turbo --exclude 'assets/*' --local-dir "$OMNI_TURBO"
python scripts/verify_weights.py "$OMNI_TURBO"
```

`verify_weights.py` checks configuration, routing, names, headers, precision and manifest coverage. Add `--sha256` to read all 66,280,504,248 bytes and compare every shard against its checksum.

[ComfyUI single-file & 4 workflows](docs/COMFYUI.md)　·　[VRAM & speed table](docs/VRAM_BENCHMARK.md)　·　[SHA-256 manifest](docs/SHA256SUMS)　·　[Shard layout](docs/WEIGHTS.md)　·　[Conversion notes](docs/TECHNICAL_NOTES.md)



<a id="h3-comparison"></a>

## How Omni combines keyframes and references

**One 33B transformer handles both inputs — and unlocks zero-shot Compose2VA.** Original [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) splits generation across two separate 33B checkpoints (`FL2VA` for text and keyframes, `Ref2VA` for multimodal references), making simultaneous keyframe + reference conditioning impossible within one backbone. Because Omni unifies all four tasks inside one shared 33B transformer and one packed 3D RoPE sequence, it not only beats dedicated H3 Ref2VA on multi-reference benchmarks, it also supports **combining keyframes with image, video and audio references in a single request (`COMPOSED2VA`) zero-shot** — including locking an opening frame while cloning a target voice from a standalone audio reference (in our 768P zero-shot probe across Base and Turbo, keyframe PSNR stayed within ±0.2 dB of pure I2VA/FL2VA, reference identity reached 0.88 ArcFace with clean two-person separation, and first-frame + audio-only voiceprint similarity jumped from 0.27 to 0.73 CAM++ with 0% WER).

<img src="https://github.com/user-attachments/assets/e2774d21-3330-4aec-9746-6d2cb82eeeeb" alt="Architecture comparison: EverWorld-Omni-1.0 routes text, first frame, first + last frames and references to one 33B transformer; MiniMax-H3 uses FL2VA for the first three and Ref2VA for references" width="900">

| Model | Generators | Text | First frame | First + last | References | Keyframes + refs (`COMPOSED2VA`) | Extra LoRAs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **EverWorld-Omni-1.0** | **1** | Omni | Omni | Omni | Omni | **Omni (zero-shot)** | None |
| [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | — | None |
| [Pika H3 Flex](https://huggingface.co/Pika-Labs/Pika-H3-Flex) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | — | 2 task-specific |
| [HyperFlow for MiniMax-H3](https://github.com/Video-Rebirth/hyperflow) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | — | 1 shared |
| [HyperFlow H3 Flash (INT8)](https://huggingface.co/VideoRebirthAI/hyperflow-h3-flash) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | — | None |

*Generator counts cover the distinct Transformer checkpoints needed for all four modes. We count LoRAs separately and exclude text encoders and VAEs.*

Pika H3 Flex pairs each generator with its own six-step LoRA. HyperFlow shares one eight-step LoRA across both generators. HyperFlow H3 Flash is a separate compressed release. We show its INT8 version, which supports image, video and audio references. We include Pika and HyperFlow in the architecture comparison only. Comparable B1–B3 results were unavailable. [VA20 I2VA evaluation](docs/REGRESSION.md)



<a id="multiref"></a>

## MultiRef-Compass · Multi-reference generation

**First among open models and third overall in our MultiRef-Compass multi-reference comparison.** Only Seedance 2.0 and Gemini-Omni rank higher. Across 13 metrics, Omni ranks ahead of Kling 3.0, HappyHouse 1.1, MiniMax-H3, Wan 2.7 and Vidu Q3-Mix.

![Overall · Mean rank across 13 metrics, lower is better](https://github.com/user-attachments/assets/f2824d21-35e0-4bb7-8ffb-da6383101b77)

<details>
<summary>Overall rankings in text</summary>

| Rank | Model | Mean rank ↓ |
| --- | ---: | ---: |
| 1 | Seedance 2.0 | 2.69 |
| 2 | Gemini-Omni | 3.62 |
| **3** | **EverWorld-Omni-1.0** | **3.69** |
| 4 | Kling 3.0 | 4.38 |
| 5 | HappyHouse 1.1 | 4.46 |
| 6 | MiniMax-H3 Ref2VA | 4.69 |
| 7 | Wan 2.7 | 6.15 |
| 8 | Vidu Q3-Mix | 6.77 |

</details>

Omni completed **300/300** generations. Using the two-decimal values above, the gap between Omni (3.69) and second-place Gemini-Omni (3.62) is **0.07** in mean rank. That difference alone tells us neither the size of a quality gap nor its statistical significance.

### First among open models in MultiRef-Compass multi-reference comparison

Across the seven video metrics shared by all four open models, **Omni leads with a mean rank of 1.43**, followed by MiniMax-H3 Ref2VA, SkyReels-V3 and Wan2.1-VACE.

![Open models · Mean rank across 7 shared video metrics, lower is better](https://github.com/user-attachments/assets/0745a2a4-0a22-455a-bac0-3f5a568025b6)

<details>
<summary>Open model rankings in text</summary>

| Rank | Model | Mean rank ↓ |
| --- | ---: | ---: |
| **1** | **EverWorld-Omni-1.0** | **1.43** |
| 2 | MiniMax-H3 Ref2VA | 1.71 |
| 3 | SkyReels-V3 | 2.86 |
| 4 | Wan2.1-VACE | 4.00 |

</details>

### Beyond MiniMax-H3 · Ahead on 9 of 13 metrics

Across 300 matched pairs, **Omni scored higher on video technical quality (VTQ) in 203 cases**. Original H3 Ref2VA scored higher in 97, with 0 ties. Their overall ranks were 3 and 6, respectively. The paired 95% confidence intervals for gains in video technical quality and sound source correctness were above zero.

| Character binding (BC) | Sound source correctness (SC) | Speech content accuracy (SCA) |
|---|---|---|
| **4.9300** · Does the right character perform the action? | **4.9798** · Does the sound come from the right source? | **4.8861** · Do the spoken words match the script? |

| Model | Cases | Overall | Video quality | Entity fidelity | Binding | Sound source | Speech accuracy |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Seedance 2.0 | 282/300 | 1 | **0.2225** | **0.6104** | 4.6360 | 4.8492 | 4.7850 |
| **EverWorld-Omni-1.0** | 300/300 | 3 | 0.2141 | 0.6024 | **4.9300** | **4.9798** | **4.8861** |
| MiniMax-H3 Ref | 300/300 | 6 | 0.2027 | 0.5997 | 4.9044 | 4.7055 | 4.8762 |

Seedance 2.0 leads these three models in video quality and entity fidelity. Omni scores higher on 5 metrics than the published Seedance 2.0 results.

<details>
<summary><b>How we ranked the models</b></summary>

We combined eight entries from [MultiRef-Compass Tables 2 and 3](https://arxiv.org/html/2607.14189v1) with local results for Omni and H3. We ranked every available score per metric and averaged the 13 ranks for complete entries. Two video-only models lack audio scores. We reranked the four open models on their shared metrics. Both comparisons include this release. Sample counts and review procedures vary, so the results apply only to the multi-reference comparisons shown here.

</details>

[All 13 scores and paired confidence intervals](docs/MULTIREF.md) · [Download Base CSV](pages/data/multiref.csv)

### Ref2VA · 6-step Turbo · 7.24× faster generation

Across **300 Ref2VA cases** on MultiRef-Compass B1–B3, **R5 step 60 EMA** averaged **4.5406/5** on nine judge metrics, just **0.0008** behind 50-step Base at **4.5414/5**. MiniMax-H3 Ref scored 4.4941/5.

Mean generation time for a 10.125-second clip at 1344 × 768 fell from **811.0 s** to **112.1 s**, an **86.2%** reduction. Both runs used two GPUs per clip and cached conditioning. Timing includes denoising and audio/video decoding, excluding model loading, input encoding and file output. [Timing method and breakdown](docs/VRAM_BENCHMARK.md)

**Turbo leads both Base and H3 in video technical quality, audio technical quality and lip sync.** Base leads Turbo in entity fidelity and binding correctness. For the other eight metrics, the paired intervals against Base include zero.

| Metric | Turbo | Base | H3 Ref | Pairs | Δ vs Base (95% CI) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Video technical quality (`VTQ`) | **0.2189** | 0.2141 | 0.2027 | 300 | **+0.0047** [+0.0028, +0.0067] |
| Audio technical quality (`ATQ`) | **7.4923** | 7.4222 | 7.4254 | 300 | **+0.0701** [+0.0276, +0.1134] |
| Lip synchronization (`SLS`) | **4.2895** | 4.1659 | 4.0723 | 103 | **+0.2073** [+0.0738, +0.3439] |
| Entity fidelity (`EF`) | **0.5906** | 0.6024 | 0.5997 | 287 | **-0.0139** [-0.0223, -0.0054] |
| Binding correctness (`BC`) | **4.8678** | 4.9300 | 4.9044 | 300 | **-0.0622** [-0.1067, -0.0200] |
| Detail preservation (`DP`) | **4.3261** | 4.3196 | 4.2324 | 300 | +0.0065 [-0.1226, +0.1376] |
| Anatomy and physics (`AQ`) | **3.6258** | 3.7333 | 3.7500 | 300 | -0.1075 [-0.2175, +0.0000] |
| Event–sound match (`ESM`) | **4.4079** | 4.2667 | 4.2417 | 204 | +0.1471 [-0.0147, +0.3137] |
| Sound source correctness (`SC`) | **4.9397** | 4.9798 | 4.7055 | 197 | -0.0406 [-0.1218, +0.0406] |
| Visual instruction following (`VT`) | **4.5652** | 4.5617 | 4.5747 | 294 | +0.0035 [-0.0756, +0.0843] |
| Audio instruction following (`AT`) | **4.5266** | 4.4444 | 4.3527 | 207 | +0.0821 [-0.0773, +0.2415] |
| Speech content accuracy (`SCA`) | **4.9010** | 4.8861 | 4.8762 | 202 | +0.0149 [-0.0198, +0.0693] |
| Temporal ordering (`TO`) | **4.7054** | 4.7511 | 4.8097 | 215 | -0.0465 [-0.1581, +0.0651] |

Pairs and deltas use Base as the comparator. Means cover each model’s eligible cases. Deltas use only their intersection. Bold deltas have a 95% confidence interval that excludes zero.

[Full results and methodology](docs/MULTIREF_TURBO.md) · [Download CSV](pages/data/multiref_turbo.csv) · [Download JSON](pages/data/multiref_turbo.json)



<a id="omnivbench"></a>

## OmniVBench · 768P reference-to-video generation

**Base scored 71.79 overall, 1.36 points above MiniMax-H3 in the same run.** The largest gains were in motion (+3.41) and style (+2.95). Six-step Turbo led the three models on video quality at **44.52**.

All three models generated at **1344 × 768 (768P)**. The 813 cases, 18 tasks, seven families and scoring rules match the [official OmniVBench protocol](https://wxliii.github.io/OmniVBench/benchmark.html). EverWorld ran this comparison independently.

| Model | Steps | Overall | RF | IR | VQ |
| --- | ---: | ---: | ---: | ---: | ---: |
| EverWorld-Omni-1.0 Base | 50 | **71.79** | **77.82** | **93.46** | 44.09 |
| EverWorld-Omni-1.0-Turbo | 6 | 70.52 | 74.50 | 92.54 | **44.52** |
| MiniMax-H3 Ref2VA | 50 | 70.43 | 74.10 | 93.34 | 43.86 |

RF measures reference fidelity, IR instruction realization and VQ video quality. The judge filtered one Turbo case for RF and IR (812 each). All other scores use 813 cases.

[All seven families, 18 tasks and methods](docs/OMNIVBENCH.md) · [Download CSV](pages/data/omnivbench.csv) · [Download JSON](pages/data/omnivbench.json)


<a id="audio"></a>

## Synchronized audio · Evaluation and progress

**Joint 32 kHz stereo sound across all four modes.** Omni denoises audio latents alongside video inside the same 33B transformer (`audio_scheduler` shift 3, video shift 12) and pairs it with `caption_v4` inline audio–action binding, silent-listener rules and audio/AV reference inputs (`--ref audio:` / `--ref av:`).

- **MultiRef-Compass B1–B3 (6 audio metrics, 300 cases):** 50-step Base ties Seedance 2.0 at a **3.33** descriptive mean rank across all 8 audio-capable models, ranking **#1** on sound source correctness (`SC` **4.9798**) and speech accuracy (`SCA` **4.8861**) and **#2** on lip sync (`SLS` **4.1659**). Six-step Turbo R5 outscores MiniMax-H3 Ref on **all 6 audio metrics** and leads both Base and H3 with paired 95% CIs above zero on **`ATQ` (7.4923)** and **`SLS` (4.2895)**.
- **VA20 I2VA evaluation:** Across 20 VABench I2VA cases (separate encoding pipelines), Omni leads MiniMax-H3 on 8 of 11 metrics including text–audio CLAP (**0.4486** vs 0.3773) and audio QA (**0.7900** vs 0.6775), while H3 leads on AudioBox aesthetics (`3.6902` vs `3.6780`) and mean AV offset (`0.625 s` vs `0.735 s`).

| Audio metric (MultiRef-Compass) | Turbo (6 steps) | Base (50 steps) | H3 Ref (50 steps) | Turbo vs H3 Δ (95% CI) |
| --- | ---: | ---: | ---: | ---: |
| Audio technical quality (`ATQ`) | **7.4923** | 7.4222 | 7.4254 | **+0.0669** [+0.0083, +0.1252] |
| Lip synchronization (`SLS`) | **4.2895** | 4.1659 | 4.0723 | **+0.2267** [+0.0302, +0.4242] |
| Event–sound match (`ESM`) | **4.4079** | 4.2667 | 4.2417 | +0.1429 [-0.0635, +0.3439] |
| Sound source correctness (`SC`) | 4.9397 | **4.9798** | 4.7055 | **+0.2699** [+0.1350, +0.4294] |
| Audio instruction following (`AT`) | **4.5266** | 4.4444 | 4.3527 | +0.1739 [+0.0000, +0.3478] |
| Speech content accuracy (`SCA`) | **4.9010** | 4.8861 | 4.8762 | +0.0248 [-0.0149, +0.0792] |

[Full audio report, architecture and roadmap](docs/AUDIO.md) · [VA20 evaluation](docs/REGRESSION.md) · [Download VA20 CSV](pages/data/vabench.csv)


<a id="quickstart"></a>

## Quickstart

For ComfyUI, download the [text-to-video workflow JSON](comfyui/workflows/everworld_omni_t2va.json) and follow the [setup guide](docs/COMFYUI.md).

For the CLI, install Python 3.10+, Git, FFmpeg with H.264 encoding and matching CUDA builds of PyTorch, torchvision and torchaudio. The first run also downloads the shared H3 components. For GPUs that cannot fit the BF16 transformer, start with the quantized ComfyUI path.

```bash
git clone https://github.com/everworld-games/EverWorld-Omni.git
cd EverWorld-Omni
python -m pip install -e .
ffmpeg -version
everworld-omni --variant turbo --cpu-offload \
  --prompt "A ceramic cup lands on a wooden table with a soft clink. Rain taps the window." \
  --duration 5 --width 768 --height 448 --seed 42 --out "$HOME/omni-outputs/rain_turbo.mp4"
```

Turbo uses six steps. Switch to `--variant base` for the separate 50-step checkpoint. [Offline setup](docs/WEIGHTS.md#offline) reuses downloaded components. Keyframes and multimodal references are **not** mutually exclusive — combine them freely in `COMPOSED2VA` requests. The SDK accepts targets of 5–15 seconds; five seconds aligns to 124 frames and ten to 243.

| Mode | Starting point | Add to the command |
|---|---|---|
| **COMPOSED2VA** | **Keyframes + references** | `--first-frame opening.jpg --ref image:guest.png` |
| **COMPOSED2VA (voice)** | **First frame + standalone audio** | `--first-frame portrait.png --ref audio:voice.wav` |
| T2VA | Text | No extra arguments |
| I2VA | First frame | `--first-frame start.png` |
| FL2VA | First and last frames | `--first-frame start.png --last-frame end.png` |
| REF2VA | Ordered references | `--ref image:cast.png --ref audio:voice.wav` |

For REF2VA and COMPOSED2VA, follow the [prompt format](docs/TECHNICAL_NOTES.md) (in COMPOSED2VA, keyframes occupy `<Picture 1>` / `<Picture 2>` and image references continue numbering after them; for dense multi-reference + paired-keyframe combinations, 50-step Base is recommended). To open the local interface, run the following command.

```bash
python -m pip install -e ".[ui]"
python app.py --variant turbo --cpu-offload --output-dir "$HOME/omni-outputs"
```

<details>
<summary><b>All options</b></summary>

**Command line `everworld-omni`**

| Argument | Default | Description |
|:---|:---|:---|
| `--prompt` | required | Prompt in English or Chinese, or a prepared H3 prompt |
| `--out` | required | Output MP4 path |
| `--model-id` | by variant | Hugging Face repo id or local directory matching `--variant` |
| `--base-components` | `MiniMaxAI/MiniMax-H3` | Repo or local directory for the shared encoders and VAEs |
| `--variant` | `base` | Model variant: `base` (50-step) or `turbo` (6-step) |
| `--duration` | `10.0` | Target length in seconds, 5 to 15 |
| `--height` · `--width` | model default | Output size in pixels |
| `--first-frame` | — | First keyframe image (I2VA, FL2VA, or combined with `--ref` in COMPOSED2VA) |
| `--last-frame` | — | Last keyframe image (FL2VA, or combined with `--ref` in COMPOSED2VA) |
| `--ref` | — | Reference media, repeatable, in prompt order; can be combined with `--first-frame`/`--last-frame`; prefix `image:` `video:` `av:` or `audio:`, otherwise the extension decides |
| `--steps` | `50` / `6` | Sampling steps (defaults to 50 for `base`, 6 for `turbo`) |
| `--seed` | `42` | Random seed |
| `--cpu-offload` | off | Offload whole components; the full 33B transformer must still fit on the GPU |
| `--save-prompt` | — | File for the prompt actually sent to the model |
| `--director-model` | — | Opt in to prompt rewriting with a separately provided model |
| `--director-backend` | `local` | `local` (Transformers) or `api` (OpenAI-compatible) |
| `--director-api-base` | `$OPENAI_BASE_URL` | Endpoint for the `api` backend, `http://127.0.0.1:8000/v1` when unset |
| `--director-api-key` | `$OPENAI_API_KEY` | Key for the `api` backend |
| `--no-director` | off | Pass the prompt verbatim even when `--director-model` is set |

**Local interface `app.py`**

| Argument | Default | Description |
|:---|:---|:---|
| `--output-dir` | required | Directory for generated MP4 files |
| `--base-model` | `EverWorld/EverWorld-Omni-1.0` | 50-step Base repo or local directory |
| `--turbo-model` | `EverWorld/EverWorld-Omni-1.0-Turbo` | 6-step Turbo repo or local directory |
| `--variant` | `base` | Initial UI variant (`base` or `turbo`) |
| `--host` | `127.0.0.1` | Interface address |
| `--port` | `7860` | Interface port |

`--base-components`, `--director-model`, `--director-backend` and `--cpu-offload` behave as on the command line.


</details>

<a id="showcase"></a>

## Showcase

Eight matched comparisons across three input modes. Both models start from the same inputs, original prompt and seed, then rewrite it separately. **Omni** on the left, original **MiniMax-H3** on the right. Clip scores are out of 5. [Play all 14 full comparisons on the project page](https://everworld.games/en/omni/#showcase)

| Mode | Case | What to look for | Clip score · Omni / H3 |
|:---|:---|:---|:---|
| Ref2VA | [Velvet on stage](#velvet) | A new costume for the same character | Visual instruction following **5.00** / 2.67 |
| Ref2VA | [Rehearsal](#laces) | Precise direction for each character | Visual instruction following **4.10** / 2.60 |
| Ref2VA | [Underwater shutter](#reef) | Fine details survive the close-up | Detail preservation **5.00** / 4.00 |
| Ref2VA | [Hologram](#orbit) | A gesture brings the display to life | Visual instruction following **5.00** / 2.67 |
| I2VA | [Kiln fire](#kiln) | A slow pullback reveals the potter’s workshop | Visual QA score **1.00** / 0.80 |
| I2VA | [Empty court](#court) | The bounce recedes with the ball | First-to-last level drop · dB **27.9** / 4.8 |
| T2VA | [Storm front](#storm) | A lone figure gives the storm its scale | — |
| T2VA | [Whales overhead](#whales) | A whale call rises above the score | — |


### Ref2VA　Multi-reference

One set of references fixes the characters, objects and setting.

<a id="velvet"></a>

**Velvet on stage　·　A new costume for the same character**

[![Velvet on stage · Omni / MiniMax-H3 · A new costume for the same character](https://github.com/user-attachments/assets/7027b7a4-7f89-48a4-868d-1f996c2f9216)](pages/assets/comparison/velvet.mp4)

Omni swaps the mushroom hat and green cape for dark velvet. The kitten keeps its orange and white markings as it turns from profile to close-up.

<sub>`4.00 s` Profile　`9.08 s` Scroll reveal　·　[Play the dual-view clip](pages/assets/comparison/velvet.mp4)　·　[Stills](pages/assets/comparison/velvet.jpg)</sub>

<details>
<summary>Prompt and what to compare</summary>

Pause at the scroll reveal. Omni matches the hat to the velvet coat, while H3 keeps the mushroom hat from the references.

> `@Image1 wears a gothic velvet coat with dark metal accessories and a matching hat`

<p lang="en"><code>@Image1, @Image2, and @Image3 show the same person. @Image1; Scene 1: A wide establishing shot in a toy animation style. A fairy-tale strings track supports the setting. @Image1 stands in the backstage of a small theater, framed by heavy, draped velvet curtains. @Image1 wears a gothic velvet coat with dark metal accessories and a matching hat, maintaining a forward-facing posture with a neutral, curious expression. Scene 2: A medium shot. @Image2 slowly rotates to the left, peering into the dim theater wings with a side-facing posture. The dark metal buttons and a pendant catch the faint stage light. Scene 3: A close-up shot. @Image3 briskly turns back to face forward, shifting to an expression of calm determination. Detailed dark metal earrings and a brooch are visible on the velvet attire. Scene 4: A final holding shot. @Image1 reveals a small ornate scroll, holding it firmly. @Image1 maintains a stable, poised stance against the velvet backdrop, looking directly ahead with a subtle, confident smile.</code></p>

</details>

<a id="laces"></a>

**Rehearsal　·　Precise direction for each character**

[![Rehearsal · Omni / MiniMax-H3 · Precise direction for each character](https://github.com/user-attachments/assets/55eb6ce8-5cf1-40c3-81de-1cf896626696)](pages/assets/comparison/laces.mp4)

Omni gives the woman in image 2 the requested mint jacket and white pants, keeps her patterned scarf and has her kneel to tie the other dancer’s shoe.

<sub>`4.04 s` Outfit　`4.68 s` Heel　`8.88 s` Laces　·　[Play the dual-view clip](pages/assets/comparison/laces.mp4)　·　[Stills](pages/assets/comparison/laces.jpg)</sub>

<details>
<summary>Prompt and what to compare</summary>

At four seconds, the woman in H3 still wears black. In Omni, the close-up then follows her hands as she adjusts the heel and tightens the yellow laces.

> `@Image2, wearing a mint-green jacket and white pants, kneels down to adjust the fit of @Image3.`

<p lang="en"><code>@Image1 is one subject, @Image2 is another subject, and @Image3 is the object. In a large industrial rehearsal room with raw architectural details and work lights, @Image1 slides one foot into @Image3. An ambient music track supports the setting. @Image2, wearing a mint-green jacket and white pants, kneels down to adjust the fit of @Image3. The sound of footsteps accompanies the action. @Image2 pulls the back of @Image3 into place and then tightens @Image3 firmly, with the focused lighting of the rehearsal space highlighting the action throughout the sequence.</code></p>

</details>

<a id="reef"></a>

**Underwater shutter　·　Fine details survive the close-up**

[![Underwater shutter · Omni / MiniMax-H3 · Fine details survive the close-up](https://github.com/user-attachments/assets/5120fcda-2342-4468-8bf4-603840f25590)](pages/assets/comparison/reef.mp4)

Omni brings the character, camera and reef together from three images. Even as the camera covers the character’s face, the ear flaps and green scarf remain visible.

<sub>`2.50 s` Wide shot　`7.33 s` Close-up　·　[Play the dual-view clip](pages/assets/comparison/reef.mp4)　·　[Stills](pages/assets/comparison/reef.jpg)</sub>

<details>
<summary>Prompt and what to compare</summary>

Compare the close-up with image 1. Omni retains the hat and scarf. H3 reveals round ears and drops both accessories.

> `@Image1 holds @Image2, raises @Image2 to eye level, adjusts the ring on @Image2`

<p lang="en"><code>@Image1 is the person, @Image2 is the object, and @Image3 is the background. In a cartoon style, @Image1, who is @Image1, is exploring @Image3&#39;s underwater coral reef. @Image1 wears a purple adventure vest with orange trim and rounded boots. As the sequence continues, @Image1 says, &#34;This place makes the moment feel real&#34;. @Image1 holds @Image2, raises @Image2 to eye level, adjusts the ring on @Image2, and presses the button on @Image2 to capture the surroundings.</code></p>

</details>

<a id="orbit"></a>

**Hologram　·　A gesture brings the display to life**

![Hologram · Omni / MiniMax-H3 · A gesture brings the display to life](https://github.com/user-attachments/assets/abe72b92-ff4b-49bb-8109-f7f356648980)

Both astronauts raise a hand. Eight seconds in, a cyan hologram lights up beside the fingertips in Omni. In H3, the hand moves through empty air.

<sub>`7.62 s` The gesture　`8.75 s` Display on　·　[Play on the project page](https://everworld.games/en/omni/#showcase)</sub>

<details>
<summary>Prompt and what to compare</summary>

Compare the two moments. None of the three references shows a display. The instruction to adjust it comes in the final sentence.

> The astronaut reacts to new data, pauses, makes a small hand gesture to adjust a holographic interface, then turns and holds still.

<p lang="en"><code>@Image1, @Image2, and @Image3 show the same person. In a polished sci-fi animation style, @Image1&#39;s @Image1 begins with a neutral gaze. A pulsing sci-fi synth music track supports the setting. @Image2&#39;s @Image1 slowly tilts the head, scanning the horizon with focused intensity. Upon checking a display, @Image3&#39;s @Image1 shows a warm, wide smile. Suddenly, the expression shifts to surprise as if reacting to a new data readout. @Image1&#39;s @Image1 maintains an alert posture while glancing across the space ahead. During the remaining seconds, @Image2&#39;s @Image1 adds a measured pause, a small hand gesture to adjust a holographic interface, a controlled body turn, and a final steady pose, letting the action unfold clearly across the full ten-second duration.</code></p>

</details>

### I2VA　Image to video

From one starting image. Compare motion, camera and sound.

<a id="kiln"></a>

**Kiln fire　·　A slow pullback reveals the potter’s workshop**

![Kiln fire · Omni / MiniMax-H3 · A slow pullback reveals the potter’s workshop](https://github.com/user-attachments/assets/e027c7e3-b4d2-472a-b8ef-3aadb21995dd)

Omni pulls back from the fire to reveal the pots on the shelf, then the window mentioned in the prompt. The crackle softens as the camera retreats. H3 pushes in until the flames and brickwork fill the frame.

<sub>`0.35 s` Near the fire　`7.65 s` By the window　·　[Play on the project page](https://everworld.games/en/omni/#showcase)</sub>

<details>
<summary>Prompt and what to compare</summary>

Look to the right as the window comes into view. Compare the crackle with the first two seconds, when the camera is closest to the fire.

> A fire crackles in an old pottery workshop. Ceramics occasionally clink and a breeze comes in through the window.

<p lang="en">In an ancient pottery workshop, the furnace fire crackles softly, occasionally punctuated by the clear clink of ceramics touching. The indoor soundscape is filled with warm reverberations, as the sound of flames bounces off the brick walls, creating a calm and focused atmosphere. Faintly audible in the background, the whisper of wind comes through the window, enhancing the sense of quiet within.</p>

</details>

<a id="court"></a>

**Empty court　·　The bounce recedes with the ball**

![Empty court · Omni / MiniMax-H3 · The bounce recedes with the ball](https://github.com/user-attachments/assets/60157fa1-9dce-440b-8112-0640dc534131)

The first impact sounds close. As the ball crosses the court, the last two bounces fade into the room in Omni. In H3, the final impact still rings out.

<sub>`2.05 s` listen to each original track　·　[Play on the project page](https://everworld.games/en/omni/#showcase)</sub>

<details>
<summary>Prompt and what to compare</summary>

Listen from the first bounce to the last. We compared RMS levels within each track using 0.49-second windows centered at 2.60 and 8.92 seconds. A larger drop means a quieter final bounce.

> A basketball bounces on a hardwood floor. Short, crisp impacts echo across the empty gym and gradually fade.

<p lang="en">In an indoor basketball court with a wooden floor, a basketball bounces lightly, producing crisp impact sounds. The rubber surface of the basketball collides with the hard wooden floor, creating short and powerful sounds accompanied by slight echoes. The rhythm of the bouncing ball is strong, and the sound spreads across the empty space, gradually fading away. Pay attention to the positioning of the sound source and the details of the reflected sound, ensuring that the sound propagation matches the spatial characteristics of the court.</p>

</details>

### T2VA　Text to video

Text only, with a shared seed and 50 sampling steps.

<a id="storm"></a>

**Storm front　·　A lone figure gives the storm its scale**

![Storm front · Omni / MiniMax-H3 · A lone figure gives the storm its scale](https://github.com/user-attachments/assets/59b004e8-a564-441d-bc1b-c9e2a7779d8b)

Omni keeps the figure low on the left and reveals two funnels at different depths across the plain. At the same moment, the forest below fills most of the H3 frame. Only the base of the storm is visible.

<sub>`2.62 s` The reveal　`9.30 s` Wide view　·　[Play on the project page](https://everworld.games/en/omni/#showcase)</sub>

<details>
<summary>Prompt and what to compare</summary>

Compare the sky above the horizon at 2.6 seconds. By 9.3 seconds both shots are wide. Notice how the tree on the right frames the storm in Omni.

> A person on a cliff watches in awe as a massive tornado rips across the distant plains.

<p lang="en">A person stands at the edge of a cliff, watching a massive and powerful tornado tearing across the plains in the distance. His/her expression is not one of fear, but of profound and chilling awe.</p>

</details>

<a id="whales"></a>

**Whales overhead　·　A whale call rises above the score**

![Whales overhead · Omni / MiniMax-H3 · A whale call rises above the score](https://github.com/user-attachments/assets/13d7a0bd-2146-4f23-875f-05e35b1f321c)

As one whale passes overhead, a second emerges between the towers. In Omni, a distinct call climbs above the rumble and falls away. In H3, the low call blends into the strings.

<sub>`4.50 s` listen to each original track　·　[Play on the project page](https://everworld.games/en/omni/#showcase)</sub>

<details>
<summary>Prompt and what to compare</summary>

Play from 4.50 seconds on each track. Listen for the rising and falling pitch just as the whale crosses the skyline.

> Whales weave through clouds over a city. Their low songs echo between towers, punctuated by the scrape of fins against antennas.

<p lang="en">Gigantic whales weave through the clouds above the city, their deep, melodious songs echoing through the urban canyons. Occasionally, their fins graze the antennas of skyscrapers, producing a loud metallic scraping sound.</p>

</details>


<sub>References and prompts from [MultiRef-Compass](https://huggingface.co/datasets/zxhhhhhh/MultiRef-Compass) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and [VABench](https://github.com/tanABCC/VABench) under Apache 2.0, scaled to fit and excerpted. Kiln fire and Empty court come from a 20-case evaluation with different encoding pipelines.</sub>


<a id="roadmap"></a>

## From 1.5B to 33B · The road to real-time interaction

<img src="https://github.com/user-attachments/assets/52ab9edb-6fff-4ad5-b9d2-16065206e8a5" alt="EverWorld roadmap: Prototype, EverWorld 1.0 and EverWorld-Omni-1.0, then Omni-1.5 offline generation, Omni-2.0 control and memory, Omni-3.0 real-time generation and agentic video generation" width="900">

[**EverWorld**](https://everworld.games/en/) aims to build a world-leading open real-time world model so anyone can create a virtual world, step inside and interact with it.

| Stage | Progress |
|---|---|
| **Oct–Nov 2026 · Prototype** | Starting with Wan2.1-1.3B, we added camera control, geometry and spatial memory so the model can draw on earlier views as it explores. |
| **Dec 9, 2026 · EverWorld 1.0** | Across [158 WBench Navi tasks](https://everworld.games/en/#wbench), the 1.5B model placed **first overall (75.2) and first in interaction (86.2)** among six models at or below 2B. Navigation tests control and scene consistency. Long-term memory requires separate evaluation. |
| **Now · EverWorld-Omni-1.0** | From 1.5B to 33B, our first scaling milestone. The 50-step Base generates 24 fps video with 32 kHz stereo sound. |

**The next challenge is generation quality.** When players choose the viewpoint, the world has to hold up from every angle. Motion must feel plausible, characters have to remain recognizable across views, and sound must follow the action.

| What comes next | Goal |
|---|---|
| **Omni-1.5** · Offline multimodal generation | Larger sets of more complex multimodal references (including multi-reference voice and audio), stronger physics simulation, tighter event–sound timing and longer clips, for example 45 seconds. |
| **Omni-2.0** · Control and memory | Bring the control and memory architecture from EverWorld 1.0 to Omni. Measure action response, consistency across viewpoints, persistent world state and versioned event/sound memory so one-shot sounds do not replay. |
| **Omni-3.0** · Real-time generation | Combine streaming generation with few-step inference, streaming audio understanding and low-latency full-duplex speech synced with lip motion and scene audio to shorten response time. |
| **Beyond** · Agentic video generation | Compose orchestrates space and scene rules. In Evolve, agents with memory and goals act on their own and keep the world changing. |

[![EverWorld roadmap for Play, Compose and Evolve](https://github.com/user-attachments/assets/2c2bc818-2a4f-473e-811e-c1a946ba3c30)](https://everworld.games/en/guide/)


<a id="plan"></a>

## Open-source plan

- EverWorld-Omni-1.0 (50-step Base)
  - [x] Inference SDK and `everworld-omni` CLI including Compose2VA
  - [x] Diffusers weights on Hugging Face
  - [x] Local Gradio interface
  - [x] Weight verifier, native-to-Diffusers and ComfyUI single-file converters
  - [x] MultiRef-Compass (300 cases), OmniVBench (813 cases) and [Synchronized Audio](docs/AUDIO.md) reports with per-metric CSVs
- EverWorld-Omni-1.0-Turbo (6-step)
  - [x] Weights, 6-step renoise SDK support and 300-case MultiRef-Compass report
- ComfyUI & ecosystem
  - [x] ComfyUI single-file packaging (`bf16` / `fp8_scaled` / `int8_convrot`) and four workflow JSONs
  - [x] LoRA training script and three starter recipes
- EverWorld-Omni-PE-1.0 (prompt model)
  - [ ] Weights


<a id="community"></a>

## Community & Ecosystem

- **ComfyUI single-file & workflows**: [ComfyUI Guide](docs/COMFYUI.md) · [`comfyui/workflows/`](comfyui/workflows/) (T2VA / I2VA / FL2VA / REF2VA templates loading one unified Omni file in both FL2VA and Ref2VA slots)
- **LoRA training & starter recipes**: Because Omni matches the MiniMax-H3 transformer geometry, one LoRA applies across all four modes. Use `scripts/train_lora.py` (dual PEFT + ComfyUI LoRA export) and three starter configs in [`configs/lora_examples/`](configs/lora_examples/); see [LoRA Training Guide](docs/LORA_TRAINING.md)
- **FAQ & commercial eligibility**: [FAQ](docs/FAQ.md) (MiniMax H3 Community License commercial terms, territory scope, RTX 4090/5090 VRAM setup)
- **Community works & discussion**: Share quantizations, LoRAs, workflows and clips in [GitHub Discussions](https://github.com/everworld-games/EverWorld-Omni/discussions) to be featured in [Community Works](docs/COMMUNITY.md)


### Citation

```bibtex
@misc{everworldomni2026,
  title        = {EverWorld-Omni-1.0: An All-in-One Open Multimodal Video Foundation Model},
  author       = {EverWorld Team},
  year         = {2026},
  howpublished = {\url{https://github.com/everworld-games/EverWorld-Omni}},
  note         = {33B unified backbone for text, first-frame, keyframe and multimodal-reference audio-video generation}
}
```


<a id="acknowledgements"></a>

## Acknowledgements

EverWorld-Omni-1.0 builds on these projects.

- [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3): the base model, text encoder and both VAEs
- [Diffusers](https://github.com/huggingface/diffusers): the modular inference pipeline
- [MultiRef-Compass](https://huggingface.co/datasets/zxhhhhhh/MultiRef-Compass): multi-reference benchmark and showcase inputs (CC BY 4.0)
- [OmniVBench](https://wxliii.github.io/OmniVBench/benchmark.html): multimodal reference benchmark and scoring protocol
- [VABench](https://github.com/tanABCC/VABench): first-frame and text-to-video benchmark and showcase inputs (Apache 2.0)



<a id="star-history"></a>

## Star history

[![Star History Chart](https://api.star-history.com/svg?repos=everworld-games/EverWorld-Omni&type=Date)](https://star-history.com/#everworld-games/EverWorld-Omni&Date)

<a id="scope-and-license"></a>

## Territory & Licence Notice

Base and Turbo are fine-tuned from MiniMax-H3. Model weights are governed by the MiniMax H3 Community License Agreement and are available only in the Applicable Territory (**excluding the EU, UK, Republic of Korea, and USA**).

The SDK and scripts are licensed under [Apache-2.0](LICENSE). See [NOTICE](NOTICE) and the [FAQ](docs/FAQ.md).

> MiniMax H3 is licensed under the MiniMax H3 Community License Agreement, Copyright © 2026 MiniMax. All Rights Reserved.
