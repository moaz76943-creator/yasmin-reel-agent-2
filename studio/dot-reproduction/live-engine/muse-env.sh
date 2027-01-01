# Source this in Bash from the inspected live-engine checkout, after muse.py passes.
export LIVE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
export ST="$LIVE/dot-studio-source"
export DOT_CACHE="${DOT_CACHE:-$HOME/.dot-reels-runtime}"
export DOT_DEPS="$DOT_CACHE/deps"
export DOT_CHROMIUM_ARCHIVE="$DOT_CACHE/renderer-runtime-cache/sparticuz-chromium-141.0.0.tgz"
export DOT_CHROMIUM_CACHE="$DOT_CACHE/browser-141"
export DOT_WHISPER_MODEL="$DOT_CACHE/models/whisper-tiny-en"
export DOT_KOKORO_RUNTIME="$DOT_CACHE/kokoro-native-lab"
export PYTHONPATH="$ST:$DOT_DEPS"
export TMPDIR="$DOT_CACHE/tmp"
export HF_HUB_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1
mkdir -p "$TMPDIR"
