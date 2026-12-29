#!/bin/bash
# final mix: voice + owner's music (ducked) + sfx -> two-pass loudnorm -14 LUFS / -1.5 dBTP
cd "$(dirname "$0")/.."; D=165.3; F=assets/sfx; O=video/hyperframes/assets/mix.wav
G="[1:a]atrim=0:$D,volume=${MV:--17}dB,afade=t=in:d=1,afade=t=out:st=163.3:d=2,aresample=48000[m];\
[0:a]aresample=48000,apad=whole_dur=$D,aformat=channel_layouts=stereo,asplit=2[v][k];[m][k]sidechaincompress=threshold=0.03:ratio=3:attack=25:release=450:makeup=1[md];\
[2:a]atrim=0:3.6,highpass=f=120,volume=0dB,afade=t=out:st=2.4:d=1.2[w];\
[3:a]volume=-9dB,adelay=85550:all=1[wh];[4:a]atrim=0:3,volume=-9dB,afade=t=out:st=1.6:d=1.4,adelay=110100:all=1[im];\
[5:a]volume=-13dB,asplit=6[a1][a2][a3][a4][a5][a6];[a1]adelay=31600:all=1[p1];[a2]adelay=61350:all=1[p2];[a3]adelay=73320:all=1[p3];[a4]adelay=97260:all=1[p4];[a5]adelay=120000:all=1[p5];[a6]adelay=133900:all=1[p6];"
I="-i output/voice.wav -i assets/music/my_music.mp3 -i $F/water_pour.mp3 -i $F/whoosh.mp3 -i $F/impact.mp3 -i $F/pop.mp3"
if [ "$1" = stem ]; then ffmpeg -v error -y $I -filter_complex "$G[v]anullsink;[w][wh][im][p1][p2][p3][p4][p5][p6]amix=inputs=9:normalize=0,anullsink;[md]anull[o]" -map "[o]" -t $D $2; exit; fi
G="$G[v][md][w][wh][im][p1][p2][p3][p4][p5][p6]amix=inputs=11:normalize=0:duration=longest,atrim=0:$D"
M=$(ffmpeg -hide_banner -nostats $I -filter_complex "$G,loudnorm=I=-14:TP=-1.8:LRA=9:print_format=json[o]" -map "[o]" -f null - 2>&1 | sed -n '/^{/,/^}/p'); g(){ echo "$M" | grep "\"$1\"" | sed 's/.*: "\(.*\)".*/\1/'; }
ffmpeg -v error -y $I -filter_complex "$G,volume=2dB,alimiter=limit=0.78:level=0:attack=4:release=60:latency=1,loudnorm=I=-14:TP=-1.8:LRA=9,aresample=48000[o]" -map "[o]" -ar 48000 -c:a pcm_s16le $O
echo "$M" | tr -d '\n'; ffmpeg -hide_banner -nostats -i $O -af ebur128=peak=true -f null - 2>&1 | grep -E '^ +(I|LRA|Peak):'
