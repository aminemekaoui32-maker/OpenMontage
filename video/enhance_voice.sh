# usage: enh.sh in out  : gentle studio chain (tuned: Gemini audio is already clean)
AF="afftdn=nr=${NR:-4}:nf=-50,highpass=f=70,equalizer=f=300:t=q:w=1.2:g=-1.5,equalizer=f=130:t=q:w=1:g=1.5,equalizer=f=4000:t=q:w=1.5:g=1.5,highshelf=f=9000:g=1.5,deesser=i=0.3,acompressor=threshold=-20dB:ratio=2.5:attack=10:release=120:makeup=2,alimiter=limit=0.95:level=0"
M=$(ffmpeg -hide_banner -nostats -i "$1" -af "$AF,loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$M" | grep "\"$1\"" | sed 's/.*: "\(.*\)".*/\1/'; }
ffmpeg -v error -y -i "$1" -af "aresample=48000,$AF,loudnorm=I=-16:TP=-1.5:LRA=9:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=48000" -ar 48000 -ac 1 -c:a pcm_s24le "$2"
echo "$M" | tr -d '\n'; echo
