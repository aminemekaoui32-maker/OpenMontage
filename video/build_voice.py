"""Join the paragraph takes -> output/voice_raw.wav ; enhance -> output/voice.wav"""
import subprocess,re,numpy as np,wave,json,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));V=R+"/video/voice_parts/"
GAP=[.45,.40,.45,.50,.40,.45,.45,.45]
SR=24000;out=[];t=0;off=[]
for i in range(9):
    f=f"{V}p{i}.wav"
    e=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",f,"-af","ebur128","-f","null","-"],capture_output=True,text=True).stderr
    I=float(re.findall(r"I:\s+(-[\d.]+) LUFS",e)[-1])
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32).copy()
    a=np.where(np.abs(x)>.004)[0]; s,en=max(0,a[0]-int(.04*SR)),min(len(x),a[-1]+int(.10*SR)); x=x[s:en]   # tight edges
    x*=10**((-20.5-I)/20); n=int(.012*SR); x[:n]*=np.linspace(0,1,n); x[-n*3:]*=np.linspace(1,0,n*3)
    off.append(round(t-s/SR,4)); out.append(x); t+=len(x)/SR
    if i<8: out.append(np.zeros(int(GAP[i]*SR),np.float32)); t+=GAP[i]
y=np.concatenate(out); print("dur",len(y)/SR,"peak",abs(y).max())
w=wave.open(R+"/output/voice_raw.wav","wb");w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes());w.close()
json.dump(off,open(R+"/video/voice_parts/offsets.json","w"))
