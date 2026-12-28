"""Unit tests for 6-step Turbo SDK, ComfyUI single-file packaging, workflows, and LoRA export."""
from __future__ import annotations

import json
from pathlib import Path
import sys
from types import SimpleNamespace

import pytest
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from everworld_omni.pipeline import (
    DEFAULT_REPOS,
    DEFAULT_STEPS,
    TURBO_BASE_KNOTS,
    EverWorldOmniPipeline,
    _bind_turbo_schedule,
)
import convert_to_comfyui as c2c
import train_lora as tl


def test_turbo_defaults_and_schedule_binding():
    assert DEFAULT_REPOS["turbo"] == "EverWorld/EverWorld-Omni-1.0-Turbo"
    assert DEFAULT_STEPS["turbo"] == 6
    assert TURBO_BASE_KNOTS == (1.0, 0.75, 0.50, 0.25, 0.10, 0.04, 0.0)

    recorded = {}

    class DummySched:
        def set_timesteps(self, num_inference_steps=None, device=None, sigmas=None):
            recorded["steps"] = num_inference_steps
            recorded["device"] = device
            recorded["sigmas"] = sigmas

    sched = _bind_turbo_schedule(DummySched())
    sched.set_timesteps(6, device="cpu")
    assert recorded["sigmas"] == list(TURBO_BASE_KNOTS)
    assert recorded["device"] == "cpu"
    # Non-6 step calls pass through verbatim
    sched.set_timesteps(50, device="cpu")
    assert recorded["steps"] == 50 and recorded["sigmas"] is None


def test_comfy_hadamard_convrot_and_fp8_roundtrip():
    h64 = c2c.build_regular_hadamard(64, torch.device("cpu"))
    assert h64.shape == (64, 64)
    # Regular Hadamard is orthogonal & symmetric: H @ H^T == I
    ident = h64 @ h64.T
    assert torch.allclose(ident, torch.eye(64), atol=1e-5)

    torch.manual_seed(0)
    w = torch.randn(32, 256, dtype=torch.bfloat16) * 0.05
    q8, s8, meta8 = c2c.quantize_int8_convrot(w, group_size=256, device=torch.device("cpu"))
    assert q8.dtype == torch.int8 and q8.shape == (32, 256)
    assert s8.dtype == torch.float32 and s8.shape == (32, 1)
    assert json.loads(bytes(meta8.tolist())) == {
        "format": "int8_tensorwise",
        "convrot": True,
        "convrot_groupsize": 256,
    }
    dq8 = c2c.dequantize_int8_convrot_sample(q8, s8, group_size=256, rows=32)
    rel_err8 = (dq8 - w.float()).norm() / w.float().norm()
    assert rel_err8 < 0.02

    qf, sf, metaf = c2c.quantize_fp8_scaled(w, device=torch.device("cpu"))
    assert qf.dtype == torch.float8_e4m3fn and sf.shape == ()
    assert json.loads(bytes(metaf.tolist())) == {"format": "float8_e4m3fn"}
    dqf = qf.float() * sf.float()
    rel_errf = (dqf - w.float()).norm() / w.float().norm()
    assert rel_errf < 0.08


def test_comfy_qkv_and_swiglu_roundtrip():
    # Native [56, 3, 128, 8] -> ComfyUI [3, 56, 128, 8]
    torch.manual_seed(1)
    nat_qkv = torch.randn(56 * 3 * 128, 8, dtype=torch.bfloat16)
    comfy_qkv = c2c.native_qkv_to_comfy(nat_qkv)
    # Must match splitting native into Q/K/V then concatenating
    h = nat_qkv.view(56, 3, 128, 8)
    expected = torch.cat([h[:, 0].reshape(-1, 8), h[:, 1].reshape(-1, 8), h[:, 2].reshape(-1, 8)], dim=0)
    assert torch.equal(comfy_qkv, expected)


def test_adaln_curve_basis_and_pruned_metadata():
    torch.manual_seed(7)
    te = {
        "time_embedder.proj_in.weight": torch.randn(64, 256) * 0.02,
        "time_embedder.proj_in.bias": torch.randn(64) * 0.01,
        "time_embedder.proj_out.weight": torch.randn(32, 64) * 0.02,
        "time_embedder.proj_out.bias": torch.randn(32) * 0.01,
    }
    table, basis_vh, rel_l2 = c2c.compute_adaln_curve_basis(te, grid=1025, rank=12)
    assert table.shape == (1025, 12) and table.dtype == torch.float32
    assert basis_vh.shape == (12, 32) and basis_vh.dtype == torch.float32
    assert rel_l2 < 1e-4

    # Verify projected adaln linear matches unpruned forward pass at off-grid timesteps
    w_adaln = torch.randn(48, 32) * 0.05
    w_pruned = w_adaln @ basis_vh.T
    t_off = torch.tensor([0.073, 0.314, 0.888], dtype=torch.float32)
    e_true = c2c.evaluate_minimax_time_embedder(
        t_off,
        te["time_embedder.proj_in.weight"],
        te["time_embedder.proj_in.bias"],
        te["time_embedder.proj_out.weight"],
        te["time_embedder.proj_out.bias"],
    )
    y_true = e_true @ w_adaln.T
    pos = t_off * (1025 - 1)
    i0 = pos.floor().long()
    coords = torch.lerp(table[i0], table[i0 + 1], (pos - i0.float())[:, None])
    y_pruned = coords @ w_pruned.T
    assert (y_pruned - y_true).norm() / y_true.norm() < 1e-4

    meta = c2c.build_comfy_metadata(prune_adaln=True, adaln_grid=1025, adaln_rank=12)
    tr_cfg = json.loads(meta["config"])["transformer"]
    assert tr_cfg["time_embed_dim"] == 12
    assert tr_cfg["adaln_curve_grid"] == 1025
    assert c2c._quant_group_size("blocks.0.adaln_proj.linear.weight", prune_adaln=True) is None
    assert c2c._quant_group_size("blocks.0.adaln_proj.linear.weight", prune_adaln=False) == 64
    assert c2c._quant_group_size("blocks.0.attn.qkv_proj.weight", prune_adaln=True) == 256


def test_five_comfyui_workflows_valid_and_unified():
    wf_dir = ROOT / "comfyui/workflows"
    expected_files = {
        "everworld_omni_t2va.json": "FL2VA",
        "everworld_omni_i2va.json": "FL2VA",
        "everworld_omni_fl2va.json": "FL2VA",
        "everworld_omni_ref2va.json": "Ref2VA",
        "everworld_omni_compose2va.json": "FL2VA+Ref2VA",
    }
    loaded_unets = set()
    for fname, expected_slot in expected_files.items():
        path = wf_dir / fname
        assert path.is_file(), f"Missing workflow {fname}"
        wf = json.loads(path.read_text(encoding="utf-8"))
        meta = wf["extra"]["everworld_omni"]
        assert meta["replaced_h3_slot"] == expected_slot
        nodes = list(wf.get("nodes", []))
        for sg in wf.get("definitions", {}).get("subgraphs", []):
            nodes.extend(sg.get("nodes", []))
        unets = [n["widgets_values"][0] for n in nodes if n.get("type") == "UNETLoader"]
        assert len(unets) == 1
        assert unets[0] == "everworld_omni_1.0_turbo_pruned_int8_convrot.safetensors"
        loaded_unets.add(unets[0])
        # External Turbo LoRA toggle must default OFF when using Omni Turbo natively
        for n in nodes:
            if n.get("type") == "PrimitiveBoolean" and "Turbo" in str(n.get("title", "")):
                assert n["widgets_values"][0] is False
    # All 5 workflows load the exact same single pruned unified Omni file!
    assert len(loaded_unets) == 1


def test_comfyui_lora_export_and_starter_configs(tmp_path):
    cfg_dir = ROOT / "configs/lora_examples"
    configs = sorted(cfg_dir.glob("*.yaml"))
    assert len(configs) == 3
    for cp in configs:
        cfg = tl.load_yaml_or_json(cp)
        assert cfg["video_shift"] == 12.0 and cfg["audio_shift"] == 3.0
        assert cfg["rank"] >= 8 and cfg["model_id"].startswith("EverWorld/EverWorld-Omni-1.0")

    # Verify PEFT -> ComfyUI LoRA QKV & SwiGLU packing on synthetic tensors
    r, d_in, d_q, d_ff = 4, 16, 24, 32
    peft_sd = {
        "base_model.model.transformer_blocks.0.attn.to_q.lora_A.weight": torch.randn(r, d_in),
        "base_model.model.transformer_blocks.0.attn.to_q.lora_B.weight": torch.randn(d_q, r),
        "base_model.model.transformer_blocks.0.attn.to_k.lora_A.weight": torch.randn(r, d_in),
        "base_model.model.transformer_blocks.0.attn.to_k.lora_B.weight": torch.randn(d_q, r),
        "base_model.model.transformer_blocks.0.attn.to_v.lora_A.weight": torch.randn(r, d_in),
        "base_model.model.transformer_blocks.0.attn.to_v.lora_B.weight": torch.randn(d_q, r),
        "base_model.model.transformer_blocks.0.attn.to_out.0.lora_A.weight": torch.randn(r, d_q),
        "base_model.model.transformer_blocks.0.attn.to_out.0.lora_B.weight": torch.randn(d_in, r),
        "base_model.model.transformer_blocks.0.ff.net.0.proj.lora_A.weight": torch.randn(r, d_in),
        "base_model.model.transformer_blocks.0.ff.net.0.proj.lora_B.weight": torch.randn(2 * d_ff, r),
        "base_model.model.transformer_blocks.0.ff.net.2.lora_A.weight": torch.randn(r, d_ff),
        "base_model.model.transformer_blocks.0.ff.net.2.lora_B.weight": torch.randn(d_in, r),
    }
    out = tl.export_comfyui_lora(peft_sd, tmp_path / "test_lora.safetensors", alpha=16.0)
    assert out.is_file()
    from safetensors import safe_open
    with safe_open(str(out), framework="pt", device="cpu") as sf:
        keys = set(sf.keys())
        assert "diffusion_model.blocks.0.attn.qkv_proj.lora_down.weight" in keys
        assert sf.get_tensor("diffusion_model.blocks.0.attn.qkv_proj.lora_down.weight").shape == (3 * r, d_in)
        assert sf.get_tensor("diffusion_model.blocks.0.attn.qkv_proj.lora_up.weight").shape == (3 * d_q, 3 * r)
        # Verify SwiGLU up/gate swap
        orig_b = peft_sd["base_model.model.transformer_blocks.0.ff.net.0.proj.lora_B.weight"].to(torch.bfloat16)
        b_half, a_half = orig_b.chunk(2, dim=0)
        assert torch.equal(
            sf.get_tensor("diffusion_model.blocks.0.mlp.fc1.lora_up.weight"),
            torch.cat([a_half, b_half], dim=0),
        )
