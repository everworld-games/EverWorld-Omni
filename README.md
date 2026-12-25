<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/banner-en-dark.svg">
  <img src="pages/assets/readme/banner-en-light.svg" alt="EverWorld-Omni-1.0 — An All-in-One Open Multimodal Video Foundation Model" width="900">
</picture>

<br>

**Advancing open video generation. Building towards real-time interactive worlds.**

Start with text, a first frame, a pair of keyframes or multimodal references. One 33B model generates the visuals, dialogue, sound effects and music together. Our goal is to build the world’s most capable open model for multimodal video generation, so anyone can create a world and interact with it in real time.

[![Hugging Face](https://img.shields.io/badge/%F0%9F%A4%97%20Hugging%20Face-EverWorld--Omni--1.0-ffd21e?labelColor=0a1620&style=flat-square)](https://huggingface.co/EverWorld/EverWorld-Omni-1.0) [![SDK license: Apache-2.0](https://img.shields.io/badge/SDK%20license-Apache--2.0-1b4a5e?labelColor=0a1620&style=flat-square)](LICENSE) [![Transformer: 33B](https://img.shields.io/badge/transformer-33B-1b4a5e?labelColor=0a1620&style=flat-square)](docs/WEIGHTS.md) [![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-1b4a5e?labelColor=0a1620&style=flat-square&logo=python&logoColor=white)](#quickstart) [![PyTorch 2.6+](https://img.shields.io/badge/PyTorch-2.6%2B-1b4a5e?labelColor=0a1620&style=flat-square&logo=pytorch&logoColor=white)](pyproject.toml)

| **#1** | **#3** | **9 / 13** | **33B** |
|:---:|:---:|:---:|:---:|
| Open models<br><sub>7 shared video metrics</sub> | Overall<br><sub>Mean rank on 13 metrics</sub> | Metrics ahead of H3<br><sub>Higher mean than Ref2VA</sub> | Parameters<br><sub>One unified backbone</sub> |

**[Project Page](https://everworld.games/en/omni/)　·　[News](#news)　·　[Weights](#weights)　·　[ComfyUI](docs/COMFYUI.md)　·　[Architecture](#h3-comparison)　·　[Benchmarks](#multiref) · [OmniVBench](#omnivbench)　·　[Quickstart](#quickstart)　·　[VRAM & Speed](docs/VRAM_BENCHMARK.md)　·　[Community & FAQ](docs/FAQ.md)　·　[简体中文](README.zh-CN.md)**

<sub>50-step Base ranks first among 4 open models and #3 of 8 overall on MultiRef-Compass B1–B3. <a href="docs/MULTIREF_TURBO.md">6-step Turbo</a> scores 4.5406/5 across nine judge metrics with <a href="docs/VRAM_BENCHMARK.md">7.24× faster Ref2VA generation</a>.</sub>

<sub>**Territory & Licence Notice**: Fine-tuned from MiniMax-H3. Model weights are governed by the MiniMax H3 Community License Agreement and are available only in the Applicable Territory (**excluding the EU, UK, Republic of Korea, and USA**). The SDK and scripts are Apache-2.0.</sub>


<a href="https://everworld.games/en/omni/#film"><img src="pages/assets/readme/watch.en.jpg" width="800" alt="Watch the 90-second Omni 1.0 film in English"></a>

**[Watch the 90-second film](https://everworld.games/en/omni/#film)** · [中文配音](https://everworld.games/zh/omni/#film) · [MP4](https://huggingface.co/EverWorld/EverWorld-Omni-1.0/resolve/main/assets/film-v3/omni.en.mp4) · [Captions](https://huggingface.co/EverWorld/EverWorld-Omni-1.0/resolve/main/assets/film-v3/omni.en.vtt) · [AI disclosure & credits](docs/FILM.md)

First run: [Text-to-video workflow](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/workflows/everworld_omni_t2va.json?download=true) · [ComfyUI setup](docs/COMFYUI.md) · [Run 6-step Turbo](#quickstart)


</div>


<a id="news"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/news-dark.svg"><img src="pages/assets/readme/icons/news.svg" width="28" height="28" align="absmiddle" alt=""></picture> News

- **2026-12-25** · [Turbo R5 step 60 EMA](docs/MULTIREF_TURBO.md) averaged 4.5406/5 across nine judge metrics on 300 cases, 0.0008 points behind Base. [View generation times](docs/VRAM_BENCHMARK.md)
- **2026-12-24** · **6-step Turbo** ([EverWorld-Omni-1.0-Turbo](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-Turbo)) completed full 300-case MultiRef-Compass evaluation and Diffusers packaging; **ComfyUI single-file weights (`bf16` / `fp8_scaled` / `int8_convrot`) + four starter workflows**, L20Z VRAM & latency benchmarks, and LoRA training recipes are now live.
- **2026-12-23** · EverWorld-Omni-1.0 is open: the inference SDK and the 50-step Base weights are on [GitHub](https://github.com/everworld-games/EverWorld-Omni) and [Hugging Face](https://huggingface.co/EverWorld/EverWorld-Omni-1.0).
- **2026-12-21** · The [EverWorld Omni 1.0 project page](https://everworld.games/en/omni/) goes live.
- **2026-12-09** · EverWorld 1.0 (1.5B) is released, first overall and first in interaction among six models at or below 2B on [WBench Navi](https://everworld.games/en/#wbench).



<a id="plan"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/plan-dark.svg"><img src="pages/assets/readme/icons/plan.svg" width="28" height="28" align="absmiddle" alt=""></picture> Open-source plan

- EverWorld-Omni-1.0 (50-step Base)
  - [x] Inference SDK and `everworld-omni` CLI
  - [x] Diffusers weights on Hugging Face
  - [x] Local Gradio interface
  - [x] Weight verifier, native-to-Diffusers and ComfyUI single-file converters
  - [x] MultiRef-Compass 300-case results with per-metric CSV
- EverWorld-Omni-1.0-Turbo (6-step)
  - [x] Weights, 6-step renoise SDK support and 300-case MultiRef-Compass report
- ComfyUI & ecosystem
  - [x] ComfyUI single-file packaging (`bf16` / `fp8_scaled` / `int8_convrot`) and four workflow JSONs
  - [x] LoRA training script and three starter recipes
- EverWorld-Omni-PE-1.0 (prompt model)
  - [ ] Weights


<details>
<summary><b>Contents</b></summary>

- [News](#news) · [Open-source plan](#plan) · [Abstract](#abstract) · [Highlights](#highlights)
- [Models and weights](#weights) · [Architecture](#h3-comparison) · [Benchmarks](#multiref) · [OmniVBench](#omnivbench)
- [Quickstart](#quickstart) · [Roadmap](#roadmap) · [Showcase](#showcase)
- [Scope and license](#scope-and-license) · [Acknowledgements](#acknowledgements) · [Star history](#star-history)


</details>


<a id="abstract"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/abstract-dark.svg"><img src="pages/assets/readme/icons/abstract.svg" width="28" height="28" align="absmiddle" alt=""></picture> Abstract

EverWorld-Omni-1.0 is an all-in-one open multimodal video foundation model. A single 33B transformer, fine-tuned from MiniMax-H3, covers text, first-frame, first-and-last-frame and multimodal-reference generation, producing 24 fps video with synchronized 32 kHz stereo sound in one pass. The original H3 release splits these tasks across two generators, FL2VA and Ref2VA. Omni serves all four with one set of weights.

In our MultiRef-Compass B1–B3 multi-reference comparison, Omni ranks #1 among open models and #3 overall, with higher mean scores than MiniMax-H3 Ref2VA on 9 of 13 metrics across 300 matched pairs. It is the first scaling milestone of EverWorld, which aims to build an open real-time interactive world model.



<a id="highlights"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/spark-dark.svg"><img src="pages/assets/readme/icons/spark.svg" width="28" height="28" align="absmiddle" alt=""></picture> Highlights

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/highlights-en-dark.svg">
  <img src="pages/assets/readme/highlights-en.svg" alt="Four inputs, one model: T2VA, I2VA, FL2VA and REF2VA share a single 33B generation backbone. Picture and sound together: 24 fps video with 32 kHz stereo. Beats the specialist: ahead on 9 of 13 metrics against H3 Ref2VA, with video quality 203–97 across 300 matched pairs" width="900">
</picture>



<a id="weights"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/package-dark.svg"><img src="pages/assets/readme/icons/package.svg" width="28" height="28" align="absmiddle" alt=""></picture> Models and weights

For a first render, start with [6-step Turbo in ComfyUI](docs/COMFYUI.md). Existing H3 users keep their encoder and both VAEs and need just one Omni file to replace FL2VA and Ref2VA. On a fresh install, plan for about 49.5 GiB on disk for Turbo INT8 and the three shared files, or 134 GiB for a Diffusers checkpoint and its [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) components. Allow extra cache space. These are not VRAM estimates.

| Model | Parameters | Input → Output | Status |
|:---|:---|:---|:---|
| **[EverWorld-Omni-1.0](https://huggingface.co/EverWorld/EverWorld-Omni-1.0)**<br><sub>50-step Base · unified backbone</sub> | 33B dense<br><sub>15 shards · 61.73 GiB</sub> | Text / first frame / keyframe pair / references<br>→ 24 fps video + 32 kHz stereo | **Weights public**<br><sub>Open download</sub> |
| **[EverWorld-Omni-1.0-Turbo](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-Turbo)**<br><sub>6 steps · R5 step 60 EMA</sub> | 33B dense<br><sub>15 shards · 61.73 GiB</sub> | The same four modes<br>→ 6-step renoise sampling, no extra LoRA | **Available**<br><sub>[300-case report](docs/MULTIREF_TURBO.md)</sub> |
| **[EverWorld-Omni-1.0-ComfyUI](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI)**<br><sub>ComfyUI single-file · `bf16` / `fp8_scaled` / `int8_convrot`</sub> | Base & Turbo<br><sub>31.67 / 31.70 / 61.73 GiB</sub> | One file for FL2VA and Ref2VA<br>→ 4 starter workflow JSONs included | **Weights public**<br><sub>See [ComfyUI Guide](docs/COMFYUI.md)</sub> |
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

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/layers-dark.svg"><img src="pages/assets/readme/icons/layers.svg" width="28" height="28" align="absmiddle" alt=""></picture> True Omni architecture · One generalist, four modes

**A single 33B generator can outperform a specialist.** Original [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) uses FL2VA for text, first-frame and first-to-last-frame generation, then switches to Ref2VA for multimodal references. Omni covers all four modes with one model and ranks ahead of the dedicated Ref2VA model on multi-reference generation.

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

Pika H3 Flex pairs each generator with its own six-step LoRA. HyperFlow shares one eight-step LoRA across both generators. HyperFlow H3 Flash is a separate compressed release. We show its INT8 version, which supports image, video and audio references. We include Pika and HyperFlow in the architecture comparison only. Comparable B1–B3 results were unavailable. [VA20 I2VA evaluation](docs/REGRESSION.md)



<a id="multiref"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/ranking-dark.svg"><img src="pages/assets/readme/icons/ranking.svg" width="28" height="28" align="absmiddle" alt=""></picture> Competing with the world's leading video models

**First among open models and third overall in our MultiRef-Compass multi-reference comparison.** Only Seedance 2.0 and Gemini-Omni rank higher. Across 13 metrics, Omni ranks ahead of Kling 3.0, HappyHouse 1.1, MiniMax-H3, Wan 2.7 and Vidu Q3-Mix.

![Overall · Mean rank across 13 metrics, lower is better](pages/assets/feature/overall-en.png)

Omni completed **300/300** generations. Using the two-decimal values above, the gap between Omni (3.69) and second-place Gemini-Omni (3.62) is **0.07** in mean rank. That difference alone tells us neither the size of a quality gap nor its statistical significance.

### First among open models in MultiRef-Compass multi-reference comparison

Across the seven video metrics shared by all four open models, **Omni leads with a mean rank of 1.43**, followed by MiniMax-H3 Ref2VA, SkyReels-V3 and Wan2.1-VACE.

![Open models · Mean rank across 7 shared video metrics, lower is better](pages/assets/feature/open-en.png)

### Beyond MiniMax-H3 · Ahead on 9 of 13 metrics

Across 300 matched pairs, **Omni scored higher on video technical quality (VTQ) in 203 cases**. Original H3 Ref2VA scored higher in 97, with 0 ties. The two models ranked #3 and #6 overall, respectively. The paired 95% confidence intervals for gains in video technical quality and sound source correctness were above zero.

| Character binding (BC) | Sound source correctness (SC) | Speech content accuracy (SCA) |
|---|---|---|
| **4.9300** · Does the right character perform the action? | **4.9798** · Does the sound come from the right source? | **4.8861** · Do the spoken words match the script? |

| Model | Cases | Overall | Video quality | Entity fidelity | Binding | Sound source | Speech accuracy |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Seedance 2.0 | 282/300 | #1 | **0.2225** | **0.6104** | 4.6360 | 4.8492 | 4.7850 |
| **EverWorld-Omni-1.0** | 300/300 | #3 | 0.2141 | 0.6024 | **4.9300** | **4.9798** | **4.8861** |
| MiniMax-H3 Ref | 300/300 | #6 | 0.2027 | 0.5997 | 4.9044 | 4.7055 | 4.8762 |

Seedance 2.0 leads these three models in video quality and entity fidelity. Omni scores higher on 5 metrics than the published Seedance 2.0 results.

<details>
<summary><b>How we ranked the models</b></summary>

We combined eight entries from [MultiRef-Compass Tables 2 and 3](https://arxiv.org/html/2607.14189v1) with local results for Omni and H3. We ranked every available score per metric and averaged the 13 ranks for complete entries. Two video-only models lack audio scores. We reranked the four open models on their shared metrics. Both comparisons include this release. Sample counts and review procedures vary, so the results apply only to the multi-reference comparisons shown here.

</details>

[All 13 scores and paired confidence intervals](docs/MULTIREF.md) · [Download Base CSV](pages/data/multiref.csv)

### 6-step Turbo · 7.24× faster generation

Across **300 Ref2VA cases** on MultiRef-Compass B1–B3, **R5 step 60 EMA** averaged **4.5406/5** on nine judge metrics, just **0.0008** behind 50-step Base at **4.5414/5**. MiniMax-H3 Ref scored 4.4941/5.

Mean generation time for a 10.125-second clip at 1344 × 768 fell from **811.0 s** to **112.1 s**, a **86.2%** reduction. Both runs used two GPUs per clip and cached conditioning. Timing includes denoising and audio/video decoding, excluding model loading, input encoding and file output. [Timing method and breakdown](docs/VRAM_BENCHMARK.md)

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

### OmniVBench · 768P reference-to-video generation

**Base scored 71.79 overall, 1.36 points above MiniMax-H3 in the same run.** The largest gains were in motion (+3.41) and style (+2.95). Six-step Turbo led the three models on video quality at **44.52**.

All three models generated at **1344 × 768 (768P)**. The 813 cases, 18 tasks, seven families and scoring rules match the [official OmniVBench protocol](https://wxliii.github.io/OmniVBench/benchmark.html). EverWorld ran this comparison independently.

| Model | Steps | Overall | RF | IR | VQ |
| --- | ---: | ---: | ---: | ---: | ---: |
| EverWorld-Omni-1.0 Base | 50 | **71.79** | **77.82** | **93.46** | 44.09 |
| EverWorld-Omni-1.0-Turbo | 6 | 70.52 | 74.50 | 92.54 | **44.52** |
| MiniMax-H3 Ref2VA | 50 | 70.43 | 74.10 | 93.34 | 43.86 |

RF measures reference fidelity, IR instruction realization and VQ video quality. The judge filtered one Turbo case for RF and IR (812 each). All other scores use 813 cases.

[All seven families, 18 tasks and methods](docs/OMNIVBENCH.md) · [Download CSV](pages/data/omnivbench.csv)

<a id="quickstart"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/terminal-dark.svg"><img src="pages/assets/readme/icons/terminal.svg" width="28" height="28" align="absmiddle" alt=""></picture> Quickstart

Using ComfyUI? [Start with a single file](docs/COMFYUI.md); no SDK required. For the CLI, install Python 3.10+, Git, FFmpeg with H.264 encoding and matching CUDA builds of PyTorch, torchvision and torchaudio. The first run also downloads the shared H3 components. For GPUs that cannot fit the BF16 transformer, start with the quantized ComfyUI path.

```bash
git clone https://github.com/everworld-games/EverWorld-Omni.git
cd EverWorld-Omni
python -m pip install -e .
ffmpeg -version
everworld-omni --variant turbo --cpu-offload \
  --prompt "A ceramic cup lands on a wooden table with a soft clink. Rain taps the window." \
  --duration 5 --width 768 --height 448 --seed 42 --out "$HOME/omni-outputs/rain_turbo.mp4"
```

Turbo uses six steps. Switch to `--variant base` for the separate 50-step checkpoint. [Offline setup](docs/WEIGHTS.md#offline) reuses downloaded components. Choose one input combination per generation. The SDK accepts targets of 5–15 seconds; five seconds aligns to 124 frames and ten to 243.

| Mode | Starting point | Add to the command |
|---|---|---|
| <img src="pages/assets/readme/icons/t-text.svg" width="18" height="18" align="absmiddle" alt=""> T2VA | Text | No extra arguments |
| <img src="pages/assets/readme/icons/t-image.svg" width="18" height="18" align="absmiddle" alt=""> I2VA | First frame | `--first-frame start.png` |
| <img src="pages/assets/readme/icons/t-keyframes.svg" width="18" height="18" align="absmiddle" alt=""> FL2VA | First and last frames | `--first-frame start.png --last-frame end.png` |
| <img src="pages/assets/readme/icons/t-refs.svg" width="18" height="18" align="absmiddle" alt=""> REF2VA | Ordered references | `--ref image:cast.png --ref audio:voice.wav` |

For REF2VA, follow the [prompt format](docs/TECHNICAL_NOTES.md). To open the local interface, run the following command.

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
| `--first-frame` | — | First keyframe image for I2VA and FL2VA |
| `--last-frame` | — | Last keyframe image for FL2VA |
| `--ref` | — | Reference media, repeatable, in prompt order; prefix `image:` `video:` `av:` or `audio:`, otherwise the extension decides |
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


<a id="roadmap"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/route-dark.svg"><img src="pages/assets/readme/icons/route.svg" width="28" height="28" align="absmiddle" alt=""></picture> From 1.5B to 33B · The road to real-time interaction

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/roadmap-en.svg">
  <img src="pages/assets/readme/roadmap-en.svg" alt="EverWorld roadmap: Prototype, EverWorld 1.0 and EverWorld-Omni-1.0, then Omni-1.5 offline generation, Omni-2.0 control and memory, Omni-3.0 real-time generation and agentic video generation" width="900">
</picture>

[**EverWorld**](https://everworld.games/en/) aims to build a world-leading open real-time world model so anyone can create a virtual world, step inside and interact with it.

| Stage | Progress |
|---|---|
| **Oct–Nov 2026 · Prototype** | Starting with Wan2.1-1.3B, we added camera control, geometry and spatial memory so the model can draw on earlier views as it explores. |
| **Dec 9, 2026 · EverWorld 1.0** | Across [158 WBench Navi tasks](https://everworld.games/en/#wbench), the 1.5B model placed **first overall (75.2) and first in interaction (86.2)** among six models at or below 2B. Navigation tests control and scene consistency. Long-term memory requires separate evaluation. |
| **Now · EverWorld-Omni-1.0** | From 1.5B to 33B, our first scaling milestone. The 50-step Base generates 24 fps video with 32 kHz stereo sound. |

**The next challenge is generation quality.** When players choose the viewpoint, the world has to hold up from every angle. Motion must feel plausible, characters have to remain recognizable across views, and sound must follow the action.

| What comes next | Goal |
|---|---|
| **Omni-1.5** · Offline multimodal generation | Larger sets of more complex multimodal references, stronger physics simulation and longer clips, for example 45 seconds. |
| **Omni-2.0** · Control and memory | Bring the control and memory architecture from EverWorld 1.0 to Omni. Measure action response, consistency across viewpoints and whether world state persists over long sessions. |
| **Omni-3.0** · Real-time generation | Combine streaming generation with few-step inference to shorten the time between a player's action and the response on screen. |
| **Beyond** · Agentic video generation | Compose orchestrates space and scene rules. In Evolve, agents with memory and goals act on their own and keep the world changing. |

[![EverWorld roadmap for Play, Compose and Evolve](pages/assets/everworld-series.webp)](https://everworld.games/en/guide/)



<a id="showcase"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/film-dark.svg"><img src="pages/assets/readme/icons/film.svg" width="28" height="28" align="absmiddle" alt=""></picture> Showcase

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

[![Velvet on stage · Omni / MiniMax-H3 · A new costume for the same character](pages/assets/comparison/velvet.webp)](pages/assets/comparison/velvet.mp4)

Omni swaps the mushroom hat and green cape for dark velvet. The kitten keeps its orange and white markings as it turns from profile to close-up.

<sub>`4.00 s` Profile　`9.08 s` Scroll reveal　·　[Play the dual-view clip](pages/assets/comparison/velvet.mp4)　·　[Stills](pages/assets/comparison/velvet.jpg)</sub>

<details>
<summary>Prompt and what to compare</summary>

Pause at the scroll reveal. Omni matches the hat to the velvet coat, while H3 keeps the mushroom hat from the references.

> @Image1 wears a gothic velvet coat with dark metal accessories and a matching hat

<p lang="en">@Image1, @Image2, and @Image3 show the same person. @Image1; Scene 1: A wide establishing shot in a toy animation style. A fairy-tale strings track supports the setting. @Image1 stands in the backstage of a small theater, framed by heavy, draped velvet curtains. @Image1 wears a gothic velvet coat with dark metal accessories and a matching hat, maintaining a forward-facing posture with a neutral, curious expression. Scene 2: A medium shot. @Image2 slowly rotates to the left, peering into the dim theater wings with a side-facing posture. The dark metal buttons and a pendant catch the faint stage light. Scene 3: A close-up shot. @Image3 briskly turns back to face forward, shifting to an expression of calm determination. Detailed dark metal earrings and a brooch are visible on the velvet attire. Scene 4: A final holding shot. @Image1 reveals a small ornate scroll, holding it firmly. @Image1 maintains a stable, poised stance against the velvet backdrop, looking directly ahead with a subtle, confident smile.</p>

</details>

<a id="laces"></a>

**Rehearsal　·　Precise direction for each character**

[![Rehearsal · Omni / MiniMax-H3 · Precise direction for each character](pages/assets/comparison/laces.webp)](pages/assets/comparison/laces.mp4)

Omni gives the woman in image 2 the requested mint jacket and white pants, keeps her patterned scarf and has her kneel to tie the other dancer’s shoe.

<sub>`4.04 s` Outfit　`4.68 s` Heel　`8.88 s` Laces　·　[Play the dual-view clip](pages/assets/comparison/laces.mp4)　·　[Stills](pages/assets/comparison/laces.jpg)</sub>

<details>
<summary>Prompt and what to compare</summary>

At four seconds, the woman in H3 still wears black. In Omni, the close-up then follows her hands as she adjusts the heel and tightens the yellow laces.

> @Image2, wearing a mint-green jacket and white pants, kneels down to adjust the fit of @Image3.

<p lang="en">@Image1 is one subject, @Image2 is another subject, and @Image3 is the object. In a large industrial rehearsal room with raw architectural details and work lights, @Image1 slides one foot into @Image3. An ambient music track supports the setting. @Image2, wearing a mint-green jacket and white pants, kneels down to adjust the fit of @Image3. The sound of footsteps accompanies the action. @Image2 pulls the back of @Image3 into place and then tightens @Image3 firmly, with the focused lighting of the rehearsal space highlighting the action throughout the sequence.</p>

</details>

<a id="reef"></a>

**Underwater shutter　·　Fine details survive the close-up**

[![Underwater shutter · Omni / MiniMax-H3 · Fine details survive the close-up](pages/assets/comparison/reef.webp)](pages/assets/comparison/reef.mp4)

Omni brings the character, camera and reef together from three images. Even as the camera covers the character’s face, the ear flaps and green scarf remain visible.

<sub>`2.50 s` Wide shot　`7.33 s` Close-up　·　[Play the dual-view clip](pages/assets/comparison/reef.mp4)　·　[Stills](pages/assets/comparison/reef.jpg)</sub>

<details>
<summary>Prompt and what to compare</summary>

Compare the close-up with image 1. Omni retains the hat and scarf. H3 reveals round ears and drops both accessories.

> @Image1 holds @Image2, raises @Image2 to eye level, adjusts the ring on @Image2

<p lang="en">@Image1 is the person, @Image2 is the object, and @Image3 is the background. In a cartoon style, @Image1, who is @Image1, is exploring @Image3&#39;s underwater coral reef. @Image1 wears a purple adventure vest with orange trim and rounded boots. As the sequence continues, @Image1 says, &#34;This place makes the moment feel real&#34;. @Image1 holds @Image2, raises @Image2 to eye level, adjusts the ring on @Image2, and presses the button on @Image2 to capture the surroundings.</p>

</details>

<a id="orbit"></a>

**Hologram　·　A gesture brings the display to life**

![Hologram · Omni / MiniMax-H3 · A gesture brings the display to life](pages/assets/comparison/orbit.webp)

Both astronauts raise a hand. Eight seconds in, a cyan hologram lights up beside the fingertips in Omni. In H3, the hand moves through empty air.

<sub>`7.62 s` The gesture　`8.75 s` Display on　·　[Play on the project page](https://everworld.games/en/omni/#showcase)</sub>

<details>
<summary>Prompt and what to compare</summary>

Compare the two moments. None of the three references shows a display. The instruction to adjust it comes in the final sentence.

> The astronaut reacts to new data, pauses, makes a small hand gesture to adjust a holographic interface, then turns and holds still.

<p lang="en">@Image1, @Image2, and @Image3 show the same person. In a polished sci-fi animation style, @Image1&#39;s @Image1 begins with a neutral gaze. A pulsing sci-fi synth music track supports the setting. @Image2&#39;s @Image1 slowly tilts the head, scanning the horizon with focused intensity. Upon checking a display, @Image3&#39;s @Image1 shows a warm, wide smile. Suddenly, the expression shifts to surprise as if reacting to a new data readout. @Image1&#39;s @Image1 maintains an alert posture while glancing across the space ahead. During the remaining seconds, @Image2&#39;s @Image1 adds a measured pause, a small hand gesture to adjust a holographic interface, a controlled body turn, and a final steady pose, letting the action unfold clearly across the full ten-second duration.</p>

</details>

### I2VA　Image to video

From one starting image. Compare motion, camera and sound.

<a id="kiln"></a>

**Kiln fire　·　A slow pullback reveals the potter’s workshop**

![Kiln fire · Omni / MiniMax-H3 · A slow pullback reveals the potter’s workshop](pages/assets/comparison/kiln.webp)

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

![Empty court · Omni / MiniMax-H3 · The bounce recedes with the ball](pages/assets/comparison/court.webp)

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

![Storm front · Omni / MiniMax-H3 · A lone figure gives the storm its scale](pages/assets/comparison/storm.webp)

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

![Whales overhead · Omni / MiniMax-H3 · A whale call rises above the score](pages/assets/comparison/whales.webp)

As one whale passes overhead, a second emerges between the towers. In Omni, a distinct call climbs above the rumble and falls away. In H3, the low call blends into the strings.

<sub>`4.50 s` listen to each original track　·　[Play on the project page](https://everworld.games/en/omni/#showcase)</sub>

<details>
<summary>Prompt and what to compare</summary>

Play from 4.50 seconds on each track. Listen for the rising and falling pitch just as the whale crosses the skyline.

> Whales weave through clouds over a city. Their low songs echo between towers, punctuated by the scrape of fins against antennas.

<p lang="en">Gigantic whales weave through the clouds above the city, their deep, melodious songs echoing through the urban canyons. Occasionally, their fins graze the antennas of skyscrapers, producing a loud metallic scraping sound.</p>

</details>


<sub>References and prompts from [MultiRef-Compass](https://huggingface.co/datasets/zxhhhhhh/MultiRef-Compass) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and [VABench](https://github.com/tanABCC/VABench) under Apache 2.0, scaled to fit and excerpted. Kiln fire and Empty court come from a 20-case evaluation with different encoding pipelines.</sub>



<a id="community"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/spark-dark.svg"><img src="pages/assets/readme/icons/spark.svg" width="28" height="28" align="absmiddle" alt=""></picture> Community & Ecosystem

- **ComfyUI single-file & workflows**: [ComfyUI Guide](docs/COMFYUI.md) · [`comfyui/workflows/`](comfyui/workflows/) (T2VA / I2VA / FL2VA / REF2VA templates loading one unified Omni file in both FL2VA and Ref2VA slots)
- **LoRA training & starter recipes**: Because Omni matches the MiniMax-H3 transformer geometry, one LoRA applies across all four modes. Use `scripts/train_lora.py` (dual PEFT + ComfyUI LoRA export) and three starter configs in [`configs/lora_examples/`](configs/lora_examples/); see [LoRA Training Guide](docs/LORA_TRAINING.md)
- **FAQ & commercial eligibility**: [FAQ](docs/FAQ.md) (MiniMax H3 Community License commercial terms, territory scope, RTX 4090/5090 VRAM setup)
- **Community works & discussion**: Share quantizations, LoRAs, workflows and clips in [GitHub Discussions](https://github.com/everworld-games/EverWorld-Omni/discussions) to be featured in [Community Works](docs/COMMUNITY.md)



<a id="scope-and-license"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/shield-dark.svg"><img src="pages/assets/readme/icons/shield.svg" width="28" height="28" align="absmiddle" alt=""></picture> Scope and license

This release ships the inference SDK, 50-step Base weights, 6-step Turbo weights, ComfyUI single-file converters & four workflows, and LoRA training scripts. EverWorld-Omni-PE-1.0 is still training. The SDK uses [Apache-2.0](LICENSE). Both Base and Turbo weights are fine-tuned from `MiniMaxAI/MiniMax-H3` and are governed by the MiniMax H3 Community License Agreement (**excluding the EU, UK, Republic of Korea, and USA**). See [NOTICE](NOTICE) and [FAQ](docs/FAQ.md).

> MiniMax H3 is licensed under the MiniMax H3 Community License Agreement, Copyright © 2026 MiniMax. All Rights Reserved.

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

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/ack-dark.svg"><img src="pages/assets/readme/icons/ack.svg" width="28" height="28" align="absmiddle" alt=""></picture> Acknowledgements

EverWorld-Omni-1.0 builds on these projects.

- [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3): the base model, text encoder and both VAEs
- [Diffusers](https://github.com/huggingface/diffusers): the modular inference pipeline
- [MultiRef-Compass](https://huggingface.co/datasets/zxhhhhhh/MultiRef-Compass): multi-reference benchmark and showcase inputs (CC BY 4.0)
- [VABench](https://github.com/tanABCC/VABench): first-frame and text-to-video benchmark and showcase inputs (Apache 2.0)



<a id="star-history"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/star-dark.svg"><img src="pages/assets/readme/icons/star.svg" width="28" height="28" align="absmiddle" alt=""></picture> Star history

[![Star History Chart](https://api.star-history.com/svg?repos=everworld-games/EverWorld-Omni&type=Date)](https://star-history.com/#everworld-games/EverWorld-Omni&Date)

<div align="center"><sub><a href="https://everworld.games/en/omni/">everworld.games</a>　·　<a href="https://huggingface.co/EverWorld/EverWorld-Omni-1.0">Hugging Face</a>　·　<a href="#multiref">Benchmarks</a>　·　<a href="docs/TECHNICAL_NOTES.md">Technical notes</a>　·　<a href="docs/MULTIREF.md">Full MultiRef results</a></sub></div>
