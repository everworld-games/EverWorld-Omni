# EverWorld-Omni 1.0

[English](README.md) · **简体中文**

[视频](#videos) · [评测榜单](#multiref) · [快速开始](#quickstart) · [技术路线](#roadmap) · [50 步 Base 权重](docs/WEIGHTS.md) · [技术说明](docs/TECHNICAL_NOTES.md)

[![SDK license: Apache-2.0](https://img.shields.io/badge/SDK%20license-Apache--2.0-blue?style=flat-square)](LICENSE) [![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue?style=flat-square)](#quickstart) [![Transformer: 33B](https://img.shields.io/badge/transformer-33B-blue?style=flat-square)](docs/WEIGHTS.md) [![Status: preview](https://img.shields.io/badge/status-preview-orange?style=flat-square)](#scope-and-license)

**一个 33B 模型，四种音视频创作模式。**

EverWorld-Omni 1.0 是一个开放的多模态视频生成模型。输入文本、首帧、首尾帧或有序参考素材，输出 24 fps 视频与 32 kHz 立体声。四种模式共用同一个 33B Transformer。

**MultiRef-Compass 开放模型对照第 1，开闭源综合第 3。** 原版 [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) 用两个生成模型覆盖同样的四种模式，Omni 只用同一个。在多模态参考生成上，Omni 对比 H3 专用模型 Ref2VA，**13 项指标中 9 项得分更高**。

[![三方同题视频。左为 EverWorld-Omni，中为 MiniMax-H3 Ref2VA，右为 Seedance 2.5 Flash](pages/assets/comparison/preview.webp)](pages/assets/comparison/snow.mp4)

*左至右：**EverWorld-Omni 1.0**、MiniMax-H3 Ref2VA、Seedance 2.5 Flash。*

[▶ 雪夜木屋](pages/assets/comparison/snow.mp4)　·　[▶ 竹林提灯](pages/assets/comparison/lantern.mp4)　·　[▶ 霓虹茶摊](pages/assets/comparison/tea.mp4)

| **#1 / 4**　开放模型 | **#3 / 8**　开闭源综合 | **3 项第一**　角色与声音 |
|---|---|---|
| 7 项共有视频指标 | 13 项完整成绩，Omni 完成 300/300 | 绑定正确性、声源正确性、语音内容准确性 |

*本项目按 MultiRef-Compass B1–B3 论文数据与本地评测重算排名。Omni 为 50 步 Base 预览版。*

<a id="overview"></a>

## 模型速览

| | |
|---|---|
| Transformer | 单一统一模型 · 33,122,992,896 个参数，15 个分片（61.73 GiB） |
| 模式 | T2VA · I2VA · FL2VA · REF2VA |
| 输出 | 24 fps 视频 · 32 kHz 立体声 · 单次 4–15 秒 |
| 采样 | 50 步 Euler · 视频 / 音频 shift 为 12 / 3 |
| 格式 | Diffusers · 638 个张量，BF16 与 FP32 |
| 获取状态 | 预览版：仓库内提供推理代码、权重清单与校验脚本；Base 模型包尚未公布公开下载 |
| 许可 | 代码：[Apache-2.0](LICENSE) · Base 权重：MiniMax H3 Community License Agreement（[NOTICE](NOTICE)） |

## 从 1.5B 到 33B，为什么要做 Omni？

[**EverWorld**](https://everworld.games/zh/) 的目标是打造领先的开源实时交互世界模型。创作者可以构建一个世界，让人们走进其中，自由探索、与角色对话、共同改变它的未来。模型需要实时生成每个视角的画面与声音，也需要记住每次交互带来的变化。

**EverWorld 1.0 在 1.5B 上验证了交互控制和空间记忆。** 玩家决定镜头往哪里走，模型结合之前看过的场景生成新视角。在 [WBench Navi 的 158 个导航任务](https://everworld.games/zh/#wbench)中，EverWorld 1.0 以 **75.2 综合分、86.2 交互分**，在同期对照的六款 ≤2B 模型中两项第一。

**EverWorld-Omni 1.0 是这条路线上的首个 Scaling 里程碑。** 当玩家可以自由移动，模型就要从任意视角生成可信的人物、动作与声音。为此，我们把生成规模扩展到 **33B**，目标是打造**开源 SOTA 级多模态视频生成模型**。当前版本生成完整的有声视频片段。下一步，我们会把 1.0 验证过的控制和记忆能力带到 Omni，推进低延迟、可持续交互的世界生成。

<a id="videos"></a>

## 视频

### 同题实测 · EverWorld-Omni、MiniMax-H3 Ref2VA、Seedance 2.5 Flash

| 三方同题视频 | 观看重点 |
|---|---|
| [▶ 雪夜木屋](pages/assets/comparison/snow.mp4) | 先看镜头落在雪地还是壁炉旁，再切换原声，听清是谁在说话。 |
| [▶ 竹林提灯](pages/assets/comparison/lantern.mp4) | **第 8 秒**，Omni 和 Flash 里的角色面向镜头，H3 里的角色已经转身。再看提灯的位置。 |
| [▶ 霓虹茶摊](pages/assets/comparison/tea.mp4) | **第 5 至 8 秒**，跟着茶杯走。Omni 推近到握住杯柄的手，H3 保留双人构图，Flash 从杯子切回人物。 |

三列依次为 **Omni、H3 Ref2VA、Seedance 2.5 Flash**。每组给三款模型相同的创作要求与三张参考图，各模型分别处理提示词。原速展示共同的前 10 秒，保留三条原声音轨，默认播放 Omni。本次演示使用 `doubao-seedance-2-5-flash-261115`，由服务端选择随机种子。下方榜单收录的是 **Seedance 2.0** 的论文成绩，2.5 Flash 未参与排名。

另看 Omni 与 H3 的双人场景对比　[机场交接](pages/assets/comparison/gate.mp4) · [公园抓拍](pages/assets/comparison/shutter.mp4)

### 更多 Omni 原声样片

| [文本生成 · 群舞](pages/assets/videos/unified_t2va.mp4) | [首尾帧 · 逆光剪影](pages/assets/videos/unified_fl2va.mp4) | [多模态参考 · 宴会](pages/assets/videos/unified_ref2va.mp4) |
|---|---|---|
| [![T2VA](pages/assets/posters/unified_t2va.jpg)](pages/assets/videos/unified_t2va.mp4) | [![FL2VA](pages/assets/posters/unified_fl2va.jpg)](pages/assets/videos/unified_fl2va.mp4) | [![REF2VA](pages/assets/posters/unified_ref2va.jpg)](pages/assets/videos/unified_ref2va.mp4) |

<a id="multiref"></a>

## 评测榜单 · MultiRef-Compass B1–B3

MultiRef-Compass 评测多模态参考生成。Omni 完成 **300/300** 条样例。以下结果覆盖参考模式，对照论文成绩与本地评测模型。

### 1. 开源与闭源总榜

在有完整成绩的 8 款模型中，Omni **13 项综合第 3，4 项自动指标第 2**。它在绑定正确性 BC（4.9300）、声源正确性 SC（4.9798）和语音内容准确性 SCA（4.8861）上均列第一。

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

### 2. 三款对照 · Omni、Seedance 2.0 与 MiniMax-H3

| 模型 | 完成数 | 综合名次 | 画质 | 实体保真 | 绑定正确性 | 声源正确性 | 语音准确性 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Seedance 2.0 | 282/300 | #1 | **0.2225** | **0.6104** | 4.6360 | 4.8492 | 4.7850 |
| **EverWorld-Omni 1.0** | 300/300 | #3 | 0.2141 | 0.6024 | **4.9300** | **4.9798** | **4.8861** |
| MiniMax-H3 Ref | 300/300 | #6 | 0.2027 | 0.5997 | 4.9044 | 4.7055 | 4.8762 |

Seedance 2.0 综合第一，在这三款模型中画质和实体保真最高。Omni 在 13 项中有 **5 项**高于 Seedance 2.0 的论文分数，其中绑定正确性、声源正确性和语音内容准确性位居本次总榜第一。

[论文表 2、表 3](https://arxiv.org/html/2607.14189v1)提供 Seedance 2.0 分数。Omni 和 H3 为本地评测。不同来源的样本量与评审流程有差异。[Seedance 2.0 官方独立样片](https://seed.bytedance.com/zh/seedance2_0)与上方同题视频分开展示。

### 3. 开源与开放权重模型

#### 四种模式，一个生成模型

从文字试拍，到用首尾帧设计运镜，再到用参考素材指定演员、动作和声线，**EverWorld-Omni 1.0 始终使用同一个 33B 生成模型**。切换到多模态参考时，其他四个 H3 版本从 FL2VA 切换到 Ref2VA，Omni 继续使用原来的生成主干。

| 模型 | 生成主干 | 文本 | 首帧 | 首尾帧 | 多模态参考 | 额外 LoRA |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **EverWorld-Omni 1.0** | **1** | Omni | Omni | Omni | Omni | 无需 |
| [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | 无需 |
| [Pika H3 Flex](https://huggingface.co/Pika-Labs/Pika-H3-Flex) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | 2 份专用 |
| [HyperFlow for MiniMax-H3](https://github.com/Video-Rebirth/hyperflow) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | 1 份共用 |
| [HyperFlow H3 Flash (INT8)](https://huggingface.co/VideoRebirthAI/hyperflow-h3-flash) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | 无需 |

Pika H3 Flex 为两个主干各提供一份 6 步 LoRA。HyperFlow 的 8 步 LoRA 可在两个主干间共用。HyperFlow H3 Flash 是独立的压缩版，表中选用支持图像、视频和音频参考的 INT8 版本。

*生成主干数按覆盖四种模式所需的不同 Transformer 权重统计。LoRA 单独列出，文本编码器和 VAE 不计入主干数。*

#### 开放模型成绩 · 7 项共有指标

以下排名只包含有同口径成绩的四款模型。我们尚未取得 Pika H3 Flex 或两款 HyperFlow 的 B1–B3 对应成绩，因此仅在上表比较它们的模型架构。

在 MultiRef-Compass 上，我们用 Omni 的参考模式对比原版 H3 Ref2VA。**Omni 在 13 项中有 9 项得分更高，综合排名第 3，H3 Ref2VA 第 6。** 同题配对结果中，画面技术质量和声源正确性两项提升的 95% 置信区间均高于零。该评测仅覆盖多模态参考生成。

**开放模型对照中，Omni 以 1.43 的平均名次位列第 1/4。** 两款开源基线仅报告视频成绩，因此只在这四款模型的 7 项共有指标上重新排名。Omni 在画面技术质量、实体保真、绑定正确性和细节保留上领先，H3 在解剖与物理合理性、视觉指令遵循和时间顺序上领先。

| 模型 | 7 项均名次 ↓ | VTQ | EF | AQ | BC | DP | VT | TO |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **EverWorld-Omni 1.0** | 1.43 | **0.2141** | **0.6024** | 3.7333 | **4.9300** | **4.3196** | 4.5617 | 4.7511 |
| MiniMax-H3 Ref | 1.71 | 0.2027 | 0.5997 | **3.7500** | 4.9044 | 4.2324 | **4.5747** | **4.8097** |
| SkyReels-V3 | 2.86 | 0.2062 | 0.5720 | 3.3761 | 4.2410 | 4.0200 | 3.6126 | 3.0944 |
| Wan2.1-VACE | 4.00 | 0.1633 | 0.5204 | 3.0923 | 3.8582 | 3.4790 | 3.5198 | 3.0925 |

Omni 为预览版。Omni 结果使用 50 步原生推理与 `caption_v4`。不同来源的评审流程有差异，排名仅作描述。转换后 SDK 的评测仍在进行。

[13 项完整指标与配对区间](docs/MULTIREF.md) · [CSV](pages/data/multiref.csv) · [JSON](pages/data/multiref.json) · [VA20 首帧评测](docs/REGRESSION.md)

<a id="quickstart"></a>

## 快速开始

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

准备参考生成时，请按 [提示词格式](docs/TECHNICAL_NOTES.md) 编写。启动本地界面可使用下方命令。

```bash
python app.py --base-model "$OMNI_BASE" --base-components "$H3_COMPONENTS" \
  --output-dir "$HOME/omni-outputs"
```

## 50 步 Base 权重

本次预览包含推理代码和已整理的 [模型包清单](docs/WEIGHTS.md)。权重单独存放，模型目录需包含 `transformer/` 及两份调度器配置。文本编码器、分词器、处理器和两个 VAE 从 [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) 加载。两部分都准备好后即可按下文使用本地目录。模型包尚未公布公开下载。

| 组件 | 规格 |
|---|---|
| 统一 Transformer | 33,122,992,896 个参数，15 个分片，61.73 GiB |
| 采样 | 50 步 Euler，视频 / 音频 shift 为 12 / 3 |
| 模型格式 | Diffusers，638 个张量，BF16 与 FP32 混合 |
| 核对文件 | [SHA-256 清单](docs/SHA256SUMS) · [分片大小](docs/WEIGHTS.md) |

<a id="roadmap"></a>

## EverWorld 技术路线

| 阶段 | 进展与下一步 |
|---|---|
| **2026 年 10–11 月 · 架构原型** | 以 Wan2.1-1.3B 为底模，加入相机控制、几何与空间记忆模块，让模型在探索中利用历史视角。 |
| **2026 年 12 月 9 日 · EverWorld 1.0** | 1.5B 模型在 [WBench Navi](https://meituan-longcat.github.io/WBench/#leaderboard) 同量级对照中取得综合和交互双第一。导航结果衡量连续控制与场景一致性，长期记忆需单独评测。 |
| **当前 · Omni 1.0** | 首次将 EverWorld 的生成能力扩展到 33B。50 步 Base 生成完整的 24 fps 视频与 32 kHz 立体声片段。 |
| **下一步 · 实时交互** | 将 1.0 的交互控制与记忆架构接入 Omni，通过流式生成和少步推理降低延迟。重点衡量动作生效速度、跨视角一致性以及长期交互后世界状态能否保留。 |

[![EverWorld 的长期路线，Play、Compose 与 Evolve](pages/assets/everworld-series.webp)](https://everworld.games/zh/guide/)

<a id="scope-and-license"></a>

## 范围与许可

本次预览仅提供 50 步 Base。Turbo 与 Prompt-8B 仍在准备中，运行上述命令无需这两套权重。代码使用 [Apache-2.0](LICENSE)，Base 权重适用模型包内的 MiniMax H3 Community License Agreement，详见 [NOTICE](NOTICE)。

> MiniMax H3 is licensed under the MiniMax H3 Community License Agreement, Copyright © 2026 MiniMax. All Rights Reserved.
