# EverWorld-Omni 1.0



### 探索开源视频生成的能力上限

**MultiRef-Compass 开放模型第一，开闭源综合第三。**

EverWorld-Omni 1.0 是一个 **33B 多模态视频基础模型**，也是 EverWorld 迈向开源 SOTA 级实时交互世界模型的首个大规模生成模型。

在多模态参考生成任务中，Omni 在 **13 项指标中的 9 项超越原版 MiniMax-H3**，并在角色绑定、声源正确性和语音内容准确性三个维度取得包括闭源旗舰在内的全场第一。

| 🏆 第 1 | 🥉 第 3 | 9 / 13 | 3 项第一 |
|:---:|:---:|:---:|:---:|
| 开放模型 | 开闭源综合 | 超越 MiniMax-H3 | 单项全场领先 |

**[▶ 观看演示](#videos)　[模型权重](docs/WEIGHTS.md)　[评测榜单](#multiref)　[快速开始](#quickstart)**　·　[English](README.md)

<sub>50 步 Base 私有预览，权重尚未公开。排名由本项目基于 MultiRef-Compass B1–B3 重算，开放榜比较 4 款模型，总榜比较 8 款成绩完整的模型。</sub>


<a id="videos"></a>

[![Omni 原声演示 · 逆光剪影、群舞与宴席](pages/assets/feature/showreel.webp)](pages/assets/feature/showreel.mp4)

[**▶ 播放原声剪辑**](pages/assets/feature/showreel.mp4)　·　完整作品　[逆光剪影](pages/assets/videos/unified_fl2va.mp4)　[群舞](pages/assets/videos/unified_t2va.mp4)　[宴席](pages/assets/videos/unified_ref2va.mp4)　·　[与 H3 同题对比 ↓](#compare)


<a id="multiref"></a>

## 与全球领先的视频模型同场竞技

**开闭源总榜第三，仅次于 Seedance 2.0 和 Gemini-Omni。** 在 13 项综合排名中，Omni 领先 Kling 3.0、HappyHouse 1.1、MiniMax-H3、Wan 2.7 和 Vidu Q3-Mix。

![开闭源总榜 · 13 项平均名次，越低越好](pages/assets/feature/overall-zh.png)

Omni 完成 **300/300** 条生成。按图中保留两位小数的平均名次计算，Omni（3.69）与第二名 Gemini-Omni（3.62）相差 **0.07**。这是名次差，不能据此判断质量差距或统计显著性。

### 开放模型榜第一

只看四款开放模型共有的七项视频指标，**Omni 以 1.43 的平均名次领先**，其后依次是 MiniMax-H3 Ref2VA、SkyReels-V3 和 Wan2.1-VACE。

![开放模型榜 · 7 项共有视频指标平均名次，越低越好](pages/assets/feature/open-zh.png)

**排名口径**　我们合并了 [MultiRef-Compass 论文表 2、表 3](https://arxiv.org/html/2607.14189v1) 的八款模型和本地评测的 Omni、H3。总榜逐项对有成绩的模型排名，再对 13 项名次求平均。两款纯视频模型缺少音频成绩，不列综合名次。开放榜在四款模型内重新排名。两榜均纳入预览版 Omni。各来源样本量、评审流程有差异，领先结论仅限本次多参考生成对照。

[查看 13 项分数与配对置信区间](docs/MULTIREF.md) · [下载 CSV](pages/data/multiref.csv)


## 超越原版 MiniMax-H3 · 13 项中 9 项领先

在 300 组同题对照中，**Omni 有 203 组画面技术质量（VTQ）得分更高**，原版 H3 Ref2VA 有 97 组更高，0 组持平。两者在 13 项总榜中分别排名第 3 和第 6。Omni 有 9 项均分更高，其中画面技术质量和声源正确性两项的配对差值 95% 置信区间均高于零。

### 三项全场第一，分别衡量什么？

| 角色绑定（BC） | 声源正确性（SC） | 语音内容准确性（SCA） |
|---|---|---|
| **4.9300** · 动作是否由指定角色完成 | **4.9798** · 声音是否来自正确的对象 | **4.8861** · 台词是否说对 |

| 模型 | 完成数 | 综合名次 | 画质 | 实体保真 | 绑定正确性 | 声源正确性 | 语音准确性 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Seedance 2.0 | 282/300 | #1 | **0.2225** | **0.6104** | 4.6360 | 4.8492 | 4.7850 |
| **EverWorld-Omni 1.0** | 300/300 | #3 | 0.2141 | 0.6024 | **4.9300** | **4.9798** | **4.8861** |
| MiniMax-H3 Ref | 300/300 | #6 | 0.2027 | 0.5997 | 4.9044 | 4.7055 | 4.8762 |

Seedance 2.0 在这三款模型中画质和实体保真最高。Omni 在 5 项上高于 Seedance 2.0 的论文分数。



<a id="h3-comparison"></a>

## 通用模型也能超越专用模型

**同一个 33B 生成主干覆盖四种模式。** 原版 [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) 用 FL2VA 处理文字、首帧和首尾帧，另用 Ref2VA 处理多模态参考。Omni 把四种任务统一在一个模型中，在多模态参考生成上取得了比专用 Ref2VA 更高的综合排名。

| 模型 | 生成主干 | 文本 | 首帧 | 首尾帧 | 多模态参考 | 额外 LoRA |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **EverWorld-Omni 1.0** | **1** | Omni | Omni | Omni | Omni | 无需 |
| [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | 无需 |
| [Pika H3 Flex](https://huggingface.co/Pika-Labs/Pika-H3-Flex) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | 2 份专用 |
| [HyperFlow for MiniMax-H3](https://github.com/Video-Rebirth/hyperflow) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | 1 份共用 |
| [HyperFlow H3 Flash (INT8)](https://huggingface.co/VideoRebirthAI/hyperflow-h3-flash) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | 无需 |

Pika H3 Flex 为两个主干各提供一份 6 步 LoRA。HyperFlow 的 8 步 LoRA 可在两个主干间共用。HyperFlow H3 Flash 是独立的压缩版，表中选用支持图像、视频和音频参考的 INT8 版本。

*生成主干数按覆盖四种模式所需的不同 Transformer 权重统计。LoRA 单独列出，文本编码器和 VAE 不计入主干数。*

Pika 和 HyperFlow 仅参与架构对照，尚无可纳入本次榜单的同口径成绩。[VA20 首帧评测](docs/REGRESSION.md)


<a id="compare"></a>

## 先看输入，再看成片

每组使用相同的三张参考图、原始英文提示词和随机种子。两边分别扩写，以下比较完整生成流程。点击动图可查看原速双音轨视频，左侧为 Omni，右侧为原版 H3 Ref2VA。


### 01　丝绒戏服

> 提示词节选（中译） · 让图 1 的小猫穿哥特式丝绒外套，搭配深色金属饰品和同款帽子。

[![丝绒戏服 · Omni / H3](pages/assets/comparison/preview.webp)](pages/assets/comparison/velvet.mp4)

[▶ 播放完整视频](pages/assets/comparison/velvet.mp4)　看最后两秒。Omni 的小猫穿上深色丝绒戏服，H3 的小猫仍戴着蘑菇帽、披着绿斗篷。

原文明确要求换装。Omni 扩写保留猫的脸，替换衣帽。H3 扩写要求保留原来的蘑菇帽和绿斗篷。

<details>
<summary>展开完整英文提示词</summary>

<p lang="en">@Image1, @Image2, and @Image3 show the same person. @Image1; Scene 1: A wide establishing shot in a toy animation style. A fairy-tale strings track supports the setting. @Image1 stands in the backstage of a small theater, framed by heavy, draped velvet curtains. @Image1 wears a gothic velvet coat with dark metal accessories and a matching hat, maintaining a forward-facing posture with a neutral, curious expression. Scene 2: A medium shot. @Image2 slowly rotates to the left, peering into the dim theater wings with a side-facing posture. The dark metal buttons and a pendant catch the faint stage light. Scene 3: A close-up shot. @Image3 briskly turns back to face forward, shifting to an expression of calm determination. Detailed dark metal earrings and a brooch are visible on the velvet attire. Scene 4: A final holding shot. @Image1 reveals a small ornate scroll, holding it firmly. @Image1 maintains a stable, poised stance against the velvet backdrop, looking directly ahead with a subtle, confident smile.</p>

</details>


### 02　试戴墨镜

> 提示词节选（中译） · 图 1 问“眼镜戴正了吗？”图 2 答“再往鼻梁上推一点。”

[![试戴墨镜 · Omni / H3](pages/assets/comparison/lenses.webp)](pages/assets/comparison/lenses.mp4)

[▶ 播放完整视频](pages/assets/comparison/lenses.mp4)　两个人说话时，谁在画面里？Omni 拍到两位角色，H3 的近景始终跟着试戴墨镜的女子。

两边都保留了连续镜头和两句对白。Omni 明写两人同框，H3 强调跟拍女子。原文未指定两人必须同框，末尾有一个未完成的问句。

<details>
<summary>展开完整英文提示词</summary>

<p lang="en">@Image1 is one subject, @Image2 is another subject, and @Image3 is the object. In a single continuous shot, @Image1, wearing @Image1&#39;s bohemian layered shawl with an intricate vintage brooch and dangling artisan earrings, raises @Image3 toward @Image1&#39;s face. @Image1 is also wearing a wide-brimmed felt hat. The sound of plastic clicks of @Image3 being adjusted accompanies the action. @Image1 then smoothly slides @Image3 onto the bridge of @Image1&#39;s nose, settling them into place under natural lighting. As the sequence continues, @Image1 says, &#34;Are the lenses sitting straight?&#34;. @Image2 says, &#34;A little higher on the bridge.&#34;. @Image1 asks, &#39;</p>

</details>


### 03　海底快门

> 提示词节选（中译） · 图 1 的角色拿着图 2 的相机，举到眼前，再转动镜头环。

[![海底快门 · Omni / H3](pages/assets/comparison/reef.webp)](pages/assets/comparison/reef.mp4)

[▶ 播放完整视频](pages/assets/comparison/reef.mp4)　从全景看到相机举起。Omni 保留了图 1 的护耳帽和绿围巾，H3 露出圆耳朵，省去了帽子和围巾。

原文指定换上紫色背心和圆头靴。Omni 扩写还点名保留帽子和围巾，H3 扩写强调脸颊与圆耳朵。

<details>
<summary>展开完整英文提示词</summary>

<p lang="en">@Image1 is the person, @Image2 is the object, and @Image3 is the background. In a cartoon style, @Image1, who is @Image1, is exploring @Image3&#39;s underwater coral reef. @Image1 wears a purple adventure vest with orange trim and rounded boots. As the sequence continues, @Image1 says, &#34;This place makes the moment feel real&#34;. @Image1 holds @Image2, raises @Image2 to eye level, adjusts the ring on @Image2, and presses the button on @Image2 to capture the surroundings.</p>

</details>


参考图与英文提示词来自 [MultiRef-Compass](https://github.com/zxhhh0201/MultiRef-Compass)（[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)）。参考图已等比缩放，动图展示原文节选与中文翻译。



<a id="roadmap"></a>

## 开源视频生成的前沿，实时交互世界的起点。

[**EverWorld**](https://everworld.games/zh/) 的目标是构建世界领先的开源实时交互世界模型，让每个人都能创造并进入一个可以实时交互的虚拟世界。

**EverWorld 1.0 在 1.5B 上验证了交互控制和空间记忆。** 我们从 Wan2.1-1.3B 出发，让玩家决定镜头往哪里走，模型结合之前看过的场景生成新视角。在 [WBench Navi 的 158 个导航任务](https://everworld.games/zh/#wbench)中，EverWorld 1.0 以 **75.2 综合分、86.2 交互分**，在同期对照的六款 ≤2B 模型中两项第一。

**下一道挑战是生成质量。** 当视角由玩家决定，世界需要从任意角度呈现可信的细节与运动。角色要在镜头之外延续，声音也要随人物和环境变化。为此，我们启动了 EverWorld-Omni，目标是打造开源 SOTA 级多模态视频基础模型。

**从 1.5B 到 33B，Omni 1.0 是规模扩展的第一个里程碑。** 在 MultiRef-Compass 多参考生成对照中，它登顶开放模型榜，进入开闭源综合前三。

| 阶段 | 进展与下一步 |
|---|---|
| **2026 年 10–11 月 · 架构原型** | 以 Wan2.1-1.3B 为底模，加入相机控制、几何与空间记忆模块，让模型在探索中利用历史视角。 |
| **2026 年 12 月 9 日 · EverWorld 1.0** | 1.5B 模型在 [WBench Navi](https://meituan-longcat.github.io/WBench/#leaderboard) 同量级对照中取得综合和交互双第一。导航结果衡量连续控制与场景一致性，长期记忆需单独评测。 |
| **当前 · Omni 1.0** | 首次将 EverWorld 的生成能力扩展到 33B。50 步 Base 生成完整的 24 fps 视频与 32 kHz 立体声片段。 |
| **下一步 · 实时交互** | 将 1.0 的交互控制与记忆架构接入 Omni，通过流式生成和少步推理降低延迟。重点衡量动作生效速度、跨视角一致性以及长期交互后世界状态能否保留。 |

[![EverWorld 的长期路线，Play、Compose 与 Evolve](pages/assets/everworld-series.webp)](https://everworld.games/zh/guide/)


<a id="overview"></a>

## 模型速览


[![SDK license: Apache-2.0](https://img.shields.io/badge/SDK%20license-Apache--2.0-blue?style=flat-square)](LICENSE) [![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue?style=flat-square)](#quickstart) [![Transformer: 33B](https://img.shields.io/badge/transformer-33B-blue?style=flat-square)](docs/WEIGHTS.md) [![Status: preview](https://img.shields.io/badge/status-preview-orange?style=flat-square)](#scope-and-license)


| | |
|---|---|
| Transformer | 33,122,992,896 个参数，15 个分片（61.73 GiB） |
| 模式 | T2VA · I2VA · FL2VA · REF2VA |
| 输出 | 24 fps 视频 · 32 kHz 立体声 · 单次 4–15 秒 |
| 采样 | 50 步 Euler · 视频 / 音频 shift 为 12 / 3 |
| 格式 | Diffusers · 638 个张量，BF16 与 FP32 |
| 获取状态 | 私有预览包含推理代码、模型清单与校验脚本。Base 权重尚未公开。 |
| 许可 | 代码 · [Apache-2.0](LICENSE) · Base 权重 · MiniMax H3 Community License Agreement（[NOTICE](NOTICE)） |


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

启动本地界面可使用下方命令。准备参考生成时，请按 [提示词格式](docs/TECHNICAL_NOTES.md) 编写脚本。

```bash
python app.py --base-model "$OMNI_BASE" --base-components "$H3_COMPONENTS" \
  --output-dir "$HOME/omni-outputs"
```

## 50 步 Base 权重

本次预览包含推理代码和已整理的 [模型包清单](docs/WEIGHTS.md)。权重单独存放，模型目录需包含 `transformer/` 及两份调度器配置。文本编码器、分词器、处理器和两个 VAE 从 [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) 加载。上方示例需要这两个本地目录。

| 组件 | 规格 |
|---|---|
| 统一 Transformer | 33,122,992,896 个参数，15 个分片，61.73 GiB |
| 采样 | 50 步 Euler，视频 / 音频 shift 为 12 / 3 |
| 模型格式 | Diffusers，638 个张量，BF16 与 FP32 混合 |
| 核对文件 | [SHA-256 清单](docs/SHA256SUMS) · [分片大小](docs/WEIGHTS.md) |


<a id="scope-and-license"></a>

## 范围与许可

本次预览仅提供 50 步 Base。Turbo 与 Prompt-8B 仍在准备中，运行上述命令无需这两套权重。代码使用 [Apache-2.0](LICENSE)，Base 权重适用模型包内的 MiniMax H3 Community License Agreement，详见 [NOTICE](NOTICE)。

> MiniMax H3 is licensed under the MiniMax H3 Community License Agreement, Copyright © 2026 MiniMax. All Rights Reserved.
