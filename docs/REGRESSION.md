# VABench I2VA evaluation (VA20)

[Overview](../README.md) · [MultiRef-Compass](MULTIREF.md) · [Audio report](AUDIO.md) · [VA20 CSV](../pages/data/vabench.csv)

The native 50-step Base uses Euler sampling, CFG 1, video shift 12, audio shift 3 and TP2. This suite is separate from MultiRef-Compass. All 20 VA20 cases use I2VA. Sample counts reflect eligibility for each metric.

## VA20 · 20 cases

| Metric | Direction | n | EverWorld-Omni-1.0 | MiniMax-H3 |
| --- | :---: | ---: | ---: | ---: |
| `first_audiobox` | ↑ | 20 | 3.677971 | **3.690218** |
| `second_viclip` | ↑ | 20 | **0.258169** | 0.252655 |
| `second_clap` | ↑ | 20 | **0.448570** | 0.377317 |
| `second_imagebind` | ↑ | 20 | **0.240905** | 0.234736 |
| `second_desync` | ↓ | 20 | 0.735000 | **0.625000** |
| `third_alignment` | ↑ | 20 | **5.000000** | 4.900000 |
| `third_expressiveness` | ↑ | 20 | 4.400000 | 4.400000 |
| `third_visual_reality` | ↑ | 20 | **5.000000** | 4.800000 |
| `third_audio_reality` | ↑ | 20 | **4.650000** | 4.550000 |
| `fourth_qa_audio` | ↑ | 20 | **0.789999** | 0.677500 |
| `fourth_qa_vision` | ↑ | 20 | **0.895953** | 0.894761 |

Across these 20 I2VA cases, Omni leads on 8 of 11 metrics and ties on 1 (`third_expressiveness`), with H3 ahead on AudioBox aesthetics (`first_audiobox`) and mean AV offset (`second_desync`). Note that Omni and H3 used different encoding pipelines in this 20-case evaluation; see [VA20 CSV](../pages/data/vabench.csv).
