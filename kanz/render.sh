#!/bin/bash
# Full rebuild: media -> html -> lint -> render -> remux with 192k AAC. Pass "fast" to skip media prep.
set -e; cd "$(dirname "$0")/.."
[ "$1" = fast ] || python3 kanz/scripts/prep_media.py
python3 kanz/scripts/build_html.py
npx --yes hyperframes lint kanz/hyperframes | tail -1
npx hyperframes render kanz/hyperframes -o output/_hf.mp4 --fps 30 --crf 18 --sdr -w 3
ffmpeg -y -v error -i output/_hf.mp4 -i output/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart output/kanz.mp4
rm output/_hf.mp4; ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,pix_fmt,bit_rate:format=duration,size -of default=nw=1 output/kanz.mp4
