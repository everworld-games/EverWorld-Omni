# EverWorld-Omni 1.0

**English** · [简体中文](README.zh-CN.md) · [EverWorld series](https://everworld.games/en/#wbench) · [MultiRef results](docs/MULTIREF.md) · [Weights](docs/WEIGHTS.md) · [Technical notes](docs/TECHNICAL_NOTES.md)

**EverWorld-Omni 1.0 is the joint audio-video milestone in the EverWorld series by [@jn-sidao](https://github.com/jn-sidao).** Our long-term goal is to build an open-source, real-time interactive video world model that sets the state of the art in how generated worlds respond to people.

[![EverWorld series vision · A harbor shop, the docks and a lighthouse across Play, Compose and Evolve](pages/assets/everworld-series.webp)](https://everworld.games/en/#wbench)

## From turning left to ringing the bell

Step into the harbor shop in the [EverWorld film](https://everworld.games/en/#applications). Turn left and the counter comes into view. Press the bell and the chime should begin as your finger touches it. Unfold a map, turn toward the lighthouse, then look back. The map should still be open.

That short visit asks three different things of a video world model.

| Milestone | Question | Evidence |
|---|---|---|
| [EverWorld 1.0 · 1.5B](https://everworld.games/en/#wbench) | Can the camera follow a sequence of movement instructions? | **75.2 overall** and **86.2 interaction** on [WBench Navi](https://meituan-longcat.github.io/WBench/), the highest scores in the six-model comparison up to 2B parameters on the project site. |
| **EverWorld-Omni 1.0 · 33B** | Can it keep people and objects distinct and match sounds to their sources? | **300/300** generations on [MultiRef-Compass B1–B3](docs/MULTIREF.md). Omni leads our comparison in binding correctness, sound source correctness and speech content accuracy. |
| **Next · Continuous interaction** | Can it respond when you change course and remember what you changed? | The next tests measure input-to-response latency, persistent state across views and audiovisual continuity during interaction. |

The two 1.0 models address complementary parts of the same experience. Omni’s **50-step Base** generates a complete clip at a time. A single 33B transformer accepts text, a first frame, paired keyframes or multimodal references. It produces 24 fps video with 32 kHz stereo audio. The frame rate describes playback. Real-time interaction remains a research goal.

## Watch with sound

| Text · T2VA | First and last frames · FL2VA | Multimodal references · REF2VA |
|---|---|---|
| [![T2VA](pages/assets/posters/unified_t2va.jpg)](pages/assets/videos/unified_t2va.mp4) | [![FL2VA](pages/assets/posters/unified_fl2va.jpg)](pages/assets/videos/unified_fl2va.mp4) | [![REF2VA](pages/assets/posters/unified_ref2va.jpg)](pages/assets/videos/unified_ref2va.mp4) |

[Play T2VA](pages/assets/videos/unified_t2va.mp4) · [Play FL2VA](pages/assets/videos/unified_fl2va.mp4) · [Play REF2VA](pages/assets/videos/unified_ref2va.mp4)

## MultiRef-Compass · B1–B3

**Omni scores higher than both open-source baselines in the paper on all seven metrics they report.** SkyReels-V3 and Wan2.1-VACE have no audio scores. A dash marks an unreported score.

We recomputed per-metric ranks for the eight models in [Tables 2 and 3](https://arxiv.org/html/2607.14189v1) plus two local runs, original H3 and Omni. Omni ranks **#3 of 8** complete entries by mean rank across 13 metrics (**3.69**) and **#2** across four automated metrics (**3.00**). Its nine judge scores average **4.5414 / 5**.

`n` counts eligible Omni clips. Our ranks include every model with a score on that metric.

| Metric | Omni 1.0 | n | Rank | MiniMax-H3 Ref | SkyReels-V3 | Wan2.1-VACE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| VTQ | **0.2141** | 300 | 3/10 | 0.2027 | 0.2062 | 0.1633 |
| ATQ | **7.4222** | 300 | 4/8 | 7.4254 | — | — |
| EF | **0.6024** | 289 | 3/10 | 0.5997 | 0.5720 | 0.5204 |
| SLS | **4.1659** | 117 | 2/8 | 4.0723 | — | — |
| AQ | **3.7333** | 300 | 6/10 | 3.7500 | 3.3761 | 3.0923 |
| BC | **4.9300** | 300 | 1/10 | 4.9044 | 4.2410 | 3.8582 |
| DP | **4.3196** | 300 | 7/10 | 4.2324 | 4.0200 | 3.4790 |
| ESM | **4.2667** | 225 | 7/8 | 4.2417 | — | — |
| SC | **4.9798** | 198 | 1/8 | 4.7055 | — | — |
| VT | **4.5617** | 294 | 5/10 | 4.5747 | 3.6126 | 3.5198 |
| AT | **4.4444** | 207 | 5/8 | 4.3527 | — | — |
| SCA | **4.8861** | 202 | 1/8 | 4.8762 | — | — |
| TO | **4.7511** | 221 | 3/10 | 4.8097 | 3.0944 | 3.0925 |

Native 50-step inference used `caption_v4`. Against original H3, paired 95% intervals were above zero for video technical quality (VTQ) and sound source correctness (SC). Differences in checklists and review procedures limit cross-source comparisons. Evaluation of the converted SDK is pending.

[All ten entries and paired intervals](docs/MULTIREF.md) · [CSV](pages/data/multiref.csv) · [JSON](pages/data/multiref.json) · [VA20 I2VA evaluation](docs/REGRESSION.md)

## From a clip to a world you can revisit

The [EverWorld roadmap](https://everworld.games/en/guide/) follows the same harbor. In **Play**, you can ring the bell, open the map and see the changes when you turn back. **Compose** gives creators control of the paths and rules connecting the shop, the docks and the lighthouse. In **Evolve**, a guide can remember your agreement and revise the plan with you when you change course.

Omni contributes the audiovisual generation capability. The next step is to accept new actions during generation, bring down response time and measure whether object state, character identity and sound persist across successive clips.


*First and last frames · Select the frame to play with sound.* [Text to video](pages/assets/videos/unified_t2va.mp4) · [Multimodal references](pages/assets/videos/unified_ref2va.mp4)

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
