# MultiRef-Compass · B1–B3

[Overview](../README.md) · [CSV](../pages/data/multiref.csv) · [JSON with paired statistics](../pages/data/multiref.json)

The 50-step native model with caption_v4 completed 300 of 300 cases. Its mean rank across 13 metrics is **3.69** (#3 of 8 complete entries). Its four automated metrics average **3.00** in rank (#2). The mean of nine judge scores is **4.5414 / 5**.

## Overall comparison · closed and open models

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

## Open-source and open-weight baselines · seven shared metrics

[MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) uses two generators across four modes. FL2VA handles text and keyframes, while Ref2VA handles multimodal references. Omni covers all four modes with one generator. This benchmark compares only the reference mode against H3’s specialized Ref2VA model.

| Model | Mean rank 7 ↓ | VTQ | EF | AQ | BC | DP | VT | TO |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **EverWorld-Omni 1.0** | 1.43 | **0.2141** | **0.6024** | 3.7333 | **4.9300** | **4.3196** | 4.5617 | 4.7511 |
| MiniMax-H3 Ref | 1.71 | 0.2027 | 0.5997 | **3.7500** | 4.9044 | 4.2324 | **4.5747** | **4.8097** |
| SkyReels-V3 | 2.86 | 0.2062 | 0.5720 | 3.3761 | 4.2410 | 4.0200 | 3.6126 | 3.0944 |
| Wan2.1-VACE | 4.00 | 0.1633 | 0.5204 | 3.0923 | 3.8582 | 3.4790 | 3.5198 | 3.0925 |

We rank these four entries separately on the seven metrics they all report. The Omni preview leads in VTQ, EF, BC and DP. Original H3 leads in AQ, VT and TO. Omni scores above both open-source models in the paper on all seven. The six audio-related metrics are unavailable for SkyReels-V3 and Wan2.1-VACE. This subset does not measure audio leadership.

## How to read the tables

Eight comparison rows come from [MultiRef-Compass v1, Tables 2 and 3](https://arxiv.org/html/2607.14189v1). We add two local evaluations, MiniMax-H3 Ref and EverWorld-Omni 1.0 with caption_v4. We compute ranks over these ten entries for this report. The benchmark authors did not assign them. The paper and local judge protocols differ in checklist construction and review stages. Cross-source ranks are descriptive. Only local runs enter paired comparisons.

Higher scores are better. Bold cells mark the highest score in each column. Ranks use all available scores per metric, with shared ranks for ties. Rank 4 and Rank 13 are unweighted means of the corresponding per-metric ranks. Two video-only entries lack audio scores. They contribute to individual ranks where applicable and have no overall rank.

## Automated metrics

| Model | Cases | VTQ | ATQ | EF | SLS | Rank 4 ↓ | Rank 13 ↓ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Seedance 2.0 | 282/300 | 0.2225 | 7.4562 | 0.6104 | 3.1727 | 2.50 | 2.69 |
| Gemini-Omni | 245/300 | **0.2373** | 7.3126 | 0.5967 | **4.5333** | 3.25 | 3.62 |
| **EverWorld-Omni 1.0** | 300/300 | 0.2141 | 7.4222 | 0.6024 | 4.1659 | 3.00 | 3.69 |
| Kling 3.0 | 300/300 | 0.1869 | 7.3333 | **0.6160** | 2.8560 | 5.25 | 4.38 |
| HappyHouse 1.1 | 300/300 | 0.1953 | **7.7729** | 0.5952 | 3.0951 | 5.00 | 4.46 |
| MiniMax-H3 Ref | 300/300 | 0.2027 | 7.4254 | 0.5997 | 4.0723 | 4.00 | 4.69 |
| Wan 2.7 | 300/300 | 0.1846 | 7.2296 | 0.5656 | 2.7732 | 8.25 | 6.15 |
| Vidu Q3-Mix | 300/300 | 0.2041 | 7.1909 | 0.5763 | 3.1603 | 6.25 | 6.77 |
| SkyReels-V3 | 300/300 | 0.2062 | — | 0.5720 | — | — | — |
| Wan2.1-VACE | 300/300 | 0.1633 | — | 0.5204 | — | — | — |

DOVER++ measures VTQ. AudioBox PQ measures ATQ. EF includes the paste penalty. SLS uses SyncNet with the stability filter. Score scales differ across columns.

## Multimodal judge · 1–5

| Model | Cases | AQ | BC | DP | ESM | SC | VT | AT | SCA | TO | Mean 9 ↑ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Seedance 2.0 | 282/300 | **3.9452** | 4.6360 | **4.8500** | **4.8528** | 4.8492 | **4.7054** | 4.6377 | 4.7850 | 4.7123 | 4.6637 |
| Gemini-Omni | 245/300 | 3.9100 | 4.6290 | 4.4370 | 4.8079 | 4.8933 | 4.6865 | 4.6114 | 4.7233 | 4.7481 | 4.6052 |
| **EverWorld-Omni 1.0** | 300/300 | 3.7333 | **4.9300** | 4.3196 | 4.2667 | **4.9798** | 4.5617 | 4.4444 | **4.8861** | 4.7511 | 4.5414 |
| Kling 3.0 | 300/300 | 3.8994 | 4.5180 | 4.8000 | 4.8421 | 4.8792 | 4.4508 | **4.7101** | 4.8630 | 4.6919 | 4.6283 |
| HappyHouse 1.1 | 300/300 | 3.4909 | 4.5740 | **4.8500** | 4.8181 | 4.9441 | 4.6954 | 4.1932 | 4.8537 | 4.7033 | 4.5692 |
| MiniMax-H3 Ref | 300/300 | 3.7500 | 4.9044 | 4.2324 | 4.2417 | 4.7055 | 4.5747 | 4.3527 | 4.8762 | **4.8097** | 4.4941 |
| Wan 2.7 | 300/300 | 3.7869 | 4.5110 | 4.7970 | 4.7458 | 4.8699 | 4.5319 | 4.3816 | 4.4100 | 4.7611 | 4.5328 |
| Vidu Q3-Mix | 300/300 | 3.3038 | 4.3570 | 4.3630 | 4.7461 | 4.8308 | 4.2875 | 4.5894 | 4.2830 | 4.2670 | 4.3364 |
| SkyReels-V3 | 300/300 | 3.3761 | 4.2410 | 4.0200 | — | — | 3.6126 | — | — | 3.0944 | — |
| Wan2.1-VACE | 300/300 | 3.0923 | 3.8582 | 3.4790 | — | — | 3.5198 | — | — | 3.0925 | — |

## Eligible samples per metric

The headline case count measures completed generations. Individual metrics have their own eligibility filters. SLS, for example, uses 117 Omni clips, 62 H3 clips and 54 shared clips.

| Metric | Omni | MiniMax-H3 Ref |
| --- | ---: | ---: |
| VTQ | 300 | 300 |
| ATQ | 300 | 300 |
| EF | 289 | 291 |
| SLS | 117 | 62 |
| AQ | 300 | 300 |
| BC | 300 | 300 |
| DP | 300 | 300 |
| ESM | 225 | 211 |
| SC | 198 | 163 |
| VT | 294 | 294 |
| AT | 207 | 207 |
| SCA | 202 | 202 |
| TO | 221 | 226 |

## Paired comparisons

Each row uses the intersection of eligible cases. Δ is the mean of per-case differences (Omni minus reference), before rounding. We resampled paired differences within each board 20,000 times with seed 42 and took the 2.5th and 97.5th percentiles. Bold deltas have a 95% interval excluding zero. Intervals are per metric, without a multiple-testing correction. W/T/L counts wins, ties and losses. An interval covering zero does not establish equivalence.

### Compared with MiniMax-H3 Ref

| Metric | Pairs | Omni | Reference | Δ | 95% CI | W/T/L |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| VTQ | 300 | 0.2141 | 0.2027 | **+0.0114** | [+0.0084, +0.0143] | 203/0/97 |
| ATQ | 300 | 7.4222 | 7.4254 | -0.0032 | [-0.0690, +0.0602] | 162/0/138 |
| EF | 288 | 0.6017 | 0.5989 | +0.0028 | [-0.0076, +0.0131] | 151/0/137 |
| SLS | 54 | 4.1241 | 4.0989 | +0.0252 | [-0.1944, +0.2447] | 24/3/27 |
| AQ | 300 | 3.7333 | 3.7500 | -0.0167 | [-0.1425, +0.1100] | 136/50/114 |
| BC | 300 | 4.9300 | 4.9044 | +0.0256 | [-0.0111, +0.0622] | 33/240/27 |
| DP | 300 | 4.3196 | 4.2324 | +0.0872 | [-0.0498, +0.2274] | 86/140/74 |
| ESM | 184 | 4.2826 | 4.2663 | +0.0163 | [-0.1793, +0.2120] | 49/85/50 |
| SC | 162 | 4.9753 | 4.7284 | **+0.2469** | [+0.1235, +0.3951] | 13/149/0 |
| VT | 294 | 4.5617 | 4.5747 | -0.0130 | [-0.1116, +0.0854] | 65/160/69 |
| AT | 207 | 4.4444 | 4.3527 | +0.0918 | [-0.0966, +0.2802] | 27/160/20 |
| SCA | 202 | 4.8861 | 4.8762 | +0.0099 | [-0.0099, +0.0297] | 3/198/1 |
| TO | 216 | 4.7454 | 4.8287 | -0.0833 | [-0.2037, +0.0324] | 11/187/18 |

## Metric glossary

- **VTQ** · Video technical quality
- **ATQ** · Audio technical quality
- **EF** · Entity fidelity
- **SLS** · Lip synchronization
- **AQ** · Anatomy and physics
- **BC** · Binding correctness
- **DP** · Detail preservation
- **ESM** · Event–sound match
- **SC** · Sound source correctness
- **VT** · Visual instruction following
- **AT** · Audio instruction following
- **SCA** · Speech content accuracy
- **TO** · Temporal ordering
