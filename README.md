# EverWorld-Omni 1.0

**English** · [简体中文](README.zh-CN.md) · [EverWorld series](https://everworld.games/en/#wbench) · [MultiRef results](docs/MULTIREF.md) · [Weights](docs/WEIGHTS.md) · [Technical notes](docs/TECHNICAL_NOTES.md)

## One Omni model. Four ways to create with video and sound.

**Start with a sentence. Bring a photo to life. Set the opening and closing shots. Or direct a character with visual and audio references.** Built on [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3), EverWorld-Omni 1.0 is the first 33B audiovisual foundation model in the EverWorld series to support all four modes. Each generation pairs video with synchronized stereo sound.

Imagine a rainy night at a harbor shop. Someone opens the door. Which parts of that moment do you want to direct?

| Mode | Your creative control |
|---|---|
| **Text** · T2VA | Write “A wooden door opens slowly. A brass bell chimes over the rain.” Start with just those words. |
| **First frame** · I2VA | Start from a photo of the shop. Keep the opening composition and let a visitor walk into the frame. |
| **First and last frames** · FL2VA | Open on a wide shot of the doorway and end on a close-up of a map on the counter. Omni fills in the motion. |
| **Multimodal references** · REF2VA | Give the shopkeeper a face from a photo, a gesture from a video and a voice from a recording. |

**In our MultiRef-Compass comparison, Omni ranks #3 of 8 complete entries across open and closed models, and #1 of 4 on the seven shared metrics in the open-model comparison.** This milestone brings EverWorld closer to a strong open-source video foundation model for real-time interactive worlds.

## Watch with sound

| Text · T2VA | First and last frames · FL2VA | Multimodal references · REF2VA |
|---|---|---|
| [![T2VA](pages/assets/posters/unified_t2va.jpg)](pages/assets/videos/unified_t2va.mp4) | [![FL2VA](pages/assets/posters/unified_fl2va.jpg)](pages/assets/videos/unified_fl2va.mp4) | [![REF2VA](pages/assets/posters/unified_ref2va.jpg)](pages/assets/videos/unified_ref2va.mp4) |

[Play T2VA](pages/assets/videos/unified_t2va.mp4) · [Play FL2VA](pages/assets/videos/unified_fl2va.mp4) · [Play REF2VA](pages/assets/videos/unified_ref2va.mp4)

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

**Omni ranks #1 of 4 on the seven shared metrics, with a mean rank of 1.43.** Omni leads in visual technical quality, entity fidelity, binding and detail preservation. Original H3 leads in anatomy and physics, visual instruction following and temporal ordering.

This table recomputes ranks within the four entries. Omni is a pre-release candidate. MiniMax-H3 has publicly available weights. The paper’s two open-source baselines report video scores only, and Omni scores higher on all seven shared metrics.

| Model | Mean rank 7 ↓ | VTQ | EF | AQ | BC | DP | VT | TO |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **EverWorld-Omni 1.0** | 1.43 | **0.2141** | **0.6024** | 3.7333 | **4.9300** | **4.3196** | 4.5617 | 4.7511 |
| MiniMax-H3 Ref | 1.71 | 0.2027 | 0.5997 | **3.7500** | 4.9044 | 4.2324 | **4.5747** | **4.8097** |
| SkyReels-V3 | 2.86 | 0.2062 | 0.5720 | 3.3761 | 4.2410 | 4.0200 | 3.6126 | 3.0944 |
| Wan2.1-VACE | 4.00 | 0.1633 | 0.5204 | 3.0923 | 3.8582 | 3.4790 | 3.5198 | 3.0925 |

Native 50-step inference used `caption_v4`. Against original H3, paired 95% intervals were above zero for video technical quality (VTQ) and sound source correctness (SC). Differences in checklists and review procedures limit cross-source comparisons. Evaluation of the converted SDK is pending.

[All ten entries and paired intervals](docs/MULTIREF.md) · [CSV](pages/data/multiref.csv) · [JSON](pages/data/multiref.json) · [VA20 I2VA evaluation](docs/REGRESSION.md)

## From directing a shot to interacting with a world

The door chimes. The player turns away. The camera needs to follow. When they turn back, the shopkeeper should still look and sound like the same person.

That moment connects two milestones by [@jn-sidao](https://github.com/jn-sidao). [EverWorld 1.0 (1.5B)](https://everworld.games/en/#wbench) tested whether the camera follows successive movement commands. It scored **75.2 overall** and **86.2 for interaction** on [WBench Navi](https://meituan-longcat.github.io/WBench/). **Omni 1.0** gives creators control over characters, actions and sound. The 50-step Base produces complete clips with 24 fps video and 32 kHz stereo audio.

[![The EverWorld roadmap from the harbor shop to the lighthouse](pages/assets/everworld-series.webp)](https://everworld.games/en/#wbench)

The [EverWorld roadmap](https://everworld.games/en/guide/) follows the same harbor. In **Play**, you can ring the bell, open the map and see the changes when you turn back. **Compose** gives creators control of the paths and rules connecting the shop, the docks and the lighthouse. In **Evolve**, a guide can remember your agreement and revise the plan with you when you change course.

Our long-term goal is state-of-the-art, open-source real-time interactive video generation. The next step is to accept new actions during generation, bring down response time and measure whether object state, character identity and sound persist across successive clips.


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
