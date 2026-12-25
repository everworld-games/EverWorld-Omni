# MultiRef-Compass · 6-step Turbo

[Overview](../README.md) · [Base leaderboard](MULTIREF.md) · [CSV](../pages/data/multiref_turbo.csv) · [JSON](../pages/data/multiref_turbo.json) · [Generation times](VRAM_BENCHMARK.md)

**[EverWorld-Omni-1.0-Turbo · R5 step 60 EMA](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-Turbo/tree/daf518eae80cc29cc1b8a25ad3e9fab57914f62a)** completed all **300** Ref2VA cases on MultiRef-Compass B1–B3. The checkpoint uses six shifted stochastic renoise steps, video shift 12, audio shift 3 and CFG 1. Each clip has 243 frames at 1344 × 768 and 24 fps, with 32 kHz stereo audio.

## Quality across nine judge metrics

| Model | Steps | Mean score out of 5 ↑ |
|:---|---:|---:|
| **EverWorld-Omni-1.0-Turbo · R5 step 60 EMA** | 6 | **4.5406** |
| EverWorld-Omni-1.0 Base | 50 | 4.5414 |
| MiniMax-H3 Ref | 50 | 4.4941 |

Turbo finished **0.0008 points** behind Base on this average. The mean weights the nine judge metrics equally and excludes the four automated metrics. A small difference in the mean alone does not establish equivalence.

- **Turbo leads on video technical quality (VTQ), audio technical quality (ATQ) and lip sync (SLS)** against both Base and MiniMax-H3 Ref. The lip sync comparison includes 103 eligible pairs against Base and 48 against H3.
- **Base leads on entity fidelity (EF) and binding correctness (BC)** against Turbo. The intervals for the other eight comparisons with Base include zero, including detail preservation (DP) and sound source correctness (SC).

## All 13 metrics

Each mean uses all eligible cases for that model. Each delta uses only cases eligible for both models, so subtracting the displayed means can give a different result. **Bold deltas** have a paired 95% confidence interval that excludes zero. A positive delta favors Turbo.

| Metric | Turbo | Base | vs Base Δ (95% CI) | H3 Ref | vs H3 Δ (95% CI) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `VTQ` | **0.2189** | 0.2141 | **+0.0047** [+0.0028, +0.0067] | 0.2027 | **+0.0161** [+0.0131, +0.0191] |
| `ATQ` | **7.4923** | 7.4222 | **+0.0701** [+0.0276, +0.1134] | 7.4254 | **+0.0669** [+0.0083, +0.1252] |
| `EF` | **0.5906** | 0.6024 | **-0.0139** [-0.0223, -0.0054] | 0.5997 | **-0.0115** [-0.0224, -0.0007] |
| `SLS` | **4.2895** | 4.1659 | **+0.2073** [+0.0738, +0.3439] | 4.0723 | **+0.2267** [+0.0302, +0.4242] |
| `AQ` | **3.6258** | 3.7333 | -0.1075 [-0.2175, +0.0000] | 3.7500 | -0.1242 [-0.2475, +0.0000] |
| `BC` | **4.8678** | 4.9300 | **-0.0622** [-0.1067, -0.0200] | 4.9044 | -0.0367 [-0.0856, +0.0111] |
| `DP` | **4.3261** | 4.3196 | +0.0065 [-0.1226, +0.1376] | 4.2324 | +0.0937 [-0.0356, +0.2252] |
| `ESM` | **4.4079** | 4.2667 | +0.1471 [-0.0147, +0.3137] | 4.2417 | +0.1429 [-0.0635, +0.3439] |
| `SC` | **4.9397** | 4.9798 | -0.0406 [-0.1218, +0.0406] | 4.7055 | **+0.2699** [+0.1350, +0.4294] |
| `VT` | **4.5652** | 4.5617 | +0.0035 [-0.0756, +0.0843] | 4.5747 | -0.0096 [-0.1122, +0.0923] |
| `AT` | **4.5266** | 4.4444 | +0.0821 [-0.0773, +0.2415] | 4.3527 | +0.1739 [+0.0000, +0.3478] |
| `SCA` | **4.9010** | 4.8861 | +0.0149 [-0.0198, +0.0693] | 4.8762 | +0.0248 [-0.0149, +0.0792] |
| `TO` | **4.7054** | 4.7511 | -0.0465 [-0.1581, +0.0651] | 4.8097 | **-0.1262** [-0.2336, -0.0234] |

## How to read the results

All three models used the same 300 cases, 100 per board. We resampled matched pairs within each board for 20,000 bootstrap draws with seed 42. The [CSV](../pages/data/multiref_turbo.csv) includes the sample counts, intervals and wins, ties and losses for both comparisons. The four automated metrics use DOVER++ (VTQ), AudioBox PQ (ATQ), paste-corrected entity fidelity (EF) and SyncNet with stability filtering (SLS). The other nine use a shared judging protocol.

The [original video archive](https://huggingface.co/datasets/EverWorld/EverWorld-Omni-1.0-MultiRef300/tree/9f94c92207543d50a37fc3586f747597d7a14b4f) contains the previous Turbo release. The scores above refer to R5 step 60 EMA.
