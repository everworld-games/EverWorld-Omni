# EverWorld-Omni 1.0

**English** · [简体中文](README.zh-CN.md)

[Videos](#videos) · [Benchmarks](#multiref) · [Quickstart](#quickstart) · [Roadmap](#roadmap) · [50-step Base weights](docs/WEIGHTS.md) · [Technical notes](docs/TECHNICAL_NOTES.md)

[![SDK license: Apache-2.0](https://img.shields.io/badge/SDK%20license-Apache--2.0-blue?style=flat-square)](LICENSE) [![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue?style=flat-square)](#quickstart) [![Transformer: 33B](https://img.shields.io/badge/transformer-33B-blue?style=flat-square)](docs/WEIGHTS.md) [![Status: preview](https://img.shields.io/badge/status-preview-orange?style=flat-square)](#scope-and-license)

**One 33B model. Four ways to create video with sound.**

EverWorld-Omni 1.0 is an open multimodal video generator. From text, a first frame, paired keyframes or ordered references, it returns a clip with 24 fps video and 32 kHz stereo sound. All four modes run on the same 33B transformer.

**#1 in our open-model comparison and #3 overall on MultiRef-Compass.** [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) needs two generators for the same four modes; Omni needs one. On reference generation, Omni **outscored H3’s dedicated Ref2VA model on 9 of 13 metrics**.

[![Matched scenes. Left to right, EverWorld-Omni, MiniMax-H3 Ref2VA and Seedance 2.5 Flash](pages/assets/comparison/preview.webp)](pages/assets/comparison/snow.mp4)

*Left to right: **EverWorld-Omni 1.0**, MiniMax-H3 Ref2VA, Seedance 2.5 Flash.*

[▶ Snowbound](pages/assets/comparison/snow.mp4)　·　[▶ Bamboo forest](pages/assets/comparison/lantern.mp4)　·　[▶ Neon tea](pages/assets/comparison/tea.mp4)

| **#1 / 4**  Open comparison | **#3 / 8**  Open and closed | **3 first places**  Characters and sound |
|---|---|---|
| Seven shared video metrics | All 13 metrics, 300/300 Omni generations | Binding, sound source correctness and speech accuracy |

*Our ranks combine published MultiRef-Compass B1–B3 scores with local evaluations. Omni is a preview of the 50-step Base.*

<a id="overview"></a>

## At a glance

| | |
|---|---|
| Transformer | One unified model · 33,122,992,896 parameters in 15 shards (61.73 GiB) |
| Modes | T2VA · I2VA · FL2VA · REF2VA |
| Output | 24 fps video · 32 kHz stereo sound · 4–15 s per request |
| Sampling | 50 Euler steps · video and audio shifts of 12 and 3 |
| Format | Diffusers · 638 tensors in BF16 and FP32 |
| Availability | Preview: SDK, weight manifest and verifier are in this repo; a public download of the Base model package has not been announced |
| License | SDK: [Apache-2.0](LICENSE) · Base weights: MiniMax H3 Community License Agreement ([NOTICE](NOTICE)) |

## Why scale EverWorld from 1.5B to 33B?

[**EverWorld**](https://everworld.games/en/) aims to build a leading open-source world model for real-time interaction. Creators build a world that people can explore, populate and reshape together. The model needs to render what each person sees and hears as they move, and remember what their actions change.

**EverWorld 1.0 validated interactive control and spatial memory at 1.5B.** The player directs the camera. The model draws on previously seen parts of the scene to generate new views. Across [158 WBench Navi tasks](https://everworld.games/en/#wbench), it placed **first overall (75.2) and first in interaction (86.2)** among six models at or below 2B in our comparison.

**EverWorld-Omni 1.0 is our first scaling milestone.** A player can move anywhere, so characters, actions and sounds need to stay believable from any viewpoint. We are scaling generation to **33B** to build **a state-of-the-art open-source multimodal video generator**. Today, Omni generates complete clips with stereo sound. Next, we will bring the control and memory architecture from EverWorld 1.0 to Omni for continuous, low-latency interaction.

<a id="videos"></a>

## Videos

### Matched clips · EverWorld-Omni, MiniMax-H3 Ref2VA, Seedance 2.5 Flash

| Matched clip | What to watch |
|---|---|
| [▶ Snowbound](pages/assets/comparison/snow.mp4) | Notice who is out in the snow and who is by the fire. Switch tracks to match voices to faces. |
| [▶ Bamboo forest](pages/assets/comparison/lantern.mp4) | **At 0:08**, the character faces the camera in Omni and Flash and turns away in H3. Check where the lantern ends up. |
| [▶ Neon tea](pages/assets/comparison/tea.mp4) | **From 0:05 to 0:08**, follow the cup. Omni moves in on the grip, H3 holds a two-shot and Flash cuts from the cup back to the characters. |

Left to right, **Omni, H3 Ref2VA and Seedance 2.5 Flash**. All three received the same original instructions and three reference images with model-specific prompt processing. We show the first 10 seconds at original speed. All three original soundtracks are included, with Omni selected by default. We used `doubao-seedance-2-5-flash-261115` with a service-selected seed. The benchmark below includes published **Seedance 2.0** scores. It does not rank 2.5 Flash.

More Omni and H3 pair comparisons · [At the gate](pages/assets/comparison/gate.mp4) · [The photographer](pages/assets/comparison/shutter.mp4)

### More Omni clips with sound

| [Text · Dance ensemble](pages/assets/videos/unified_t2va.mp4) | [First and last frames · Silhouette](pages/assets/videos/unified_fl2va.mp4) | [Multimodal references · Banquet](pages/assets/videos/unified_ref2va.mp4) |
|---|---|---|
| [![T2VA](pages/assets/posters/unified_t2va.jpg)](pages/assets/videos/unified_t2va.mp4) | [![FL2VA](pages/assets/posters/unified_fl2va.jpg)](pages/assets/videos/unified_fl2va.mp4) | [![REF2VA](pages/assets/posters/unified_ref2va.jpg)](pages/assets/videos/unified_ref2va.mp4) |

<a id="multiref"></a>

## Benchmarks · MultiRef-Compass B1–B3

MultiRef-Compass evaluates multimodal reference generation. Omni completed **300/300** cases. Results below cover the reference mode against published and locally evaluated models.

### 1. Overall leaderboard · open and closed models

Omni ranks **#3 across 13 metrics** and **#2 across four automated metrics** among 8 complete entries. It leads on binding correctness (BC, 4.9300), sound source correctness (SC, 4.9798) and speech content accuracy (SCA, 4.8861).

We combine eight models from [Tables 2 and 3](https://arxiv.org/html/2607.14189v1) with original H3 and Omni evaluated locally. Each column ranks the models with a score. We average the ranks, leaving two video-only entries without an overall rank.

| Place | Model | Access | Cases | Mean rank 13 ↓ | Mean rank 4 ↓ | Judge mean ↑ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | Seedance 2.0 | Closed | 282/300 | 2.69 | 2.50 | 4.6637 |
| 2 | Gemini-Omni | Closed | 245/300 | 3.62 | 3.25 | 4.6052 |
| 3 | **EverWorld-Omni 1.0** | Preview | 300/300 | 3.69 | 3.00 | 4.5414 |
| 4 | Kling 3.0 | Closed | 300/300 | 4.38 | 5.25 | 4.6283 |
| 5 | HappyHouse 1.1 | Closed | 300/300 | 4.46 | 5.00 | 4.5692 |
| 6 | MiniMax-H3 Ref | Open weights | 300/300 | 4.69 | 4.00 | 4.4941 |
| 7 | Wan 2.7 | Closed | 300/300 | 6.15 | 8.25 | 4.5328 |
| 8 | Vidu Q3-Mix | Closed | 300/300 | 6.77 | 6.25 | 4.3364 |
| — | SkyReels-V3 | Open | 300/300 | — | — | — |
| — | Wan2.1-VACE | Open | 300/300 | — | — | — |

### 2. Head to head · Omni, Seedance 2.0 and MiniMax-H3

| Model | Cases | Overall | Video quality | Entity fidelity | Binding | Sound source | Speech accuracy |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Seedance 2.0 | 282/300 | #1 | **0.2225** | **0.6104** | 4.6360 | 4.8492 | 4.7850 |
| **EverWorld-Omni 1.0** | 300/300 | #3 | 0.2141 | 0.6024 | **4.9300** | **4.9798** | **4.8861** |
| MiniMax-H3 Ref | 300/300 | #6 | 0.2027 | 0.5997 | 4.9044 | 4.7055 | 4.8762 |

Seedance 2.0 leads overall and has the highest video quality and entity fidelity scores of the three. Omni scores higher than the published Seedance 2.0 results on **5 of 13 metrics**. It leads the full comparison on binding, sound source correctness and speech content accuracy.

Seedance 2.0 scores come from [Tables 2 and 3](https://arxiv.org/html/2607.14189v1). We evaluated Omni and H3 locally. Sample counts and review procedures differ. [Official Seedance 2.0 demos](https://seed.bytedance.com/en/seedance2_0) are separate from the matched clips above.

### 3. Open and open-weight models

#### Four modes with a single generator

Start with a prompt, set the opening and closing frames, then direct the cast, motion and voices with references. **EverWorld-Omni 1.0 uses the same 33B generator throughout.** The other four H3 releases switch from FL2VA to Ref2VA when you introduce multimodal references.

| Model | Generators | Text | First frame | First + last | References | Extra LoRAs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **EverWorld-Omni 1.0** | **1** | Omni | Omni | Omni | Omni | None |
| [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | None |
| [Pika H3 Flex](https://huggingface.co/Pika-Labs/Pika-H3-Flex) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | 2 task-specific |
| [HyperFlow for MiniMax-H3](https://github.com/Video-Rebirth/hyperflow) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | 1 shared |
| [HyperFlow H3 Flash (INT8)](https://huggingface.co/VideoRebirthAI/hyperflow-h3-flash) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | None |

Pika H3 Flex pairs each generator with its own six-step LoRA. HyperFlow shares one eight-step LoRA across both generators. HyperFlow H3 Flash is a separate compressed release. We show its INT8 version, which supports image, video and audio references.

*Generator counts cover the distinct Transformer checkpoints needed for all four modes. We count LoRAs separately and exclude text encoders and VAEs.*

#### Open-model results · seven shared metrics

The ranking covers four models with comparable scores. We have no matching B1–B3 results for Pika H3 Flex or either HyperFlow release, so they appear only in the architecture comparison above.

On MultiRef-Compass, **Omni scored higher on 9 of 13 metrics and ranked #3 overall, compared with #6 for H3 Ref2VA.** Paired 95% intervals for the gains in video technical quality and sound source correctness were above zero. This benchmark evaluates multimodal reference generation only.

**Omni ranks #1 of 4 with a mean rank of 1.43 in the open-model comparison.** The two open-source baselines report video scores only. We rerank the four entries on their seven shared metrics. Omni leads in video technical quality, entity fidelity, binding correctness and detail preservation. H3 leads in anatomy and physics, visual instruction following and temporal ordering.

| Model | Mean rank 7 ↓ | VTQ | EF | AQ | BC | DP | VT | TO |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **EverWorld-Omni 1.0** | 1.43 | **0.2141** | **0.6024** | 3.7333 | **4.9300** | **4.3196** | 4.5617 | 4.7511 |
| MiniMax-H3 Ref | 1.71 | 0.2027 | 0.5997 | **3.7500** | 4.9044 | 4.2324 | **4.5747** | **4.8097** |
| SkyReels-V3 | 2.86 | 0.2062 | 0.5720 | 3.3761 | 4.2410 | 4.0200 | 3.6126 | 3.0944 |
| Wan2.1-VACE | 4.00 | 0.1633 | 0.5204 | 3.0923 | 3.8582 | 3.4790 | 3.5198 | 3.0925 |

Omni is a preview. Omni results use native 50-step inference with `caption_v4`. Review procedures differ across sources, so ranks are descriptive. Evaluation of the converted SDK is pending.

[All 13 metrics and paired intervals](docs/MULTIREF.md) · [CSV](pages/data/multiref.csv) · [JSON](pages/data/multiref.json) · [VA20 I2VA evaluation](docs/REGRESSION.md)

<a id="quickstart"></a>

## Quickstart

Use Python 3.10+, Git, FFmpeg and a compatible CUDA build of PyTorch. From the SDK root, set the two paths to your local packages.

```bash
python -m pip install -e ".[ui]"
export OMNI_BASE=/path/to/EverWorld-Omni-1.0
export H3_COMPONENTS=/path/to/MiniMax-H3
python scripts/verify_weights.py "$OMNI_BASE"

everworld-omni --model-id "$OMNI_BASE" --base-components "$H3_COMPONENTS" \
  --prompt "A ceramic cup lands on a wooden table with a soft clink. Rain taps the window." \
  --duration 10 --steps 50 --seed 42 --out "$HOME/omni-outputs/rain.mp4"
```

The CLI uses your prompt as written. Pick one input combination per generation. A ten-second request aligns to 243 frames on the model’s temporal grid.

| Mode | Starting point | Add to the command |
|---|---|---|
| T2VA | Text | No extra arguments |
| I2VA | First frame | `--first-frame start.png` |
| FL2VA | First and last frames | `--first-frame start.png --last-frame end.png` |
| REF2VA | Ordered references | `--ref image:cast.png --ref audio:voice.wav` |

For REF2VA, follow the [prompt format](docs/TECHNICAL_NOTES.md). To open the local interface, run the following command.

```bash
python app.py --base-model "$OMNI_BASE" --base-components "$H3_COMPONENTS" \
  --output-dir "$HOME/omni-outputs"
```

## 50-step Base weights

This preview includes the SDK and the [weight manifest](docs/WEIGHTS.md). The separate Base package contains `transformer/` and two schedulers. The text encoder, tokenizer, processor and both VAEs come from [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3). The examples use local copies of both packages. A public download of the model package has not been announced.

| Component | Specification |
|---|---|
| Unified transformer | 33,122,992,896 parameters in 15 shards · 61.73 GiB |
| Sampling | 50 Euler steps · video and audio shifts of 12 and 3 |
| Format | Diffusers · 638 tensors in BF16 and FP32 |
| Verification | [SHA-256 manifest](docs/SHA256SUMS) · [Shard sizes](docs/WEIGHTS.md) |

<a id="roadmap"></a>

## EverWorld roadmap

| Stage | Progress and next steps |
|---|---|
| **Oct–Nov 2026 · Prototype** | Starting with Wan2.1-1.3B, we added camera control, geometry and spatial memory so the model can draw on earlier views as it explores. |
| **Dec 9, 2026 · EverWorld 1.0** | The 1.5B model led our size class on [WBench Navi](https://meituan-longcat.github.io/WBench/#leaderboard) for overall and interaction scores. Navigation tests control and scene consistency. Long-term memory requires separate evaluation. |
| **Now · Omni 1.0** | Our first scaling milestone brings video generation to 33B. The 50-step Base generates complete clips with 24 fps video and 32 kHz stereo sound. |
| **Next · Real-time interaction** | Bring the control and memory architecture from 1.0 to Omni. Use streaming and fewer inference steps to lower latency. Measure action response, consistency across viewpoints and persistence over long sessions. |

[![EverWorld roadmap for Play, Compose and Evolve](pages/assets/everworld-series.webp)](https://everworld.games/en/guide/)

<a id="scope-and-license"></a>

## Scope and license

This preview covers 50-step Base. Turbo and Prompt-8B are in development. The examples run independently of both. The SDK uses [Apache-2.0](LICENSE). The MiniMax H3 Community License Agreement in the model package governs the Base weights. See [NOTICE](NOTICE).

> MiniMax H3 is licensed under the MiniMax H3 Community License Agreement, Copyright © 2026 MiniMax. All Rights Reserved.
