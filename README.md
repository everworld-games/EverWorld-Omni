# EverWorld-Omni 1.0

**English** · [简体中文](README.zh-CN.md) · [Videos](#videos) · [Benchmarks](#multiref) · [Quickstart](#quickstart) · [Roadmap](#roadmap) · [50-step Base weights](docs/WEIGHTS.md) · [Technical notes](docs/TECHNICAL_NOTES.md)


[![SDK license: Apache-2.0](https://img.shields.io/badge/SDK%20license-Apache--2.0-blue?style=flat-square)](LICENSE) [![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue?style=flat-square)](#quickstart) [![Transformer: 33B](https://img.shields.io/badge/transformer-33B-blue?style=flat-square)](docs/WEIGHTS.md) [![Status: preview](https://img.shields.io/badge/status-preview-orange?style=flat-square)](#scope-and-license)



**State-of-the-art multi-reference video among open models on MultiRef-Compass**

EverWorld-Omni 1.0 ranks **#1/4 among open models** and **#3/8 overall**. It leads the full comparison in character binding, sound source correctness and speech content accuracy.

**One 33B model, four ways to create video with sound.** Start with text, a first frame, paired keyframes or multimodal references. Omni outscored the original [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) specialist Ref2VA on **9 of 13** metrics.

<a id="compare"></a>

[![Watch three matched scenes with EverWorld-Omni on the left and MiniMax-H3 Ref2VA on the right](pages/assets/comparison/preview.webp)](pages/assets/comparison/flight.mp4)

[▶ Broomstick dive](pages/assets/comparison/flight.mp4)　·　[▶ The pass](pages/assets/comparison/pass.mp4)　·　[▶ Underwater shutter](pages/assets/comparison/reef.mp4)


| **#1/4**  Open models | **#3/8**  Open and closed models | **203/300**  Matched clips with higher video quality |
|---|---|---|
| Seven shared video metrics | All 13 metrics | Video technical quality (VTQ) vs. original [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) Ref2VA |

*Private preview of the 50-step Base. We calculated ranks for multi-reference generation using published MultiRef-Compass B1–B3 scores and local evaluations.*

<a id="overview"></a>

## At a glance

| | |
|---|---|
| Transformer | 33,122,992,896 parameters in 15 shards (61.73 GiB) |
| Modes | T2VA · I2VA · FL2VA · REF2VA |
| Output | 24 fps video · 32 kHz stereo sound · 4–15 s per request |
| Sampling | 50 Euler steps · video and audio shifts of 12 and 3 |
| Format | Diffusers · 638 tensors in BF16 and FP32 |
| Availability | Private preview with inference code, a weight manifest and a verifier. Base weights are pending release. |
| License | SDK · [Apache-2.0](LICENSE) · Base weights · MiniMax H3 Community License Agreement ([NOTICE](NOTICE)) |

## Why scale EverWorld from 1.5B to 33B?

[**EverWorld**](https://everworld.games/en/) aims to build a leading open-source world model for real-time interaction. Creators build a world that people can explore, populate and reshape together. The model needs to render what each person sees and hears as they move, and remember what their actions change.

**EverWorld 1.0 validated interactive control and spatial memory at 1.5B.** Starting with Wan2.1-1.3B, we gave players control of the camera. The model draws on previously seen parts of the scene to generate new views. Across [158 WBench Navi tasks](https://everworld.games/en/#wbench), it placed **first overall (75.2) and first in interaction (86.2)** among six models at or below 2B in our comparison.

**EverWorld-Omni 1.0 is our first scaling milestone.** A player can move anywhere, so characters, actions and sounds need to stay believable from any viewpoint. We scaled the video foundation model to **33B** to build **a state-of-the-art open-source multimodal video generator**. Today, Omni generates complete clips with stereo sound. Next, we will bring the control and memory architecture from EverWorld 1.0 to Omni for continuous, low-latency interaction.

<a id="videos"></a>

## Videos

### Matched MultiRef-Compass clips · EverWorld-Omni and MiniMax-H3 Ref2VA

| Selected clip | What to watch | Case score · Omni / H3 |
|---|---|---|
| [▶ Broomstick dive](pages/assets/comparison/flight.mp4) | Watch the rider lean into the turn, then follow her expression as she flies up to the lens. | Anatomy and physics **4.25 / 2.75** |
| [▶ The pass](pages/assets/comparison/pass.mp4) | Follow the orange ball. Omni cuts from the dribble to the receiver while H3 stays with the robot. | Audio instructions **5.00 / 1.00** |
| [▶ Underwater shutter](pages/assets/comparison/reef.mp4) | As the camera moves in, track the hat, scarf and lens through the turn. | Detail preservation **5.00 / 4.00** |
| [▶ At the gate](pages/assets/comparison/gate.mp4) | Follow the luggage tag from the handoff to the departing suitcase. | Detail preservation **5.00 / 3.17** |
| [▶ The photographer](pages/assets/comparison/shutter.mp4) | Listen as the conversation cuts from a two-shot to alternating close-ups. | Sound source **5.00 / 1.00** |

Omni appears on the left and H3 Ref2VA on the right. We matched the original instructions, references and random seed. Each model processed its own prompt. The clips play at normal speed with both original audio tracks, defaulting to Omni. The scores above are for selected cases. Full results follow.

### More Omni clips with sound

| [Text · Dance ensemble](pages/assets/videos/unified_t2va.mp4) | [First and last frames · Silhouette](pages/assets/videos/unified_fl2va.mp4) | [Multimodal references · Banquet](pages/assets/videos/unified_ref2va.mp4) |

|---|---|---|
| [![T2VA](pages/assets/posters/unified_t2va.jpg)](pages/assets/videos/unified_t2va.mp4) | [![FL2VA](pages/assets/posters/unified_fl2va.jpg)](pages/assets/videos/unified_fl2va.mp4) | [![REF2VA](pages/assets/posters/unified_ref2va.jpg)](pages/assets/videos/unified_ref2va.mp4) |

<a id="multiref"></a>

## Benchmarks · MultiRef-Compass B1–B3


### 1. Overall leaderboard · open and closed models

Omni completed **300/300** generations. It ranks **#3 across 13 metrics** and **#2 across four automated metrics** among 8 complete entries. It ranks first across open and closed models on all three metrics below.

| Character binding (BC) | Sound source correctness (SC) | Speech content accuracy (SCA) |
|---|---|---|
| **4.9300** · Does the right character perform the action? | **4.9798** · Does the sound come from the right source? | **4.8861** · Do the spoken words match the script? |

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


<a id="h3-comparison"></a>

### 3. Open-source and open-weight model comparison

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

#### MultiRef-Compass · Open-model results

The ranking covers four models with comparable scores. We have no matching B1–B3 results for Pika H3 Flex or either HyperFlow release, so they appear only in the architecture comparison above.

Across 300 matched pairs, **Omni scored higher on video technical quality (VTQ) in 203 cases**. Original H3 Ref2VA scored higher in 97, with 0 ties. The two models ranked #3 and #6 overall, respectively. Omni had higher means on 9 of 13 metrics. The paired 95% confidence intervals for gains in video technical quality and sound source correctness were above zero.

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

This preview includes the SDK and the [weight manifest](docs/WEIGHTS.md). The separate Base package contains `transformer/` and two schedulers. The text encoder, tokenizer, processor and both VAEs come from [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3). The examples use local copies of both packages.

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
