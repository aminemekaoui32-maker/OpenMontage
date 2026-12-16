#!/usr/bin/env bash
# Mux the HyperFrames render with the exact final mix: H.264 yuv420p, AAC 192k, faststart.
set -euo pipefail
VID=$1; MIX=$2; OUT=$3
ffmpeg -y -hide_banner -loglevel error -i "$VID" -i "$MIX" -map 0:v:0 -map 1:a:0 \
  -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -r 30 -profile:v high \
  -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "$OUT"
