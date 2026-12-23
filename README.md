<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/banner-en-dark.svg">
  <img src="pages/assets/readme/banner-en-light.svg" alt="EverWorld-Omni-1.0 — An All-in-One Open Multimodal Video Foundation Model" width="900">
</picture>

<br>

<a href="#scope-and-license"><img src="https://img.shields.io/badge/status-Private%20preview-92e5cf?labelColor=0a1620&style=flat-square" alt="Status: private preview"></a> <a href="LICENSE"><img src="https://img.shields.io/badge/SDK%20license-Apache--2.0-1b4a5e?labelColor=0a1620&style=flat-square" alt="SDK license: Apache-2.0"></a> <a href="docs/WEIGHTS.md"><img src="https://img.shields.io/badge/transformer-33B-1b4a5e?labelColor=0a1620&style=flat-square" alt="Transformer: 33B"></a> <a href="#quickstart"><img src="https://img.shields.io/badge/Python-3.10%2B-1b4a5e?labelColor=0a1620&style=flat-square&logo=python&logoColor=white" alt="Python 3.10+"></a> <a href="pyproject.toml"><img src="https://img.shields.io/badge/PyTorch-2.5%2B-1b4a5e?labelColor=0a1620&style=flat-square&logo=pytorch&logoColor=white" alt="PyTorch 2.5+"></a>

Start with text, a first frame, a pair of keyframes or multimodal references. One 33B model generates the visuals, dialogue, sound effects and music together — and ranks **#1 among open models, #3 overall** on MultiRef-Compass.
Our goal is to build the world’s most capable open model for multimodal video generation, so anyone can create a world and interact with it in real time.

| **#1 / 4** | **#3 / 8** | **9 / 13** | **3 × #1** |
|:---:|:---:|:---:|:---:|
| Open models<br><sub>7 shared video metrics</sub> | Overall<br><sub>Mean rank on 13 metrics</sub> | Ahead of MiniMax-H3<br><sub>Higher mean scores than Ref2VA</sub> | First across the field<br><sub>BC · SC · SCA</sub> |

</div>

<div align="center">

**[Project Page](https://everworld.games/en/omni/)　·　[Samples](#compare)　·　[Benchmarks](#multiref)　·　[Architecture](#h3-comparison)　·　[Roadmap](#roadmap)　·　[Quickstart](#quickstart)　·　[Weights](docs/WEIGHTS.md)　·　[简体中文](README.zh-CN.md)**

<sub>MultiRef-Compass B1–B3 · Our multi-reference comparison covers four open models and 8 complete entries overall. The 50-step Base is in private preview on Hugging Face (<a href="https://huggingface.co/EverWorld/EverWorld-Omni-1.0">EverWorld/EverWorld-Omni-1.0</a>).</sub>

</div>


<a id="highlights"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/spark-dark.svg"><img src="pages/assets/readme/icons/spark.svg" width="28" height="28" align="absmiddle" alt=""></picture> Highlights

- <img src="pages/assets/readme/icons/chip.svg" width="20" height="20" align="absmiddle" alt=""> **One 33B transformer for every mode.** Text, first frame, first + last frames and multimodal references all route to the same model. No task-specific LoRAs.
- <img src="pages/assets/readme/icons/film.svg" width="20" height="20" align="absmiddle" alt=""> **Picture and sound in one pass.** 24 fps video with 32 kHz stereo sound, 4–15 seconds per request, 50 Euler steps.
- <img src="pages/assets/readme/icons/ranking.svg" width="20" height="20" align="absmiddle" alt=""> **First among open models.** #1 of 4 open models and #3 of 8 overall on MultiRef-Compass B1–B3, and first place on 3 of 13 metrics (BC · SC · SCA).
- <img src="pages/assets/readme/icons/layers.svg" width="20" height="20" align="absmiddle" alt=""> **Ahead of the dedicated specialist.** Higher mean scores than MiniMax-H3 Ref2VA on 9 of 13 metrics across 300 matched pairs — 203 wins to 97 on video technical quality, 0 ties.


<a id="compare"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/film-dark.svg"><img src="pages/assets/readme/icons/film.svg" width="28" height="28" align="absmiddle" alt=""></picture> Samples

Each pair starts with the same three images, original prompt and seed. Each model uses its own prompt rewrite, so these examples compare the full pipelines. Omni is on the left and original H3 Ref2VA on the right. Select a preview to open the full comparison. The MP4 plays Omni’s audio by default. Select the second track in a compatible player to hear H3.

**Jump to**　[01 Velvet on stage](#clip-01)　·　[02 Lacing up for rehearsal](#clip-02)　·　[03 Underwater shutter](#clip-03)


<a id="clip-01"></a>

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


<a id="clip-02"></a>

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


<a id="clip-03"></a>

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


<a id="multiref"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/ranking-dark.svg"><img src="pages/assets/readme/icons/ranking.svg" width="28" height="28" align="absmiddle" alt=""></picture> Benchmarks

**MultiRef-Compass B1–B3 · multi-reference generation.** Ranks are recomputed from the published scores and our local runs.

### Overall leaderboard

**First among open models, third overall.** Only Seedance 2.0 and Gemini-Omni rank higher. Across 13 metrics, Omni ranks ahead of Kling 3.0, HappyHouse 1.1, MiniMax-H3, Wan 2.7 and Vidu Q3-Mix.

![Overall · Mean rank across 13 metrics, lower is better](pages/assets/feature/overall-en.png)

Using the two-decimal values above, the gap between Omni (3.69) and second-place Gemini-Omni (3.62) is **0.07** in mean rank. That difference alone tells us neither the size of a quality gap nor its statistical significance.

### Open models

Across the seven video metrics shared by all four open models, **Omni leads with a mean rank of 1.43**, followed by MiniMax-H3 Ref2VA, SkyReels-V3 and Wan2.1-VACE.

![Open models · Mean rank across 7 shared video metrics, lower is better](pages/assets/feature/open-en.png)

### Omni vs MiniMax-H3 Ref2VA

**Ahead on 9 of 13 metrics across 300 matched pairs.** Omni scores higher on video technical quality (VTQ) in **203** pairs, H3 Ref2VA in 97, with 0 ties. The two models rank #3 and #6 overall. Paired 95% confidence intervals for the gains in video technical quality and sound source correctness were above zero.

**Best in class on 3 of 13 metrics:** character binding (BC) **4.9300**, sound source correctness (SC) **4.9798** and speech content accuracy (SCA) **4.8861**.

| Model | Overall | Video quality | Entity fidelity | Binding (BC) | Sound source (SC) | Speech accuracy (SCA) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Seedance 2.0 | #1 | **0.2225** | **0.6104** | 4.6360 | 4.8492 | 4.7850 |
| **EverWorld-Omni-1.0** | #3 | 0.2141 | 0.6024 | **4.9300** | **4.9798** | **4.8861** |
| MiniMax-H3 Ref | #6 | 0.2027 | 0.5997 | 4.9044 | 4.7055 | 4.8762 |

*Bold marks the highest score in each column.*

Seedance 2.0 leads these three models in video quality and entity fidelity. Omni scores higher on 5 metrics than the published Seedance 2.0 results.

<details>
<summary><b>How we ranked the models</b></summary>
<br>

We combined eight entries from [MultiRef-Compass Tables 2 and 3](https://arxiv.org/html/2607.14189v1) with local results for Omni and H3. We ranked every available score per metric and averaged the 13 ranks for complete entries. Two video-only models lack audio scores. We reranked the four open models on their shared metrics. Both comparisons include this preview. Sample counts and review procedures vary, so the results apply only to the multi-reference comparisons shown here.

</details>

[All 13 scores and paired confidence intervals](docs/MULTIREF.md) · [Download CSV](pages/data/multiref.csv)


<a id="h3-comparison"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/layers-dark.svg"><img src="pages/assets/readme/icons/layers.svg" width="28" height="28" align="absmiddle" alt=""></picture> Architecture

**One generalist, four modes — and it outperforms the specialist.** Original [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) uses FL2VA for text, first-frame and first-to-last-frame generation, then switches to Ref2VA for multimodal references. Omni covers all four modes with one model and ranks ahead of the dedicated Ref2VA model on multi-reference generation.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/arch-en.svg">
  <img src="pages/assets/readme/arch-en.svg" alt="Architecture comparison: EverWorld-Omni-1.0 routes text, first frame, first + last frames and references to one 33B transformer; MiniMax-H3 uses FL2VA for the first three and Ref2VA for references" width="900">
</picture>

| Model | Generators | Text | First frame | First + last | References | Extra LoRAs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **EverWorld-Omni-1.0** | **1** | Omni | Omni | Omni | Omni | None |
| [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | None |
| [Pika H3 Flex](https://huggingface.co/Pika-Labs/Pika-H3-Flex) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | 2 task-specific |
| [HyperFlow for MiniMax-H3](https://github.com/Video-Rebirth/hyperflow) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | 1 shared |
| [HyperFlow H3 Flash (INT8)](https://huggingface.co/VideoRebirthAI/hyperflow-h3-flash) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | None |

*Generator counts cover the distinct Transformer checkpoints needed for all four modes. We count LoRAs separately and exclude text encoders and VAEs.*

Pika H3 Flex pairs each generator with its own six-step LoRA. HyperFlow shares one eight-step LoRA across both generators. HyperFlow H3 Flash is a separate compressed release. We show its INT8 version, which supports image, video and audio references. Pika and HyperFlow appear in the architecture comparison only; comparable B1–B3 results were unavailable. [VA20 I2VA evaluation](docs/REGRESSION.md)


<a id="roadmap"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/route-dark.svg"><img src="pages/assets/readme/icons/route.svg" width="28" height="28" align="absmiddle" alt=""></picture> Roadmap

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/roadmap-en.svg">
  <img src="pages/assets/readme/roadmap-en.svg" alt="EverWorld roadmap: Prototype (Oct–Nov 2026), EverWorld 1.0 (Dec 9, 2026), EverWorld-Omni-1.0 (now); next Omni-1.5 offline multimodal generation, Omni-2.0 control and memory, Omni-3.0 real-time generation; beyond: agentic video generation (Compose, Evolve)" width="900">
</picture>

[**EverWorld**](https://everworld.games/en/) aims to build a world-leading open real-time world model so anyone can create a virtual world, step inside and interact with it.

**EverWorld 1.0 (1.5B) ranked first in its parameter class.** Across [158 WBench Navi tasks](https://everworld.games/en/#wbench), it placed **first overall (75.2) and first in interaction (86.2)** among six models at or below 2B in our comparison. Starting with Wan2.1-1.3B, we gave players control of the camera; the model draws on previously seen parts of the scene to generate new views, validating interactive control and spatial memory at 1.5B. Navigation tests control and scene consistency; long-term memory requires separate evaluation.

**The next challenge is generation quality.** When players choose the viewpoint, the world has to hold up from every angle. Motion must feel plausible, characters have to remain recognizable across views, and sound must follow the action. We started EverWorld-Omni to build a state-of-the-art open multimodal video foundation model.

**EverWorld-Omni-1.0 is our first scaling milestone — the foundation the versions ahead build on.** The 50-step Base generates complete clips with 24 fps video and 32 kHz stereo sound. It ranks **#1 among open models and #3 overall** in our MultiRef-Compass comparison, ahead of MiniMax-H3, Kling 3.0 and Wan 2.7. Next, **Omni-1.5** raises offline multimodal generation: larger sets of more complex multimodal references, longer clips (e.g. 45 s) and stronger physics simulation. **Omni-2.0** brings the control and memory architecture from 1.0 to Omni for interactive controlled generation, measured on action response, consistency across viewpoints and persistence over long sessions. **Omni-3.0** takes generation into real time. Beyond that lies agentic video generation, where Compose and Evolve let agents with memory and goals shape the scene.

[![EverWorld roadmap for Play, Compose and Evolve](pages/assets/everworld-series.webp)](https://everworld.games/en/guide/)


<a id="overview"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/chip-dark.svg"><img src="pages/assets/readme/icons/chip.svg" width="28" height="28" align="absmiddle" alt=""></picture> Specifications

| | Component | Specification |
|:---:|:---|:---|
| <img src="pages/assets/readme/icons/t-chip.svg" width="22" height="22" align="absmiddle" alt=""> | **Transformer** | One unified model · 33,122,992,896 parameters in 15 shards (61.73 GiB) |
| <img src="pages/assets/readme/icons/t-layers.svg" width="22" height="22" align="absmiddle" alt=""> | **Modes** | T2VA · I2VA · FL2VA · REF2VA |
| <img src="pages/assets/readme/icons/t-play.svg" width="22" height="22" align="absmiddle" alt=""> | **Output** | 24 fps video · 32 kHz stereo sound · 4–15 s per request |
| <img src="pages/assets/readme/icons/t-clock.svg" width="22" height="22" align="absmiddle" alt=""> | **Sampling** | 50 Euler steps · video and audio shifts of 12 and 3 |
| <img src="pages/assets/readme/icons/t-file.svg" width="22" height="22" align="absmiddle" alt=""> | **Format** | Diffusers · 638 tensors in BF16 and FP32 |
| <img src="pages/assets/readme/icons/t-package.svg" width="22" height="22" align="absmiddle" alt=""> | **Base package** | `transformer/` and two schedulers · text encoder, tokenizer, processor and both VAEs from MiniMax-H3 |
| <img src="pages/assets/readme/icons/t-lock.svg" width="22" height="22" align="absmiddle" alt=""> | **Availability** | Private preview · inference SDK, weight manifest, verifier, and private Hugging Face weights at [`EverWorld/EverWorld-Omni-1.0`](https://huggingface.co/EverWorld/EverWorld-Omni-1.0). |
| <img src="pages/assets/readme/icons/t-shield.svg" width="22" height="22" align="absmiddle" alt=""> | **License** | SDK · [Apache-2.0](LICENSE) · Base weights · MiniMax H3 Community License Agreement ([NOTICE](NOTICE)) |


<a id="quickstart"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/terminal-dark.svg"><img src="pages/assets/readme/icons/terminal.svg" width="28" height="28" align="absmiddle" alt=""></picture> Quickstart

Python 3.10+, Git, FFmpeg and a compatible CUDA build of PyTorch. Sign in with `hf auth login` to access the private Hugging Face repository [`EverWorld/EverWorld-Omni-1.0`](https://huggingface.co/EverWorld/EverWorld-Omni-1.0), then load directly from Hugging Face or download a local copy.

```bash
# 1 · Install the SDK
python -m pip install -e ".[ui]"

# 2 · Authenticate with Hugging Face (required while the model repo is private)
hf auth login

# 3a · Generate directly from Hugging Face (loads MiniMax-H3 shared components + Omni transformer)
everworld-omni --model-id EverWorld/EverWorld-Omni-1.0 \
  --prompt "A ceramic cup lands on a wooden table with a soft clink. Rain taps the window." \
  --duration 10 --steps 50 --seed 42 --out "$HOME/omni-outputs/rain.mp4"

# 3b · Or download to a local directory, verify, and run offline
export OMNI_BASE=/path/to/EverWorld-Omni-1.0
export H3_COMPONENTS=/path/to/MiniMax-H3
hf download EverWorld/EverWorld-Omni-1.0 --local-dir "$OMNI_BASE"
python scripts/verify_weights.py "$OMNI_BASE"
everworld-omni --model-id "$OMNI_BASE" --base-components "$H3_COMPONENTS" \
  --prompt "A ceramic cup lands on a wooden table with a soft clink. Rain taps the window." \
  --duration 10 --steps 50 --seed 42 --out "$HOME/omni-outputs/rain.mp4"
```

The CLI uses your prompt as written. Pick one input combination per generation. A ten-second request aligns to 243 frames on the model’s temporal grid.

| Mode | Starting point | Add to the command |
|:---|:---|:---|
| <img src="pages/assets/readme/icons/t-text.svg" width="18" height="18" align="absmiddle" alt=""> T2VA | Text | No extra arguments |
| <img src="pages/assets/readme/icons/t-image.svg" width="18" height="18" align="absmiddle" alt=""> I2VA | First frame | `--first-frame start.png` |
| <img src="pages/assets/readme/icons/t-keyframes.svg" width="18" height="18" align="absmiddle" alt=""> FL2VA | First and last frames | `--first-frame start.png --last-frame end.png` |
| <img src="pages/assets/readme/icons/t-refs.svg" width="18" height="18" align="absmiddle" alt=""> REF2VA | Ordered references | `--ref image:cast.png --ref audio:voice.wav` |

For REF2VA, follow the [prompt format](docs/TECHNICAL_NOTES.md).

<details>
<summary><b>Local interface</b> · <code>app.py</code></summary>
<br>

```bash
python app.py --base-model "$OMNI_BASE" --base-components "$H3_COMPONENTS" \
  --output-dir "$HOME/omni-outputs"
```

</details>


## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/package-dark.svg"><img src="pages/assets/readme/icons/package.svg" width="28" height="28" align="absmiddle" alt=""></picture> Weights

The 50-step Base weights are hosted in the private Hugging Face repository [`EverWorld/EverWorld-Omni-1.0`](https://huggingface.co/EverWorld/EverWorld-Omni-1.0) alongside the [weight manifest](docs/WEIGHTS.md). The Base package contains `transformer/` and two schedulers. The text encoder, tokenizer, processor and both VAEs come from [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3). Use `--model-id EverWorld/EverWorld-Omni-1.0` directly after `hf auth login`, or download a local copy with `hf download EverWorld/EverWorld-Omni-1.0 --local-dir "$OMNI_BASE"`.

| Check | Command | What it does |
|:---|:---|:---|
| Quick | `python scripts/verify_weights.py "$OMNI_BASE"` | Configuration, routing, names, headers, precision, byte counts and manifest coverage |
| Full | `python scripts/verify_weights.py "$OMNI_BASE" --sha256` | Reads all 66.28 GB and compares every shard against its checksum |

[SHA-256 manifest](docs/SHA256SUMS) · [Shard sizes and package layout](docs/WEIGHTS.md)


<a id="scope-and-license"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/shield-dark.svg"><img src="pages/assets/readme/icons/shield.svg" width="28" height="28" align="absmiddle" alt=""></picture> License

This preview covers 50-step Base. Turbo and Prompt-8B are in development. The examples run independently of both. The SDK uses [Apache-2.0](LICENSE). The MiniMax H3 Community License Agreement in the model package governs the Base weights. See [NOTICE](NOTICE).

> MiniMax H3 is licensed under the MiniMax H3 Community License Agreement, Copyright © 2026 MiniMax. All Rights Reserved.

<div align="center"><sub><a href="https://everworld.games/en/">everworld.games</a>　·　<a href="#multiref">Benchmarks</a>　·　<a href="#quickstart">Quickstart</a>　·　<a href="docs/TECHNICAL_NOTES.md">Technical notes</a>　·　<a href="docs/MULTIREF.md">Full MultiRef results</a></sub></div>
