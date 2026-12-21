# EverWorld-Omni 1.0

[English](README.md) · **简体中文** · [路线图](#roadmap) · [MultiRef 榜单](#multiref) · [模型与权重](docs/WEIGHTS.md) · [技术说明](docs/TECHNICAL_NOTES.md)

## 一个 Omni 模型，四种音视频创作方式

**从文字分镜到指定角色出演，全程使用同一个模型。** EverWorld-Omni 1.0 是 EverWorld 系列首个以单个 33B 模型支持 [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) 四种生成模式的版本。

用**文字**构思场景，用**首帧**延展画面，用**首尾帧**设计镜头，或用**多模态参考**指定角色的外貌、动作和声音。每种模式都能同步生成视频与立体声。

| [文本生成 · 群舞](pages/assets/videos/unified_t2va.mp4) | [首尾帧 · 逆光剪影](pages/assets/videos/unified_fl2va.mp4) | [多模态参考 · 宴会](pages/assets/videos/unified_ref2va.mp4) |
|---|---|---|
| [![T2VA](pages/assets/posters/unified_t2va.jpg)](pages/assets/videos/unified_t2va.mp4) | [![FL2VA](pages/assets/posters/unified_fl2va.jpg)](pages/assets/videos/unified_fl2va.mp4) | [![REF2VA](pages/assets/posters/unified_ref2va.jpg)](pages/assets/videos/unified_ref2va.mp4) |

*点击封面播放原声样片 · 50 步 Base · 24 fps 视频 · 32 kHz 立体声*

**MultiRef-Compass · 300/300 条生成完成。** 在我们的开源与闭源对照中，Omni 的 13 项综合排名为 **第 3/8**，领先专用模型 H3 Ref2VA（第 6/8）。在开放模型共有的 7 项指标上，Omni 排名 **第 1/4**。[查看两张榜单与评测口径 ↓](#multiref)

<a id="roadmap"></a>

## EverWorld 路线图 · 迈向开源实时交互世界模型

**让创作者定义世界，让每个参与者的选择改变世界的走向。** 为此，模型需要理解连续输入、记住世界的变化，并实时生成逼真的画面与声音。

[EverWorld](https://everworld.games/zh/#wbench) 和 Omni 是 [@jn-sidao](https://github.com/jn-sidao) 同一条研究路线上的两个里程碑。小模型先验证了交互与记忆架构。接下来，场景能有多丰富、角色能有多真实，取决于基础模型的生成能力。这就是我们构建 Omni 的原因。

| 时间 | 里程碑 | 解决的问题 |
|---|---|---|
| **2026 年 10–11 月** | **1.3B · 架构验证** | 在 Wan2.1-1.3B 上验证相机控制与空间记忆架构。相机跟随连续指令移动，模型在生成新视角时能重新利用此前观察到的场景信息。 |
| **2026 年 12 月 9 日** | **EverWorld 1.0 · WBench 同量级双第一** | [WBench Navi](https://meituan-longcat.github.io/WBench/#leaderboard) 上的 1.5B 参评模型取得 **综合 75.2、交互 86.2**，在[同期对照的 6 款不超过 2B 的模型](https://everworld.games/zh/#wbench)中两项均为第一。 |
| **2026 年 12 月 · 当前** | **Omni 1.0 · 33B 视频基础模型** | **目标是让视频生成质量达到开源 SOTA。** Omni 着重解决复杂场景中角色、动作和声音的准确对应，并在 MultiRef-Compass 上与开源、闭源模型同场对比。 |
| **下一阶段** | **实时交互与长期记忆** | 将已验证的控制和记忆架构接入 Omni，结合流式生成和少步推理，让用户在生成过程中随时改变方向。重点验证响应延迟、跨视角一致性和长期状态保持。 |

当前的 50 步 Base 按完整片段生成。我们的长期目标是让**开源实时交互世界模型**持续达到领先水平。沿着 [Play → Compose → Evolve](https://everworld.games/zh/guide/) 的路线，创作者将能构建可探索的空间、编排世界运行的规则，并赋予自主角色记忆和目标。

[![EverWorld 长期路线图：可交互的世界、可编排的空间、可自主演化的角色](pages/assets/everworld-series.webp)](https://everworld.games/zh/guide/)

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
