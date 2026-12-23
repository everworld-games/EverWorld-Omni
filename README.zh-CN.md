<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/banner-zh-dark.svg">
  <img src="pages/assets/readme/banner-zh-light.svg" alt="EverWorld-Omni-1.0 — All-in-One 开源多模态视频生成基础模型" width="900">
</picture>

<br>

**探索开源视频生成的能力上限，迈向实时交互世界。**

从文本、首帧、首尾帧或多模态参考出发，Omni 用同一个 33B 模型同步生成画面、对白、音效与配乐。我们的目标是打造全球最强的开源多模态视频生成模型，让每个人都能创造并进入一个可以实时交互的世界。

[![Hugging Face](https://img.shields.io/badge/%F0%9F%A4%97%20Hugging%20Face-EverWorld--Omni--1.0-ffd21e?labelColor=0a1620&style=flat-square)](https://huggingface.co/EverWorld/EverWorld-Omni-1.0) [![SDK license: Apache-2.0](https://img.shields.io/badge/SDK%20%E8%AE%B8%E5%8F%AF-Apache--2.0-1b4a5e?labelColor=0a1620&style=flat-square)](LICENSE) [![Transformer: 33B](https://img.shields.io/badge/transformer-33B-1b4a5e?labelColor=0a1620&style=flat-square)](docs/WEIGHTS.md) [![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-1b4a5e?labelColor=0a1620&style=flat-square&logo=python&logoColor=white)](#quickstart) [![PyTorch 2.5+](https://img.shields.io/badge/PyTorch-2.5%2B-1b4a5e?labelColor=0a1620&style=flat-square&logo=pytorch&logoColor=white)](pyproject.toml)

| **#1** | **#3** | **9 / 13** | **33B** |
|:---:|:---:|:---:|:---:|
| 开放模型<br><sub>7 项共有视频指标</sub> | 开闭源综合<br><sub>13 项平均名次</sub> | 指标领先原版 H3<br><sub>均分高于 Ref2VA</sub> | 模型参数<br><sub>统一生成主干</sub> |

**[项目主页](https://everworld.games/zh/omni/)　·　[模型权重](#weights)　·　[快速开始](#quickstart)　·　[样片](#showcase)　·　[评测榜单](#multiref)　·　[模型架构](#h3-comparison)　·　[技术路线](#roadmap)　·　[English](README.md)**

<sub>MultiRef-Compass B1–B3 多参考生成 · 本项目重算，开放榜 4 款、总榜 8 款。50 步 Base 权重已上线 Hugging Face。</sub>


</div>


<a id="highlights"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/spark-dark.svg"><img src="pages/assets/readme/icons/spark.svg" width="28" height="28" align="absmiddle" alt=""></picture> 亮点

- <img src="pages/assets/readme/icons/chip.svg" width="20" height="20" align="absmiddle" alt=""> **一个 33B Transformer 覆盖全部模式。** 文本、首帧、首尾帧与多模态参考都走同一个模型，无需额外 LoRA。
- <img src="pages/assets/readme/icons/film.svg" width="20" height="20" align="absmiddle" alt=""> **画面与声音一次生成。** 24 fps 视频与 32 kHz 立体声，单次 4–15 秒，50 步 Euler 采样。
- <img src="pages/assets/readme/icons/ranking.svg" width="20" height="20" align="absmiddle" alt=""> **开放模型第一。** MultiRef-Compass B1–B3 开放模型 4 款中第 1、开闭源 8 款中第 3，并在 3 项指标（BC · SC · SCA）位列全场第一。
- <img src="pages/assets/readme/icons/layers.svg" width="20" height="20" align="absmiddle" alt=""> **超越专用模型。** 300 组同题对照，13 项指标中 9 项均分高于 MiniMax-H3 Ref2VA——画面技术质量 203 胜 97 负。



<a id="weights"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/package-dark.svg"><img src="pages/assets/readme/icons/package.svg" width="28" height="28" align="absmiddle" alt=""></picture> 模型与权重

50 步 Base 的 Diffusers 权重托管在 Hugging Face：[`EverWorld/EverWorld-Omni-1.0`](https://huggingface.co/EverWorld/EverWorld-Omni-1.0)。文本编码器、分词器、处理器与两个 VAE 从 [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) 加载，Omni 只替换统一的生成主干。

| 模型 | 参数 | 支持模式 | 状态 |
|---|---|---|---|
| **[EverWorld-Omni-1.0](https://huggingface.co/EverWorld/EverWorld-Omni-1.0)** · 50 步 Base | 33B · 15 分片 · 61.73 GiB | T2VA · I2VA · FL2VA · REF2VA | 私有预览，权重已上线 |
| EverWorld-Omni-1.0-Turbo · 6 步 | 33B | 同上 | 准备中 |
| EverWorld-Prompt-8B · 提示词导演 | 8B | 四模式提示词扩写 | 准备中 |

登录后可直接远程加载，也可下载到本地再离线运行。

```bash
hf auth login
hf download EverWorld/EverWorld-Omni-1.0 --local-dir "$OMNI_BASE"
python scripts/verify_weights.py "$OMNI_BASE"
```

| 校验 | 命令 | 作用 |
|---|---|---|
| 快速 | `python scripts/verify_weights.py "$OMNI_BASE"` | 检查配置、路由、名称、文件头、精度、字节数与清单覆盖 |
| 完整 | `python scripts/verify_weights.py "$OMNI_BASE" --sha256` | 读取全部 66,280,504,248 字节，逐分片比对校验和 |

[SHA-256 清单](docs/SHA256SUMS)　·　[分片大小与模型包结构](docs/WEIGHTS.md)　·　[转换与推理说明](docs/TECHNICAL_NOTES.md)



<a id="quickstart"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/terminal-dark.svg"><img src="pages/assets/readme/icons/terminal.svg" width="28" height="28" align="absmiddle" alt=""></picture> 快速开始

准备 Python 3.10+、Git、FFmpeg 和兼容的 CUDA 版 PyTorch，在 SDK 根目录执行。

```bash
# 1 · 安装 SDK
python -m pip install -e ".[ui]"

# 2 · 直接从 Hugging Face 生成 10 秒有声片段
everworld-omni --model-id EverWorld/EverWorld-Omni-1.0 \
  --prompt "A ceramic cup lands on a wooden table with a soft clink. Rain taps the window." \
  --duration 10 --steps 50 --seed 42 --out "$HOME/omni-outputs/rain.mp4"

# 3 · 或指向已下载的本地模型包
export OMNI_BASE=/path/to/EverWorld-Omni-1.0
export H3_COMPONENTS=/path/to/MiniMax-H3
everworld-omni --model-id "$OMNI_BASE" --base-components "$H3_COMPONENTS" \
  --prompt "A ceramic cup lands on a wooden table with a soft clink. Rain taps the window." \
  --duration 10 --steps 50 --seed 42 --out "$HOME/omni-outputs/rain.mp4"
```

默认直接传入提示词。每次生成只选一种输入组合。输出时长按模型帧数规则对齐，10 秒请求对应 243 帧。

| 模式 | 输入 | 在示例命令中添加 |
|---|---|---|
| <img src="pages/assets/readme/icons/t-text.svg" width="18" height="18" align="absmiddle" alt=""> T2VA | 文本 | 无需额外参数 |
| <img src="pages/assets/readme/icons/t-image.svg" width="18" height="18" align="absmiddle" alt=""> I2VA | 首帧 | `--first-frame start.png` |
| <img src="pages/assets/readme/icons/t-keyframes.svg" width="18" height="18" align="absmiddle" alt=""> FL2VA | 首尾帧 | `--first-frame start.png --last-frame end.png` |
| <img src="pages/assets/readme/icons/t-refs.svg" width="18" height="18" align="absmiddle" alt=""> REF2VA | 多模态参考 | `--ref image:cast.png --ref audio:voice.wav` |

准备参考生成时，请按 [提示词格式](docs/TECHNICAL_NOTES.md) 编写脚本。启动本地界面可使用下方命令。

```bash
python app.py --base-model "$OMNI_BASE" --base-components "$H3_COMPONENTS" \
  --output-dir "$HOME/omni-outputs"
```


<a id="showcase"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/film-dark.svg"><img src="pages/assets/readme/icons/film.svg" width="28" height="28" align="absmiddle" alt=""></picture> Showcase

八组同题对照，覆盖多模态参考、首帧和纯文本三种输入。每组两边使用相同的输入、原始提示词和随机种子，各自扩写后生成，比较的是完整流程。左侧为 **EverWorld-Omni-1.0**，右侧为原版 **MiniMax-H3**。单例得分采用 5 分制。[在项目主页播放全部 14 组完整视频](https://everworld.games/zh/omni/#showcase)



### Ref2VA　多参考生成

MultiRef-Compass · 300 题中选出 4 组，Omni 在 13 项指标中 9 项领先 H3 Ref2VA。


#### 丝绒戏服　·　角色一致性

**换上指定戏服，保留角色特征**

[![丝绒戏服 · Omni / MiniMax-H3 · 换上指定戏服，保留角色特征](pages/assets/comparison/velvet.webp)](pages/assets/comparison/velvet.mp4)

**[▶ 播放完整双屏视频 · 10 秒](pages/assets/comparison/velvet.mp4)**　·　[查看同一时刻的静帧](pages/assets/comparison/velvet.jpg)


Omni 把蘑菇帽和绿斗篷换成了黑色丝绒戏服。从侧脸到正面特写，小猫的橘白花纹依然清晰。

> 提示词摘要 · 让图 1 的小猫穿哥特式丝绒外套，搭配深色金属饰品和同款帽子。

在小猫亮出卷轴时对比两顶帽子。Omni 的帽子与丝绒外套配套，H3 保留了参考图里的蘑菇帽。

观察　`4.00 s` 侧身　·　`9.08 s` 亮出卷轴

本例　**视觉指令遵循**　Omni **5.00**　·　MiniMax-H3 2.67

<details>
<summary>展开完整英文提示词</summary>

<p lang="en">@Image1, @Image2, and @Image3 show the same person. @Image1; Scene 1: A wide establishing shot in a toy animation style. A fairy-tale strings track supports the setting. @Image1 stands in the backstage of a small theater, framed by heavy, draped velvet curtains. @Image1 wears a gothic velvet coat with dark metal accessories and a matching hat, maintaining a forward-facing posture with a neutral, curious expression. Scene 2: A medium shot. @Image2 slowly rotates to the left, peering into the dim theater wings with a side-facing posture. The dark metal buttons and a pendant catch the faint stage light. Scene 3: A close-up shot. @Image3 briskly turns back to face forward, shifting to an expression of calm determination. Detailed dark metal earrings and a brooch are visible on the velvet attire. Scene 4: A final holding shot. @Image1 reveals a small ornate scroll, holding it firmly. @Image1 maintains a stable, poised stance against the velvet backdrop, looking directly ahead with a subtle, confident smile.</p>

</details>


#### 排练室　·　多角色指令遵循

**更精准地遵循多角色指令**

[![排练室 · Omni / MiniMax-H3 · 更精准地遵循多角色指令](pages/assets/comparison/laces.webp)](pages/assets/comparison/laces.mp4)

**[▶ 播放完整双屏视频 · 10 秒](pages/assets/comparison/laces.mp4)**　·　[查看同一时刻的静帧](pages/assets/comparison/laces.jpg)


Omni 让图 2 的人换上指定的薄荷绿夹克和白裤，保留花纹围巾，再蹲下帮图 1 的人系鞋带。

> 提示词摘要 · 图 2 的人穿薄荷绿夹克和白裤，蹲下调整图 3 的鞋子。

第 4 秒，H3 中蹲下的人仍穿着参考图中的黑衣黑裤。继续看 Omni 的手部特写，她先提好鞋跟，再拉紧黄色鞋带。

观察　`4.04 s` 人物与服装　·　`4.68 s` 提鞋跟　·　`8.88 s` 拉紧鞋带

本例　**视觉指令遵循**　Omni **4.10**　·　MiniMax-H3 2.60

<details>
<summary>展开完整英文提示词</summary>

<p lang="en">@Image1 is one subject, @Image2 is another subject, and @Image3 is the object. In a large industrial rehearsal room with raw architectural details and work lights, @Image1 slides one foot into @Image3. An ambient music track supports the setting. @Image2, wearing a mint-green jacket and white pants, kneels down to adjust the fit of @Image3. The sound of footsteps accompanies the action. @Image2 pulls the back of @Image3 into place and then tightens @Image3 firmly, with the focused lighting of the rehearsal space highlighting the action throughout the sequence.</p>

</details>


#### 海底快门　·　参考细节保留

**镜头推近，角色配饰依然完整**

[![海底快门 · Omni / MiniMax-H3 · 镜头推近，角色配饰依然完整](pages/assets/comparison/reef.webp)](pages/assets/comparison/reef.mp4)

**[▶ 播放完整双屏视频 · 10 秒](pages/assets/comparison/reef.mp4)**　·　[查看同一时刻的静帧](pages/assets/comparison/reef.jpg)


Omni 把三张图里的角色、相机和珊瑚礁放进同一个镜头。角色举起相机遮住半张脸，护耳帽和绿围巾仍能一眼认出。

> 提示词摘要 · 图 1 的角色拿着图 2 的相机，举到眼前，再转动镜头环。

对照图 1 和举起相机的特写。Omni 保留了帽子与围巾，H3 露出圆耳朵，两件配饰都消失了。

观察　`2.50 s` 海底全景　·　`7.33 s` 举起相机

本例　**细节保留**　Omni **5.00**　·　MiniMax-H3 4.00

<details>
<summary>展开完整英文提示词</summary>

<p lang="en">@Image1 is the person, @Image2 is the object, and @Image3 is the background. In a cartoon style, @Image1, who is @Image1, is exploring @Image3&#39;s underwater coral reef. @Image1 wears a purple adventure vest with orange trim and rounded boots. As the sequence continues, @Image1 says, &#34;This place makes the moment feel real&#34;. @Image1 holds @Image2, raises @Image2 to eye level, adjusts the ring on @Image2, and presses the button on @Image2 to capture the surroundings.</p>

</details>


#### 全息控制台　·　手势与反馈

**指尖抬起，全息屏点亮**

![全息控制台 · Omni / MiniMax-H3 · 指尖抬起，全息屏点亮](pages/assets/comparison/orbit.webp)

**[▶ 在项目主页播放完整视频](https://everworld.games/zh/omni/#showcase)**


两段里，宇航员都抬了手。第 8 秒，Omni 在指尖前点亮一块青色全息屏，H3 的手势停在半空。

> 提示词摘要 · 宇航员看到新数据，神情从微笑转为惊讶。她稍作停顿，抬手调整全息界面，然后转身站定。

对照两个时间点。三张参考图里都没有屏幕，界面来自提示词最后一句。

观察　`7.62 s` 手势　·　`8.75 s` 界面亮起

本例　**视觉指令遵循**　Omni **5.00**　·　MiniMax-H3 2.67

<details>
<summary>展开完整英文提示词</summary>

<p lang="en">@Image1, @Image2, and @Image3 show the same person. In a polished sci-fi animation style, @Image1&#39;s @Image1 begins with a neutral gaze. A pulsing sci-fi synth music track supports the setting. @Image2&#39;s @Image1 slowly tilts the head, scanning the horizon with focused intensity. Upon checking a display, @Image3&#39;s @Image1 shows a warm, wide smile. Suddenly, the expression shifts to surprise as if reacting to a new data readout. @Image1&#39;s @Image1 maintains an alert posture while glancing across the space ahead. During the remaining seconds, @Image2&#39;s @Image1 adds a measured pause, a small hand gesture to adjust a holographic interface, a controlled body turn, and a final steady pose, letting the action unfold clearly across the full ten-second duration.</p>

</details>



### I2VA　首帧生成

VABench · 从同一张首帧出发，比较运动、运镜和声音。


#### 窑火　·　运镜与环境声

**镜头离开炉火，窗边的陶罐才露出来**

![窑火 · Omni / MiniMax-H3 · 镜头离开炉火，窗边的陶罐才露出来](pages/assets/comparison/kiln.webp)

**[▶ 在项目主页播放完整视频](https://everworld.games/zh/omni/#showcase)**


Omni 从窑口缓缓后退，先带出木架上的陶罐，再露出提示词里的窗。火苗的噼啪声也随之变轻。H3 推向窑口，画面最后只剩下火焰和砖墙。

> 提示词摘要 · 古老的制陶作坊里，炉火轻响，偶尔有陶器相碰的声音。风从窗外吹来。

从窑口看向画面右侧。窗格出现时，回听开头两秒的火声，留意镜头和声源之间的距离。

观察　`0.35 s` 听近处的炉火　·　`7.65 s` 窗边陶罐

本例　**画面问答得分**　Omni **1.00**　·　MiniMax-H3 0.80

<details>
<summary>展开完整英文提示词</summary>

<p lang="en">In an ancient pottery workshop, the furnace fire crackles softly, occasionally punctuated by the clear clink of ceramics touching. The indoor soundscape is filled with warm reverberations, as the sound of flames bounces off the brick walls, creating a calm and focused atmosphere. Faintly audible in the background, the whisper of wind comes through the window, enhancing the sense of quiet within.</p>

</details>


#### 空球馆　·　声场层次

**球弹到远端，落地声也跟着远去**

![空球馆 · Omni / MiniMax-H3 · 球弹到远端，落地声也跟着远去](pages/assets/comparison/court.webp)

**[▶ 在项目主页播放完整视频](https://everworld.games/zh/omni/#showcase)**


第一下落地声就在耳边。球弹向球馆另一端，Omni 的最后两声渐渐隐进回响里，H3 的最后一下依然很响。

> 提示词摘要 · 篮球在空球馆的木地板上弹跳。每一下都短促、清脆，带一点回声。声音在场馆里散开，逐渐消退。

从第一次落地听到最后一次。取 2.60 秒和 8.92 秒前后各 0.245 秒，比较同一音轨两个片段的均方根电平。数值越大，球声变轻的幅度越大。

试听　`2.05 s` 分别播放两路原声

本例　**首末两次落地的电平降幅 · dB**　Omni **27.9**　·　MiniMax-H3 4.8

<details>
<summary>展开完整英文提示词</summary>

<p lang="en">In an indoor basketball court with a wooden floor, a basketball bounces lightly, producing crisp impact sounds. The rubber surface of the basketball collides with the hard wooden floor, creating short and powerful sounds accompanied by slight echoes. The rhythm of the bouncing ball is strong, and the sound spreads across the empty space, gradually fading away. Pay attention to the positioning of the sound source and the details of the reflected sound, ensuring that the sound propagation matches the spatial characteristics of the court.</p>

</details>



### T2VA　文本生成

VABench · 仅输入文字，两边使用相同的种子和 50 步采样。


#### 风暴前沿　·　空间构图

**悬崖上的人，平原上的风暴**

![风暴前沿 · Omni / MiniMax-H3 · 悬崖上的人，平原上的风暴](pages/assets/comparison/storm.webp)

**[▶ 在项目主页播放完整视频](https://everworld.games/zh/omni/#showcase)**


Omni 把人留在左下角，镜头刚抬起，两道漏斗云就隔着整片平原显出远近。此时 H3 的画面大半还是脚下的林地，风柱只露出底部。

> 提示词摘要 · 一个人站在悬崖边，敬畏地望着巨大的龙卷风横扫远方的平原。

2.6 秒看地平线以上露出了多少天空。到 9.3 秒，两边都已拉开全景，再看人物、风柱和右侧树梢的比例。

观察　`2.62 s` 风暴入画　·　`9.30 s` 悬崖全景

<details>
<summary>展开完整英文提示词</summary>

<p lang="en">A person stands at the edge of a cliff, watching a massive and powerful tornado tearing across the plains in the distance. His/her expression is not one of fear, but of profound and chilling awe.</p>

</details>


#### 云端鲸歌　·　声音设计

**巨鲸掠过楼顶，一声长鸣穿过配乐**

![云端鲸歌 · Omni / MiniMax-H3 · 巨鲸掠过楼顶，一声长鸣穿过配乐](pages/assets/comparison/whales.webp)

**[▶ 在项目主页播放完整视频](https://everworld.games/zh/omni/#showcase)**


第一头鲸掠过天线，第二头从楼间浮现。Omni 的鲸鸣在低频轰响中升高，又缓缓回落。H3 的低鸣更多地融进了管弦乐。

> 提示词摘要 · 巨鲸在城市上空的云层中穿行，歌声低沉悠扬，在高楼之间回荡。鱼鳍偶尔擦过天线，发出金属刮擦声。

从 4.50 秒开始播放，分别听两路原声。留意鲸腹划过天际线时，旋律上方那条先升后降的声音。

试听　`4.50 s` 分别播放两路原声

<details>
<summary>展开完整英文提示词</summary>

<p lang="en">Gigantic whales weave through the clouds above the city, their deep, melodious songs echoing through the urban canyons. Occasionally, their fins graze the antennas of skyscrapers, producing a loud metallic scraping sound.</p>

</details>



参考图与英文提示词来自 [MultiRef-Compass](https://huggingface.co/datasets/zxhhhhhh/MultiRef-Compass)（[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)）与 [VABench](https://github.com/tanABCC/VABench)（Apache 2.0）。参考图与首帧已等比缩放，提示词含节选、摘要与中译。《窑火》和《空球馆》来自两边分别编码的 20 题评测。文生视频的三组共用英文提示词、文本编码与随机种子。观察只针对所示片段。




<a id="multiref"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/ranking-dark.svg"><img src="pages/assets/readme/icons/ranking.svg" width="28" height="28" align="absmiddle" alt=""></picture> 与全球领先的视频模型同场竞技

**MultiRef-Compass 开放模型第一，开闭源综合第三。** 总榜仅次于 Seedance 2.0 和 Gemini-Omni。在 13 项综合排名中，Omni 领先 Kling 3.0、HappyHouse 1.1、MiniMax-H3、Wan 2.7 和 Vidu Q3-Mix。

![开闭源总榜 · 13 项平均名次，越低越好](pages/assets/feature/overall-zh.png)

Omni 完成 **300/300** 条生成。按图中保留两位小数的平均名次计算，Omni（3.69）与第二名 Gemini-Omni（3.62）相差 **0.07**。这是名次差，不能据此判断质量差距或统计显著性。

### 开放模型榜第一

只看四款开放模型共有的七项视频指标，**Omni 以 1.43 的平均名次领先**，其后依次是 MiniMax-H3 Ref2VA、SkyReels-V3 和 Wan2.1-VACE。

![开放模型榜 · 7 项共有视频指标平均名次，越低越好](pages/assets/feature/open-zh.png)

### 超越原版 MiniMax-H3 · 13 项中 9 项领先

在 300 组同题对照中，**Omni 有 203 组画面技术质量（VTQ）得分更高**，原版 H3 Ref2VA 有 97 组更高，0 组持平。两者在 13 项总榜中分别排名第 3 和第 6。其中画面技术质量和声源正确性两项的配对差值 95% 置信区间均高于零。

| 角色绑定（BC） | 声源正确性（SC） | 语音内容准确性（SCA） |
|---|---|---|
| **4.9300** · 动作是否由指定角色完成 | **4.9798** · 声音是否来自正确的对象 | **4.8861** · 台词是否说对 |

| 模型 | 完成数 | 综合名次 | 画质 | 实体保真 | 绑定正确性 | 声源正确性 | 语音准确性 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Seedance 2.0 | 282/300 | #1 | **0.2225** | **0.6104** | 4.6360 | 4.8492 | 4.7850 |
| **EverWorld-Omni-1.0** | 300/300 | #3 | 0.2141 | 0.6024 | **4.9300** | **4.9798** | **4.8861** |
| MiniMax-H3 Ref | 300/300 | #6 | 0.2027 | 0.5997 | 4.9044 | 4.7055 | 4.8762 |

Seedance 2.0 在这三款模型中画质和实体保真最高。Omni 在 5 项上高于 Seedance 2.0 的论文分数。

**排名口径**　我们合并了 [MultiRef-Compass 论文表 2、表 3](https://arxiv.org/html/2607.14189v1) 的八款模型和本地评测的 Omni、H3。总榜逐项对有成绩的模型排名，再对 13 项名次求平均。两款纯视频模型缺少音频成绩，不列综合名次。开放榜在四款模型内重新排名。两榜均纳入预览版 Omni。各来源样本量、评审流程有差异，领先结论仅限本次多参考生成对照。

[查看 13 项分数与配对置信区间](docs/MULTIREF.md) · [下载 CSV](pages/data/multiref.csv)



<a id="h3-comparison"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/layers-dark.svg"><img src="pages/assets/readme/icons/layers.svg" width="28" height="28" align="absmiddle" alt=""></picture> 通用模型也能超越专用模型

**同一个 33B 生成主干覆盖四种模式。** 原版 [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) 用 FL2VA 处理文字、首帧和首尾帧，另用 Ref2VA 处理多模态参考。Omni 把四种任务统一在一个模型中，在多模态参考生成上取得了比专用 Ref2VA 更高的综合排名。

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

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/route-dark.svg"><img src="pages/assets/readme/icons/route.svg" width="28" height="28" align="absmiddle" alt=""></picture> 从 1.5B 到 33B，走向实时交互世界

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/roadmap-zh.svg">
  <img src="pages/assets/readme/roadmap-zh.svg" alt="EverWorld 技术路线：架构原型、EverWorld 1.0、EverWorld-Omni-1.0，以及 Omni-1.5 多模态离线生成、Omni-2.0 控制与记忆、Omni-3.0 实时生成和智能体视频生成" width="900">
</picture>

[**EverWorld**](https://everworld.games/zh/) 的目标是构建世界领先的开源实时交互世界模型，让每个人都能创造并进入一个可以实时交互的虚拟世界。

| 阶段 | 进展 |
|---|---|
| **2026 年 10–11 月 · 架构原型** | 以 Wan2.1-1.3B 为底模，加入相机控制、几何与空间记忆模块，让模型在探索中利用历史视角。 |
| **2026 年 12 月 9 日 · EverWorld 1.0** | 1.5B 模型在 [WBench Navi 的 158 个导航任务](https://everworld.games/zh/#wbench)中以 **75.2 综合分、86.2 交互分**，在六款 ≤2B 模型中两项第一。导航结果衡量连续控制与场景一致性，长期记忆需单独评测。 |
| **当前 · EverWorld-Omni-1.0** | 从 1.5B 到 33B，首次把 EverWorld 的生成能力扩展到 33B。50 步 Base 同步生成 24 fps 视频与 32 kHz 立体声。 |

**下一道挑战是生成质量。** 当视角由玩家决定，世界需要从任意角度呈现可信的细节与运动。角色要在镜头之外延续，声音也要随人物和环境变化。

| 后续规划 | 目标 |
|---|---|
| **Omni-1.5** · 多模态离线生成 | 支持更多、更复杂的多模态参考，改善物理模拟，并探索生成更长的视频，例如 45 秒的片段。 |
| **Omni-2.0** · 交互控制与记忆 | 将 EverWorld 1.0 的控制与记忆架构引入 Omni，评测动作响应、跨视角一致性，并单独验证长时间交互后世界状态能否保留。 |
| **Omni-3.0** · 实时生成 | 结合流式生成与少步推理，缩短从玩家发出指令到画面作出响应的时间，让交互可以连续进行。 |
| **更远的目标** · 智能体视频生成 | 通过 Compose 编排空间与场景规则。在 Evolve 中，拥有记忆和目标的智能体自主行动，让世界持续演化。 |

[![EverWorld 的长期路线，Play、Compose 与 Evolve](pages/assets/everworld-series.webp)](https://everworld.games/zh/guide/)



<a id="scope-and-license"></a>

## <picture><source media="(prefers-color-scheme: dark)" srcset="pages/assets/readme/icons/shield-dark.svg"><img src="pages/assets/readme/icons/shield.svg" width="28" height="28" align="absmiddle" alt=""></picture> 范围与许可

本次预览提供 50 步 Base 的推理代码与权重。Turbo 与 Prompt-8B 仍在准备中，运行上述命令无需这两套权重。代码使用 [Apache-2.0](LICENSE)，Base 权重适用模型包内的 MiniMax H3 Community License Agreement，详见 [NOTICE](NOTICE)。

> MiniMax H3 is licensed under the MiniMax H3 Community License Agreement, Copyright © 2026 MiniMax. All Rights Reserved.

<div align="center"><sub><a href="https://everworld.games/zh/omni/">everworld.games</a>　·　<a href="https://huggingface.co/EverWorld/EverWorld-Omni-1.0">Hugging Face</a>　·　<a href="#multiref">评测榜单</a>　·　<a href="docs/TECHNICAL_NOTES.md">技术说明</a>　·　<a href="docs/MULTIREF.md">完整 MultiRef 结果</a></sub></div>
