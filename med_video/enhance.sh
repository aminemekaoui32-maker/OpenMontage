#!/usr/bin/env bash
# Studio-mic enhance chain. Usage: enhance.sh in.wav out.wav [nr]
set -euo pipefail
IN=$1; OUT=$2; NR=${3:-12}
CHAIN="aresample=48000,afftdn=nr=${NR}:nf=-30,highpass=f=75,equalizer=f=300:t=q:w=1.2:g=-2.5,equalizer=f=130:t=q:w=1:g=1.5,equalizer=f=4000:t=q:w=1.5:g=2.5,highshelf=f=10000:g=1.5,deesser=i=0.4,acompressor=threshold=-20dB:ratio=3:attack=10:release=120:makeup=3,alimiter=limit=0.95"
# two-pass loudnorm
J=$(ffmpeg -hide_banner -nostats -i "$IN" -af "$CHAIN,loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$J" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -y -hide_banner -loglevel error -i "$IN" -af "$CHAIN,loudnorm=I=-16:TP=-1.5:LRA=9:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=48000" -ar 48000 -c:a pcm_s16le "$OUT"
