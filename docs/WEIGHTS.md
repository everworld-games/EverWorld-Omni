# EverWorld-Omni-1.0 · Base & 6-Step Turbo Weights

[Overview](../README.md) · [ComfyUI Single-File Guide](COMFYUI.md) · [VRAM & Speed](VRAM_BENCHMARK.md) · [SHA-256 manifest](SHA256SUMS) · [Machine-readable shard inventory](../pages/data/weights.json) · [Conversion notes](TECHNICAL_NOTES.md)

**Availability** · Diffusers transformer packages live on Hugging Face at [`EverWorld/EverWorld-Omni-1.0`](https://huggingface.co/EverWorld/EverWorld-Omni-1.0) (50-step Base) and [`EverWorld/EverWorld-Omni-1.0-Turbo`](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-Turbo) (6-step Turbo). Both are openly downloadable. Use is governed by the MiniMax H3 Community License Agreement and is permitted only within the Applicable Territory (**excluding the EU, UK, Republic of Korea, and USA**). Load directly with `--model-id`, or fetch a local copy with `hf download`.

- **ComfyUI single-file weights** (AdaLN-pruned `int8_convrot` / `fp8_scaled` at ~19.68 GiB for both **Turbo** and **Base**, plus unpruned `bf16`, `fp8_scaled`, `int8_convrot`) and five workflow JSONs: hosted at [`EverWorld/EverWorld-Omni-1.0-ComfyUI`](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-ComfyUI) — see [ComfyUI Guide](COMFYUI.md).
- [R5 step 60 EMA results](MULTIREF_TURBO.md) cover [Turbo revision `daf518ea`](https://huggingface.co/EverWorld/EverWorld-Omni-1.0-Turbo/tree/daf518eae80cc29cc1b8a25ad3e9fab57914f62a). To reproduce the evaluated weights, add `--revision daf518eae80cc29cc1b8a25ad3e9fab57914f62a` to the Turbo download command. The [original 600-clip archive](https://huggingface.co/datasets/EverWorld/EverWorld-Omni-1.0-MultiRef300/tree/9f94c92207543d50a37fc3586f747597d7a14b4f) uses the previous Turbo weights.
- **ModelScope:** `scripts/upload_modelscope.py` is a publisher tool, not a user download command.

## Contents

The 15 shards contain **33,122,992,896 parameters** and occupy **66,280,504,248 bytes** (66.28 GB, 61.73 GiB). These figures exclude the shared MiniMax-H3 components and runtime memory. The index accounts for 66,280,430,080 bytes of tensor data. Safetensors headers account for the difference.

```text
EverWorld-Omni-1.0/
├── LICENSE
├── NOTICE
├── README.md
├── SHA256SUMS
├── model_index.json
├── modular_model_index.json
├── multiref.csv
├── multiref.json
├── audio_scheduler/scheduler_config.json
├── scheduler/scheduler_config.json
└── transformer/
    ├── config.json
    ├── diffusion_pytorch_model.safetensors.index.json
    ├── diffusion_pytorch_model-00001-of-00015.safetensors
    ├── …
    ├── diffusion_pytorch_model-00015-of-00015.safetensors
    └── SHA256SUMS
```

Pass the parent directory as `--model-id`. Provide a local MiniMax-H3 component directory through `--base-components` with its modular index, `text_encoder/`, `tokenizer/`, `processor/`, `vae/`, `audio_vae/` and both scheduler configs. The SDK loads only the shared components from H3 and uses the Omni transformer for all modes.

## Offline

Install the SDK from the [quickstart](../README.md#quickstart) before disconnecting. Pick **one** variant; the four modes do not require four downloads. This example skips showcase media and both original H3 generators. It uses the root Diffusers components, **not** the `FL2VA/` or `Ref2VA/` distribution. Set `variant=base` for the other model. Run the following in Bash from the SDK checkout:

```bash
variant=turbo
repo=EverWorld/EverWorld-Omni-1.0
if [ "$variant" = turbo ]; then repo="$repo-Turbo"; fi
export OMNI_MODEL="$HOME/models/${repo##*/}"
export H3_COMPONENTS="$HOME/models/MiniMax-H3"
hf download "$repo" --exclude 'assets/*' --local-dir "$OMNI_MODEL"
hf download MiniMaxAI/MiniMax-H3 \
  'model_index.json' 'modular_model_index.json' 'text_encoder/*' 'tokenizer/*' \
  'processor/*' 'vae/*' 'audio_vae/*' 'scheduler/*' 'audio_scheduler/*' \
  'LICENSE*' 'NOTICE*' --local-dir "$H3_COMPONENTS"
python scripts/verify_weights.py "$OMNI_MODEL"
HF_HUB_OFFLINE=1 everworld-omni --variant "$variant" --model-id "$OMNI_MODEL" \
  --base-components "$H3_COMPONENTS" --cpu-offload --duration 5 --width 768 --height 448 \
  --prompt "A teapot whistles softly by a window in the rain." --out "$HOME/omni-outputs/first.mp4"
```

Run the download commands with Hub access enabled. Only the final command sets `HF_HUB_OFFLINE=1`. If a public download returns HTTP 429, wait for the indicated retry time and resume in the same directory. Signing in with `hf auth login` lets the Hub use your account’s limits.

## Verification

Run the first command from the SDK root for a quick check of configuration, routing, names, headers, precision, byte counts and manifest coverage. It does not hash the weight payloads. The second command reads all 66.28 GB to compare every shard against the supplied checksums.

```bash
python scripts/verify_weights.py "$OMNI_MODEL"
python scripts/verify_weights.py "$OMNI_MODEL" --sha256
```

Use the manifest in the downloaded package on Linux. Base and Turbo have different weights and digests.

```bash
(cd "$OMNI_MODEL" && sha256sum --check SHA256SUMS)
```

The manifest reuses the shard hashes recorded at conversion. Configuration and metadata digests are computed when the preview is built.

## Shards

| Shard | Bytes | Tensors |
| --- | ---: | ---: |
| `diffusion_pytorch_model-00001-of-00015.safetensors` | 4,702,846,128 | 46 |
| `diffusion_pytorch_model-00002-of-00015.safetensors` | 4,336,072,880 | 41 |
| `diffusion_pytorch_model-00003-of-00015.safetensors` | 4,701,942,704 | 43 |
| `diffusion_pytorch_model-00004-of-00015.safetensors` | 4,336,072,872 | 41 |
| `diffusion_pytorch_model-00005-of-00015.safetensors` | 4,701,942,704 | 43 |
| `diffusion_pytorch_model-00006-of-00015.safetensors` | 4,336,072,880 | 41 |
| `diffusion_pytorch_model-00007-of-00015.safetensors` | 4,701,942,688 | 43 |
| `diffusion_pytorch_model-00008-of-00015.safetensors` | 4,336,072,880 | 41 |
| `diffusion_pytorch_model-00009-of-00015.safetensors` | 4,701,942,704 | 43 |
| `diffusion_pytorch_model-00010-of-00015.safetensors` | 4,336,072,872 | 41 |
| `diffusion_pytorch_model-00011-of-00015.safetensors` | 4,701,942,704 | 43 |
| `diffusion_pytorch_model-00012-of-00015.safetensors` | 4,336,072,880 | 41 |
| `diffusion_pytorch_model-00013-of-00015.safetensors` | 4,701,942,696 | 43 |
| `diffusion_pytorch_model-00014-of-00015.safetensors` | 4,336,072,840 | 41 |
| `diffusion_pytorch_model-00015-of-00015.safetensors` | 3,013,491,816 | 47 |

The 638 keys include 626 BF16 and 12 FP32 tensors. The MiniMax H3 Community License Agreement in the weight package applies to the derivative weights.
