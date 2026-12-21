# EverWorld-Omni 1.0

**English** · [简体中文](README.zh-CN.md) · [Roadmap](#roadmap) · [MultiRef results](#multiref) · [Models & weights](docs/WEIGHTS.md) · [Technical notes](docs/TECHNICAL_NOTES.md)

## One Omni model. Four ways to create with video and sound.

**Go from a written storyboard to a performance with your chosen cast using the same model.** EverWorld-Omni 1.0 is the first in the EverWorld series to support all four [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) modes in a single 33B generator.

Describe a scene in **text**, animate a **first frame**, direct a shot with **two keyframes**, or use **multimodal references** to define a character’s appearance, movement and voice. All four modes generate video with synchronized stereo sound.

| [Text · Dance ensemble](pages/assets/videos/unified_t2va.mp4) | [First and last frames · Silhouette](pages/assets/videos/unified_fl2va.mp4) | [Multimodal references · Banquet](pages/assets/videos/unified_ref2va.mp4) |
|---|---|---|
| [![T2VA](pages/assets/posters/unified_t2va.jpg)](pages/assets/videos/unified_t2va.mp4) | [![FL2VA](pages/assets/posters/unified_fl2va.jpg)](pages/assets/videos/unified_fl2va.mp4) | [![REF2VA](pages/assets/posters/unified_ref2va.jpg)](pages/assets/videos/unified_ref2va.mp4) |

*Select a cover to watch with sound · 50-step Base · 24 fps video · 32 kHz stereo*

**MultiRef-Compass · 300/300 generations completed.** In our comparison of open and closed models, Omni ranked **#3 of 8** across 13 metrics, ahead of the dedicated H3 Ref2VA model (#6). Omni ranked **#1 of 4** on the seven shared metrics in the open-model comparison. [See both leaderboards and methodology ↓](#multiref)

<a id="roadmap"></a>

## EverWorld roadmap · Toward open, real-time interactive world models

**Creators define the world. Participants shape what happens next.** To make that possible, a model must respond to a continuous stream of actions, remember how those actions change the world, and render it in real time with convincing video and sound.

[EverWorld](https://everworld.games/en/#wbench) and Omni are milestones in one research program by [@jn-sidao](https://github.com/jn-sidao). Small-scale experiments validated the control and memory architecture. How rich a scene can be and how convincingly its characters can act now depend on the generator. That’s why we built Omni.

| When | Milestone | What it enables |
|---|---|---|
| **Oct–Nov 2026** | **1.3B · Architecture validation** | We tested camera control and spatial memory on Wan2.1-1.3B. The camera follows successive commands, and the model can reuse earlier observations when generating a new viewpoint. |
| **Dec 9, 2026** | **EverWorld 1.0 · Two firsts in its size class** | The 1.5B entry on [WBench Navi](https://meituan-longcat.github.io/WBench/#leaderboard) scored **75.2 overall** and **86.2 for interaction**. It led both measures among the [six models at or below 2B in our snapshot](https://everworld.games/en/#wbench). |
| **Dec 2026 · Now** | **Omni 1.0 · 33B video foundation model** | The next challenge is matching people, actions and sounds in complex scenes. We’re building toward state-of-the-art open video generation and measuring progress against both open and closed models on MultiRef-Compass. |
| **Next** | **Real-time interaction and long-term memory** | Bring the control and memory architecture to Omni. Stream generation in fewer steps so people can change course mid-scene. Measure response latency, consistency across viewpoints and how long changes persist. |

The 50-step Base generates complete clips. Our long-term goal is to advance the state of the art in **open-source, real-time interactive world models**. The [Play → Compose → Evolve](https://everworld.games/en/guide/) roadmap gives creators a path from building explorable spaces to programming their rules and giving autonomous characters memories and goals.

[![EverWorld roadmap from interactive spaces to programmable worlds and autonomous characters](pages/assets/everworld-series.webp)](https://everworld.games/en/guide/)

<a id="multiref"></a>

## MultiRef-Compass · B1–B3

### 1. Overall leaderboard · open and closed models

Omni completed **300/300** generations. It ranks **#3 across 13 metrics** and **#2 across four automated metrics** among 8 complete entries. It leads on binding correctness (BC, 4.9300), sound source correctness (SC, 4.9798) and speech content accuracy (SCA, 4.8861).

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

### 2. Open-source and open-weight model comparison

#### Four modes with a single generator

[MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) distributes these tasks across two generators. FL2VA handles text, a first frame or both keyframes. Ref2VA specializes in multimodal references. **One 33B Omni model handles all four.** Creators can start with a written scene and then add a cast, motion and voices. Developers deploy a single generator for the full workflow.

| Four-mode coverage | Text | First frame | First and last frames | Multimodal references | Generators needed |
|---|---|---|---|---|---|
| MiniMax-H3 | FL2VA | FL2VA | FL2VA | Ref2VA | 2 |
| **EverWorld-Omni 1.0** | Omni | Omni | Omni | Omni | **1** |

#### How does Omni compare with a dedicated reference model?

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


## 50-step Base weights

This preview includes the SDK and the [weight manifest](docs/WEIGHTS.md). The separate Base package contains `transformer/` and two schedulers. The text encoder, tokenizer, processor and both VAEs come from [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3). The examples use local copies of both packages.

| Component | Specification |
|---|---|
| Unified transformer | 33,122,992,896 parameters in 15 shards · 61.73 GiB |
| Sampling | 50 Euler steps · video and audio shifts of 12 and 3 |
| Format | Diffusers · 638 tensors in BF16 and FP32 |
| Verification | [SHA-256 manifest](docs/SHA256SUMS) · [Shard sizes](docs/WEIGHTS.md) |

## Run locally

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

## Scope and license

This preview covers 50-step Base. Turbo and Prompt-8B are in development. The examples run independently of both. The SDK uses [Apache-2.0](LICENSE). The MiniMax H3 Community License Agreement in the model package governs the Base weights. See [NOTICE](NOTICE).

> MiniMax H3 is licensed under the MiniMax H3 Community License Agreement, Copyright © 2026 MiniMax. All Rights Reserved.
