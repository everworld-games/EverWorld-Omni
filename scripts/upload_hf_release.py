#!/usr/bin/env python3
"""Upload EverWorld-Omni-1.0 packages (Base, Turbo, ComfyUI single-files, or MultiRef-300 dataset) to Hugging Face.

Usage:
  export HF_TOKEN="<your-hf-write-token>"
  python scripts/upload_hf_release.py --repo-id EverWorld/EverWorld-Omni-1.0-Turbo \
      --local-dir /path/to/hf_omni_1p0_turbo --repo-type model
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import time

from upload_modelscope import audit_clean


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo-id", required=True, help="Target HF repo, e.g. EverWorld/EverWorld-Omni-1.0-Turbo")
    ap.add_argument("--local-dir", type=Path, required=True)
    ap.add_argument("--repo-type", choices=["model", "dataset"], default="model")
    ap.add_argument("--private", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if not args.local_dir.is_dir():
        raise SystemExit(f"Directory not found: {args.local_dir}")
    files = [p for p in args.local_dir.rglob("*") if p.is_file() and ".git" not in p.parts]
    total_bytes = sum(p.stat().st_size for p in files)
    leaks = audit_clean(args.local_dir)
    if leaks:
        raise SystemExit("Cleanliness audit FAILED:\n" + "\n".join(leaks[:10]))
    print(f"[1/4] Local package ready: {len(files)} files, {total_bytes:,} bytes ({total_bytes/(1024**3):.2f} GiB)")

    if args.dry_run:
        print(f"[DRY-RUN] Clean package verified for {args.repo_type} {args.repo_id}.")
        return

    token = os.environ.get("HF_TOKEN") or os.environ.get("HUGGING_FACE_HUB_TOKEN")
    if not token:
        raise SystemExit("Set HF_TOKEN before uploading.")

    from huggingface_hub import HfApi

    api = HfApi(token=token)
    api.create_repo(repo_id=args.repo_id, repo_type=args.repo_type, private=args.private, exist_ok=True)
    print(f"[2/4] Repo ready: https://huggingface.co/{'datasets/' if args.repo_type=='dataset' else ''}{args.repo_id}")

    t0 = time.time()
    api.upload_large_folder(
        repo_id=args.repo_id,
        repo_type=args.repo_type,
        folder_path=str(args.local_dir),
        ignore_patterns=[".git/*", "__pycache__/*", "*.tmp"],
    )
    print(f"[3/4] upload_large_folder completed in {time.time()-t0:.1f}s")

    remote = {
        item.path: item.size
        for item in api.list_repo_tree(repo_id=args.repo_id, repo_type=args.repo_type, recursive=True)
        if getattr(item, "size", None) is not None
    }
    matched = 0
    for p in files:
        rel = p.relative_to(args.local_dir).as_posix()
        if remote.get(rel) != p.stat().st_size:
            raise AssertionError(f"Remote size mismatch for {rel}: local={p.stat().st_size} remote={remote.get(rel)}")
        matched += 1
    print(f"[4/4] Remote verification PASSED: {matched}/{len(files)} files match exact byte sizes ({total_bytes:,} bytes)")


if __name__ == "__main__":
    main()
