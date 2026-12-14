#!/usr/bin/env bash
# Runs once when the codespace (or its prebuild) is created.
# Installs every tool the labs use, so participants spend no time on setup.
set -euo pipefail
cd "$(dirname "$0")/.."

echo "== 1/5 ffmpeg and fonts (for video editing and captions)"
sudo apt-get update -qq
sudo apt-get install -y -qq ffmpeg fonts-dejavu-core >/dev/null

echo "== 2/5 uv and the Python packages"
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
uv sync --all-groups

echo "== 3/5 Whisper speech-to-text model (used in Lab 2.3)"
uv run python -c "from faster_whisper import WhisperModel; WhisperModel('base', device='cpu', compute_type='int8')"

echo "== 4/5 OpenCode (used in Lab 2.1)"
curl -fsSL https://opencode.ai/install | bash

echo "== 5/5 A sample video in input/ (you can add your own too)"
uv run make_sample.py

echo "== Setup done"
