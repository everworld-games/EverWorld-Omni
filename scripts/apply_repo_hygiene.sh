#!/usr/bin/env bash
# Apply GitHub repository hygiene settings (homepage, Discussions, topics) for everworld-games/EverWorld-Omni.
# Requires a GitHub token with Administration: Write permission in GITHUB_TOKEN.
set -euo pipefail

: "${GITHUB_TOKEN:?Set GITHUB_TOKEN with Administration: Write scope before running.}"
REPO="${GITHUB_REPO:-everworld-games/EverWorld-Omni}"

echo "1/2 Setting homepage + enabling Discussions on $REPO ..."
curl -fsSL -X PATCH \
  -H "Authorization: Bearer $GITHUB_TOKEN" \
  -H "Accept: application/vnd.github+json" \
  "https://api.github.com/repos/$REPO" \
  -d '{"homepage":"https://everworld.games/omni/","has_discussions":true}' \
  | python3 -c "import sys,json; d=json.load(sys.stdin); print('  OK:', {k:d.get(k) for k in ('full_name','homepage','has_discussions')})"

echo "2/2 Setting expanded repository topics ..."
curl -fsSL -X PUT \
  -H "Authorization: Bearer $GITHUB_TOKEN" \
  -H "Accept: application/vnd.github+json" \
  "https://api.github.com/repos/$REPO/topics" \
  -d '{"names":["audio-video-generation","diffusion-models","multimodal","video-generation","world-model","comfyui","minimax-h3","text-to-video","image-to-video","lip-sync","sglang"]}' \
  | python3 -c "import sys,json; print('  OK topics:', json.load(sys.stdin).get('names'))"
