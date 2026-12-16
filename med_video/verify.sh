#!/usr/bin/env bash
# Probe, loudness and frame checks for the delivery file.
set -euo pipefail
F=$1; D=$(dirname "$F")/frames; mkdir -p "$D"
ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height,r_frame_rate,pix_fmt -of default=nw=1 "$F"
ffprobe -v error -select_streams a:0 -show_entries stream=codec_name,bit_rate,sample_rate -of default=nw=1 "$F"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$F"); echo "duration=$DUR"
ffmpeg -hide_banner -nostats -i "$F" -af ebur128=peak=true -f null - 2>&1 | sed -n '/Summary/,$p' | grep -E "I:|LRA:|Peak:"
for t in 0 3 15 30 45 $(python3 -c "print(round($DUR-0.1,2))"); do
  ffmpeg -y -hide_banner -loglevel error -ss $t -i "$F" -frames:v 1 -q:v 3 "$D/frame_${t}s.jpg"
done
# black / frozen-empty frame detection
ffmpeg -hide_banner -nostats -i "$F" -vf blackdetect=d=0.1:pix_th=0.08 -an -f null - 2>&1 | grep -c black_start | sed 's/^/black segments: /'
ls "$D"
