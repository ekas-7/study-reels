#!/bin/sh
# Installs what the reels need, once. Safe to run again.
set -e
cd "$(dirname "$0")"
if [ "$1" = "--upscaler" ]; then  # Optional, 52 MB: only for tools/enlarge_sheet.py.
  tmp=$(mktemp -d); mkdir -p work/.tools
  curl -fL -o "$tmp/e.zip" https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesrgan-ncnn-vulkan-20220424-macos.zip
  echo "e0ad05580abfeb25f8d8fb55aaf7bedf552c375b5b4d9bd3c8d59764d2cc333a  $tmp/e.zip" | shasum -a 256 -c -
  unzip -qo "$tmp/e.zip" -d "$tmp"; cp -R "$tmp/realesrgan-ncnn-vulkan" "$tmp/models" work/.tools/
  chmod u+x work/.tools/realesrgan-ncnn-vulkan; rm -r "$tmp"; echo "Real-ESRGAN is ready."; exit 0
fi
command -v uv >/dev/null || { echo "Install uv first: brew install uv"; exit 1; }
command -v ffmpeg >/dev/null || { echo "Install ffmpeg first: brew install ffmpeg"; exit 1; }
[ -x .venv/bin/python ] || uv venv -q --python 3.12 .venv
.venv/bin/python -c "import pymupdf, numpy, yaml, PIL" 2>/dev/null || uv pip install --python .venv/bin/python pymupdf numpy pyyaml pillow
# The voice: reuse the Waifu Desk app's Kokoro if it is on this Mac, else make our own (about 1.3 GB).
if [ ! -x "$HOME/.claude/annie-desktop/tts/.venv-mlx/bin/python" ] && [ ! -x .venv-voice/bin/python ]; then
  uv venv -q --python 3.12 .venv-voice
  uv pip install --python .venv-voice/bin/python mlx-audio==0.6.10 "misaki[en]==0.9.4" soundfile \
    "en-core-web-sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl"
fi
# These are not installed here, only checked.
[ "$(node -p 'process.versions.node.split(".")[0]' 2>/dev/null || echo 0)" -ge 22 ] || echo "MISSING Node.js 22 or newer: brew install node"
[ -f "$HOME/.claude/skills/hyperframes/scripts/plugin-cli.mjs" ] || echo "MISSING the HyperFrames skill: npx hyperframes skills update"
command -v whisper-cli >/dev/null || echo "MISSING whisper-cli, needed by ./reels verify: brew install whisper-cpp"
[ -f "$HOME/.cache/hyperframes/whisper/models/ggml-small.en.bin" ] || echo "MISSING the whisper small.en model, needed by ./reels verify: see docs/SETUP.md"
echo "Done. Anything marked MISSING above still needs installing."
