#!/usr/bin/env python3
"""Minimal LoRA trainer & ComfyUI-compatible LoRA exporter for EverWorld-Omni-1.0.

Because EverWorld-Omni-1.0 shares the exact MiniMaxH3Transformer3DModel architecture
across all four modes (T2VA, I2VA, FL2VA, REF2VA), a single LoRA adapter trained on the
unified transformer applies cleanly to every mode and exports to both:
  1. Diffusers / PEFT format (adapter_model.safetensors + adapter_config.json)
  2. ComfyUI single-file LoRA format (diffusion_model.blocks.* keys)

Existing MiniMax-H3 LoRA trainers that target MiniMaxH3Transformer3DModel work directly
with EverWorld-Omni-1.0 by pointing --model-id at EverWorld/EverWorld-Omni-1.0 (Base)
or EverWorld/EverWorld-Omni-1.0-Turbo (6-step).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List, Sequence

import torch
from safetensors.torch import save_file

DEFAULT_TARGET_MODULES = [
    "attn.to_q",
    "attn.to_k",
    "attn.to_v",
    "attn.to_out.0",
    "ff.net.0.proj",
    "ff.net.2",
]


def load_yaml_or_json(path: Path) -> Dict[str, object]:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        return json.loads(text)
    try:
        import yaml  # type: ignore

        return yaml.safe_load(text)
    except ImportError:
        # Lightweight key: value fallback for flat starter configs
        cfg: Dict[str, object] = {}
        for raw in text.splitlines():
            line = raw.split("#", 1)[0].strip()
            if not line or ":" not in line:
                continue
            k, v = [p.strip() for p in line.split(":", 1)]
            if v.startswith("[") and v.endswith("]"):
                cfg[k] = [x.strip().strip("'\"") for x in v[1:-1].split(",") if x.strip()]
            elif v.lower() in ("true", "false"):
                cfg[k] = v.lower() == "true"
            else:
                try:
                    cfg[k] = int(v)
                except ValueError:
                    try:
                        cfg[k] = float(v)
                    except ValueError:
                        cfg[k] = v.strip("'\"")
        return cfg


def inject_lora(
    transformer: torch.nn.Module,
    *,
    rank: int = 16,
    alpha: int = 16,
    dropout: float = 0.0,
    target_modules: Sequence[str] = DEFAULT_TARGET_MODULES,
) -> torch.nn.Module:
    from peft import LoraConfig, get_peft_model

    transformer.requires_grad_(False)
    config = LoraConfig(
        r=int(rank),
        lora_alpha=int(alpha),
        lora_dropout=float(dropout),
        target_modules=list(target_modules),
        init_lora_weights="gaussian",
    )
    return get_peft_model(transformer, config)


def export_comfyui_lora(
    peft_state: Dict[str, torch.Tensor],
    out_path: Path,
    *,
    alpha: float,
) -> Path:
    """Convert Diffusers/PEFT LoRA weights on MiniMaxH3Transformer3DModel into ComfyUI LoRA keys."""
    comfy_sd: Dict[str, torch.Tensor] = {}
    qkv_down: Dict[str, Dict[str, torch.Tensor]] = {}
    qkv_up: Dict[str, Dict[str, torch.Tensor]] = {}

    for raw_k, tensor in peft_state.items():
        k = raw_k
        for pfx in ("base_model.model.", "transformer."):
            if k.startswith(pfx):
                k = k[len(pfx) :]
        if k.startswith("transformer_blocks."):
            idx_s, rest = k[len("transformer_blocks.") :].split(".", 1)
            blk = f"diffusion_model.blocks.{idx_s}"
        elif k.startswith("token_refiner.refiner_blocks."):
            idx_s, rest = k[len("token_refiner.refiner_blocks.") :].split(".", 1)
            blk = f"diffusion_model.token_refiner.blocks.{idx_s}"
        else:
            continue

        is_a = ".lora_A." in rest
        is_b = ".lora_B." in rest
        if not (is_a or is_b):
            continue
        mod = rest.split(".lora_", 1)[0]
        kind = "lora_down" if is_a else "lora_up"
        t = tensor.detach().cpu().to(torch.bfloat16).contiguous()

        if mod in ("attn.to_q", "attn.to_k", "attn.to_v"):
            part = mod.split(".")[1]
            bucket = qkv_down if is_a else qkv_up
            bucket.setdefault(blk, {})[part] = t
            if len(bucket[blk]) == 3:
                parts = bucket.pop(blk)
                if is_a:
                    # Concatenate input projections along rank dim (3*r, in_features)
                    comfy_sd[f"{blk}.attn.qkv_proj.lora_down.weight"] = torch.cat(
                        [parts["to_q"], parts["to_k"], parts["to_v"]], dim=0
                    ).contiguous()
                else:
                    # Block-diagonal up matrix matching [Q_all, K_all, V_all] output order
                    rows = sum(p.shape[0] for p in (parts["to_q"], parts["to_k"], parts["to_v"]))
                    cols = sum(p.shape[1] for p in (parts["to_q"], parts["to_k"], parts["to_v"]))
                    full = torch.zeros((rows, cols), dtype=torch.bfloat16)
                    r0 = c0 = 0
                    for p in (parts["to_q"], parts["to_k"], parts["to_v"]):
                        dr, dc = p.shape
                        full[r0 : r0 + dr, c0 : c0 + dc] = p
                        r0 += dr
                        c0 += dc
                    comfy_sd[f"{blk}.attn.qkv_proj.lora_up.weight"] = full
                    comfy_sd[f"{blk}.attn.qkv_proj.alpha"] = torch.tensor(float(alpha), dtype=torch.float32)
        elif mod == "ff.net.0.proj":
            if is_b:
                # Swap [up, gate] -> [gate, up] to match ComfyUI _swiglu_eager
                b, a = t.chunk(2, dim=0)
                t = torch.cat([a, b], dim=0).contiguous()
                comfy_sd[f"{blk}.mlp.fc1.alpha"] = torch.tensor(float(alpha), dtype=torch.float32)
            comfy_sd[f"{blk}.mlp.fc1.{kind}.weight"] = t
        elif mod == "attn.to_out.0":
            comfy_sd[f"{blk}.attn.out_proj.{kind}.weight"] = t
            if is_b:
                comfy_sd[f"{blk}.attn.out_proj.alpha"] = torch.tensor(float(alpha), dtype=torch.float32)
        elif mod == "ff.net.2":
            comfy_sd[f"{blk}.mlp.fc2.{kind}.weight"] = t
            if is_b:
                comfy_sd[f"{blk}.mlp.fc2.alpha"] = torch.tensor(float(alpha), dtype=torch.float32)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    save_file(comfy_sd, str(out_path), metadata={"format": "pt", "everworld_omni_lora": "1.0"})
    return out_path


def run_training(cfg: Dict[str, object]) -> None:
    from diffusers import MiniMaxH3Transformer3DModel
    from peft import get_peft_model_state_dict

    model_id = str(cfg.get("model_id", "EverWorld/EverWorld-Omni-1.0"))
    data_dir = Path(str(cfg["latent_dataset_dir"]))
    out_dir = Path(str(cfg["output_dir"]))
    rank = int(cfg.get("rank", 16))
    alpha = int(cfg.get("alpha", 16))
    lr = float(cfg.get("learning_rate", 1e-4))
    steps = int(cfg.get("max_steps", 500))
    grad_accum = int(cfg.get("grad_accum", 4))
    video_shift = float(cfg.get("video_shift", 12.0))
    audio_shift = float(cfg.get("audio_shift", 3.0))
    target_modules = list(cfg.get("target_modules", DEFAULT_TARGET_MODULES))

    samples = sorted(data_dir.glob("*.pt"))
    if not samples:
        raise SystemExit(
            f"No pre-encoded .pt latent samples found in {data_dir}. "
            "See docs/LORA_TRAINING.md for the expected latent schema."
        )

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    sub = "transformer" if not Path(model_id).is_dir() or (Path(model_id) / "transformer").is_dir() else None
    transformer = MiniMaxH3Transformer3DModel.from_pretrained(
        model_id, subfolder=sub, torch_dtype=torch.bfloat16
    )
    if cfg.get("gradient_checkpointing", True):
        transformer.enable_gradient_checkpointing()
    model = inject_lora(transformer, rank=rank, alpha=alpha, target_modules=target_modules).to(device)
    model.train()

    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=lr, weight_decay=0.01)
    opt.zero_grad(set_to_none=True)

    for step in range(1, steps + 1):
        sample = torch.load(samples[(step - 1) % len(samples)], map_location=device, weights_only=False)
        x0_v = sample["video_latents"].to(device=device, dtype=torch.bfloat16)
        x0_a = sample["audio_latents"].to(device=device, dtype=torch.bfloat16)
        txt = sample["text_embeddings"].to(device=device, dtype=torch.bfloat16)

        u = torch.rand(1, device=device, dtype=torch.float32)
        sig_v = (video_shift * u) / (1.0 + (video_shift - 1.0) * u)
        sig_a = (audio_shift * u) / (1.0 + (audio_shift - 1.0) * u)
        eps_v = torch.randn_like(x0_v)
        eps_a = torch.randn_like(x0_a)
        xt_v = (1.0 - sig_v.to(x0_v.dtype)) * x0_v + sig_v.to(x0_v.dtype) * eps_v
        xt_a = (1.0 - sig_a.to(x0_a.dtype)) * x0_a + sig_a.to(x0_a.dtype) * eps_a

        # H3 predicts data-ward velocity: v_target = x0 - eps, timestep t = 1 - sigma
        out = model(
            hidden_states=xt_v,
            audio_hidden_states=xt_a,
            encoder_hidden_states=txt,
            timestep=(1.0 - sig_v),
            audio_timestep=(1.0 - sig_a),
            return_dict=True,
        )
        loss_v = torch.nn.functional.mse_loss(out.sample.float(), (x0_v - eps_v).float())
        loss_a = torch.nn.functional.mse_loss(out.audio_sample.float(), (x0_a - eps_a).float())
        loss = (loss_v + loss_a) / grad_accum
        loss.backward()

        if step % grad_accum == 0 or step == steps:
            torch.nn.utils.clip_grad_norm_([p for p in model.parameters() if p.requires_grad], 1.0)
            opt.step()
            opt.zero_grad(set_to_none=True)
        if step % max(1, int(cfg.get("log_every", 10))) == 0 or step == steps:
            print(f"[LoRA step {step}/{steps}] loss_v={loss_v.item():.4f} loss_a={loss_a.item():.4f}", flush=True)

    out_dir.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(str(out_dir / "peft"))
    comfy_out = export_comfyui_lora(
        get_peft_model_state_dict(model),
        out_dir / f"{cfg.get('name', 'everworld_omni_lora')}_comfyui.safetensors",
        alpha=alpha,
    )
    print(f"[DONE] Saved PEFT adapter to {out_dir / 'peft'} and ComfyUI LoRA to {comfy_out}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, required=True, help="YAML or JSON LoRA training config")
    ap.add_argument("--export-only-peft", type=Path, default=None, help="Convert an existing PEFT adapter_model.safetensors to ComfyUI LoRA")
    ap.add_argument("--out-comfy", type=Path, default=None)
    args = ap.parse_args()

    cfg = load_yaml_or_json(args.config)
    if args.export_only_peft:
        from safetensors.torch import load_file

        sd = load_file(str(args.export_only_peft))
        out = args.out_comfy or args.export_only_peft.with_name("comfyui_lora.safetensors")
        export_comfyui_lora(sd, out, alpha=float(cfg.get("alpha", 16)))
        print(f"[EXPORTED] {out}")
        return
    run_training(cfg)


if __name__ == "__main__":
    main()
