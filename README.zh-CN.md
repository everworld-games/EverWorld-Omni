# EverWorld-Omni 1.0

[English](README.md) · **简体中文** · [EverWorld 系列](https://everworld.games/en/#wbench) · [MultiRef 成绩](docs/MULTIREF.md) · [模型权重](docs/WEIGHTS.md) · [技术说明](docs/TECHNICAL_NOTES.md)

**EverWorld-Omni 1.0 是 [@jn-sidao](https://github.com/jn-sidao) 在 EverWorld 系列中完成的音视频联合生成里程碑。** 我们的长期目标是做出开源、实时、可交互的世界视频模型，并让它在真实交互任务上持续达到领先水平。

[![EverWorld 系列愿景图，从港口小店到灯塔，Play、Compose、Evolve 三个阶段](pages/assets/everworld-series.webp)](https://everworld.games/en/#wbench)

## 从听懂“向左转”，到听见柜台上的铃声

想象你走进 [EverWorld 短片](https://everworld.games/en/#applications)里的港口小店。你向左转，柜台进入视野。你伸手按铃，铃声应该在手指碰到铃的那一刻响起。你摊开地图，转身望向灯塔。再回头时，地图应该还摊在原处。

这几秒钟的体验，需要模型同时解决三个问题。

| 里程碑 | 要解决的问题 | 已有证据 |
|---|---|---|
| [EverWorld 1.0 · 1.5B](https://everworld.games/en/#wbench) | 镜头能否跟上连续的移动指令？ | [WBench Navi](https://meituan-longcat.github.io/WBench/) 综合 **75.2**、交互 **86.2**，在官网列出的 6 款不超过 2B 的模型中两项均居首。 |
| **EverWorld-Omni 1.0 · 33B** | 能否同时保留人物与物体的身份，让动作和声音对应起来？ | [MultiRef-Compass B1–B3](docs/MULTIREF.md) 完成 **300/300**，绑定正确性、声源正确性和语音内容准确性在本页对照中均为第一。 |
| **下一步 · 持续交互** | 用户随时改变动作，画面和声音能否及时响应，之前的改变能否保留？ | 需要在连续交互中测量输入到响应的延迟、跨镜头状态保持和音画连续性。 |

两个 1.0 对应同一系列的两项能力。Omni 的 **50 步 Base** 逐段生成完整音视频，单个 33B Transformer 支持文字、首帧、首尾帧和多模态参考四种输入，输出 24 fps 视频与 32 kHz 双声道音频。24 fps 描述的是播放帧率，实时交互仍是研发目标。

## 查看带声音的样片

| 文本生成 · T2VA | 首尾帧生成 · FL2VA | 多模态参考 · REF2VA |
|---|---|---|
| [![T2VA](pages/assets/posters/unified_t2va.jpg)](pages/assets/videos/unified_t2va.mp4) | [![FL2VA](pages/assets/posters/unified_fl2va.jpg)](pages/assets/videos/unified_fl2va.mp4) | [![REF2VA](pages/assets/posters/unified_ref2va.jpg)](pages/assets/videos/unified_ref2va.mp4) |

[播放文本样片](pages/assets/videos/unified_t2va.mp4) · [播放首尾帧样片](pages/assets/videos/unified_fl2va.mp4) · [播放多模态样片](pages/assets/videos/unified_ref2va.mp4)

## MultiRef-Compass · B1–B3

**在论文两款开源基线都有成绩的 7 项指标上，Omni 的分数全部更高。** SkyReels-V3 和 Wan2.1-VACE 均缺少音频成绩。表中横线表示该项没有报告分数。

我们把[原论文表 2 和表 3](https://arxiv.org/html/2607.14189v1)的 8 个模型与本地评测的原版 H3、Omni 放在一起，逐项重排名次。Omni 的 13 项平均名次为 **3.69**，在 8 个完整条目中排 **第 3**。四项自动指标平均名次 **3.00**，排 **第 2**。九项多模态评审均分 **4.5414 / 5**。

下表的 `n` 是 Omni 各项的有效样本数。名次按该项有成绩的模型计算，属于本项目的对照分析。

| 指标 | Omni 1.0 | n | 名次 | MiniMax-H3 Ref | SkyReels-V3 | Wan2.1-VACE |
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

原生 50 步推理使用 `caption_v4`。与原版 H3 的同题配对中，画面技术质量 VTQ 和声源正确性 SC 的 95% 置信区间完全高于零。论文和本地评审的清单与复核流程存在差异，跨来源比较仅供参考。转换后的 SDK 尚未复测。

[10 个模型完整对照与置信区间](docs/MULTIREF.md) · [CSV](pages/data/multiref.csv) · [JSON](pages/data/multiref.json) · [VA20 首帧评测](docs/REGRESSION.md)

## 从一段视频到持续交互

[EverWorld 路线图](https://everworld.games/en/guide/)沿着同一个场景展开。**Play** 要让你在店里按铃、打开地图，转身后还能看见自己的改变。**Compose** 让创作者连起小店、码头和灯塔，修改路线与规则。**Evolve** 让引路人记得和你的约定，并在你中途改道时一起调整计划。

Omni 为这条路线提供音视频生成能力。接下来要把它接入连续生成，让新指令及时生效，并在降低延迟的同时验证物体状态、角色身份与声音能否跨段保持。


## 50 步 Base 权重

本次预览包含推理代码和已整理的模型包清单。权重单独存放，模型目录需包含 `transformer/` 及两份调度器配置。文本编码器、分词器、处理器和两个 VAE 从 [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) 加载。两部分都准备好后即可按下文使用本地目录。

| 组件 | 规格 |
|---|---|
| 统一 Transformer | 33,122,992,896 个参数，15 个分片，61.73 GiB |
| 采样 | 50 步 Euler，视频 / 音频 shift 为 12 / 3 |
| 模型格式 | Diffusers，638 个张量，BF16 与 FP32 混合 |
| 核对文件 | [SHA-256 清单](docs/SHA256SUMS) · [分片大小](docs/WEIGHTS.md) |

## 从本地运行

准备兼容的 PyTorch 和 CUDA 环境、Python 3.10+、Git 和 FFmpeg。请在 SDK 根目录执行下方命令。先将两个路径改为你的模型目录。

```bash
python -m pip install -e ".[ui]"
export OMNI_BASE=/path/to/EverWorld-Omni-1.0
export H3_COMPONENTS=/path/to/MiniMax-H3
python scripts/verify_weights.py "$OMNI_BASE"

everworld-omni --model-id "$OMNI_BASE" --base-components "$H3_COMPONENTS" \
  --prompt "A ceramic cup lands on a wooden table with a soft clink. Rain taps the window." \
  --duration 10 --steps 50 --seed 42 --out "$HOME/omni-outputs/rain.mp4"
```

默认直接传入提示词。每次生成只选一种输入组合。输出时长按模型帧数规则对齐，10 秒请求对应 243 帧。

| 模式 | 输入 | 在示例命令中添加 |
|---|---|---|
| T2VA | 文本 | 无需额外参数 |
| I2VA | 首帧 | `--first-frame start.png` |
| FL2VA | 首尾帧 | `--first-frame start.png --last-frame end.png` |
| REF2VA | 多模态参考 | `--ref image:cast.png --ref audio:voice.wav` |

启动本地界面可使用下方命令。准备参考生成时，请按 [提示词格式](docs/TECHNICAL_NOTES.md) 编写脚本。

```bash
python app.py --base-model "$OMNI_BASE" --base-components "$H3_COMPONENTS" \
  --output-dir "$HOME/omni-outputs"
```

## 范围与许可

本次预览仅提供 50 步 Base。Turbo 与 Prompt-8B 仍在准备中，运行上述命令无需这两套权重。代码使用 [Apache-2.0](LICENSE)，Base 权重适用模型包内的 MiniMax H3 Community License Agreement，详见 [NOTICE](NOTICE)。

> MiniMax H3 is licensed under the MiniMax H3 Community License Agreement, Copyright © 2026 MiniMax. All Rights Reserved.
