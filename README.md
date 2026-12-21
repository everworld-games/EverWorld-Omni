

# EverWorld-Omni-1.0

### An All-in-One Open Multimodal Video Foundation Model

Start with text, a first frame, a pair of keyframes or multimodal references. One 33B model generates the visuals, dialogue, sound effects and music together.

Our goal is to build the world’s most capable open model for multimodal video generation, so anyone can create a world and interact with it in real time.

| #1 | #3 | 9 / 13 | 3 × #1 |
|:---:|:---:|:---:|:---:|
| Open Models | Overall | Ahead of MiniMax-H3 | Best-in-Class Metrics |

**[Project Page](https://everworld.games/en/omni/)　[Benchmark](#multiref)　[Compare](#compare)　[Model Weights](docs/WEIGHTS.md)　[Quick Start](#quickstart)　[Roadmap](#roadmap)**　·　[简体中文](README.zh-CN.md)

<sub>MultiRef-Compass B1–B3 · Our multi-reference comparison covers four open models and 8 complete entries overall. The 50-step Base is in private preview. Weights are pending release.</sub>


<a id="multiref"></a>

## Competing with the World's Leading Video Models

**First among open models and third overall in our MultiRef-Compass comparison.** Only Seedance 2.0 and Gemini-Omni rank higher. Across 13 metrics, Omni ranks ahead of Kling 3.0, HappyHouse 1.1, MiniMax-H3, Wan 2.7 and Vidu Q3-Mix.

![Overall · Mean rank across 13 metrics, lower is better](pages/assets/feature/overall-en.png)

Omni completed **300/300** generations. Using the two-decimal values above, the gap between Omni (3.69) and second-place Gemini-Omni (3.62) is **0.07** in mean rank. That difference alone tells us neither the size of a quality gap nor its statistical significance.

### First among open models

Across the seven video metrics shared by all four open models, **Omni leads with a mean rank of 1.43**, followed by MiniMax-H3 Ref2VA, SkyReels-V3 and Wan2.1-VACE.

![Open models · Mean rank across 7 shared video metrics, lower is better](pages/assets/feature/open-en.png)

**How we ranked the models**　We combined eight entries from [MultiRef-Compass Tables 2 and 3](https://arxiv.org/html/2607.14189v1) with local results for Omni and H3. We ranked every available score per metric and averaged the 13 ranks for complete entries. Two video-only models lack audio scores. We reranked the four open models on their shared metrics. Both comparisons include this preview. Sample counts and review procedures vary, so the results apply only to the multi-reference comparisons shown here.

[All 13 scores and paired confidence intervals](docs/MULTIREF.md) · [Download CSV](pages/data/multiref.csv)


## Beyond MiniMax-H3 · Ahead on 9 of 13 metrics

Across 300 matched pairs, **Omni scored higher on video technical quality (VTQ) in 203 cases**. Original H3 Ref2VA scored higher in 97, with 0 ties. The two models ranked #3 and #6 overall, respectively. Omni had higher means on 9 of 13 metrics. The paired 95% confidence intervals for gains in video technical quality and sound source correctness were above zero.

### Three best-in-class results

| Character binding (BC) | Sound source correctness (SC) | Speech content accuracy (SCA) |
|---|---|---|
| **4.9300** · Does the right character perform the action? | **4.9798** · Does the sound come from the right source? | **4.8861** · Do the spoken words match the script? |

| Model | Cases | Overall | Video quality | Entity fidelity | Binding | Sound source | Speech accuracy |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Seedance 2.0 | 282/300 | #1 | **0.2225** | **0.6104** | 4.6360 | 4.8492 | 4.7850 |
| **EverWorld-Omni-1.0** | 300/300 | #3 | 0.2141 | 0.6024 | **4.9300** | **4.9798** | **4.8861** |
| MiniMax-H3 Ref | 300/300 | #6 | 0.2027 | 0.5997 | 4.9044 | 4.7055 | 4.8762 |

Seedance 2.0 leads these three models in video quality and entity fidelity. Omni scores higher on 5 metrics than the published Seedance 2.0 results.


<a id="h3-comparison"></a>

## True Omni Architecture · One generalist, four modes

**A single 33B generator can outperform a specialist.** Original [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) uses FL2VA for text, first-frame and first-to-last-frame generation, then switches to Ref2VA for multimodal references. Omni covers all four modes with one model and ranks ahead of the dedicated Ref2VA model on multi-reference generation.

| Model | Generators | Text | First frame | First + last | References | Extra LoRAs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **EverWorld-Omni-1.0** | **1** | Omni | Omni | Omni | Omni | None |
| [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | None |
| [Pika H3 Flex](https://huggingface.co/Pika-Labs/Pika-H3-Flex) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | 2 task-specific |
| [HyperFlow for MiniMax-H3](https://github.com/Video-Rebirth/hyperflow) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | 1 shared |
| [HyperFlow H3 Flash (INT8)](https://huggingface.co/VideoRebirthAI/hyperflow-h3-flash) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | None |

Pika H3 Flex pairs each generator with its own six-step LoRA. HyperFlow shares one eight-step LoRA across both generators. HyperFlow H3 Flash is a separate compressed release. We show its INT8 version, which supports image, video and audio references.

*Generator counts cover the distinct Transformer checkpoints needed for all four modes. We count LoRAs separately and exclude text encoders and VAEs.*

We include Pika and HyperFlow in the architecture comparison only. Comparable B1–B3 results were unavailable. [VA20 I2VA evaluation](docs/REGRESSION.md)


<a id="compare"></a>

## From references to results

Each pair starts with the same three images, original prompt and seed. Each model uses its own prompt rewrite, so these examples compare the full pipelines. Omni is on the left and original H3 Ref2VA on the right. Select a preview to open the full comparison. The MP4 plays Omni’s audio by default. Select the second track in a compatible player to hear H3.


### 01　Velvet on stage

> Prompt excerpt · @Image1 wears a gothic velvet coat with dark metal accessories and a matching hat

[![Velvet on stage · Omni / H3 · @Image1 wears a gothic velvet coat with dark metal accessories and a matching hat](pages/assets/comparison/velvet.webp)](pages/assets/comparison/velvet.mp4)

**[▶ Watch the full comparison · 10s](pages/assets/comparison/velvet.mp4)**　·　[View matched stills](pages/assets/comparison/velvet.jpg)

Compare the costumes. The cat wears dark velvet in Omni. In H3 it keeps the mushroom hat and green cape.

The prompt requests a new outfit. Omni’s rewrite keeps the cat’s face and changes the clothes. H3’s rewrite calls for the original mushroom hat and green cape.

<details>
<summary>Full original prompt</summary>

<p lang="en">@Image1, @Image2, and @Image3 show the same person. @Image1; Scene 1: A wide establishing shot in a toy animation style. A fairy-tale strings track supports the setting. @Image1 stands in the backstage of a small theater, framed by heavy, draped velvet curtains. @Image1 wears a gothic velvet coat with dark metal accessories and a matching hat, maintaining a forward-facing posture with a neutral, curious expression. Scene 2: A medium shot. @Image2 slowly rotates to the left, peering into the dim theater wings with a side-facing posture. The dark metal buttons and a pendant catch the faint stage light. Scene 3: A close-up shot. @Image3 briskly turns back to face forward, shifting to an expression of calm determination. Detailed dark metal earrings and a brooch are visible on the velvet attire. Scene 4: A final holding shot. @Image1 reveals a small ornate scroll, holding it firmly. @Image1 maintains a stable, poised stance against the velvet backdrop, looking directly ahead with a subtle, confident smile.</p>

</details>


### 02　Lacing up for rehearsal

> Prompt excerpt · @Image2, wearing a mint-green jacket and white pants, kneels down to adjust the fit of @Image3.

[![Lacing up for rehearsal · Omni / H3 · @Image2, wearing a mint-green jacket and white pants, kneels down to adjust the fit of @Image3.](pages/assets/comparison/laces.webp)](pages/assets/comparison/laces.mp4)

**[▶ Watch the full comparison · 10s](pages/assets/comparison/laces.mp4)**　·　[View matched stills](pages/assets/comparison/laces.jpg)

Look at the woman kneeling by the shoe. She wears the requested mint jacket and white pants in Omni. In H3 she keeps the black outfit from the reference.

Both rewrites assign the adjustment to the woman in image 2. Omni changes her clothes and keeps her patterned scarf. H3 explicitly retains her original black outfit.

<details>
<summary>Full original prompt</summary>

<p lang="en">@Image1 is one subject, @Image2 is another subject, and @Image3 is the object. In a large industrial rehearsal room with raw architectural details and work lights, @Image1 slides one foot into @Image3. An ambient music track supports the setting. @Image2, wearing a mint-green jacket and white pants, kneels down to adjust the fit of @Image3. The sound of footsteps accompanies the action. @Image2 pulls the back of @Image3 into place and then tightens @Image3 firmly, with the focused lighting of the rehearsal space highlighting the action throughout the sequence.</p>

</details>


### 03　Underwater shutter

> Prompt excerpt · @Image1 holds @Image2, raises @Image2 to eye level, adjusts the ring on @Image2

[![Underwater shutter · Omni / H3 · @Image1 holds @Image2, raises @Image2 to eye level, adjusts the ring on @Image2](pages/assets/comparison/reef.webp)](pages/assets/comparison/reef.mp4)

**[▶ Watch the full comparison · 10s](pages/assets/comparison/reef.mp4)**　·　[View matched stills](pages/assets/comparison/reef.jpg)

Compare the camera operator’s outfit. Omni keeps both from image 1. H3 shows round ears and omits both accessories.

The prompt calls for a purple vest and rounded boots. Omni’s rewrite also names the hat and scarf. H3’s rewrite emphasizes cheeks and round ears.

<details>
<summary>Full original prompt</summary>

<p lang="en">@Image1 is the person, @Image2 is the object, and @Image3 is the background. In a cartoon style, @Image1, who is @Image1, is exploring @Image3&#39;s underwater coral reef. @Image1 wears a purple adventure vest with orange trim and rounded boots. As the sequence continues, @Image1 says, &#34;This place makes the moment feel real&#34;. @Image1 holds @Image2, raises @Image2 to eye level, adjusts the ring on @Image2, and presses the button on @Image2 to capture the surroundings.</p>

</details>


Images and prompts from [MultiRef-Compass](https://github.com/zxhhh0201/MultiRef-Compass) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Images are scaled to fit. The comparisons show excerpts with Chinese translations.



<a id="roadmap"></a>

## From 1.5B to 33B · The road to real-time interaction

[**EverWorld**](https://everworld.games/en/) aims to build a world-leading open real-time world model so anyone can create a virtual world, step inside and interact with it.

**EverWorld 1.0 validated interactive control and spatial memory at 1.5B.** Starting with Wan2.1-1.3B, we gave players control of the camera. The model draws on previously seen parts of the scene to generate new views. Across [158 WBench Navi tasks](https://everworld.games/en/#wbench), it placed **first overall (75.2) and first in interaction (86.2)** among six models at or below 2B in our comparison.

**The next challenge is generation quality.** When players choose the viewpoint, the world has to hold up from every angle. Motion must feel plausible, characters have to remain recognizable across views, and sound must follow the action. We started EverWorld-Omni to build a state-of-the-art open multimodal video foundation model.

**From 1.5B to 33B, EverWorld-Omni-1.0 marks our first step in scaling generation.** It leads the open models and ranks third overall in our MultiRef-Compass comparison.

| Stage | Progress and next steps |
|---|---|
| **Oct–Nov 2026 · Prototype** | Starting with Wan2.1-1.3B, we added camera control, geometry and spatial memory so the model can draw on earlier views as it explores. |
| **Dec 9, 2026 · EverWorld 1.0** | The 1.5B model led our size class on [WBench Navi](https://meituan-longcat.github.io/WBench/#leaderboard) for overall and interaction scores. Navigation tests control and scene consistency. Long-term memory requires separate evaluation. |
| **Now · EverWorld-Omni-1.0** | Our first scaling milestone brings video generation to 33B. The 50-step Base generates complete clips with 24 fps video and 32 kHz stereo sound. |
| **Next · Real-time interaction** | Bring the control and memory architecture from 1.0 to Omni. Use streaming and fewer inference steps to lower latency. Measure action response, consistency across viewpoints and persistence over long sessions. |

[![EverWorld roadmap for Play, Compose and Evolve](pages/assets/everworld-series.webp)](https://everworld.games/en/guide/)


<a id="overview"></a>

## Model overview


[![SDK license: Apache-2.0](https://img.shields.io/badge/SDK%20license-Apache--2.0-blue?style=flat-square)](LICENSE) [![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue?style=flat-square)](#quickstart) [![Transformer: 33B](https://img.shields.io/badge/transformer-33B-blue?style=flat-square)](docs/WEIGHTS.md) [![Status: preview](https://img.shields.io/badge/status-preview-orange?style=flat-square)](#scope-and-license)


| | |
|---|---|
| Transformer | 33,122,992,896 parameters in 15 shards (61.73 GiB) |
| Modes | T2VA · I2VA · FL2VA · REF2VA |
| Output | 24 fps video · 32 kHz stereo sound · 4–15 s per request |
| Sampling | 50 Euler steps · video and audio shifts of 12 and 3 |
| Format | Diffusers · 638 tensors in BF16 and FP32 |
| Availability | Private preview with inference code, a weight manifest and a verifier. Base weights are pending release. |
| License | SDK · [Apache-2.0](LICENSE) · Base weights · MiniMax H3 Community License Agreement ([NOTICE](NOTICE)) |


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


<a id="scope-and-license"></a>

## Scope and license

This preview covers 50-step Base. Turbo and Prompt-8B are in development. The examples run independently of both. The SDK uses [Apache-2.0](LICENSE). The MiniMax H3 Community License Agreement in the model package governs the Base weights. See [NOTICE](NOTICE).

> MiniMax H3 is licensed under the MiniMax H3 Community License Agreement, Copyright © 2026 MiniMax. All Rights Reserved.
