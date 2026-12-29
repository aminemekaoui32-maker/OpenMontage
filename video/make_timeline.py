"""Forced alignment on output/voice.wav -> output/words.json"""
import os,sys,json
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+"/video")
from script import PARAS; from align import align
import subprocess
off=json.load(open(R+"/video/voice_parts/offsets.json"));words=[]
dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",R+"/output/voice.wav"]))
for i,p in enumerate(PARAS):
    a=max(0,off[i]-.1); b=(off[i+1] if i<8 else dur)
    t=f"/tmp/_seg{i}.wav"; subprocess.run(["ffmpeg","-v","error","-y","-ss",str(a),"-to",str(b),"-i",R+"/output/voice.wav",t]);
    for w,s,e,c in align(t,p): words.append(dict(p=i,w=w,s=round(s+a,3),e=round(e+a,3),c=c))
    os.remove(t)
json.dump(words,open(R+"/output/words.json","w"),ensure_ascii=False,indent=0); print(len(words),dur)
