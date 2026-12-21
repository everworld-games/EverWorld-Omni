# EverWorld-Omni 1.0

[English](README.md) · **简体中文** · [看同题对比](#compare) · [技术路线](#roadmap) · [MultiRef 榜单](#multiref) · [模型与权重](docs/WEIGHTS.md) · [使用说明](docs/TECHNICAL_NOTES.md)

## 一个能走进去、能改变、也能记住变化的世界

[**EverWorld**](https://everworld.games/zh/) 的愿景是打造开源的实时交互世界模型。创作者定义空间、角色和规则，每个人都能进入其中。你采取的行动、说过的话，会改变这个世界接下来发生的事。

**EverWorld 1.0 先验证了交互控制和空间记忆。** 在 1.5B 规模上，模型能跟随连续的相机指令，并利用看过的场景生成新的视角。在 [WBench Navi 的 158 个导航任务](https://everworld.games/zh/#wbench)中，EverWorld 1.0 以综合 **75.2**、交互 **86.2**，在我们对比的 6 款 ≤2B 模型中双项第一。

**当镜头可以自由移动，镜头里的世界要如何保持可信？** 多人同框时，谁在说话、谁在行动、声音从哪里传来，都要在镜头切换后依然对得上。

### EverWorld-Omni 1.0 · Scaling 的第一个里程碑

我们的目标是打造**开源 SOTA 级别的多模态视频生成模型**，为下一代实时交互世界打好基础。基于 [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3)，我们用**一个 33B Omni 模型**支持**文本、首帧、首尾帧、多模态参考**四种生成模式，同步生成视频和立体声。原版 H3 覆盖这四种模式需要两个生成模型。

在本项目的 MultiRef-Compass 对照中，Omni 完成 **300/300** 条生成，13 项综合 **第 3/8**，按 7 项共有指标在开放模型对照中 **第 1/4**。**角色与属性绑定、声源正确性、语音内容准确性**三项均居首位。

<a id="compare"></a>

## 同题视频对照 · EverWorld-Omni 与 MiniMax-H3

[![观看同题对比，左侧为 Omni，右侧为 MiniMax-H3 Ref2VA](pages/assets/comparison/preview.webp)](pages/assets/comparison/neon.mp4)

| 完整视频 · 每段约 10 秒 | 观察重点 |
|---|---|
| [▶ 霓虹夜市](pages/assets/comparison/neon.mp4) | 从街景切到面部特写，观察说话者、口型与声音的对应关系。 |
| [▶ 林间吊桥](pages/assets/comparison/bridge.mp4) | 沿着绳索观察手部动作，比较运镜时人物与环境的空间关系。 |
| [▶ 日落门廊](pages/assets/comparison/dusk.mp4) | 从双人全景进入对话，比较人物身份、视线与镜头构图。 |

左为 **Omni**，右为 **H3 Ref2VA**。三组精选样片使用相同的原始创作要求、参考素材与随机种子，各模型分别处理提示词。完整视频保留双方原速画面和两条原声音轨，默认播放 Omni，可用支持多音轨的播放器切换。

### 与 Seedance 2.0、MiniMax-H3 相比，Omni 做到了什么？

在 MultiRef-Compass 的 13 项指标中，Omni 有 **9 项**高于 MiniMax-H3 Ref2VA，**5 项**高于 Seedance 2.0 的论文分数。三者中，Seedance 2.0 综合排名最高，在画质和实体保真上领先。Omni 的优势集中在角色与声音的对应关系上。

| 模型 | 完成数 | 综合名次 | 画质 | 实体保真 | 绑定正确性 | 声源正确性 | 语音准确性 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Seedance 2.0 | 282/300 | #1 | **0.2225** | **0.6104** | 4.6360 | 4.8492 | 4.7850 |
| **EverWorld-Omni 1.0** | 300/300 | #3 | 0.2141 | 0.6024 | **4.9300** | **4.9798** | **4.8861** |
| MiniMax-H3 Ref | 300/300 | #6 | 0.2027 | 0.5997 | 4.9044 | 4.7055 | 4.8762 |

表中名次取自本项目重算的总榜。Omni 与 H3 为本地评测，Seedance 2.0 数据来自[论文表 2、表 3](https://arxiv.org/html/2607.14189v1)。不同来源的评审流程和样本数有差异。下方链接为 Seedance 官方独立样片，未纳入上方同题视频。

[查看 Seedance 2.0 官方独立样片 ↗](https://seed.bytedance.com/zh/seedance2_0) · [查看 13 项完整数据](docs/MULTIREF.md)

### 更多 Omni 原声样片

| [文本生成 · 群舞](pages/assets/videos/unified_t2va.mp4) | [首尾帧 · 逆光剪影](pages/assets/videos/unified_fl2va.mp4) | [多模态参考 · 宴会](pages/assets/videos/unified_ref2va.mp4) |
|---|---|---|
| [![T2VA](pages/assets/posters/unified_t2va.jpg)](pages/assets/videos/unified_t2va.mp4) | [![FL2VA](pages/assets/posters/unified_fl2va.jpg)](pages/assets/videos/unified_fl2va.mp4) | [![REF2VA](pages/assets/posters/unified_ref2va.jpg)](pages/assets/videos/unified_ref2va.mp4) |

<a id="roadmap"></a>

## EverWorld 技术路线

| 阶段 | 进展与下一步 |
|---|---|
| **2026 年 10–11 月 · 架构原型** | 以 Wan2.1-1.3B 为底模，加入相机控制、几何与空间记忆模块，让模型在探索中利用历史视角。 |
| **2026 年 12 月 9 日 · EverWorld 1.0** | 1.5B 模型在 [WBench Navi](https://meituan-longcat.github.io/WBench/#leaderboard) 同量级对照中取得综合和交互双第一。导航结果衡量连续控制与场景一致性，长期记忆需单独评测。 |
| **当前 · Omni 1.0** | 首次将 EverWorld 的生成能力扩展到 33B。50 步 Base 生成完整的 24 fps 视频与 32 kHz 立体声片段。 |
| **下一步 · 实时交互** | 将 1.0 的交互控制与记忆架构接入 Omni，通过流式生成和少步推理降低延迟。重点衡量动作生效速度、跨视角一致性以及长期交互后世界状态能否保留。 |

[![EverWorld 的长期路线，Play、Compose 与 Evolve](pages/assets/everworld-series.webp)](https://everworld.games/zh/guide/)


<a id="multiref"></a>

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

#### 同样四种模式，Omni 用一个模型完成

[MiniMax-H3 官方版本](https://huggingface.co/MiniMaxAI/MiniMax-H3) 将四种模式分给两个生成模型。FL2VA 负责文本、首帧和首尾帧，Ref2VA 专门处理多模态参考。**Omni 用同一个 33B 模型完成全部四种任务。** 创作者可以先用文字试拍，再加入演员形象、动作和声线参考。开发者只需部署一个生成模型，切换模式无需换模型。

| 覆盖四种模式 | 文本 | 首帧 | 首尾帧 | 多模态参考 | 所需生成模型 |
|---|---|---|---|---|---|
| MiniMax-H3 | FL2VA | FL2VA | FL2VA | Ref2VA | 2 个 |
| **EverWorld-Omni 1.0** | Omni | Omni | Omni | Omni | **1 个** |

#### 多模态参考生成，统一模型与专用模型同场比较

在 MultiRef-Compass 上，我们用 Omni 的参考模式对比原版 H3 Ref2VA。**Omni 在 13 项中有 9 项得分更高，综合排名第 3，H3 Ref2VA 第 6。** 同题配对结果中，画面技术质量和声源正确性两项提升的 95% 置信区间均高于零。该评测仅覆盖多模态参考生成。

**开放模型对照中，Omni 以 1.43 的平均名次位列第 1/4。** 两款开源基线仅报告视频成绩，因此只在这四款模型的 7 项共有指标上重新排名。Omni 在画面技术质量、实体保真、绑定正确性和细节保留上领先，H3 在解剖与物理合理性、视觉指令遵循和时间顺序上领先。

| 模型 | 7 项均名次 ↓ | VTQ | EF | AQ | BC | DP | VT | TO |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **EverWorld-Omni 1.0** | 1.43 | **0.2141** | **0.6024** | 3.7333 | **4.9300** | **4.3196** | 4.5617 | 4.7511 |
| MiniMax-H3 Ref | 1.71 | 0.2027 | 0.5997 | **3.7500** | 4.9044 | 4.2324 | **4.5747** | **4.8097** |
| SkyReels-V3 | 2.86 | 0.2062 | 0.5720 | 3.3761 | 4.2410 | 4.0200 | 3.6126 | 3.0944 |
| Wan2.1-VACE | 4.00 | 0.1633 | 0.5204 | 3.0923 | 3.8582 | 3.4790 | 3.5198 | 3.0925 |

Omni 为预览版。Omni 采用原生 50 步推理与 `caption_v4`。论文与本地评审流程存在差异，跨来源名次仅供参考。转换后的 SDK 尚未复测。

[全部 13 项成绩与置信区间](docs/MULTIREF.md) · [CSV](pages/data/multiref.csv) · [JSON](pages/data/multiref.json) · [VA20 首帧评测](docs/REGRESSION.md)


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
