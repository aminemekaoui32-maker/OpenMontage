#!/bin/bash
# Rebuild from recorded narration parts: media -> mix -> html -> lint -> render -> remux with 192k AAC.
# "fast" skips media prep. Output video stays local (never committed).
set -e; cd "$(dirname "$0")/.."
[ "$1" = fast ] || python3 sante/scripts/prep_media.py
python3 sante/scripts/sfx_mix.py | tail -2
python3 sante/scripts/build_html.py
npx --yes hyperframes lint sante/hyperframes | tail -1
npx hyperframes render sante/hyperframes -o output/_hf.mp4 --fps 30 --crf 17 --sdr -w 3
ffmpeg -y -v error -i output/_hf.mp4 -i output/mix.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 19 -maxrate 9M -bufsize 16M -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart output/sante.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,pix_fmt,bit_rate:format=duration,size -of default=nw=1 output/sante.mp4
