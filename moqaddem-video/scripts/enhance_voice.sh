#!/usr/bin/env bash
# Studio-style enhance of voice_raw.wav -> output/voice_clean.wav (works on a copy; raw untouched)
set -euo pipefail; cd "$(dirname "$0")/../output"
cp voice_raw.wav /tmp/voice_work.wav
# ArabyVoice TTS is digitally clean (noise floor -inf), so denoise is kept very light (nr=6, nf=-50) to avoid metallic artifacts.
PRE="aresample=48000,volume=-3dB,afftdn=nr=6:nf=-50,highpass=f=75,equalizer=f=300:t=q:w=1.2:g=-2.5,equalizer=f=130:t=q:w=1:g=1.5,equalizer=f=4000:t=q:w=1.5:g=2.5,highshelf=f=10000:g=1.5,deesser=i=0.4,acompressor=threshold=-20dB:ratio=3:attack=10:release=120:makeup=3,alimiter=limit=0.95:level=false"
M=$(ffmpeg -hide_banner -i /tmp/voice_work.wav -af "$PRE,loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$M" | python3 -c "import sys,json;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -hide_banner -y -loglevel error -i /tmp/voice_work.wav -af "$PRE,loudnorm=I=-16:TP=-1.5:LRA=9:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=48000" -c:a pcm_s16le voice_enhanced.wav
