# OmniVBench · 768P reference-to-video generation

[简体中文](OMNIVBENCH.zh-CN.md) · [CSV](../pages/data/omnivbench.csv) · [JSON](../pages/data/omnivbench.json)

**Base scored 71.79 overall, 1.36 points above MiniMax-H3 in the same run.** The largest gains were in motion (+3.41) and style (+2.95). Six-step Turbo led the three models on video quality at **44.52**.

All three models generated at **1344 × 768 (768P)**. The 813 cases, 18 tasks, seven families and scoring rules match the [official OmniVBench protocol](https://wxliii.github.io/OmniVBench/benchmark.html). EverWorld ran this comparison independently.

| Model | Steps | Overall | RF | IR | VQ |
| --- | ---: | ---: | ---: | ---: | ---: |
| EverWorld-Omni-1.0 Base | 50 | **71.79** | **77.82** | **93.46** | 44.09 |
| EverWorld-Omni-1.0-Turbo | 6 | 70.52 | 74.50 | 92.54 | **44.52** |
| MiniMax-H3 Ref2VA | 50 | 70.43 | 74.10 | 93.34 | 43.86 |

RF measures reference fidelity, IR instruction realization and VQ video quality. The judge filtered one Turbo case for RF and IR (812 each). All other scores use 813 cases.

## Seven families in official order

| Model | Content | Motion | Style | Structure | Narrative | Multi-content | Cross-aspect | Overall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Base | **77.52** | **63.22** | **65.24** | **72.48** | **74.22** | 77.99 | 71.85 | **71.79** |
| Turbo | 77.42 | 59.58 | 62.73 | 70.35 | 73.60 | 77.80 | **72.16** | 70.52 |
| H3 Ref2VA | 76.48 | 59.81 | 62.29 | 70.90 | 74.11 | **78.00** | 71.44 | 70.43 |

### Case counts and scores

| Family | Cases | Base | Turbo | H3 Ref2VA |
| --- | ---: | ---: | ---: | ---: |
| Content | 112 | **77.52** | 77.42 | 76.48 |
| Motion | 95 | **63.22** | 59.58 | 59.81 |
| Style | 43 | **65.24** | 62.73 | 62.29 |
| Structure | 108 | **72.48** | 70.35 | 70.90 |
| Narrative | 120 | **74.22** | 73.60 | 74.11 |
| Multi-content | 112 | 77.99 | 77.80 | **78.00** |
| Cross-aspect | 223 | 71.85 | **72.16** | 71.44 |

## All 18 tasks

| Family | Task | Cases | Base | Turbo | H3 Ref2VA |
| --- | --- | ---: | ---: | ---: | ---: |
| Content | Character | 54 | 80.29 | **80.48** | 79.04 |
| Content | Object | 33 | 74.02 | **74.19** | 72.34 |
| Content | Scene | 25 | 76.17 | 75.21 | **76.41** |
| Motion | Action | 47 | **57.94** | 56.47 | 55.07 |
| Motion | Camera motion | 48 | **68.40** | 62.63 | 64.45 |
| Style | Style | 43 | **65.24** | 62.73 | 62.29 |
| Structure | Greybox | 19 | **76.77** | 73.01 | 70.66 |
| Structure | Line art | 44 | **69.24** | 67.17 | 67.06 |
| Structure | Rough storyboard | 45 | 73.83 | 72.33 | **74.77** |
| Narrative | Multi panel storyboard | 45 | 74.90 | 72.07 | **75.16** |
| Narrative | Preceding shot | 25 | 66.77 | **69.94** | 69.80 |
| Narrative | Story ref | 50 | **77.34** | 76.82 | 75.33 |
| Multi-content | Direct entity composition | 62 | 77.40 | 77.55 | **77.58** |
| Multi-content | Grounded factor composition | 50 | **78.73** | 78.12 | 78.52 |
| Cross-aspect | Content motion | 53 | 67.90 | **68.81** | 67.94 |
| Cross-aspect | Content narrative | 80 | 74.39 | 74.34 | **74.45** |
| Cross-aspect | Content structure | 50 | 75.64 | **76.31** | 74.36 |
| Cross-aspect | Content style | 40 | **67.28** | 67.07 | 66.39 |

## Evaluation protocol

- All three models used identical references, prompts and seeds per case. Each of the 2,439 videos has 243 frames at 1344 × 768 and 24 fps. Base and H3 Ref2VA used 50 Euler steps. Turbo used six stochastic renoising steps.
- We fixed Context-IR prompts for 807 cases and used the original instructions for six. Gemini 3.1 Pro Preview judged RF and IR. VQ combines technical quality, aesthetics and physical plausibility using DOVER++, SigLIP Aesthetic V2.5 and UnifiedReward.
- Within each family, average all valid scores separately for RF, IR and VQ, then give each dimension equal weight. Overall gives each of the seven families equal weight. Missing scores stay missing. Differences use unrounded scores.
- The case set and scoring rules align with the official benchmark. Generation settings and the judging environment are specific to this run. The official table lists MiniMax H3 at 72.41. We use its matched 768P rerun at 70.43 for comparisons here.

## Paired case differences

| Paired difference | Pairs | Overall Δ [95% CI] | RF Δ [95% CI] | IR Δ [95% CI] | VQ Δ [95% CI] |
| --- | ---: | ---: | ---: | ---: | ---: |
| Base − H3 Ref2VA | 813 / 813 | +1.04 [+0.47, +1.63] | +2.95 [+1.48, +4.50] | -0.06 [-0.78, +0.66] | +0.22 [+0.01, +0.44] |
| Turbo − H3 Ref2VA | 812 / 813 | +0.15 [-0.46, +0.79] | +0.79 [-0.85, +2.46] | -1.08 [-1.83, -0.34] | +0.74 [+0.52, +0.96] |
| Turbo − Base | 812 / 813 | -0.88 [-1.46, -0.32] | -2.16 [-3.75, -0.63] | -1.01 [-1.70, -0.33] | +0.52 [+0.32, +0.72] |

The first count covers Overall, RF and IR. The second covers VQ. Each paired case carries equal weight in this table. The 95% intervals use 20,000 bootstrap draws stratified by family (seed 42). This yields a Base gain of 1.04 over H3 per case, compared with 1.36 under the seven-family macro average. The interval for Turbo versus H3 overall includes zero.

[OmniVBench paper](https://arxiv.org/abs/2609.22069) · [Dataset and terms](https://huggingface.co/datasets/wxli318/OmniVBench) · [Official evaluation code](https://github.com/wxliii/OmniVBench/tree/83374978403b3b5e3289eca69ff1a39b56421f90/evaluation)
