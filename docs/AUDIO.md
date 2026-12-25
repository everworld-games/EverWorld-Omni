# Synchronized Audio · Evaluation, Architecture & Progress

[简体中文](AUDIO.zh-CN.md) · [Overview](../README.md) · [MultiRef Base](MULTIREF.md) · [MultiRef Turbo](MULTIREF_TURBO.md) · [VA20 evaluation](REGRESSION.md) · [Inference notes](TECHNICAL_NOTES.md)

**EverWorld-Omni-1.0 generates 32 kHz stereo audio jointly with 24 fps video inside one 33B transformer across all four modes (T2VA, I2VA, FL2VA and REF2VA).** Both 50-step Base and 6-step Turbo produce dialogue, action-driven sound effects, ambient soundscapes and non-diegetic music in a single pass.

- On the six audio metrics of **MultiRef-Compass B1–B3** (300 matched Ref2VA cases), **50-step Base** ties Seedance 2.0 at a **3.33** descriptive mean rank across all 8 audio-capable models, ranks **#1** on Sound Source Correctness (`SC`: **4.9798**) and Speech Content Accuracy (`SCA`: **4.8861**), and **#2** on Lip Synchronization (`SLS`: **4.1659**).
- **Six-step Turbo (R5 step 60 EMA)** outscores MiniMax-H3 Ref on **all 6 audio metrics** and outscores 50-step Base on **5 of 6**, with paired 95% confidence intervals strictly above zero on Audio Technical Quality (`ATQ`: **7.4923**), Lip Synchronization (`SLS`: **4.2895**) and Sound Source Correctness vs H3 (`SC`: **4.9397**).

## MultiRef-Compass B1–B3 · Six audio metrics

### Matched local comparison · Base, Turbo and MiniMax-H3 Ref

All three models ran the same 300 Ref2VA cases (243 frames, 1344 × 768, 24 fps, 32 kHz stereo) under a shared local evaluation protocol. Each mean uses all eligible cases for that model; each paired Δ uses only the intersection of eligible cases (20,000 board-stratified bootstrap draws, seed 42). **Bold deltas** have a 95% confidence interval that excludes zero.

| Metric | Turbo (6 steps) | Base (50 steps) | H3 Ref (50 steps) | Turbo vs Base Δ (95% CI) | Turbo vs H3 Δ (95% CI) | Base vs H3 Δ (95% CI) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `ATQ` · Audio technical quality | **7.4923** | 7.4222 | 7.4254 | **+0.0701** [+0.0276, +0.1134] | **+0.0669** [+0.0083, +0.1252] | -0.0032 [-0.0690, +0.0602] |
| `SLS` · Lip synchronization | **4.2895** | 4.1659 | 4.0723 | **+0.2073** [+0.0738, +0.3439] | **+0.2267** [+0.0302, +0.4242] | +0.0252 [-0.1944, +0.2447] |
| `ESM` · Event–sound match | **4.4079** | 4.2667 | 4.2417 | +0.1471 [-0.0147, +0.3137] | +0.1429 [-0.0635, +0.3439] | +0.0163 [-0.1793, +0.2120] |
| `SC` · Sound source correctness | 4.9397 | **4.9798** | 4.7055 | -0.0406 [-0.1218, +0.0406] | **+0.2699** [+0.1350, +0.4294] | **+0.2469** [+0.1235, +0.3951] |
| `AT` · Audio instruction following | **4.5266** | 4.4444 | 4.3527 | +0.0821 [-0.0773, +0.2415] | +0.1739 [+0.0000, +0.3478] | +0.0918 [-0.0966, +0.2802] |
| `SCA` · Speech content accuracy | **4.9010** | 4.8861 | 4.8762 | +0.0149 [-0.0198, +0.0693] | +0.0248 [-0.0149, +0.0792] | +0.0099 [-0.0099, +0.0297] |

Eligible counts (`Turbo / Base / H3 Ref`) and paired win/tie/loss records:

| Metric | Eligible `n` (Turbo / Base / H3) | Pairs & W/T/L · Turbo vs Base | Pairs & W/T/L · Turbo vs H3 | Pairs & W/T/L · Base vs H3 |
| --- | ---: | ---: | ---: | ---: |
| `ATQ` | 300 / 300 / 300 | 300 · 169/0/131 | 300 · 181/0/119 | 300 · 162/0/138 |
| `SLS` | 110 / 117 / 62 | 103 · 61/7/35 | 48 · 27/4/17 | 54 · 24/3/27 |
| `ESM` | 228 / 225 / 211 | 204 · 54/111/39 | 189 · 46/100/43 | 184 · 49/85/50 |
| `SC` | 199 / 198 / 163 | 197 · 1/193/3 | 163 · 14/148/1 | 162 · 13/149/0 |
| `AT` | 207 / 207 / 207 | 207 · 20/171/16 | 207 · 27/166/14 | 207 · 27/160/20 |
| `SCA` | 202 / 202 / 202 | 202 · 3/196/3 | 202 · 5/194/3 | 202 · 3/198/1 |

Source data: [Base CSV](../pages/data/multiref.csv) · [Base JSON](../pages/data/multiref.json) · [Turbo CSV](../pages/data/multiref_turbo.csv) · [Turbo JSON](../pages/data/multiref_turbo.json).

### Descriptive context across all 8 audio-capable models

The table below isolates the six audio columns and per-metric ranks from the [Base leaderboard](MULTIREF.md), combining six closed entries from MultiRef-Compass v1 Tables 2–3 with the local evaluations of EverWorld-Omni-1.0 (50-step Base) and MiniMax-H3 Ref. Video-only open baselines (`SkyReels-V3`, `Wan2.1-VACE`) do not generate audio.

| Model | Access | Mean rank 6 ↓ | `ATQ` | `SLS` | `ESM` | `SC` | `AT` | `SCA` |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **EverWorld-Omni-1.0** | Open weights | **3.33** | 7.4222 (#4) | 4.1659 (#2) | 4.2667 (#7) | **4.9798 (#1)** | 4.4444 (#5) | **4.8861 (#1)** |
| Seedance 2.0 | Closed | **3.33** | 7.4562 (#2) | 3.1727 (#4) | **4.8528 (#1)** | 4.8492 (#6) | 4.6377 (#2) | 4.7850 (#5) |
| Kling 3.0 | Closed | 3.67 | 7.3333 (#5) | 2.8560 (#7) | 4.8421 (#2) | 4.8792 (#4) | **4.7101 (#1)** | 4.8630 (#3) |
| Gemini-Omni | Closed | 3.83 | 7.3126 (#6) | **4.5333 (#1)** | 4.8079 (#4) | 4.8933 (#3) | 4.6114 (#3) | 4.7233 (#6) |
| HappyHouse 1.1 | Closed | 4.00 | **7.7729 (#1)** | 3.0951 (#6) | 4.8181 (#3) | 4.9441 (#2) | 4.1932 (#8) | 4.8537 (#4) |
| MiniMax-H3 Ref | Open weights | 5.17 | 7.4254 (#3) | 4.0723 (#3) | 4.2417 (#8) | 4.7055 (#8) | 4.3527 (#7) | 4.8762 (#2) |
| Vidu Q3-Mix | Closed | 6.17 | 7.1909 (#8) | 3.1603 (#5) | 4.7461 (#5) | 4.8308 (#7) | 4.5894 (#4) | 4.2830 (#8) |
| Wan 2.7 | Closed | 6.50 | 7.2296 (#7) | 2.7732 (#8) | 4.7458 (#6) | 4.8699 (#5) | 4.3816 (#6) | 4.4100 (#7) |

**Scope & remaining gaps.** Cross-source ranks are descriptive because checklist construction, review stages and sample eligibility differ between the paper and local runs. On this 8-model table, 50-step Base leads on sound-source attribution (`SC`), spoken accuracy (`SCA`) and open-weight lip sync (`SLS`), while trailing closed models on event–sound timing (`ESM`, #7) and audio instruction following (`AT`, #5). Six-step Turbo R5 lifts both (`ESM` `4.4079`, `AT` `4.5266`) and pushes `ATQ` (`7.4923`) above Seedance 2.0 (`7.4562`), while its paired intervals against Base on `ESM` and `AT` still include zero.

## VABench I2VA audio evaluation (VA20)

Beyond MultiRef-Compass Ref2VA, 50-step Base (Euler sampling, CFG 1, video shift 12, audio shift 3, TP2) was evaluated on a 20-case VABench I2VA subset; see [VA20 evaluation](REGRESSION.md) and [VA20 CSV](../pages/data/vabench.csv).

| Metric | Direction | n | EverWorld-Omni-1.0 | MiniMax-H3 |
| --- | :---: | ---: | ---: | ---: |
| `first_audiobox` · Audio aesthetics | ↑ | 20 | 3.677971 | **3.690218** |
| `second_clap` · Text–audio alignment | ↑ | 20 | **0.448570** | 0.377317 |
| `second_imagebind` · Audio–visual alignment | ↑ | 20 | **0.240905** | 0.234736 |
| `second_desync` · Mean AV offset (s) | ↓ | 20 | 0.735000 | **0.625000** |
| `third_alignment` · Multimodal alignment (1–5) | ↑ | 20 | **5.000000** | 4.900000 |
| `third_audio_reality` · Audio realism (1–5) | ↑ | 20 | **4.650000** | 4.550000 |
| `fourth_qa_audio` · Audio QA accuracy | ↑ | 20 | **0.789999** | 0.677500 |

Across all 11 VA20 metrics (including visual metrics in [REGRESSION.md](REGRESSION.md)), Omni leads on 8 and ties on 1 (`third_expressiveness`), with the largest audio gains in text–audio CLAP (`+0.0713`) and audio QA (`+0.1125`). Original MiniMax-H3 scores higher on AudioBox aesthetics (`3.6902` vs `3.6780`) and achieves lower mean AV offset (`0.625 s` vs `0.735 s`). Note that Omni and H3 used separate encoding pipelines in this 20-case run.

## Audio architecture, prompting & conditioning

- **Joint 32 kHz stereo latent space.** The unified 33B transformer denoises video latents (`[B, 24, T, H, W]`) and stereo audio latents (`[B, 32, 2, T_a]`) together, sharing the `MiniMax-H3` text encoder and `audio_vae` (`minimax_h3_audio_vae_fp32.safetensors`). Video and audio use separate modality schedulers with shifts **12** (video) and **3** (audio): 50 Euler steps for Base, and 6 stochastic re-noising steps on the base knot grid `(1.0, 0.75, 0.50, 0.25, 0.10, 0.04, 0.0)` for Turbo.
- **Audio-aware `caption_v4` prompt director (`everworld_omni/prompt_director.py`).**
  - **Inline audio–action binding:** action-driven sounds (footsteps, impacts, clinks, rustling) are woven directly into the matching shot sentence at the moment they happen and explicitly stop when motion ceases.
  - **Diegetic vs non-diegetic separation:** environmental ambience and on-screen SFX live in `overall_soundscape`, while pure background score with no on-screen instrument belongs strictly in `non_diegetic_music`.
  - **Speaker anchoring & silent-listener rules:** verbatim quoted speech is extracted into ordered `{{LINEk}}` placeholders with Unicode-script language tags and frontal mouth visibility cues; whenever two or more subjects appear alongside dialogue, adjacent sentences specify that non-speaking listeners keep their mouths closed to prevent misattributed lip movement.
- **Audio references & voice LoRA.**
  - In REF2VA and COMPOSED2VA, pass `--ref audio:voice.wav` (mapped to `<Audio N>`) or `--ref av:clip.mp4` (mapped to both `<Video N>` and `<Audio N>`), alongside a keyframe (`--first-frame`), image reference, or video reference. The [ComfyUI REF2VA starter workflow](../comfyui/workflows/everworld_omni_ref2va.json) exposes `ref_audio` and `ref_video_audio` inputs directly.
  - Because one transformer covers all four modes, a single [Character & Voice Identity LoRA](../configs/lora_examples/character_identity.yaml) (`video_shift: 12.0`, `audio_shift: 3.0`) preserves vocal timbre across T2VA, I2VA, FL2VA and REF2VA.

## Listening comparisons

Three matched showcase clips highlight audio behavior alongside video (full playback on the [EverWorld-Omni project page](https://everworld.games/en/omni/#showcase) and [film notes](FILM.md)):

| Mode | Case | What to listen for | Measured evidence |
| --- | --- | --- | --- |
| I2VA | [Empty court](../README.md#court) | Spatial distance attenuation as the basketball bounces across the gym | First-to-last bounce RMS drop **27.9 dB** (Omni) vs **4.8 dB** (H3), 0.49 s windows at 2.60 s and 8.92 s |
| I2VA | [Kiln fire](../README.md#kiln) | Fire crackle softens as the camera pulls back to reveal pottery and window | Matched I2VA showcase from the 20-case VA20 evaluation |
| T2VA | [Whales overhead](../README.md#whales) | Distinct rising/falling whale call cuts through low rumble and strings | Unedited native listening test in [FILM.md](FILM.md): 4.50–8.50 s of each original track at equal `-5.1 dB` gain |

## Audio roadmap

Aligned with the broader [EverWorld technical roadmap](https://everworld.games/en/guide/):

| Stage | Audio focus |
| --- | --- |
| **Now · EverWorld-Omni-1.0** | Joint 24 fps video + 32 kHz stereo audio in one 33B backbone across four modes (Base 50-step & Turbo 6-step), multimodal audio/AV references, `caption_v4` inline audio–action binding and unified voice LoRA. |
| **Omni-1.5** · Offline multimodal generation | Richer multi-reference voice and audio composition, tighter event–sound timing (`ESM`) and AV sync (`desync`), and acoustic continuity over longer clips (e.g., ~45 s). |
| **Omni-2.0** · Control and memory | Versioned event memory so one-shot sounds do not replay when revisiting views, together with executable scene definitions (`A`: appearance and sound) and state-bound spatial acoustics. |
| **Omni-3.0** · Real-time & full-duplex interaction | Streaming audio understanding and a dedicated low-latency streaming speech path for real-time dialogue (supporting interruptions, mid-turn revisions and cancellation), synchronized with chunked video lip motion and scene audio without double-voicing. |
