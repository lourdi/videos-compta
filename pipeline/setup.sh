#!/bin/bash
# Installe voix (Piper FR via sherpa-onnx 1.x) et dépendances. Idempotent.
set -e
D="${PIPE_HOME:-$HOME/pipe}"; mkdir -p "$D/models"
pip install --quiet --break-system-packages --target "$D/pylib" "sherpa-onnx<2.0" numpy 2>&1 | tail -1
pip install --quiet --break-system-packages pillow 2>&1 | tail -1
if [ ! -f "$D/models/vits-piper-fr_FR-siwis-medium/tokens.txt" ]; then
  curl -sL -o "$D/m.tar.bz2" https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-fr_FR-siwis-medium.tar.bz2
  tar -xjf "$D/m.tar.bz2" -C "$D/models" && rm "$D/m.tar.bz2"
fi
if [ ! -f "$D/models/vits-piper-ar_JO-kareem-medium/tokens.txt" ]; then
  curl -sL -o "$D/a.tar.bz2" https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-ar_JO-kareem-medium.tar.bz2
  tar -xjf "$D/a.tar.bz2" -C "$D/models" && rm "$D/a.tar.bz2"
fi
which ffmpeg >/dev/null || { echo "ffmpeg manquant"; exit 1; }
echo "OK $D"
