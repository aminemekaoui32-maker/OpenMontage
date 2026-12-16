#!/usr/bin/env bash
# Music bed + SFX + voice -> output/final_mix.wav (-14 LUFS, TP -1.5 dB). Times come from output/timeline.json word times.
set -euo pipefail; cd "$(dirname "$0")/.."
D=51.94   # video length = voice (51.44) + 0.5 s
# 1) music bed: "Thriller Ambient" (CC0) from 20 s + a soft 100 BPM pulse (sine thump + filtered tick) synthesized here
ffmpeg -v error -y -ss 20 -t $D -i assets/music/thriller_ambient_src.mp3 -ac 2 -ar 48000 /tmp/amb.wav
ffmpeg -v error -y -f lavfi -i "aevalsrc='0.9*sin(2*PI*52*t)*exp(-mod(t,0.6)*16)+0.25*sin(2*PI*1800*t)*exp(-mod(t+0.3,0.6)*90)':s=48000:d=$D" \
  -af "lowpass=f=2500,volume=0.5" -ac 2 /tmp/pulse.wav
ffmpeg -v error -y -i /tmp/amb.wav -i /tmp/pulse.wav -filter_complex "[0]volume=1.0[a];[1]volume=0.22,afade=t=in:st=0:d=3[b];[a][b]amix=2:normalize=0,loudnorm=I=-20:TP=-3:LRA=11" -ar 48000 assets/music/music_bed.wav
# 2) mix
S=assets/sfx
ffmpeg -v error -y \
 -i output/voice_clean.wav -i assets/music/music_bed.wav \
 -i $S/cash.wav -i $S/stamp.wav -i $S/stamp.wav -i $S/riser.wav -i $S/gavel.wav -i $S/notification.wav \
 -i $S/whoosh.wav -i $S/whoosh.wav -i $S/whoosh.wav -i $S/whoosh.wav -i $S/whoosh.wav -i $S/whoosh.wav -i $S/paper.wav -i $S/paper.wav -i $S/stamp.wav \
 -filter_complex "
 [0]aresample=48000,pan=stereo|c0=c0|c1=c0,apad=whole_dur=$D,asplit=2[v][key];
 [1]atrim=0:$D,volume=${MUSIC_DB:--13}dB,afade=t=in:st=0:d=1,afade=t=out:st=$(python3 -c "print($D-2)"):d=2[m0];
 [m0][key]sidechaincompress=threshold=0.04:ratio=5:attack=25:release=350:makeup=1[m];
 [2]adelay=1450|1450,volume=-11dB[cash];
 [3]adelay=11400|11400,volume=-9dB[st1];
 [4]adelay=33690|33690,volume=-6dB[st2];
 [5]adelay=26130|26130,volume=-12dB[ris];
 [6]adelay=36850|36850,volume=-8dB[gav];
 [7]adelay=49700|49700,volume=-9dB[ntf];
 [8]adelay=6250|6250,volume=-15dB[w1];
 [9]adelay=15780|15780,volume=-15dB[w2];
 [10]adelay=23700|23700,volume=-15dB[w3];
 [11]adelay=38150|38150,volume=-15dB[w4];
 [12]adelay=41850|41850,volume=-15dB[w5];
 [13]adelay=47550|47550,volume=-15dB[w6];
 [14]adelay=1880|1880,volume=-16dB[p1];
 [15]adelay=20850|20850,volume=-16dB[p2];
 [16]adelay=36900|36900,volume=-9dB[st3];
 [v][m][cash][st1][st2][ris][gav][ntf][w1][w2][w3][w4][w5][w6][p1][p2][st3]amix=inputs=17:normalize=0:duration=first,atrim=0:$D[mix]" \
 -map "[mix]" -ar 48000 /tmp/premix.wav
M=$(ffmpeg -hide_banner -i /tmp/premix.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$M" | python3 -c "import sys,json;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -i /tmp/premix.wav -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=48000" -c:a pcm_s16le output/final_mix.wav
ffmpeg -hide_banner -i output/final_mix.wav -af ebur128=peak=true -f null - 2>&1 | grep -A14 Summary | grep -E " I:|LRA:|Peak:"
