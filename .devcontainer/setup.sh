#!/usr/bin/env bash
# Runs once when the codespace (or its prebuild) is created.
# Installs every tool the labs use, so participants spend no time on setup.
set -euo pipefail
cd "$(dirname "$0")/.."

# Network steps sometimes time out once. Try them again before giving up.
retry() {
  for n in 1 2 3; do
    "$@" && return 0
    echo "   attempt $n failed, retrying in 10 seconds..."
    sleep 10
  done
  return 1
}
export UV_HTTP_TIMEOUT=120

echo "== 1/5 ffmpeg and fonts (for video editing and captions)"
retry sudo apt-get update -qq
retry sudo apt-get install -y -qq ffmpeg fonts-dejavu-core >/dev/null

echo "== 2/5 uv and the Python packages"
# Install into /usr/local/bin so uv is on PATH for every terminal and for OpenCode.
retry bash -c 'curl -LsSf https://astral.sh/uv/install.sh | sudo env UV_INSTALL_DIR=/usr/local/bin INSTALLER_NO_MODIFY_PATH=1 sh'
if curl -s -o /dev/null -m 15 https://pypi.org/simple/pip/; then
  retry uv sync --all-groups
else
  # Some codespace regions (seen in India, Dec 2026) cannot reach PyPI's servers.
  # Install the same package versions from a PyPI mirror, then put uv.lock back as it was.
  echo "   PyPI is not reachable from here. Using the Aliyun PyPI mirror instead."
  retry uv sync --all-groups --default-index https://mirrors.aliyun.com/pypi/simple/
  git checkout -- uv.lock
fi

echo "== 3/5 Whisper speech-to-text model (used in Lab 2.3)"
retry uv run python -c "from faster_whisper import WhisperModel; WhisperModel('base', device='cpu', compute_type='int8')"

echo "== 4/5 OpenCode (used in Lab 2.1)"
retry bash -c 'curl -fsSL https://opencode.ai/install | bash'
sudo ln -sf "$HOME/.opencode/bin/opencode" /usr/local/bin/opencode

echo "== 5/5 A sample video in input/ (you can add your own too)"
retry uv run make_sample.py

uv --version && opencode --version && ffmpeg -version | head -1
echo "== Setup done"
