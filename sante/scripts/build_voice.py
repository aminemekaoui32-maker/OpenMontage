"""Join parts -> output/voice_raw.wav, enhance -> output/voice.wav, and write part offsets."""
import numpy as np,wave,subprocess,json,re,pathlib,sys
R=pathlib.Path(__file__).resolve().parents[2]; GAP=.42
def rd(p):
    w=wave.open(str(p));return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype('f4'),w.getframerate()
def wr(p,a,sr):
    w=wave.open(str(p),'wb');w.setparams((1,2,sr,0,'NONE',''));w.writeframes(np.clip(a,-32768,32767).astype(np.int16).tobytes());w.close()
def lufs(p):
    e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(p),'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1])
raw=[];lev=[];off=[];t=0
for i in range(9):
    p=R/f'sante/voice_parts/p{i}.wav';a,sr=rd(p);h=int(.02*sr)
    env=np.sqrt(np.convolve(a**2,np.ones(h)/h,'same'));idx=np.where(env>120)[0]
    s=max(0,idx[0]-int(.06*sr));e=min(len(a),idx[-1]+int(.14*sr));b=a[s:e].copy()
    f=int(.012*sr);b[:f]*=np.linspace(0,1,f);b[-f:]*=np.linspace(1,0,f)
    off.append(dict(part=i,offset=round(t-s/sr,4),start=round(t,3),dur=round(len(b)/sr,3)))
    g=10**((-21-lufs(p))/20); pad=np.zeros(int(GAP*sr) if i<8 else int(.1*sr))
    raw+=[b,pad];lev+=[b*g,pad];t+=(len(b)+len(pad))/sr
O=R/'output';wr(O/'voice_raw.wav',np.concatenate(raw),sr);tmp=O/'_lev.wav';wr(tmp,np.concatenate(lev),sr)
json.dump(off,open(R/'sante/parts_offsets.json','w'),indent=1)
C=("afftdn=nr=4:nf=-50,highpass=f=75,equalizer=f=300:t=q:w=1.2:g=-2,equalizer=f=130:t=q:w=1:g=1.5,equalizer=f=4000:t=q:w=1.5:g=1.5,"
"highshelf=f=10000:g=1.5,deesser=i=0.3,acompressor=threshold=-20dB:ratio=2.5:attack=10:release=120:makeup=2,alimiter=limit=0.95:level=0")
L="loudnorm=I=-16:TP=-1.5:LRA=9"
e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(tmp),'-af',f'aresample=48000,{C},{L}:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
m=json.loads(e[e.rindex('{'):e.rindex('}')+1])
subprocess.run(['ffmpeg','-y','-v','error','-i',str(tmp),'-af',f"aresample=48000,{C},{L}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true",'-ar','48000','-c:a','pcm_s16le',str(O/'voice.wav')],check=True)
tmp.unlink();print('dur',round(t,3),m)
def spec(p):
    a,sr=rd(p);n=4096;k=len(a)//n;X=np.abs(np.fft.rfft(a[:k*n].reshape(k,n)*np.hanning(n),axis=1))**2;f=np.fft.rfftfreq(n,1/sr);X=X.mean(0);tot=X.sum()
    r=np.sort(np.sqrt((a[:k*n].reshape(k,n)**2).mean(1)));r=r[r>0]
    return [round(10*np.log10(X[(f>=lo)&(f<hi)].sum()/tot),1) for lo,hi in[(20,75),(75,200),(200,500),(500,2000),(2000,5000),(5000,8000),(8000,12000)]],'peak dB',round(20*np.log10(abs(a).max()/32768),2),'floor dB',round(20*np.log10(r[len(r)//50]/32768),1),'clipped',int((abs(a)>=32766).sum())
for f in('voice_raw.wav','voice.wav'):print(f,lufs(O/f),spec(O/f))
