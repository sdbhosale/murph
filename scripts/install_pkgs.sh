#!/usr/bin/env bash
# Idempotent environment setup for the murph pipeline.
# Use as the routine's environment "setup script" (cached ~7 days) AND as the
# SessionStart hook. Fast-paths out when deps + models are already present.
set -uo pipefail
cd "$(dirname "$0")/.." || exit 0

PY=.venv/bin/python
MODEL="models/kokoro-v1.0.int8.onnx"
VOICES="models/voices-v1.0.bin"
BASE="https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0"

# Fast path: deps import cleanly and models exist -> nothing to do.
if [ -x "$PY" ] && [ -f "$MODEL" ] && [ -f "$VOICES" ] && \
   "$PY" -c "import arxiv,bs4,kokoro_onnx,lameenc,feedgen,soundfile,fitz,PIL" 2>/dev/null; then
  echo "murph: environment already set up"
  exit 0
fi

echo "murph: installing dependencies..."
uv venv .venv 2>/dev/null || true
uv pip install --python "$PY" -r requirements.txt || {
  echo "murph: pip install failed" >&2; exit 1; }

mkdir -p models
[ -f "$MODEL" ]  || { echo "murph: downloading TTS model...";  curl -fsSL -o "$MODEL"  "$BASE/kokoro-v1.0.int8.onnx" || echo "murph: model download failed" >&2; }
[ -f "$VOICES" ] || { echo "murph: downloading TTS voices..."; curl -fsSL -o "$VOICES" "$BASE/voices-v1.0.bin"       || echo "murph: voices download failed" >&2; }

echo "murph: setup complete"
