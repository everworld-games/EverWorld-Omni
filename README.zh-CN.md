<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/banner-zh-dark.svg">
  <img src="pages/assets/readme/banner-zh-light.svg" alt="EverWorld-Omni-1.0 — All-in-One 开源多模态视频生成基础模型" width="900">
</picture>

<br>

<a href="#scope-and-license"><img src="https://img.shields.io/badge/status-%E7%A7%81%E6%9C%89%E9%A2%84%E8%A7%88-92e5cf?labelColor=0a1620&style=flat-square" alt="状态：私有预览"></a> <a href="LICENSE"><img src="https://img.shields.io/badge/SDK%20%E8%AE%B8%E5%8F%AF-Apache--2.0-1b4a5e?labelColor=0a1620&style=flat-square" alt="SDK 许可：Apache-2.0"></a> <a href="docs/WEIGHTS.md"><img src="https://img.shields.io/badge/Transformer-33B-1b4a5e?labelColor=0a1620&style=flat-square" alt="Transformer：33B"></a> <a href="#quickstart"><img src="https://img.shields.io/badge/Python-3.10%2B-1b4a5e?labelColor=0a1620&style=flat-square&logo=python&logoColor=white" alt="Python 3.10+"></a> <a href="pyproject.toml"><img src="https://img.shields.io/badge/PyTorch-2.5%2B-1b4a5e?labelColor=0a1620&style=flat-square&logo=pytorch&logoColor=white" alt="PyTorch 2.5+"></a>

从文本、首帧、首尾帧或多模态参考出发，Omni 用同一个 33B 模型同步生成画面、对白、音效与配乐——在 MultiRef-Compass 上位列开放模型第一、开闭源综合第三。
我们的目标是打造全球最强的开源多模态视频生成模型，让每个人都能创造并进入一个可以实时交互的世界。

| **#1 / 4** | **#3 / 8** | **9 / 13** | **3 × #1** |
|:---:|:---:|:---:|:---:|
| 开放模型<br><sub>7 项共有视频指标</sub> | 开闭源综合<br><sub>13 项平均名次</sub> | 超越 MiniMax-H3<br><sub>均分更高的指标数</sub> | 单项全场第一<br><sub>BC · SC · SCA</sub> |

</div>

<div align="center">

**[项目主页](https://everworld.games/zh/omni/)　·　[样片](#compare)　·　[评测榜单](#multiref)　·　[模型架构](#h3-comparison)　·　[技术路线](#roadmap)　·　[快速开始](#quickstart)　·　[权重](docs/WEIGHTS.md)　·　[English](README.md)**

<sub>MultiRef-Compass B1–B3 多参考生成 · 本项目重算，开放榜 4 款、总榜 8 款。50 步 Base 私有预览权重已托管于 Hugging Face（<a href="https://huggingface.co/EverWorld/EverWorld-Omni-1.0">EverWorld/EverWorld-Omni-1.0</a>）。</sub>

</div>


<a id="highlights"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/spark-dark.svg"><img src="pages/assets/readme/icons/spark.svg" width="28" height="28" align="absmiddle" alt=""></picture> 亮点

- <img src="pages/assets/readme/icons/chip.svg" width="20" height="20" align="absmiddle" alt=""> **一个 33B Transformer 覆盖全部模式。** 文本、首帧、首尾帧与多模态参考都走同一个模型，无需额外 LoRA。
- <img src="pages/assets/readme/icons/film.svg" width="20" height="20" align="absmiddle" alt=""> **画面与声音一次生成。** 24 fps 视频与 32 kHz 立体声，单次 4–15 秒，50 步 Euler 采样。
- <img src="pages/assets/readme/icons/ranking.svg" width="20" height="20" align="absmiddle" alt=""> **开放模型第一。** MultiRef-Compass B1–B3 开放模型 4 款中第 1、开闭源 8 款中第 3，并在 3 项指标（BC · SC · SCA）位列全场第一。
- <img src="pages/assets/readme/icons/layers.svg" width="20" height="20" align="absmiddle" alt=""> **超越专用模型。** 300 组同题对照，13 项指标中 9 项均分高于 MiniMax-H3 Ref2VA——画面技术质量 203 胜 97 负。


<a id="compare"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/film-dark.svg"><img src="pages/assets/readme/icons/film.svg" width="28" height="28" align="absmiddle" alt=""></picture> 样片

每组使用相同的三张参考图、原始英文提示词和随机种子。两边各自扩写。左侧为 Omni，右侧为原版 H3 Ref2VA。点击动图可打开完整同步视频。MP4 默认播放 Omni 原声，在支持多音轨的播放器中可切换到 H3。

**快速跳转**　[01 丝绒戏服](#clip-01)　·　[02 排练室系鞋带](#clip-02)　·　[03 海底快门](#clip-03)


<a id="clip-01"></a>

### 01　丝绒戏服

> 提示词节选（中译） · 让图 1 的小猫穿哥特式丝绒外套，搭配深色金属饰品和同款帽子。

[![丝绒戏服 · Omni / H3 · 让图 1 的小猫穿哥特式丝绒外套，搭配深色金属饰品和同款帽子。](pages/assets/comparison/velvet.webp)](pages/assets/comparison/velvet.mp4)

**[▶ 播放完整双屏视频 · 10 秒](pages/assets/comparison/velvet.mp4)**　·　[查看同一时刻的静帧](pages/assets/comparison/velvet.jpg)

看小猫的衣帽。Omni 的小猫穿上深色丝绒戏服，H3 的小猫仍戴着蘑菇帽、披着绿斗篷。

原文明确要求换装。Omni 扩写保留猫的脸，替换衣帽。H3 扩写要求保留原来的蘑菇帽和绿斗篷。

<details>
<summary>展开完整英文提示词</summary>

<p lang="en">@Image1, @Image2, and @Image3 show the same person. @Image1; Scene 1: A wide establishing shot in a toy animation style. A fairy-tale strings track supports the setting. @Image1 stands in the backstage of a small theater, framed by heavy, draped velvet curtains. @Image1 wears a gothic velvet coat with dark metal accessories and a matching hat, maintaining a forward-facing posture with a neutral, curious expression. Scene 2: A medium shot. @Image2 slowly rotates to the left, peering into the dim theater wings with a side-facing posture. The dark metal buttons and a pendant catch the faint stage light. Scene 3: A close-up shot. @Image3 briskly turns back to face forward, shifting to an expression of calm determination. Detailed dark metal earrings and a brooch are visible on the velvet attire. Scene 4: A final holding shot. @Image1 reveals a small ornate scroll, holding it firmly. @Image1 maintains a stable, poised stance against the velvet backdrop, looking directly ahead with a subtle, confident smile.</p>

</details>


<a id="clip-02"></a>

### 02　排练室系鞋带

> 提示词节选（中译） · 图 2 的人穿薄荷绿夹克和白裤，蹲下调整图 3 的鞋子。

[![排练室系鞋带 · Omni / H3 · 图 2 的人穿薄荷绿夹克和白裤，蹲下调整图 3 的鞋子。](pages/assets/comparison/laces.webp)](pages/assets/comparison/laces.mp4)

**[▶ 播放完整双屏视频 · 10 秒](pages/assets/comparison/laces.mp4)**　·　[查看同一时刻的静帧](pages/assets/comparison/laces.jpg)

看蹲下系鞋带的人。Omni 画面里她穿薄荷绿夹克和白裤，H3 画面里她仍穿着参考图中的黑衣黑裤。

两边都指定图 2 的人调整鞋子。Omni 扩写按提示词改了衣裤，保留花纹围巾。H3 扩写要求保留参考图中的整套黑色服装。

<details>
<summary>展开完整英文提示词</summary>

<p lang="en">@Image1 is one subject, @Image2 is another subject, and @Image3 is the object. In a large industrial rehearsal room with raw architectural details and work lights, @Image1 slides one foot into @Image3. An ambient music track supports the setting. @Image2, wearing a mint-green jacket and white pants, kneels down to adjust the fit of @Image3. The sound of footsteps accompanies the action. @Image2 pulls the back of @Image3 into place and then tightens @Image3 firmly, with the focused lighting of the rehearsal space highlighting the action throughout the sequence.</p>

</details>


<a id="clip-03"></a>

### 03　海底快门

> 提示词节选（中译） · 图 1 的角色拿着图 2 的相机，举到眼前，再转动镜头环。

[![海底快门 · Omni / H3 · 图 1 的角色拿着图 2 的相机，举到眼前，再转动镜头环。](pages/assets/comparison/reef.webp)](pages/assets/comparison/reef.mp4)

**[▶ 播放完整双屏视频 · 10 秒](pages/assets/comparison/reef.mp4)**　·　[查看同一时刻的静帧](pages/assets/comparison/reef.jpg)

看拿相机的角色。Omni 保留了图 1 的护耳帽和绿围巾，H3 露出圆耳朵，省去了帽子和围巾。

原文指定换上紫色背心和圆头靴。Omni 扩写还点名保留帽子和围巾，H3 扩写强调脸颊与圆耳朵。

<details>
<summary>展开完整英文提示词</summary>

<p lang="en">@Image1 is the person, @Image2 is the object, and @Image3 is the background. In a cartoon style, @Image1, who is @Image1, is exploring @Image3&#39;s underwater coral reef. @Image1 wears a purple adventure vest with orange trim and rounded boots. As the sequence continues, @Image1 says, &#34;This place makes the moment feel real&#34;. @Image1 holds @Image2, raises @Image2 to eye level, adjusts the ring on @Image2, and presses the button on @Image2 to capture the surroundings.</p>

</details>


参考图与英文提示词来自 [MultiRef-Compass](https://github.com/zxhhh0201/MultiRef-Compass)（[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)）。参考图已等比缩放，对照图展示原文节选与中文翻译。


<a id="multiref"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/ranking-dark.svg"><img src="pages/assets/readme/icons/ranking.svg" width="28" height="28" align="absmiddle" alt=""></picture> 评测榜单

**MultiRef-Compass B1–B3 · 多模态参考生成。** 排名由论文成绩与本地评测重算。

### 开闭源总榜

**开放模型第一，开闭源综合第三。** 总榜仅次于 Seedance 2.0 和 Gemini-Omni。在 13 项综合排名中，Omni 领先 Kling 3.0、HappyHouse 1.1、MiniMax-H3、Wan 2.7 和 Vidu Q3-Mix。

![开闭源总榜 · 13 项平均名次，越低越好](pages/assets/feature/overall-zh.png)

按图中保留两位小数的平均名次计算，Omni（3.69）与第二名 Gemini-Omni（3.62）相差 **0.07**。这是名次差，不能据此判断质量差距或统计显著性。

### 开放模型

只看四款开放模型共有的七项视频指标，**Omni 以 1.43 的平均名次领先**，其后依次是 MiniMax-H3 Ref2VA、SkyReels-V3 和 Wan2.1-VACE。

![开放模型榜 · 7 项共有视频指标平均名次，越低越好](pages/assets/feature/open-zh.png)

### Omni 对比 MiniMax-H3 Ref2VA

**300 组同题对照，13 项中 9 项领先。** Omni 有 **203** 组画面技术质量（VTQ）得分更高，原版 H3 Ref2VA 有 97 组更高，0 组持平。两者在 13 项总榜中分别排名第 3 和第 6。画面技术质量和声源正确性两项的配对差值 95% 置信区间均高于零。

**三项全场第一：** 角色绑定（BC）**4.9300**、声源正确性（SC）**4.9798**、语音内容准确性（SCA）**4.8861**。

| 模型 | 综合名次 | 画质 | 实体保真 | 绑定正确性 (BC) | 声源正确性 (SC) | 语音准确性 (SCA) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Seedance 2.0 | #1 | **0.2225** | **0.6104** | 4.6360 | 4.8492 | 4.7850 |
| **EverWorld-Omni-1.0** | #3 | 0.2141 | 0.6024 | **4.9300** | **4.9798** | **4.8861** |
| MiniMax-H3 Ref | #6 | 0.2027 | 0.5997 | 4.9044 | 4.7055 | 4.8762 |

*加粗为该列最高分。*

Seedance 2.0 在这三款模型中画质和实体保真最高。Omni 在 5 项上高于 Seedance 2.0 的论文分数。

<details>
<summary><b>排名口径</b></summary>
<br>

我们合并了 [MultiRef-Compass 论文表 2、表 3](https://arxiv.org/html/2607.14189v1) 的八款模型和本地评测的 Omni、H3。总榜逐项对有成绩的模型排名，再对 13 项名次求平均。两款纯视频模型缺少音频成绩，不列综合名次。开放榜在四款模型内重新排名。两榜均纳入预览版 Omni。各来源样本量、评审流程有差异，领先结论仅限本次多参考生成对照。

</details>

[查看 13 项分数与配对置信区间](docs/MULTIREF.md) · [下载 CSV](pages/data/multiref.csv)


<a id="h3-comparison"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/layers-dark.svg"><img src="pages/assets/readme/icons/layers.svg" width="28" height="28" align="absmiddle" alt=""></picture> 模型架构

**通用模型也能超越专用模型。** 原版 [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) 用 FL2VA 处理文字、首帧和首尾帧，另用 Ref2VA 处理多模态参考。Omni 把四种任务统一在一个模型中，在多模态参考生成上取得了比专用 Ref2VA 更高的综合排名。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/arch-zh.svg">
  <img src="pages/assets/readme/arch-zh.svg" alt="架构对照：EverWorld-Omni-1.0 用同一个 33B Transformer 覆盖文本、首帧、首尾帧与多模态参考；MiniMax-H3 前三种用 FL2VA，多模态参考用 Ref2VA" width="900">
</picture>

| 模型 | 生成主干 | 文本 | 首帧 | 首尾帧 | 多模态参考 | 额外 LoRA |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **EverWorld-Omni-1.0** | **1** | Omni | Omni | Omni | Omni | 无需 |
| [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | 无需 |
| [Pika H3 Flex](https://huggingface.co/Pika-Labs/Pika-H3-Flex) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | 2 份专用 |
| [HyperFlow for MiniMax-H3](https://github.com/Video-Rebirth/hyperflow) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | 1 份共用 |
| [HyperFlow H3 Flash (INT8)](https://huggingface.co/VideoRebirthAI/hyperflow-h3-flash) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | 无需 |

*生成主干数按覆盖四种模式所需的不同 Transformer 权重统计。LoRA 单独列出，文本编码器和 VAE 不计入主干数。*

Pika H3 Flex 为两个主干各提供一份 6 步 LoRA。HyperFlow 的 8 步 LoRA 可在两个主干间共用。HyperFlow H3 Flash 是独立的压缩版，表中选用支持图像、视频和音频参考的 INT8 版本。Pika 和 HyperFlow 仅参与架构对照，尚无可纳入本次榜单的同口径成绩。[VA20 首帧评测](docs/REGRESSION.md)


<a id="roadmap"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/route-dark.svg"><img src="pages/assets/readme/icons/route.svg" width="28" height="28" align="absmiddle" alt=""></picture> 技术路线

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/roadmap-zh.svg">
  <img src="pages/assets/readme/roadmap-zh.svg" alt="EverWorld 技术路线：架构原型（2026 年 10–11 月）、EverWorld 1.0（12 月 9 日）、EverWorld-Omni-1.0（当前）；接下来 Omni-1.5 多模态离线生成、Omni-2.0 控制与记忆、Omni-3.0 实时生成；更远：智能体视频生成时代（Compose、Evolve）" width="900">
</picture>

[**EverWorld**](https://everworld.games/zh/) 的目标是构建世界领先的开源实时交互世界模型，让每个人都能创造并进入一个可以实时交互的虚拟世界。

**EverWorld 1.0（1.5B）在同等参数量级中排名第一。** 在 [WBench Navi 的 158 个导航任务](https://everworld.games/zh/#wbench)中，它以 **75.2 综合分、86.2 交互分**，在同期对照的六款 ≤2B 模型中两项第一。我们从 Wan2.1-1.3B 出发，让玩家决定镜头往哪里走，模型结合之前看过的场景生成新视角，在 1.5B 上验证了交互控制与空间记忆。导航结果衡量连续控制与场景一致性，长期记忆需单独评测。

**下一道挑战是生成质量。** 当视角由玩家决定，世界需要从任意角度呈现可信的细节与运动。角色要在镜头之外延续，声音也要随人物和环境变化。为此，我们启动了 EverWorld-Omni，目标是打造开源 SOTA 级多模态视频生成基础模型。

**EverWorld-Omni-1.0 是规模扩展的第一个里程碑，也是后续版本的底座。** 50 步 Base 生成完整的 24 fps 视频与 32 kHz 立体声片段，在 MultiRef-Compass 多参考生成对照中位列开放模型第一、开闭源综合第三，领先 MiniMax-H3、Kling 3.0 与 Wan 2.7。接下来：**Omni-1.5** 提升多模态离线生成能力——更大数量、更复杂的多模态参考，更长视频（如 45 秒），以及更强的物理模拟；**Omni-2.0** 把 1.0 的交互控制与记忆架构带入 Omni，走向交互控制生成，并衡量动作生效速度、跨视角一致性以及长期交互后世界状态能否保留；**Omni-3.0** 进入实时生成。再往后是智能体视频生成时代：Compose 与 Evolve，让有记忆与目标的智能体推动场景演化。

[![EverWorld 的长期路线，Play、Compose 与 Evolve](pages/assets/everworld-series.webp)](https://everworld.games/zh/guide/)


<a id="overview"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/chip-dark.svg"><img src="pages/assets/readme/icons/chip.svg" width="28" height="28" align="absmiddle" alt=""></picture> 规格参数

| | 组件 | 规格 |
|:---:|:---|:---|
| <img src="pages/assets/readme/icons/t-chip.svg" width="22" height="22" align="absmiddle" alt=""> | **Transformer** | 统一模型 · 33,122,992,896 个参数，15 个分片（61.73 GiB） |
| <img src="pages/assets/readme/icons/t-layers.svg" width="22" height="22" align="absmiddle" alt=""> | **模式** | T2VA · I2VA · FL2VA · REF2VA |
| <img src="pages/assets/readme/icons/t-play.svg" width="22" height="22" align="absmiddle" alt=""> | **输出** | 24 fps 视频 · 32 kHz 立体声 · 单次 4–15 秒 |
| <img src="pages/assets/readme/icons/t-clock.svg" width="22" height="22" align="absmiddle" alt=""> | **采样** | 50 步 Euler · 视频 / 音频 shift 为 12 / 3 |
| <img src="pages/assets/readme/icons/t-file.svg" width="22" height="22" align="absmiddle" alt=""> | **格式** | Diffusers · 638 个张量，BF16 与 FP32 |
| <img src="pages/assets/readme/icons/t-package.svg" width="22" height="22" align="absmiddle" alt=""> | **模型包** | `transformer/` 与两份调度器 · 文本编码器、分词器、处理器和两个 VAE 来自 MiniMax-H3 |
| <img src="pages/assets/readme/icons/t-lock.svg" width="22" height="22" align="absmiddle" alt=""> | **获取状态** | 私有预览 · 包含推理代码、模型清单、校验脚本，以及私有 Hugging Face 权重 [`EverWorld/EverWorld-Omni-1.0`](https://huggingface.co/EverWorld/EverWorld-Omni-1.0)。 |
| <img src="pages/assets/readme/icons/t-shield.svg" width="22" height="22" align="absmiddle" alt=""> | **许可** | 代码 · [Apache-2.0](LICENSE) · Base 权重 · MiniMax H3 Community License Agreement（[NOTICE](NOTICE)） |


<a id="quickstart"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/terminal-dark.svg"><img src="pages/assets/readme/icons/terminal.svg" width="28" height="28" align="absmiddle" alt=""></picture> 快速开始

准备 Python 3.10+、Git、FFmpeg 和兼容的 CUDA 版 PyTorch。执行 `hf auth login` 登录有权限的 Hugging Face 账号以访问私有仓库 [`EverWorld/EverWorld-Omni-1.0`](https://huggingface.co/EverWorld/EverWorld-Omni-1.0)，可直接远程加载或下载到本地目录后运行。

```bash
# 1 · 安装 SDK
python -m pip install -e ".[ui]"

# 2 · 登录 Hugging Face（私有仓库阶段必需）
hf auth login

# 3a · 直接从 Hugging Face 远程加载并生成 10 秒有声片段
everworld-omni --model-id EverWorld/EverWorld-Omni-1.0 \
  --prompt "A ceramic cup lands on a wooden table with a soft clink. Rain taps the window." \
  --duration 10 --steps 50 --seed 42 --out "$HOME/omni-outputs/rain.mp4"

# 3b · 或下载到本地目录、校验后离线运行
export OMNI_BASE=/path/to/EverWorld-Omni-1.0
export H3_COMPONENTS=/path/to/MiniMax-H3
hf download EverWorld/EverWorld-Omni-1.0 --local-dir "$OMNI_BASE"
python scripts/verify_weights.py "$OMNI_BASE"
everworld-omni --model-id "$OMNI_BASE" --base-components "$H3_COMPONENTS" \
  --prompt "A ceramic cup lands on a wooden table with a soft clink. Rain taps the window." \
  --duration 10 --steps 50 --seed 42 --out "$HOME/omni-outputs/rain.mp4"
```

默认直接传入提示词。每次生成只选一种输入组合。输出时长按模型帧数规则对齐，10 秒请求对应 243 帧。

| 模式 | 输入 | 在示例命令中添加 |
|:---|:---|:---|
| <img src="pages/assets/readme/icons/t-text.svg" width="18" height="18" align="absmiddle" alt=""> T2VA | 文本 | 无需额外参数 |
| <img src="pages/assets/readme/icons/t-image.svg" width="18" height="18" align="absmiddle" alt=""> I2VA | 首帧 | `--first-frame start.png` |
| <img src="pages/assets/readme/icons/t-keyframes.svg" width="18" height="18" align="absmiddle" alt=""> FL2VA | 首尾帧 | `--first-frame start.png --last-frame end.png` |
| <img src="pages/assets/readme/icons/t-refs.svg" width="18" height="18" align="absmiddle" alt=""> REF2VA | 多模态参考 | `--ref image:cast.png --ref audio:voice.wav` |

准备参考生成时，请按 [提示词格式](docs/TECHNICAL_NOTES.md) 编写。

<details>
<summary><b>本地界面</b> · <code>app.py</code></summary>
<br>

```bash
python app.py --base-model "$OMNI_BASE" --base-components "$H3_COMPONENTS" \
  --output-dir "$HOME/omni-outputs"
```

</details>


## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/package-dark.svg"><img src="pages/assets/readme/icons/package.svg" width="28" height="28" align="absmiddle" alt=""></picture> 权重

50 步 Base 权重已托管于私有 Hugging Face 仓库 [`EverWorld/EverWorld-Omni-1.0`](https://huggingface.co/EverWorld/EverWorld-Omni-1.0)，并附完整的 [模型包清单](docs/WEIGHTS.md)。模型包包含 `transformer/` 及两份调度器配置，文本编码器、分词器、处理器和两个 VAE 从 [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) 加载。登录 Hugging Face 后可直接传入 `--model-id EverWorld/EverWorld-Omni-1.0`，或用 `hf download EverWorld/EverWorld-Omni-1.0 --local-dir "$OMNI_BASE"` 下载到本地。

| 校验 | 命令 | 作用 |
|:---|:---|:---|
| 快速 | `python scripts/verify_weights.py "$OMNI_BASE"` | 检查配置、路由、名称、文件头、精度、字节数与清单覆盖 |
| 完整 | `python scripts/verify_weights.py "$OMNI_BASE" --sha256` | 读取全部 66.28 GB，逐分片比对校验和 |

[SHA-256 清单](docs/SHA256SUMS) · [分片大小与模型包结构](docs/WEIGHTS.md)


<a id="scope-and-license"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/shield-dark.svg"><img src="pages/assets/readme/icons/shield.svg" width="28" height="28" align="absmiddle" alt=""></picture> 许可

本次预览仅提供 50 步 Base。Turbo 与 Prompt-8B 仍在准备中，运行上述命令无需这两套权重。代码使用 [Apache-2.0](LICENSE)，Base 权重适用模型包内的 MiniMax H3 Community License Agreement，详见 [NOTICE](NOTICE)。

> MiniMax H3 is licensed under the MiniMax H3 Community License Agreement, Copyright © 2026 MiniMax. All Rights Reserved.

<div align="center"><sub><a href="https://everworld.games/zh/">everworld.games</a>　·　<a href="#multiref">评测榜单</a>　·　<a href="#quickstart">快速开始</a>　·　<a href="docs/TECHNICAL_NOTES.md">技术说明</a>　·　<a href="docs/MULTIREF.md">完整 MultiRef 结果</a></sub></div>
