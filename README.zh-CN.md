<h2 align="center"><img src="https://github.com/user-attachments/assets/1eb05efa-4805-4b86-a899-7e7af19b984d" width="40" height="40" align="absmiddle" alt="EverWorld Omni">&nbsp;&nbsp;EverWorld-Omni-1.0</h2>

**全面解锁 Compose2VA · 首尾帧 + 任意中间锚帧 + 抠图去背景 + 多模态参考，无需重下模型权重。** 基于已发布的同一套 33B Base / Turbo 权重，更新 SDK 即可零样本组合所有视觉与音频条件，同步生成 24 fps 视频与 32 kHz 立体声。

<p align="center">
  <a href="#compose2va-unlock">解锁 Compose2VA 与样片</a> ·
  <a href="#compose2va-benchmark">8 模型横评</a> ·
  <a href="#quickstart">安装 SDK</a> ·
  <a href="https://huggingface.co/EverWorld/EverWorld-Omni-1.0">Base</a> · <a href="https://huggingface.co/EverWorld/EverWorld-Omni-1.0-Turbo">Turbo</a> ·
  <a href="https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI#try-compose2va">ComfyUI</a> ·
  <a href="https://everworld.games/zh/omni/">项目主页</a> ·
  <a href="https://github.com/everworld-games/EverWorld-Omni/issues">试用反馈</a> ·
  <a href="README.md">English</a>
</p>

https://github.com/user-attachments/assets/eceae135-c31a-4599-b087-9af9f0f4672b

<p align="center">
  <a href="https://everworld.games/media/omni-film-v3/omni.zh.mp4">中文 MP4</a> ·
  <a href="https://everworld.games/media/omni-film-v3/omni.en.mp4">English MP4</a> ·
  <a href="docs/FILM.md">字幕与署名</a>
</p>

<a id="compose2va-unlock"></a>

## 重要更新（2026-12-27）· 全面解锁 Compose2VA（无需更新模型权重）

我们现已在 SDK、CLI 与本地 Gradio Studio 中全面解锁**视觉与音频多条件自由组合（Compose2VA）**——直接运行在**已发布的 33B Base 与 Turbo 权重**上，**无需重训、无需重新下载权重**（只需 `git pull && pip install -e .`）：

1. **首尾帧 + 多模态参考共存**：在同一个 33B 主干内同时用首/尾帧锁定构图，并传入人物/道具图片、动作视频与纯音频音色参考。
2. **任意中间帧精准锚定（`--mid-frame FRAME_INDEX:PATH`）**：通过 3D RoPE 在任意 24 fps 像素帧位固定 1–2 个中间关键帧，且不改变 `<Picture>` 编号（**0 帧误差**、单锚 **18/18**、双锚 **12/12** 全命中，在 8 款开源 H3 家族模型中保真度包揽**第 1 / 第 2**）。
3. **纯色抠图参考自动去背景中和（`clean_solid_cutout_refs=True`，默认开启）**：自动识别纯黑/纯白底抠图参考并紧裁中和为棚拍中灰，将抠图贴屏黑帧从 **`1/6` 直接压到 `0/6`**（Base 与 Turbo 双双归零），实景照片不受影响。

> **欢迎大家立刻试用并给出反馈！** 直接在现有权重上跑下面的命令即可体验，欢迎在 [GitHub Issues](https://github.com/everworld-games/EverWorld-Omni/issues) 或 [Hugging Face 讨论区](https://huggingface.co/EverWorld/EverWorld-Omni-1.0/discussions) 分享作品、边界 case 与建议。

### Compose2VA 精选效果视频（原声 32 kHz 立体声）

| 精选案例 | 组合条件 | 核心实测亮点 | 高清 MP4（官网） | 预览 MP4（HF） |
|:---|:---|:---|:---:|:---:|
| **双中间锚帧 · 白色跑车 Miata** | 首帧 + `f31` + `f93` + 尾帧 + 旁白配音 | 0 帧误差 · 首尾 35.96 / 39.18 dB · 中间帧 32.89 / 38.45 dB | [高清 MP4](https://everworld.games/media/omni-compose2va/miata_dual_midframe.mp4) | [HF MP4](https://huggingface.co/EverWorld/EverWorld-Omni-1.0/resolve/main/assets/compose2va/miata_dual_midframe.mp4) |
| **双中间锚帧 · 双人演播室揭盖** | 首帧 + `f31` + `f93` + 尾帧 + 同步人声 | `f31` 与 `f93` 两处手臂揭盖姿态精准卡帧，口型与人声自然同步 | [高清 MP4](https://everworld.games/media/omni-compose2va/cloche_dual_midframe.mp4) | [HF MP4](https://huggingface.co/EverWorld/EverWorld-Omni-1.0/resolve/main/assets/compose2va/cloche_dual_midframe.mp4) |
| **抠图去黑底 · 公园首尾帧 + 黑底灰猫** | 公园首尾帧 + 纯黑底灰猫抠图 | 自动中灰去背中和后，6/6 种子零贴屏，灰猫自然走过阳光草地 | [高清 MP4](https://everworld.games/media/omni-compose2va/park_cat_cutout_clean.mp4) | [HF MP4](https://huggingface.co/EverWorld/EverWorld-Omni-1.0/resolve/main/assets/compose2va/park_cat_cutout_clean.mp4) |
| **5 条件重压 · 公园人物猫与音色** | 首尾帧 + 粉头巾人物 + 黑底猫 + 音色参考 | 124 帧全程稳锁公园场景与双主体，对比原版 H3 Ref2VA 中段黑屏 | [高清 MP4](https://everworld.games/media/omni-compose2va/park_5cond_stress.mp4) | [HF MP4](https://huggingface.co/EverWorld/EverWorld-Omni-1.0/resolve/main/assets/compose2va/park_5cond_stress.mp4) |
| **三模态重压 · 废墟首帧 + 动作视频 + 教练音色** | 首帧 + 深蹲跳跃视频 + 教练画外音 | 配合 `<d>` 对白标签与音频优先排序，实现 `0.000` WER 与 `0.748` CAM++ | [高清 MP4](https://everworld.games/media/omni-compose2va/ruins_3modality_coach.mp4) | [HF MP4](https://huggingface.co/EverWorld/EverWorld-Omni-1.0/resolve/main/assets/compose2va/ruins_3modality_coach.mp4) |

![Miata 任意中间帧精准移位对比图](https://huggingface.co/EverWorld/EverWorld-Omni-1.0/resolve/main/assets/compose2va/grid_midshift_miata.jpg)
*任意中间帧锚定（`m1_miata`）：仅改动 `--mid-frame` 帧号（`31 → 62 → 93` 及双锚 `31 + 93`），跑车到达位置精确跟随目标帧、0 帧误差，首尾帧全程锁定。*

![纯黑底抠图自动中和前后对比图](https://huggingface.co/EverWorld/EverWorld-Omni-1.0/resolve/main/assets/compose2va/grid_cutout_neutralization.jpg)
*抠图去背景中和前后对比（`b01`，种子 42）：第 1 行为原始黑底抠图（中段黑底贴屏），第 3 行为 SDK 默认开启中灰中和后的结果（6/6 种子零贴屏）。*

![8 模型 5 条件重压横评对照图](https://huggingface.co/EverWorld/EverWorld-Omni-1.0/resolve/main/assets/compose2va/grid_compare8_5cond.jpg)
*8 模型 5 条件重压横评（`b18`）：第 1 行 EverWorld-Omni Base 全程稳锁阳光公园与双主体；第 4 行 MiniMax-H3 Ref2VA 在 `f62` 发生整帧黑屏。*

<a id="compose2va-benchmark"></a>

### 8 款开源模型 Compose2VA 与任意中间帧横评（688 组同噪声对照）

在统一规格（`1344×768`、124 帧 / 24 fps、`CFG=1`、跨模型同种子初始噪声）下，对 8 套开源 H3 家族模型完成 240 条任意中间帧对照 + 448 条 20 组 Compose2VA 横评：

| 模型 | 单一统一 33B 主干？ | 中间锚帧 PSNR（0 帧误差） | 20 组首 / 尾帧 PSNR | 外环场景锁定 PSNR | 8 音频组 CAM++ | 英文 WER / 中文 CER |
|:---|:---:|---:|---:|---:|---:|---:|
| **EverWorld-Omni-1.0 Base**（50 步） | **单权重 · 零 LoRA** | **33.77 dB（第 1）** | 25.91 / 22.19 | **15.12 dB** | 0.692 | 0.214（加 `<d>` 为 `0.000`）/ 0.079 |
| **EverWorld-Omni-1.0 Turbo**（6 步） | **单权重 · 零 LoRA** | **33.60 dB（第 2）** | **26.05 / 22.42（第 1）** | 14.16 dB | 0.701 | **0.000 / 0.000（第 1）** |
| MiniMax-H3 FL2VA（50 步） | 双权重分裂 | 33.26 dB | 25.37 / 21.83 | 14.81 dB | 0.558 | 0.000 / 0.000 |
| MiniMax-H3 Ref2VA（50 步） | 双权重分裂 | 32.92 dB | 24.56 / 22.09 | 11.98 dB（漂移/黑屏） | 0.709 | 0.237 / 0.079（误读提示词） |
| Pika H3 Flex FL2VA（6 步） | 双权重 + 双 LoRA | 32.68 dB | 25.80 / 22.18 | 15.61 dB | 0.471 | 0.000 / 0.000 |
| Pika H3 Flex Ref2VA（6 步） | 双权重 + 双 LoRA | 32.48 dB | 25.48 / 22.13 | 14.57 dB | 0.730 | 0.232 / 0.105（误读提示词） |
| HyperFlow-H3 FL2VA（8 步） | 双权重 + 双 LoRA | 32.45 dB | 25.42 / 22.03 | 15.39 dB | 0.500 | 0.000 / 0.000 |
| HyperFlow-H3 Ref2VA（8 步） | 双权重 + 双 LoRA | 31.42 dB | 24.20 / 21.66 | 13.60 dB | 0.679 | 0.141 / 0.105 |

**相比其它开源模型的核心优势：** 原版 MiniMax-H3 及 Pika / HyperFlow 均将首尾帧（`FL2VA`）与多参考（`Ref2VA`）拆成两套独立 33B 权重（且需外挂多套 LoRA），导致“选 FL2VA 音色弱（CAM++ 仅 0.47–0.56），选 Ref2VA 场景易漂移黑屏且乱念英文提示词（WER 0.14–0.24、外环 PSNR 跌至 11.98 dB）”。**EverWorld-Omni-1.0 用单一 33B 主干无损统一所有能力**：任意中间帧保真度包揽**前二**、抠图去背中和后 **0/6 贴屏**、5 条件重压场景稳锁，在三模态语音任务上配合 `<d>` 对白标签达到 `0.000` WER / `0.748` CAM++。

```bash
# 立即体验完整 Compose2VA：首尾帧 + 双中间锚帧 + 抠图自动去背 + 音色克隆（沿用现有权重，无需重下）
everworld-omni --variant base --cpu-offload \
  --first-frame start.png --mid-frame 31:beat1.png --mid-frame 93:beat2.png --last-frame end.png \
  --ref audio:voice.wav --ref image:character_cutout.png \
  --prompt "<Picture 1> opens the shot as <Picture 3> steps into the scene and says, <d>[English] Keep your balance steady.</d>" \
  --seed 42 --duration 5 --width 1344 --height 768 --out compose2va_demo.mp4
```

<a id="compose2va"></a>

## 用 Compose2VA 试拍双人镜头

**两张人像，一个镜头。** 用她的特写作首帧，另一张照片指定出场人物。镜头拉远，他从左侧走进画面。

[首帧](https://huggingface.co/datasets/zxhhhhhh/MultiRef-Compass/resolve/fd20c0ce439399d8dd0e2fbd6fff9ab0cdda9b7d/images/board2/MultiOmni-board2-002/image_1.jpg) · [人物参考图](https://huggingface.co/datasets/zxhhhhhh/MultiRef-Compass/resolve/fd20c0ce439399d8dd0e2fbd6fff9ab0cdda9b7d/images/board1/MultiOmni-board1-001/image_1.png) · [完整提示词](https://huggingface.co/EverWorld/EverWorld-Omni-1.0/resolve/main/assets/compose2va/portraits.txt) · [Turbo 6 步生成画面](https://huggingface.co/EverWorld/EverWorld-Omni-1.0/resolve/main/assets/compose2va/portraits.webp)

输入图取自 [MultiRef-Compass](https://huggingface.co/datasets/zxhhhhhh/MultiRef-Compass)（2-002、1-001，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)），生成前按画幅调整。

安装[最新版 SDK](#quickstart) 后，在空目录里运行以下命令。首帧是 `<Picture 1>`，新角色来自 `<Picture 2>`。同时传入 `--first-frame` 和 `--ref`，SDK 会自动选择 `COMPOSED2VA`。

```bash
images=https://huggingface.co/datasets/zxhhhhhh/MultiRef-Compass/resolve/fd20c0ce439399d8dd0e2fbd6fff9ab0cdda9b7d/images
curl -fL "$images/board2/MultiOmni-board2-002/image_1.jpg" -o opening.jpg
curl -fL "$images/board1/MultiOmni-board1-001/image_1.png" -o guest.png
curl -fL "https://huggingface.co/EverWorld/EverWorld-Omni-1.0/resolve/main/assets/compose2va/portraits.txt" -o portraits.txt
everworld-omni --variant turbo --cpu-offload \
  --first-frame opening.jpg --ref image:guest.png \
  --prompt "$(cat portraits.txt)" --seed 42 --duration 5 \
  --width 1344 --height 768 --out portraits.mp4
```

上面沿用双人示例的输入和种子，实际画面会随运行环境变化。再加 `--last-frame end.png` 时，尾帧占用 `<Picture 2>`，请把角色图改为 `<Picture 3>`。也可以只给首帧和有权使用的人声参考：`--first-frame portrait.png --ref audio:voice.wav`。

**ComfyUI**　在 [Ref2VA 工作流](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI/resolve/main/workflows/everworld_omni_ref2va.json?download=true) 里，把角色图交给 `MiniMaxH3ReferenceToVideo`，再将它的条件输出接到 `MiniMaxH3AddGuide`，用后者指定首帧或尾帧。沿用同一份权重，无需另找第五个模板。[ComfyUI 指南](docs/COMFYUI.md)

<a id="abstract"></a>

## 摘要

**EverWorld-Omni-1.0** 是 EverWorld 迈向开源实时交互世界模型的首个大规模生成模型。我们在 MiniMax-H3 基础上训练了一个 33B Transformer，不仅支持文本、首帧、首尾帧和多模态参考，还能用 **Compose2VA**（SDK 模式名 `COMPOSED2VA`）在单次请求中将关键帧和独立参考一起输入（含首帧 + 纯音频音色参考），同步生成 24 fps 视频与 32 kHz 立体声。下列榜单评测的是多参考生成，不是组合生成。

在我们的 [MultiRef-Compass](#multiref) B1–B3 对照中，50 步 Base 位列 **4 款开放模型第 1、8 款开闭源模型综合第 3**。在 300 组同题对照中，Base 有 **9/13 项**指标均分高于 MiniMax-H3 Ref2VA。

在 [OmniVBench](#omnivbench) 的 **768P** 独立复测中，我们按官方题集和计分规则评测了 **813 个用例**。Base 综合得分 **71.79**，比同条件复测的 MiniMax-H3 高 **1.36 分**，在七类任务中有五类排名第一。

**6 步 Turbo** 综合得分 **70.52**，达到 50 步 Base 的 **98.2%**。视频质量得分 **44.52**，在本次复测的三款模型中最高。

<details>
<summary><b>目录</b></summary>

- [Compose2VA](#compose2va) · [摘要](#abstract) · [最新动态](#news) · [模型亮点](#highlights)
- [模型与权重](#weights) · [模型架构](#h3-comparison) · [MultiRef-Compass](#multiref) · [OmniVBench](#omnivbench) · [同步音频](#audio)
- [快速开始](#quickstart) · [ComfyUI](docs/COMFYUI.md) · [显存与速度](docs/VRAM_BENCHMARK.md) · [样片](#showcase)
- [技术路线](#roadmap) · [开源计划](#plan) · [社区](#community) · [致谢](#acknowledgements) · [Star 趋势](#star-history) · [地区与许可](#scope-and-license)

</details>

<a id="news"></a>

## 最新动态

- **2026-12-27** · 在已发布的 33B Base 与 Turbo 权重上[全面解锁 Compose2VA](#compose2va-unlock)（无需重下模型权重）：新增任意中间帧精准锚定（`--mid-frame`）、纯黑/白底抠图自动中灰去背（贴屏率 `1/6 → 0/6`）、Gradio 界面支持、5 组高清样片及 8 款开源模型 688 组同噪声横评，欢迎试用并反馈！
- **2026-12-25** · [Compose2VA](#compose2va) 在 SDK、CLI 与本地 Gradio Studio 中全面上线：同一请求可直接组合 `first_frame` / `last_frame` 首尾帧与图像、视频、音频参考（含首帧 + 纯音频音色参考），直接运行在统一的 33B Base 与 Turbo 权重上。欢迎用两张人像的原图和提示词试拍双人镜头。
- **2026-12-25** · 发布 [同步音频评测与进展报告](docs/AUDIO.zh-CN.md)，汇总 MultiRef-Compass 6 项音频指标（Base 与 Turbo）、VA20 首帧音频评测、音频提示词架构与演进路线。
- **2026-12-25** · 发布 [OmniVBench 768P 评测报告](docs/OMNIVBENCH.zh-CN.md)，覆盖 813 个用例、7 类任务和 18 个子任务。
- **2026-12-25** · [Turbo R5](docs/MULTIREF_TURBO.md) 完成 300 组同题复测，6 步与 50 步的九项均分相差 0.0008 分。

<details>
<summary>更早的动态</summary>

- **2026-12-24** · 发布 [6 步 Turbo](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-Turbo)、[ComfyUI 单文件与四种工作流](docs/COMFYUI.md)、[显存实测](docs/VRAM_BENCHMARK.md)和 [LoRA 训练指南](docs/LORA_TRAINING.md)。
- **2026-12-23** · 发布推理 SDK 与 [50 步 Base 权重](https://huggingface.co/EverWorld/EverWorld-Omni-1.0)。
- **2026-12-21** · [EverWorld-Omni 项目主页](https://everworld.games/zh/omni/)上线。
- **2026-12-09** · EverWorld 1.0（1.5B）发布，在 [WBench Navi](https://everworld.games/zh/#wbench) 六款不超过 2B 的模型中综合与交互双第一。

</details>

<a id="highlights"></a>

## 模型亮点

- **[Compose2VA](#compose2va) 把关键帧与参考放进同一镜头。** 首帧或首尾帧决定构图，图像、视频或纯音频参考分别引导角色、动作或声音。
- **四种基础模式，共用一个模型。** 从文本构思镜头，用首帧延续画面，用首尾帧控制转场，或组合图像、视频和音频参考。[查看架构对照](#h3-comparison)
- **32 kHz 立体声同步生成。** 角色对白、动作音效和环境声与画面一起生成；Base 在声源正确性（`SC` **4.9798**）与语音内容准确性（`SCA` **4.8861**）列总榜第 1，6 步 Turbo 在音频技术质量（`ATQ` **7.4923**）与口型同步（`SLS` **4.2895**）上同时显著领先 Base 与 H3。[音频报告](docs/AUDIO.zh-CN.md) · [查看对照样片](#showcase)
- **6 步生成。** 在 300 组双卡 Ref2VA 测试中，复用预计算输入时，Turbo 的平均生成速度为 Base 的 **7.24 倍**。[实测条件与结果](docs/VRAM_BENCHMARK.md)


<a id="weights"></a>

## 模型与权重

第一次使用，推荐 [ComfyUI 6 步 Turbo](docs/COMFYUI.md)。已经有 H3 编码器和两个 VAE 的用户只需下载一个 Omni 文件，即可替代原有的 FL2VA 与 Ref2VA。全新安装时，Turbo INT8 加三份共享组件约需 49.5 GiB 磁盘空间；Diffusers 版加 [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) 共享组件约需 134 GiB。另留缓存空间，文件大小不等于显存需求。

| 模型 | 参数 | 输入 → 输出 | 状态 |
|:---|:---|:---|:---|
| **[EverWorld-Omni-1.0](https://huggingface.co/EverWorld/EverWorld-Omni-1.0)**<br><sub>50 步 Base · 统一生成主干</sub> | 33B 稠密<br><sub>15 分片 · 61.73 GiB</sub> | Compose2VA + 文本 / 首帧 / 首尾帧 / 多模态参考<br>→ 24 fps 视频 + 32 kHz 立体声 | **权重已公开**<br><sub>可直接下载</sub> |
| **[EverWorld-Omni-1.0-Turbo](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-Turbo)**<br><sub>6 步 · R5 step 60 EMA</sub> | 33B 稠密<br><sub>15 分片 · 61.73 GiB</sub> | 同样支持 Compose2VA 与四种基础模式<br>→ 6 步 `renoise` 出片，无需额外 LoRA | **已发布**<br><sub>[300 组评测](docs/MULTIREF_TURBO.md)</sub> |
| **[EverWorld-Omni-1.0-ComfyUI](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI)**<br><sub>ComfyUI 单文件 · `bf16` / `fp8_scaled` / `int8_convrot`</sub> | Base & Turbo<br><sub>31.67 / 31.70 / 61.73 GiB</sub> | 同一文件覆盖 FL2VA、Ref2VA 与 Compose2VA<br>→ 附 4 套入门工作流 JSON | **权重已公开**<br><sub>见 [ComfyUI 指南](docs/COMFYUI.md)</sub> |
| **EverWorld-Omni-PE-1.0**<br><sub>提示词工程模型 · 可选前置</sub> | 35B-A3B MoE<br><sub>稀疏激活 3B</sub> | 中英文短指令 + 图像 / 视频 / 音频<br>→ Director-IR，供 Base 与 Turbo 共用 | 训练中<br><sub>当前改写可用任意兼容 VLM 替代</sub> |

命令行首次运行可直接跳到[快速开始](#quickstart)，自动下载所选模型。以下是可选的离线预下载：安装 SDK 后在仓库根目录执行，只下载 Turbo，不含展示视频。离线运行还需[共享编码器和 VAE](docs/WEIGHTS.md#offline)，并传入 `--variant turbo --model-id "$OMNI_TURBO"`。遇到 HTTP 429 时，按提示等待后在同一目录重试；也可用 `hf auth login` 登录。

```bash
export OMNI_TURBO="$HOME/models/EverWorld-Omni-1.0-Turbo"
hf download EverWorld/EverWorld-Omni-1.0-Turbo --exclude 'assets/*' --local-dir "$OMNI_TURBO"
python scripts/verify_weights.py "$OMNI_TURBO"
```

`verify_weights.py` 核对配置、路由、名称、文件头、精度与清单覆盖；加 `--sha256` 读取全部 66,280,504,248 字节逐分片比对。

[ComfyUI 单文件与 4 套工作流](docs/COMFYUI.md)　·　[显存与速度实测](docs/VRAM_BENCHMARK.md)　·　[SHA-256 清单](docs/SHA256SUMS)　·　[分片结构](docs/WEIGHTS.md)　·　[转换与推理说明](docs/TECHNICAL_NOTES.md)



<a id="h3-comparison"></a>

## 为什么能在一次生成中组合关键帧和参考？

**同一个 33B 生成主干统一四类任务，并零样本支持 Compose2VA（首尾帧 + 多模态参考共存）。** 原版 [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) 将文字/首尾帧（`FL2VA`）与多模态参考（`Ref2VA`）拆成两套独立的 33B 权重，物理上无法在同一次推理中混输首尾帧与参考素材。Omni 将全部条件统一到同一套 33B Transformer 与单流 3D RoPE 序列空间中：不仅在多模态参考榜单上反超原版专用 Ref2VA，还**无需重训即可在单次请求中同时输入首尾帧与图像/视频/音频参考（`COMPOSED2VA`）**——包括首帧人像 + 纯音频参考实现音色克隆（在 768P 零样本对照实测中，Base 与 Turbo 的首尾帧 PSNR 与纯 I2VA/FL2VA 误差在 ±0.2 dB 以内，新主体 ArcFace 人脸相似度最高达 0.88 且双人同框零串脸，首帧 + 纯音频参考的 CAM++ 声纹相似度由无参考对照的 0.27 提升至 0.73，语音转写 0% WER）。

<img src="https://github.com/user-attachments/assets/94010f38-7718-40a7-ba99-bcd4358436f1" alt="架构对照：EverWorld-Omni-1.0 用同一个 33B Transformer 覆盖文本、首帧、首尾帧与多模态参考；MiniMax-H3 前三种用 FL2VA，多模态参考用 Ref2VA" width="900">

| 模型 | 生成主干 | 文本 | 首帧 | 首尾帧 | 多模态参考 | 首尾帧 + 参考 (`COMPOSED2VA`) | 额外 LoRA |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **EverWorld-Omni-1.0** | **1** | Omni | Omni | Omni | Omni | **Omni（零样本直出）** | 无需 |
| [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | — | 无需 |
| [Pika H3 Flex](https://huggingface.co/Pika-Labs/Pika-H3-Flex) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | — | 2 份专用 |
| [HyperFlow for MiniMax-H3](https://github.com/Video-Rebirth/hyperflow) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | — | 1 份共用 |
| [HyperFlow H3 Flash (INT8)](https://huggingface.co/VideoRebirthAI/hyperflow-h3-flash) | 2 | FL2VA | FL2VA | FL2VA | Ref2VA | — | 无需 |

*生成主干数按覆盖四种模式所需的不同 Transformer 权重统计。LoRA 单独列出，文本编码器和 VAE 不计入主干数。*

Pika H3 Flex 为两个主干各提供一份 6 步 LoRA。HyperFlow 的 8 步 LoRA 可在两个主干间共用。HyperFlow H3 Flash 是独立的压缩版，表中选用支持图像、视频和音频参考的 INT8 版本。Pika 和 HyperFlow 仅参与架构对照，尚无可纳入本次榜单的同口径成绩。[VA20 首帧评测](docs/REGRESSION.md)



<a id="multiref"></a>

## MultiRef-Compass · 多参考生成评测

**在 MultiRef-Compass 多参考对比中开放模型第一，开闭源综合第三。** 总榜仅次于 Seedance 2.0 和 Gemini-Omni。在 13 项综合排名中，Omni 领先 Kling 3.0、HappyHouse 1.1、MiniMax-H3、Wan 2.7 和 Vidu Q3-Mix。

![开闭源总榜 · 13 项平均名次，越低越好](https://github.com/user-attachments/assets/19e2c244-b91d-4940-b8e7-c5a971b2afaf)

<details>
<summary>查看综合榜数据</summary>

| 排名 | 模型 | 平均名次 ↓ |
| --- | ---: | ---: |
| 1 | Seedance 2.0 | 2.69 |
| 2 | Gemini-Omni | 3.62 |
| **3** | **EverWorld-Omni-1.0** | **3.69** |
| 4 | Kling 3.0 | 4.38 |
| 5 | HappyHouse 1.1 | 4.46 |
| 6 | MiniMax-H3 Ref2VA | 4.69 |
| 7 | Wan 2.7 | 6.15 |
| 8 | Vidu Q3-Mix | 6.77 |

</details>

Omni 完成 **300/300** 条生成。按图中保留两位小数的平均名次计算，Omni（3.69）与第二名 Gemini-Omni（3.62）相差 **0.07**。这是名次差，不能据此判断质量差距或统计显著性。

### 在 MultiRef-Compass 多参考对比中开放模型第一

只看四款开放模型共有的七项视频指标，**Omni 以 1.43 的平均名次领先**，其后依次是 MiniMax-H3 Ref2VA、SkyReels-V3 和 Wan2.1-VACE。

![开放模型榜 · 7 项共有视频指标平均名次，越低越好](https://github.com/user-attachments/assets/177b75df-e8e1-4643-bde3-0845c58e7cba)

<details>
<summary>查看开放模型榜数据</summary>

| 排名 | 模型 | 平均名次 ↓ |
| --- | ---: | ---: |
| **1** | **EverWorld-Omni-1.0** | **1.43** |
| 2 | MiniMax-H3 Ref2VA | 1.71 |
| 3 | SkyReels-V3 | 2.86 |
| 4 | Wan2.1-VACE | 4.00 |

</details>

### 超越原版 MiniMax-H3 · 13 项中 9 项领先

在 300 组同题对照中，**Omni 有 203 组画面技术质量（VTQ）得分更高**，原版 H3 Ref2VA 有 97 组更高，0 组持平。两者在 13 项总榜中分别排名第 3 和第 6。其中画面技术质量和声源正确性两项的配对差值 95% 置信区间均高于零。

| 角色绑定（BC） | 声源正确性（SC） | 语音内容准确性（SCA） |
|---|---|---|
| **4.9300** · 动作是否由指定角色完成 | **4.9798** · 声音是否来自正确的对象 | **4.8861** · 台词是否说对 |

| 模型 | 完成数 | 综合名次 | 画质 | 实体保真 | 绑定正确性 | 声源正确性 | 语音准确性 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Seedance 2.0 | 282/300 | 1 | **0.2225** | **0.6104** | 4.6360 | 4.8492 | 4.7850 |
| **EverWorld-Omni-1.0** | 300/300 | 3 | 0.2141 | 0.6024 | **4.9300** | **4.9798** | **4.8861** |
| MiniMax-H3 Ref | 300/300 | 6 | 0.2027 | 0.5997 | 4.9044 | 4.7055 | 4.8762 |

Seedance 2.0 在这三款模型中画质和实体保真最高。Omni 在 5 项上高于 Seedance 2.0 的论文分数。

<details>
<summary><b>排名口径</b></summary>

我们合并了 [MultiRef-Compass 论文表 2、表 3](https://arxiv.org/html/2607.14189v1) 的八款模型和本地评测的 Omni、H3。总榜逐项对有成绩的模型排名，再对 13 项名次求平均。两款纯视频模型缺少音频成绩，不列综合名次。开放榜在四款模型内重新排名。两榜均纳入本次发布的 Omni。各来源样本量、评审流程有差异，领先结论仅限本次多参考生成对照。

</details>

[查看 13 项分数与配对置信区间](docs/MULTIREF.md) · [下载 Base CSV](pages/data/multiref.csv)

### Ref2VA 实测 · 6 步 Turbo 单条生成速度为 Base 的 7.24 倍

在 MultiRef-Compass B1–B3 的 **300 组 Ref2VA** 对比中，**R5 step 60 EMA** 用 6 步取得 **4.5406/5** 的九项评审均分，距 50 步 Base 的 **4.5414/5** 仅 **0.0008** 分。MiniMax-H3 Ref 的均分为 4.4941/5。

生成一条 10.125 秒的 1344 × 768 视频，平均用时从 **811.0 秒**降至 **112.1 秒**，缩短 **86.2%**。两次评测均采用双卡张量并行，复用预计算输入，计时包含去噪和音视频解码，排除模型加载、输入编码与文件写入。[计时方法与分组结果](docs/VRAM_BENCHMARK.md)

**Turbo 在画面技术质量、音频技术质量和口型同步上领先 Base 与 H3。** Base 在实体保真和角色绑定上领先 Turbo。其余八项与 Base 的差异均未达到统计显著。

| 指标 | Turbo | Base | H3 Ref | 配对数 | Δ vs Base（95% CI） |
| --- | ---: | ---: | ---: | ---: | ---: |
| 画面技术质量 (`VTQ`) | **0.2189** | 0.2141 | 0.2027 | 300 | **+0.0047** [+0.0028, +0.0067] |
| 音频技术质量 (`ATQ`) | **7.4923** | 7.4222 | 7.4254 | 300 | **+0.0701** [+0.0276, +0.1134] |
| 口型同步 (`SLS`) | **4.2895** | 4.1659 | 4.0723 | 103 | **+0.2073** [+0.0738, +0.3439] |
| 实体保真 (`EF`) | **0.5906** | 0.6024 | 0.5997 | 287 | **-0.0139** [-0.0223, -0.0054] |
| 角色绑定 (`BC`) | **4.8678** | 4.9300 | 4.9044 | 300 | **-0.0622** [-0.1067, -0.0200] |
| 细节保留 (`DP`) | **4.3261** | 4.3196 | 4.2324 | 300 | +0.0065 [-0.1226, +0.1376] |
| 解剖与物理 (`AQ`) | **3.6258** | 3.7333 | 3.7500 | 300 | -0.1075 [-0.2175, +0.0000] |
| 事件与声音匹配 (`ESM`) | **4.4079** | 4.2667 | 4.2417 | 204 | +0.1471 [-0.0147, +0.3137] |
| 声源正确性 (`SC`) | **4.9397** | 4.9798 | 4.7055 | 197 | -0.0406 [-0.1218, +0.0406] |
| 画面指令遵循 (`VT`) | **4.5652** | 4.5617 | 4.5747 | 294 | +0.0035 [-0.0756, +0.0843] |
| 音频指令遵循 (`AT`) | **4.5266** | 4.4444 | 4.3527 | 207 | +0.0821 [-0.0773, +0.2415] |
| 语音内容准确性 (`SCA`) | **4.9010** | 4.8861 | 4.8762 | 202 | +0.0149 [-0.0198, +0.0693] |
| 时序遵循 (`TO`) | **4.7054** | 4.7511 | 4.8097 | 215 | -0.0465 [-0.1581, +0.0651] |

配对数与差值均以 Base 为对照。各模型均值取各自有效样本，差值只取两者都有效的样本。加粗差值的 95% 置信区间不含零。

[查看 13 项配对结果与方法](docs/MULTIREF_TURBO.md) · [下载 CSV](pages/data/multiref_turbo.csv) · [下载 JSON](pages/data/multiref_turbo.json)



<a id="omnivbench"></a>

## OmniVBench · 768P 多参考视频生成

**Base 综合得分 71.79，比同条件复测的 MiniMax-H3 高 1.36 分。** 运动和风格分别领先 3.41 和 2.95 分。6 步 Turbo 的视频质量得分为 **44.52**，在三款模型中最高。

三款模型均以 **1344 × 768（768P）** 生成。813 个用例、18 个子任务、7 个任务族及计分方法均与 [OmniVBench 官网](https://wxliii.github.io/OmniVBench/benchmark.html) 完全对齐。下表为 EverWorld 独立复测。

| 模型 | 步数 | 综合 | 参考保真度 RF | 指令实现度 IR | 视频质量 VQ |
| --- | ---: | ---: | ---: | ---: | ---: |
| EverWorld-Omni-1.0 Base | 50 | **71.79** | **77.82** | **93.46** | 44.09 |
| EverWorld-Omni-1.0-Turbo | 6 | 70.52 | 74.50 | 92.54 | **44.52** |
| MiniMax-H3 Ref2VA | 50 | 70.43 | 74.10 | 93.34 | 43.86 |

Turbo 有 1 例被评审服务过滤，RF、IR 各计 812 例，VQ 计 813 例。其余两款各项均计 813 例。

[七类任务、18 个子任务及统计方法](docs/OMNIVBENCH.zh-CN.md) · [下载 CSV](pages/data/omnivbench.csv) · [下载 JSON](pages/data/omnivbench.json)


<a id="audio"></a>

## 同步音频 · 评测与进展

**四种模式统一生成 32 kHz 立体声。** Omni 在同一 33B Transformer 内联合去噪视频与音频潜变量（音频 `shift=3`、视频 `shift=12`），配合 `caption_v4` 行内音画绑定、多主体静默听众约束及音频/音视频参考（`--ref audio:` / `--ref av:`）。

- **MultiRef-Compass B1–B3（6 项音频指标，300 例）：** 50 步 Base 在 8 款含音频开闭源模型中以 **3.33** 的描述性平均名次并列第 1，其中声源正确性（`SC` **4.9798**）与语音内容准确性（`SCA` **4.8861**）均列第 1，口型同步（`SLS` **4.1659**）列第 2。6 步 Turbo R5 在 **6/6 项音频指标**上均超过 MiniMax-H3 Ref，并在 **`ATQ`（7.4923）** 与 **`SLS`（4.2895）** 上相对 Base 与 H3 均取得统计显著提升。
- **VA20 首帧音频评测：** 在 20 题 VABench I2VA 对照（两边分别编码）中，Omni 在 8/11 项指标领先 MiniMax-H3，包括文本-音频 CLAP（**0.4486** vs 0.3773）与音频问答（**0.7900** vs 0.6775）；H3 在 AudioBox 音频美学（`3.6902` vs `3.6780`）和平均声画偏移（`0.625 s` vs `0.735 s`）上占优。

| 音频指标（MultiRef-Compass） | Turbo（6 步） | Base（50 步） | H3 Ref（50 步） | Turbo vs H3 Δ（95% CI） |
| --- | ---: | ---: | ---: | ---: |
| 音频技术质量 (`ATQ`) | **7.4923** | 7.4222 | 7.4254 | **+0.0669** [+0.0083, +0.1252] |
| 口型同步 (`SLS`) | **4.2895** | 4.1659 | 4.0723 | **+0.2267** [+0.0302, +0.4242] |
| 事件与声音匹配 (`ESM`) | **4.4079** | 4.2667 | 4.2417 | +0.1429 [-0.0635, +0.3439] |
| 声源正确性 (`SC`) | 4.9397 | **4.9798** | 4.7055 | **+0.2699** [+0.1350, +0.4294] |
| 音频指令遵循 (`AT`) | **4.5266** | 4.4444 | 4.3527 | +0.1739 [+0.0000, +0.3478] |
| 语音内容准确性 (`SCA`) | **4.9010** | 4.8861 | 4.8762 | +0.0248 [-0.0149, +0.0792] |

[完整音频报告、架构说明与演进路线](docs/AUDIO.zh-CN.md) · [VA20 首帧评测](docs/REGRESSION.md) · [下载 VA20 CSV](pages/data/vabench.csv)


<a id="quickstart"></a>

## 快速开始

使用 ComfyUI 时，打开[文生视频工作流](comfyui/workflows/everworld_omni_t2va.json)，下载 JSON 并按[安装指南](docs/COMFYUI.md)加载模型。

使用命令行需 Python 3.10+、Git、带 H.264 编码的 FFmpeg 和匹配的 CUDA PyTorch、torchvision、torchaudio。首次运行还会下载 H3 共享组件。显存不足以容纳单个 BF16 主干时，请优先考虑 ComfyUI 量化版。

```bash
git clone https://github.com/everworld-games/EverWorld-Omni.git
cd EverWorld-Omni
python -m pip install -e .
ffmpeg -version
everworld-omni --variant turbo --cpu-offload \
  --prompt "A ceramic cup lands on a wooden table with a soft clink. Rain taps the window." \
  --duration 5 --width 768 --height 448 --seed 42 --out "$HOME/omni-outputs/rain_turbo.mp4"
```

首次建议用 6 步 Turbo。改成 `--variant base` 会切换到另一套 50 步权重。可按[离线说明](docs/WEIGHTS.md#offline)复用预下载组件。首尾帧与多模态参考**不再互斥**，可在同一请求中自由组合为 `COMPOSED2VA`。SDK 接收 5–15 秒的目标时长，按模型帧数规则对齐，5 秒对应 124 帧，10 秒对应 243 帧。

| 模式 | 输入 | 在示例命令中添加 |
|---|---|---|
| **COMPOSED2VA** | **首尾帧 + 多模态参考** | `--first-frame opening.jpg --ref image:guest.png` |
| **COMPOSED2VA（音色）** | **首帧 + 纯音频参考** | `--first-frame portrait.png --ref audio:voice.wav` |
| T2VA | 文本 | 无需额外参数 |
| I2VA | 首帧 | `--first-frame start.png` |
| FL2VA | 首尾帧 | `--first-frame start.png --last-frame end.png` |
| REF2VA | 多模态参考 | `--ref image:cast.png --ref audio:voice.wav` |

准备参考或组合生成时，请按 [提示词格式](docs/TECHNICAL_NOTES.md) 编写脚本（`COMPOSED2VA` 中首尾帧占用 `<Picture 1>` / `<Picture 2>`，参考图顺延编号；高密度多参考 + 首尾帧组合建议优先使用 50 步 Base）。启动本地界面可使用下方命令。

```bash
python -m pip install -e ".[ui]"
python app.py --variant turbo --cpu-offload --output-dir "$HOME/omni-outputs"
```

<details>
<summary><b>全部参数</b></summary>

**命令行 `everworld-omni`**

| 参数 | 默认值 | 说明 |
|:---|:---|:---|
| `--prompt` | 必填 | 中英文提示词，或已写好的 H3 提示词 |
| `--out` | 必填 | 输出 MP4 路径 |
| `--model-id` | 随版本自动选择 | Hugging Face 仓库名或与 `--variant` 对应的本地模型目录 |
| `--base-components` | `MiniMaxAI/MiniMax-H3` | 共享编码器与 VAE 的仓库或本地目录 |
| `--variant` | `base` | 模型版本：`base`（50 步）或 `turbo`（6 步） |
| `--duration` | `10.0` | 目标时长（秒），5 到 15 |
| `--height` · `--width` | 模型默认 | 输出尺寸（像素） |
| `--first-frame` | — | 首帧图片（用于 I2VA、FL2VA，或与 `--ref` 组合成 COMPOSED2VA） |
| `--last-frame` | — | 尾帧图片（用于 FL2VA，或与 `--ref` 组合成 COMPOSED2VA） |
| `--ref` | — | 参考素材，可重复，按提示词中的顺序传入，支持与 `--first-frame`/`--last-frame` 组合；加前缀 `image:` `video:` `av:` 或 `audio:`，否则按扩展名判断 |
| `--steps` | `50` / `6` | 采样步数（`base` 默认 50，`turbo` 默认 6） |
| `--seed` | `42` | 随机种子 |
| `--cpu-offload` | 关闭 | 整个组件按需移入显存，仍需容纳完整的 33B 主干 |
| `--save-prompt` | — | 保存实际送入模型的提示词 |
| `--director-model` | — | 启用提示词改写，需另行提供改写模型 |
| `--director-backend` | `local` | `local`（Transformers）或 `api`（OpenAI 兼容接口） |
| `--director-api-base` | `$OPENAI_BASE_URL` | `api` 后端的地址，未设置时为 `http://127.0.0.1:8000/v1` |
| `--director-api-key` | `$OPENAI_API_KEY` | `api` 后端的密钥 |
| `--no-director` | 关闭 | 即使设置了 `--director-model` 也原样传入提示词 |

**本地界面 `app.py`**

| 参数 | 默认值 | 说明 |
|:---|:---|:---|
| `--output-dir` | 必填 | 生成视频的保存目录 |
| `--base-model` | `EverWorld/EverWorld-Omni-1.0` | 50 步 Base 仓库或本地目录 |
| `--turbo-model` | `EverWorld/EverWorld-Omni-1.0-Turbo` | 6 步 Turbo 仓库或本地目录 |
| `--variant` | `base` | 界面默认选中的版本（`base` 或 `turbo`） |
| `--host` | `127.0.0.1` | 界面监听地址 |
| `--port` | `7860` | 界面端口 |

`--base-components`、`--director-model`、`--director-backend` 与 `--cpu-offload` 的含义与命令行相同。


</details>

<a id="showcase"></a>

## Showcase

八组同题对照，覆盖三种输入模式。两边使用相同输入、原始提示词与随机种子，各自扩写后生成。左 **Omni**，右原版 **MiniMax-H3**。单例得分 5 分制。[在项目主页播放全部 14 组完整视频](https://everworld.games/zh/omni/#showcase)

| 模式 | 案例 | 看点 | 本例得分 · Omni / H3 |
|:---|:---|:---|:---|
| Ref2VA | [丝绒戏服](#velvet) | 换上指定戏服，保留角色特征 | 视觉指令遵循 **5.00** / 2.67 |
| Ref2VA | [排练室](#laces) | 更精准地遵循多角色指令 | 视觉指令遵循 **4.10** / 2.60 |
| Ref2VA | [海底快门](#reef) | 镜头推近，角色配饰依然完整 | 细节保留 **5.00** / 4.00 |
| Ref2VA | [全息控制台](#orbit) | 指尖抬起，全息屏点亮 | 视觉指令遵循 **5.00** / 2.67 |
| I2VA | [窑火](#kiln) | 镜头离开炉火，窗边的陶罐才露出来 | 画面问答得分 **1.00** / 0.80 |
| I2VA | [空球馆](#court) | 球弹到远端，落地声也跟着远去 | 首末两次落地的电平降幅 · dB **27.9** / 4.8 |
| T2VA | [风暴前沿](#storm) | 悬崖上的人，平原上的风暴 | — |
| T2VA | [云端鲸歌](#whales) | 巨鲸掠过楼顶，一声长鸣穿过配乐 | — |


### Ref2VA　多参考生成

同一组参考图指定角色、物件与场景。

<a id="velvet"></a>

**丝绒戏服　·　换上指定戏服，保留角色特征**

[![丝绒戏服 · Omni / MiniMax-H3 · 换上指定戏服，保留角色特征](https://github.com/user-attachments/assets/7027b7a4-7f89-48a4-868d-1f996c2f9216)](pages/assets/comparison/velvet.mp4)

Omni 把蘑菇帽和绿斗篷换成了黑色丝绒戏服。从侧脸到正面特写，小猫的橘白花纹依然清晰。

<sub>`4.00 s` 侧身　`9.08 s` 亮出卷轴　·　[播放双屏视频](pages/assets/comparison/velvet.mp4)　·　[静帧](pages/assets/comparison/velvet.jpg)</sub>

<details>
<summary>提示词与观察要点</summary>

在小猫亮出卷轴时对比两顶帽子。Omni 的帽子与丝绒外套配套，H3 保留了参考图里的蘑菇帽。

> 让图 1 的小猫穿哥特式丝绒外套，搭配深色金属饰品和同款帽子。

<p lang="en"><code>@Image1, @Image2, and @Image3 show the same person. @Image1; Scene 1: A wide establishing shot in a toy animation style. A fairy-tale strings track supports the setting. @Image1 stands in the backstage of a small theater, framed by heavy, draped velvet curtains. @Image1 wears a gothic velvet coat with dark metal accessories and a matching hat, maintaining a forward-facing posture with a neutral, curious expression. Scene 2: A medium shot. @Image2 slowly rotates to the left, peering into the dim theater wings with a side-facing posture. The dark metal buttons and a pendant catch the faint stage light. Scene 3: A close-up shot. @Image3 briskly turns back to face forward, shifting to an expression of calm determination. Detailed dark metal earrings and a brooch are visible on the velvet attire. Scene 4: A final holding shot. @Image1 reveals a small ornate scroll, holding it firmly. @Image1 maintains a stable, poised stance against the velvet backdrop, looking directly ahead with a subtle, confident smile.</code></p>

</details>

<a id="laces"></a>

**排练室　·　更精准地遵循多角色指令**

[![排练室 · Omni / MiniMax-H3 · 更精准地遵循多角色指令](https://github.com/user-attachments/assets/55eb6ce8-5cf1-40c3-81de-1cf896626696)](pages/assets/comparison/laces.mp4)

Omni 让图 2 的人换上指定的薄荷绿夹克和白裤，保留花纹围巾，再蹲下帮图 1 的人系鞋带。

<sub>`4.04 s` 人物与服装　`4.68 s` 提鞋跟　`8.88 s` 拉紧鞋带　·　[播放双屏视频](pages/assets/comparison/laces.mp4)　·　[静帧](pages/assets/comparison/laces.jpg)</sub>

<details>
<summary>提示词与观察要点</summary>

第 4 秒，H3 中蹲下的人仍穿着参考图中的黑衣黑裤。继续看 Omni 的手部特写，她先提好鞋跟，再拉紧黄色鞋带。

> 图 2 的人穿薄荷绿夹克和白裤，蹲下调整图 3 的鞋子。

<p lang="en"><code>@Image1 is one subject, @Image2 is another subject, and @Image3 is the object. In a large industrial rehearsal room with raw architectural details and work lights, @Image1 slides one foot into @Image3. An ambient music track supports the setting. @Image2, wearing a mint-green jacket and white pants, kneels down to adjust the fit of @Image3. The sound of footsteps accompanies the action. @Image2 pulls the back of @Image3 into place and then tightens @Image3 firmly, with the focused lighting of the rehearsal space highlighting the action throughout the sequence.</code></p>

</details>

<a id="reef"></a>

**海底快门　·　镜头推近，角色配饰依然完整**

[![海底快门 · Omni / MiniMax-H3 · 镜头推近，角色配饰依然完整](https://github.com/user-attachments/assets/5120fcda-2342-4468-8bf4-603840f25590)](pages/assets/comparison/reef.mp4)

Omni 把三张图里的角色、相机和珊瑚礁放进同一个镜头。角色举起相机遮住半张脸，护耳帽和绿围巾仍能一眼认出。

<sub>`2.50 s` 海底全景　`7.33 s` 举起相机　·　[播放双屏视频](pages/assets/comparison/reef.mp4)　·　[静帧](pages/assets/comparison/reef.jpg)</sub>

<details>
<summary>提示词与观察要点</summary>

对照图 1 和举起相机的特写。Omni 保留了帽子与围巾，H3 露出圆耳朵，两件配饰都消失了。

> 图 1 的角色拿着图 2 的相机，举到眼前，再转动镜头环。

<p lang="en"><code>@Image1 is the person, @Image2 is the object, and @Image3 is the background. In a cartoon style, @Image1, who is @Image1, is exploring @Image3&#39;s underwater coral reef. @Image1 wears a purple adventure vest with orange trim and rounded boots. As the sequence continues, @Image1 says, &#34;This place makes the moment feel real&#34;. @Image1 holds @Image2, raises @Image2 to eye level, adjusts the ring on @Image2, and presses the button on @Image2 to capture the surroundings.</code></p>

</details>

<a id="orbit"></a>

**全息控制台　·　指尖抬起，全息屏点亮**

![全息控制台 · Omni / MiniMax-H3 · 指尖抬起，全息屏点亮](https://github.com/user-attachments/assets/abe72b92-ff4b-49bb-8109-f7f356648980)

两段里，宇航员都抬了手。第 8 秒，Omni 在指尖前点亮一块青色全息屏，H3 的手势停在半空。

<sub>`7.62 s` 手势　`8.75 s` 界面亮起　·　[在项目主页播放](https://everworld.games/zh/omni/#showcase)</sub>

<details>
<summary>提示词与观察要点</summary>

对照两个时间点。三张参考图里都没有屏幕，界面来自提示词最后一句。

> 宇航员看到新数据，神情从微笑转为惊讶。她稍作停顿，抬手调整全息界面，然后转身站定。

<p lang="en"><code>@Image1, @Image2, and @Image3 show the same person. In a polished sci-fi animation style, @Image1&#39;s @Image1 begins with a neutral gaze. A pulsing sci-fi synth music track supports the setting. @Image2&#39;s @Image1 slowly tilts the head, scanning the horizon with focused intensity. Upon checking a display, @Image3&#39;s @Image1 shows a warm, wide smile. Suddenly, the expression shifts to surprise as if reacting to a new data readout. @Image1&#39;s @Image1 maintains an alert posture while glancing across the space ahead. During the remaining seconds, @Image2&#39;s @Image1 adds a measured pause, a small hand gesture to adjust a holographic interface, a controlled body turn, and a final steady pose, letting the action unfold clearly across the full ten-second duration.</code></p>

</details>

### I2VA　首帧生成

从同一张首帧出发，比较运动、运镜和声音。

<a id="kiln"></a>

**窑火　·　镜头离开炉火，窗边的陶罐才露出来**

![窑火 · Omni / MiniMax-H3 · 镜头离开炉火，窗边的陶罐才露出来](https://github.com/user-attachments/assets/e027c7e3-b4d2-472a-b8ef-3aadb21995dd)

Omni 从窑口缓缓后退，先带出木架上的陶罐，再露出提示词里的窗。火苗的噼啪声也随之变轻。H3 推向窑口，画面最后只剩下火焰和砖墙。

<sub>`0.35 s` 听近处的炉火　`7.65 s` 窗边陶罐　·　[在项目主页播放](https://everworld.games/zh/omni/#showcase)</sub>

<details>
<summary>提示词与观察要点</summary>

从窑口看向画面右侧。窗格出现时，回听开头两秒的火声，留意镜头和声源之间的距离。

> 古老的制陶作坊里，炉火轻响，偶尔有陶器相碰的声音。风从窗外吹来。

<p lang="en">In an ancient pottery workshop, the furnace fire crackles softly, occasionally punctuated by the clear clink of ceramics touching. The indoor soundscape is filled with warm reverberations, as the sound of flames bounces off the brick walls, creating a calm and focused atmosphere. Faintly audible in the background, the whisper of wind comes through the window, enhancing the sense of quiet within.</p>

</details>

<a id="court"></a>

**空球馆　·　球弹到远端，落地声也跟着远去**

![空球馆 · Omni / MiniMax-H3 · 球弹到远端，落地声也跟着远去](https://github.com/user-attachments/assets/60157fa1-9dce-440b-8112-0640dc534131)

第一下落地声就在耳边。球弹向球馆另一端，Omni 的最后两声渐渐隐进回响里，H3 的最后一下依然很响。

<sub>`2.05 s` 分别试听两路原声　·　[在项目主页播放](https://everworld.games/zh/omni/#showcase)</sub>

<details>
<summary>提示词与观察要点</summary>

从第一次落地听到最后一次。取 2.60 秒和 8.92 秒前后各 0.245 秒，比较同一音轨两个片段的均方根电平。数值越大，球声变轻的幅度越大。

> 篮球在空球馆的木地板上弹跳。每一下都短促、清脆，带一点回声。声音在场馆里散开，逐渐消退。

<p lang="en">In an indoor basketball court with a wooden floor, a basketball bounces lightly, producing crisp impact sounds. The rubber surface of the basketball collides with the hard wooden floor, creating short and powerful sounds accompanied by slight echoes. The rhythm of the bouncing ball is strong, and the sound spreads across the empty space, gradually fading away. Pay attention to the positioning of the sound source and the details of the reflected sound, ensuring that the sound propagation matches the spatial characteristics of the court.</p>

</details>

### T2VA　文本生成

仅输入文字，两边共用种子与 50 步采样。

<a id="storm"></a>

**风暴前沿　·　悬崖上的人，平原上的风暴**

![风暴前沿 · Omni / MiniMax-H3 · 悬崖上的人，平原上的风暴](https://github.com/user-attachments/assets/59b004e8-a564-441d-bc1b-c9e2a7779d8b)

Omni 把人留在左下角，镜头刚抬起，两道漏斗云就隔着整片平原显出远近。此时 H3 的画面大半还是脚下的林地，风柱只露出底部。

<sub>`2.62 s` 风暴入画　`9.30 s` 悬崖全景　·　[在项目主页播放](https://everworld.games/zh/omni/#showcase)</sub>

<details>
<summary>提示词与观察要点</summary>

2.6 秒看地平线以上露出了多少天空。到 9.3 秒，两边都已拉开全景，再看人物、风柱和右侧树梢的比例。

> 一个人站在悬崖边，敬畏地望着巨大的龙卷风横扫远方的平原。

<p lang="en">A person stands at the edge of a cliff, watching a massive and powerful tornado tearing across the plains in the distance. His/her expression is not one of fear, but of profound and chilling awe.</p>

</details>

<a id="whales"></a>

**云端鲸歌　·　巨鲸掠过楼顶，一声长鸣穿过配乐**

![云端鲸歌 · Omni / MiniMax-H3 · 巨鲸掠过楼顶，一声长鸣穿过配乐](https://github.com/user-attachments/assets/13d7a0bd-2146-4f23-875f-05e35b1f321c)

第一头鲸掠过天线，第二头从楼间浮现。Omni 的鲸鸣在低频轰响中升高，又缓缓回落。H3 的低鸣更多地融进了管弦乐。

<sub>`4.50 s` 分别试听两路原声　·　[在项目主页播放](https://everworld.games/zh/omni/#showcase)</sub>

<details>
<summary>提示词与观察要点</summary>

从 4.50 秒开始播放，分别听两路原声。留意鲸腹划过天际线时，旋律上方那条先升后降的声音。

> 巨鲸在城市上空的云层中穿行，歌声低沉悠扬，在高楼之间回荡。鱼鳍偶尔擦过天线，发出金属刮擦声。

<p lang="en">Gigantic whales weave through the clouds above the city, their deep, melodious songs echoing through the urban canyons. Occasionally, their fins graze the antennas of skyscrapers, producing a loud metallic scraping sound.</p>

</details>


<sub>参考图与提示词来自 [MultiRef-Compass](https://huggingface.co/datasets/zxhhhhhh/MultiRef-Compass)（[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)）与 [VABench](https://github.com/tanABCC/VABench)（Apache 2.0），已等比缩放，提示词含节选与中译。《窑火》《空球馆》来自两边分别编码的 20 题评测。</sub>


<a id="roadmap"></a>

## 从 1.5B 到 33B，走向实时交互世界

<img src="https://github.com/user-attachments/assets/fc882c2f-97f8-4cfd-af70-fe1a33f783a8" alt="EverWorld 技术路线：架构原型、EverWorld 1.0、EverWorld-Omni-1.0，以及 Omni-1.5 多模态离线生成、Omni-2.0 控制与记忆、Omni-3.0 实时生成和智能体视频生成" width="900">

[**EverWorld**](https://everworld.games/zh/) 的目标是构建世界领先的开源实时交互世界模型，让每个人都能创造并进入一个可以实时交互的虚拟世界。

| 阶段 | 进展 |
|---|---|
| **2026 年 10–11 月 · 架构原型** | 以 Wan2.1-1.3B 为底模，加入相机控制、几何与空间记忆模块，让模型在探索中利用历史视角。 |
| **2026 年 12 月 9 日 · EverWorld 1.0** | 1.5B 模型在 [WBench Navi 的 158 个导航任务](https://everworld.games/zh/#wbench)中以 **75.2 综合分、86.2 交互分**，在六款 ≤2B 模型中两项第一。导航结果衡量连续控制与场景一致性，长期记忆需单独评测。 |
| **当前 · EverWorld-Omni-1.0** | 从 1.5B 到 33B，首次把 EverWorld 的生成能力扩展到 33B。50 步 Base 同步生成 24 fps 视频与 32 kHz 立体声。 |

**下一道挑战是生成质量。** 当视角由玩家决定，世界需要从任意角度呈现可信的细节与运动。角色要在镜头之外延续，声音也要随人物和环境变化。

| 后续规划 | 目标 |
|---|---|
| **Omni-1.5** · 多模态离线生成 | 支持更多、更复杂的多模态参考（含多音色/音频参考），改善物理模拟与事件-声音时序匹配，并探索生成更长的视频（例如 45 秒）与连续声场。 |
| **Omni-2.0** · 交互控制与记忆 | 将 EverWorld 1.0 的控制与记忆架构引入 Omni，评测动作响应、跨视角一致性、长期世界状态保留，以及版本化事件/声音记忆（避免一次性声音重播）。 |
| **Omni-3.0** · 实时生成 | 结合流式生成与少步推理，加入流式音频理解与低延迟全双工语音对话（与口型和场景声同步），缩短从玩家发出指令到系统响应的时间。 |
| **更远的目标** · 智能体视频生成 | 通过 Compose 编排空间与场景规则。在 Evolve 中，拥有记忆和目标的智能体自主行动，让世界持续演化。 |

[![EverWorld 的长期路线，Play、Compose 与 Evolve](https://github.com/user-attachments/assets/2c2bc818-2a4f-473e-811e-c1a946ba3c30)](https://everworld.games/zh/guide/)


<a id="plan"></a>

## 开源计划

- EverWorld-Omni-1.0（50 步 Base）
  - [x] 推理 SDK 与 `everworld-omni` 命令行（含 Compose2VA）
  - [x] Hugging Face 上的 Diffusers 权重
  - [x] 本地 Gradio 界面
  - [x] 权重校验、原生转 Diffusers 与 ComfyUI 单文件转换脚本
  - [x] MultiRef-Compass 300 题、OmniVBench 813 题与[同步音频](docs/AUDIO.zh-CN.md)评测报告及逐项 CSV
- EverWorld-Omni-1.0-Turbo（6 步）
  - [x] 权重、6 步 `renoise` SDK 支持与 MultiRef-Compass 300 题评测报告
- ComfyUI 与社区生态
  - [x] ComfyUI 单文件格式（`bf16` / `fp8_scaled` / `int8_convrot`）与四模式官方工作流 JSON
  - [x] LoRA 训练脚本与三套入门配置
- EverWorld-Omni-PE-1.0（提示词模型）
  - [ ] 权重


<a id="community"></a>

## 社区与衍生生态

- **ComfyUI 单文件与工作流**：[ComfyUI 指南](docs/COMFYUI.md) · [`comfyui/workflows/`](comfyui/workflows/)（T2VA / I2VA / FL2VA / REF2VA 四个官方模板，单文件替代 FL2VA + Ref2VA）
- **LoRA 训练与示例**：Omni 与 MiniMax-H3 主干完全同构，一套 LoRA 跨四模式通用；提供独立训练脚本 `scripts/train_lora.py`（支持导出 PEFT 与 ComfyUI 单文件 LoRA）与三套入门配置，见 [LoRA 训练指南](docs/LORA_TRAINING.md)
- **常见问题与商用说明**：[FAQ](docs/FAQ.md)（商用门槛、地区适用范围、4090/5090 显存与 ComfyUI 配置）
- **社区作品与交流**：欢迎在 [GitHub Discussions](https://github.com/everworld-games/EverWorld-Omni/discussions) 分享量化、LoRA、工作流与短片，优秀作品将收录至 [社区作品墙](docs/COMMUNITY.md)


### 引用

```bibtex
@misc{everworldomni2026,
  title        = {EverWorld-Omni-1.0: An All-in-One Open Multimodal Video Foundation Model},
  author       = {EverWorld Team},
  year         = {2026},
  howpublished = {\url{https://github.com/everworld-games/EverWorld-Omni}},
  note         = {33B unified backbone for text, first-frame, keyframe and multimodal-reference audio-video generation}
}
```


<a id="acknowledgements"></a>

## 致谢

EverWorld-Omni-1.0 建立在以下项目之上。

- [MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3)：基座模型、文本编码器与两个 VAE
- [Diffusers](https://github.com/huggingface/diffusers)：模块化推理管线
- [MultiRef-Compass](https://huggingface.co/datasets/zxhhhhhh/MultiRef-Compass)：多参考生成评测与样片输入（CC BY 4.0）
- [OmniVBench](https://wxliii.github.io/OmniVBench/benchmark.html)：多模态参考生成测试集与评分方法
- [VABench](https://github.com/tanABCC/VABench)：首帧与文生视频评测及样片输入（Apache 2.0）



<a id="star-history"></a>

## Star 趋势

[![Star History Chart](https://api.star-history.com/svg?repos=everworld-games/EverWorld-Omni&type=Date)](https://star-history.com/#everworld-games/EverWorld-Omni&Date)

<a id="scope-and-license"></a>

## 地区与许可声明

Base 和 Turbo 均基于 MiniMax-H3 微调。模型权重遵循 MiniMax H3 Community License Agreement，仅限协议允许的地区下载与使用（**不含欧盟、英国、韩国与美国**）。

推理 SDK 和脚本采用 [Apache-2.0](LICENSE) 许可。详见 [NOTICE](NOTICE) 和 [常见问题](docs/FAQ.md)。

> MiniMax H3 is licensed under the MiniMax H3 Community License Agreement, Copyright © 2026 MiniMax. All Rights Reserved.
