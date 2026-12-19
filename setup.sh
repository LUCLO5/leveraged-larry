#!/usr/bin/env bash
# One-time setup: Python packages, the Kokoro voice model, and the Poppins font.
# Also needs ffmpeg and the cairo library (macOS: brew install ffmpeg cairo; Ubuntu: apt install ffmpeg libcairo2).
set -euo pipefail
cd "$(dirname "$0")"
pip install -r requirements.txt
mkdir -p models
base=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
[ -f models/kokoro-v1.0.onnx ] || curl -L -o models/kokoro-v1.0.onnx $base/kokoro-v1.0.onnx
[ -f models/voices-v1.0.bin ]  || curl -L -o models/voices-v1.0.bin  $base/voices-v1.0.bin
fontdir="${HOME}/.fonts"; [ "$(uname)" = "Darwin" ] && fontdir="${HOME}/Library/Fonts"
mkdir -p "$fontdir"
for w in Bold Regular; do
  [ -f "$fontdir/Poppins-$w.ttf" ] || curl -L -o "$fontdir/Poppins-$w.ttf" "https://github.com/google/fonts/raw/main/ofl/poppins/Poppins-$w.ttf"
done
command -v fc-cache >/dev/null && fc-cache -f >/dev/null || true
echo "Setup done. Try: cd studio && python3 make.py ep1"
