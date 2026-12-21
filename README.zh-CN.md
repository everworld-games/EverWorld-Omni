# EverWorld-Omni 1.0

[English](README.md) · **简体中文** · [EverWorld 系列](https://everworld.games/zh/#wbench) · [MultiRef 完整榜单](docs/MULTIREF.md) · [权重](docs/WEIGHTS.md) · [技术说明](docs/TECHNICAL_NOTES.md)

## 两套 H3 生成权重，合为一个 33B 视频基础模型

**EverWorld-Omni 1.0 是 EverWorld 系列首个将 MiniMax-H3 的 FL2VA 和 Ref2VA 统一到一套生成权重的模型。** 输入一段文字、一张首帧、首尾两帧，或一组人物、动作与声音参考，都由同一个 Transformer 生成画面和立体声。切换任务时，无需更换模型权重。

**这一步的目标是为实时交互世界构建足够强的开源视频基础模型。** 在下方的 MultiRef-Compass 对照中，Omni 在开源与闭源总榜位列 **第 3/8**，在开放模型的 7 项共有指标上位列 **第 1/4**。本次预览使用 50 步 Base，按完整片段生成。

| 覆盖四种生成模式 | [原版 MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) | EverWorld-Omni 1.0 |
|---|---|---|
| 文字、首帧、首尾帧 | FL2VA | 同一套 33B 权重 |
| 多模态参考 | Ref2VA | 同一套 33B 权重 |
| 生成权重总量 | 2 × 61.73 GiB | **61.73 GiB，减少 50%** |

这里只统计两条路径所需的 Transformer 张量，不含共享编码器、VAE 或运行显存。输出为 24 fps 视频和 32 kHz 双声道音频。

**为什么要把两套模型合在一起？** 在 [EverWorld](https://everworld.games/zh/#wbench) 的港口小店里，同一个角色可能先由一张照片确定外貌，再由一段录音确定声音，接着根据玩家的动作转身、说话。我们希望每次输入变化都能沿用同一个生成模型。这就是 [@jn-sidao](https://github.com/jn-sidao) 在 EverWorld 系列中把角色外貌、动作与声音交给同一个模型的原因。

[![EverWorld 的路线，从港口小店到灯塔](pages/assets/everworld-series.webp)](https://everworld.games/zh/#wbench)

[EverWorld 1.0 的 1.5B 模型](https://everworld.games/zh/#wbench)验证镜头能否跟上连续移动指令，在 [WBench Navi](https://meituan-longcat.github.io/WBench/) 获得综合 **75.2**、交互 **86.2**。Omni 1.0 验证另一项能力，即统一生成后，人物、物体、动作和声音能否仍然准确对应。下面展示的是 Omni 生成的片段。

## 查看带声音的样片

| 文本生成 · T2VA | 首尾帧生成 · FL2VA | 多模态参考 · REF2VA |
|---|---|---|
| [![T2VA](pages/assets/posters/unified_t2va.jpg)](pages/assets/videos/unified_t2va.mp4) | [![FL2VA](pages/assets/posters/unified_fl2va.jpg)](pages/assets/videos/unified_fl2va.mp4) | [![REF2VA](pages/assets/posters/unified_ref2va.jpg)](pages/assets/videos/unified_ref2va.mp4) |

[播放文本样片](pages/assets/videos/unified_t2va.mp4) · [播放首尾帧样片](pages/assets/videos/unified_fl2va.mp4) · [播放多模态样片](pages/assets/videos/unified_ref2va.mp4)

## MultiRef-Compass · B1–B3

### 1. 开源与闭源总榜

Omni 完成 **300/300** 条生成，在有完整成绩的 8 款模型中，**13 项综合第 3，4 项自动指标第 2**。它在绑定正确性 BC（4.9300）、声源正确性 SC（4.9798）和语音内容准确性 SCA（4.8861）上均列第一。

我们将[论文表 2、表 3](https://arxiv.org/html/2607.14189v1)的 8 款模型与本地评测的原版 H3 和 Omni 合并。每项按有效成绩排名，再取名次的算术平均。两款纯视频模型缺少音频成绩，故不计综合名次。

| 综合 | 模型 | 类型 | 完成数 | 13 项均名次 ↓ | 4 项均名次 ↓ | 9 项均分 ↑ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | Seedance 2.0 | 闭源 | 282/300 | 2.69 | 2.50 | 4.6637 |
| 2 | Gemini-Omni | 闭源 | 245/300 | 3.62 | 3.25 | 4.6052 |
| 3 | **EverWorld-Omni 1.0** | 预览 | 300/300 | 3.69 | 3.00 | 4.5414 |
| 4 | Kling 3.0 | 闭源 | 300/300 | 4.38 | 5.25 | 4.6283 |
| 5 | HappyHouse 1.1 | 闭源 | 300/300 | 4.46 | 5.00 | 4.5692 |
| 6 | MiniMax-H3 Ref | 开放权重 | 300/300 | 4.69 | 4.00 | 4.4941 |
| 7 | Wan 2.7 | 闭源 | 300/300 | 6.15 | 8.25 | 4.5328 |
| 8 | Vidu Q3-Mix | 闭源 | 300/300 | 6.77 | 6.25 | 4.3364 |
| — | SkyReels-V3 | 开源 | 300/300 | — | — | — |
| — | Wan2.1-VACE | 开源 | 300/300 | — | — | — |

### 2. 开源与开放权重模型对照

**Omni 在 7 项共有指标上的平均名次为 1.43，位列第 1/4。** 在这四款模型中，Omni 领跑画面技术质量、实体保真、绑定正确性和细节保留。原版 H3 在解剖与物理合理性、视觉指令遵循和时序指令遵循上更高。

下表只在四款模型间重新排名。Omni 以待发布预览版参加，MiniMax-H3 为开放权重模型。论文中的两款开源模型仅有视频成绩，Omni 在所有 7 个可比项上都高于它们。

| 模型 | 7 项均名次 ↓ | VTQ | EF | AQ | BC | DP | VT | TO |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **EverWorld-Omni 1.0** | 1.43 | **0.2141** | **0.6024** | 3.7333 | **4.9300** | **4.3196** | 4.5617 | 4.7511 |
| MiniMax-H3 Ref | 1.71 | 0.2027 | 0.5997 | **3.7500** | 4.9044 | 4.2324 | **4.5747** | **4.8097** |
| SkyReels-V3 | 2.86 | 0.2062 | 0.5720 | 3.3761 | 4.2410 | 4.0200 | 3.6126 | 3.0944 |
| Wan2.1-VACE | 4.00 | 0.1633 | 0.5204 | 3.0923 | 3.8582 | 3.4790 | 3.5198 | 3.0925 |

原生 50 步推理使用 `caption_v4`。与原版 H3 的同题配对中，画面技术质量 VTQ 和声源正确性 SC 的 95% 置信区间完全高于零。论文和本地评审的清单与复核流程存在差异，跨来源比较仅供参考。转换后的 SDK 尚未复测。

[10 个模型完整对照与置信区间](docs/MULTIREF.md) · [CSV](pages/data/multiref.csv) · [JSON](pages/data/multiref.json) · [VA20 首帧评测](docs/REGRESSION.md)

## 从一段视频到持续交互

[EverWorld 路线图](https://everworld.games/zh/guide/)沿着同一个场景展开。**Play** 要让你在店里按铃、打开地图，转身后还能看见自己的改变。**Compose** 让创作者连起小店、码头和灯塔，修改路线与规则。**Evolve** 让引路人记得和你的约定，并在你中途改道时一起调整计划。

Omni 为这条路线提供音视频生成能力。我们的长期目标是让开源实时交互世界视频模型持续达到领先水平。接下来要把 Omni 接入连续生成，让新指令及时生效，并在降低延迟的同时验证物体状态、角色身份与声音能否跨段保持。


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
