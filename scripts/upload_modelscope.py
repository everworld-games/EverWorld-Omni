#!/usr/bin/env python3
"""Prepare and upload EverWorld-Omni-1.0 packages (Base, Turbo, ComfyUI single-files) to ModelScope.

Usage:
  export MODELSCOPE_API_TOKEN="<your-token>"
  python scripts/upload_modelscope.py --org EverWorld --base-dir /path/to/EverWorld-Omni-1.0 \
      --turbo-dir /path/to/EverWorld-Omni-1.0-Turbo --comfy-dir /path/to/comfyui_weights

Pass --dry-run to validate local package inventories and zero-leakage before uploading.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import sys
from typing import List, Tuple

LEAK_PATTERNS = re.compile(
    r"sk-[A-Za-z0-9]{20}|AIza[A-Za-z0-9_-]{20}|ghp_[A-Za-z0-9]{20}|github_pat_[A-Za-z0-9_]{20}|hf_[A-Za-z0-9]{20}",
)


def audit_clean(root: Path) -> List[str]:
    issues: List[str] = []
    for p in sorted(root.rglob("*")):
        if not p.is_file() or p.suffix.lower() in {".safetensors", ".mp4", ".png", ".jpg", ".webp", ".bin"}:
            continue
        text = p.read_text(encoding="utf-8", errors="ignore")
        for idx, line in enumerate(text.splitlines(), 1):
            if LEAK_PATTERNS.search(line):
                issues.append(f"{p.relative_to(root)}:{idx}: {line.strip()[:100]}")
    return issues


def collect_plan(args: argparse.Namespace) -> List[Tuple[str, Path]]:
    jobs: List[Tuple[str, Path]] = []
    if args.base_dir:
        jobs.append((f"{args.org}/EverWorld-Omni-1.0", args.base_dir))
    if args.turbo_dir:
        jobs.append((f"{args.org}/EverWorld-Omni-1.0-Turbo", args.turbo_dir))
    if args.comfy_dir:
        jobs.append((f"{args.org}/EverWorld-Omni-1.0-ComfyUI", args.comfy_dir))
    if not jobs:
        raise SystemExit("Provide at least one of --base-dir, --turbo-dir, or --comfy-dir.")
    return jobs


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--org", default="EverWorld", help="ModelScope organization/namespace")
    ap.add_argument("--base-dir", type=Path, default=None, help="Local Diffusers Base package directory")
    ap.add_argument("--turbo-dir", type=Path, default=None, help="Local Diffusers 6-step Turbo package directory")
    ap.add_argument("--comfy-dir", type=Path, default=None, help="Local ComfyUI single-file + workflows directory")
    ap.add_argument("--visibility", choices=["public", "private"], default="public")
    ap.add_argument("--commit-message", default="Upload EverWorld-Omni-1.0 release weights")
    ap.add_argument("--dry-run", action="store_true", help="Verify files and zero-leakage without uploading")
    args = ap.parse_args()

    jobs = collect_plan(args)
    for repo_id, folder in jobs:
        if not folder.is_dir():
            raise SystemExit(f"Directory not found: {folder}")
        files = [p for p in folder.rglob("*") if p.is_file() and ".git" not in p.parts]
        total_bytes = sum(p.stat().st_size for p in files)
        leaks = audit_clean(folder)
        if leaks:
            raise SystemExit(f"Cleanliness audit FAILED for {folder}:\n" + "\n".join(leaks[:10]))
        print(f"[AUDIT OK] {repo_id} <- {folder.name} | {len(files)} files | {total_bytes / (1024**3):.2f} GiB")

    if args.dry_run:
        print("[DRY-RUN] All packages passed audit. Set MODELSCOPE_API_TOKEN and omit --dry-run to publish.")
        return

    token = os.environ.get("MODELSCOPE_API_TOKEN")
    if not token:
        raise SystemExit("MODELSCOPE_API_TOKEN is not set. Export your ModelScope access token and retry.")

    try:
        from modelscope.hub.api import HubApi
        from modelscope.hub.constants import ModelVisibility
    except ImportError as exc:
        raise SystemExit("Install modelscope first: python -m pip install modelscope") from exc

    api = HubApi()
    api.login(token)
    vis = ModelVisibility.PUBLIC if args.visibility == "public" else ModelVisibility.PRIVATE

    for repo_id, folder in jobs:
        print(f"[UPLOAD] Creating/updating {repo_id} ({args.visibility}) ...", flush=True)
        try:
            api.create_model(model_id=repo_id, visibility=vis, license="Other")
        except Exception as exc:
            print(f"  (repo may already exist: {exc})", flush=True)
        api.upload_folder(
            repo_id=repo_id,
            folder_path=str(folder),
            commit_message=args.commit_message,
            ignore_patterns=[".git/*", "__pycache__/*", "*.tmp"],
        )
        print(f"[DONE] https://modelscope.cn/models/{repo_id}", flush=True)


if __name__ == "__main__":
    main()
