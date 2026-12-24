# MultiRef-Compass · 6-Step Turbo Evaluation (300/300 Matched Cases)

- [Overview](../README.md) · [50-Step Base Leaderboard](MULTIREF.md) · [Download Turbo CSV](../pages/data/multiref_turbo.csv) · [JSON with 95% CIs](../pages/data/multiref_turbo.json) · [600 MP4 Clips & Per-Case Dataset on Hugging Face](https://huggingface.co/datasets/EverWorld/EverWorld-Omni-1.0-MultiRef300)

**EverWorld-Omni-1.0-Turbo** completed **300 of 300** cases on MultiRef-Compass B1–B3 at 1344 × 768, 24 fps, 243 frames with synchronized 32 kHz stereo audio using **6 shifted stochastic renoise steps** (video shift 12, audio shift 3, CFG 1; zero permanent failures).

## Honest 6-Step vs 50-Step Tradeoff Summary

- **Where 6-step Turbo leads**: Across 300 matched pairs against 50-step Base, 6-step Turbo is statistically significantly ahead on **VTQ** (`+0.0032`), **ATQ** (`+0.0472`), and **SLS** (`+0.2068`), and reaches **SC = 5.0000** (`+0.2963` vs MiniMax-H3 Ref) plus **AT** (`+0.2319` vs MiniMax-H3 Ref). Its 9-metric judge mean (`4.5272`) stays within `0.014` of 50-step Base (`4.5414`) and above MiniMax-H3 Ref (`4.4941`).
- **Where 50-step Base remains stronger**: Entity fidelity (**EF**, `-0.0164` vs Base), binding correctness (**BC**, `-0.0767` vs Base), and detail preservation (**DP**, `-0.1324` vs Base) are statistically stronger at 50 steps, along with anatomy & physics (**AQ**, `-0.1067`) and temporal ordering (**TO**, `-0.1535` vs H3). Choose 50-step Base for tight multi-subject identity/detail preservation and complex temporal choreography, and 6-step Turbo for fast iteration and lip-synced dialogue.

## Full 13-Metric Paired Comparison (300/300 Cases)

Each paired delta uses the exact intersection of eligible cases. 95% confidence intervals come from board-stratified bootstrap resampling (20,000 draws, seed 42). Bold deltas exclude zero.

| Metric | 6-step Turbo | 50-step Base | vs Base Δ (95% CI) | MiniMax-H3 Ref | vs H3 Δ (95% CI) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `VTQ` | **0.2173** | 0.2141 | **+0.0032** [+0.0013, +0.0051] | 0.2027 | **+0.0146** [+0.0116, +0.0175] |
| `ATQ` | **7.4695** | 7.4222 | **+0.0472** [+0.0037, +0.0910] | 7.4254 | +0.0441 [-0.0161, +0.1039] |
| `EF` | **0.5874** | 0.6024 | **-0.0164** [-0.0247, -0.0081] | 0.5997 | **-0.0140** [-0.0245, -0.0036] |
| `SLS` | **4.2628** | 4.1659 | **+0.2068** [+0.0703, +0.3422] | 4.0723 | **+0.2199** [+0.0184, +0.4190] |
| `AQ` | **3.6267** | 3.7333 | -0.1067 [-0.2200, +0.0083] | 3.7500 | -0.1233 [-0.2542, +0.0100] |
| `BC` | **4.8533** | 4.9300 | **-0.0767** [-0.1233, -0.0333] | 4.9044 | **-0.0511** [-0.1011, -0.0033] |
| `DP` | **4.1872** | 4.3196 | **-0.1324** [-0.2565, -0.0100] | 4.2324 | -0.0452 [-0.1770, +0.0896] |
| `ESM` | **4.3404** | 4.2667 | +0.1095 [-0.0714, +0.2905] | 4.2417 | +0.1224 [-0.0816, +0.3316] |
| `SC` | **5.0000** | 4.9798 | +0.0204 [+0.0000, +0.0612] | 4.7055 | **+0.2963** [+0.1605, +0.4444] |
| `VT` | **4.5944** | 4.5617 | +0.0327 [-0.0469, +0.1122] | 4.5747 | +0.0197 [-0.0753, +0.1143] |
| `AT` | **4.5845** | 4.4444 | +0.1401 [-0.0193, +0.3043] | 4.3527 | **+0.2319** [+0.0676, +0.4010] |
| `SCA` | **4.8812** | 4.8861 | -0.0050 [-0.0495, +0.0495] | 4.8762 | +0.0050 [-0.0396, +0.0594] |
| `TO` | **4.6771** | 4.7511 | -0.0419 [-0.1488, +0.0651] | 4.8097 | **-0.1535** [-0.2698, -0.0419] |

## Judge Mean (9 MLLM Metrics, 1–5 Scale)

| Model | Steps | Mean 9 ↑ |
|---|---:|---:|
| **EverWorld-Omni-1.0 (Base)** | 50 | 4.5414 |
| **EverWorld-Omni-1.0-Turbo** | 6 | 4.5272 |
| MiniMax-H3 Ref | 50 | 4.4941 |

## Methodology Note

All three models were evaluated on the exact same 300-case MultiRef-Compass B1–B3 benchmark (Boards 1, 2 and 3, 100 cases per board). Local automated metrics use DOVER++ (`VTQ`), AudioBox PQ (`ATQ`), EF with paste correction (`EF`), and SyncNet with stability filtering (`SLS`). All 9 VLM metrics use the same judging protocol. Cross-source ranks against published paper numbers are descriptive; only matched local runs enter paired intervals.
