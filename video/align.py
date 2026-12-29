"""Forced alignment (MMS CTC) of the ORIGINAL script words onto a wav. usage: align(wav_path, text) -> [(word,start,end,score)]"""
import re,torch,torchaudio,json,sys,subprocess,numpy as np,uroman
from transformers import AutoModelForCTC,AutoTokenizer
from torchaudio.functional import forced_align,merge_tokens
torch.set_num_threads(4)
R="MahmoudAshraf/mms-300m-1130-forced-aligner"
_m=None
def load():
    global _m,_v,_u
    if _m is None:
        _m=AutoModelForCTC.from_pretrained(R).eval(); _v={k.lower():v for k,v in AutoTokenizer.from_pretrained(R).get_vocab().items()}; _u=uroman.Uroman()
    return _m
def align(wav,text):
    load()
    pcm=subprocess.run(["ffmpeg","-v","error","-i",wav,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout
    x=torch.from_numpy(np.frombuffer(pcm,dtype=np.float32).copy())
    x=(x-x.mean())/(x.std()+1e-7)
    with torch.inference_mode(): lp=torch.log_softmax(_m(x[None]).logits,-1)
    words=text.split(); toks=[];idx=[]
    for i,w in enumerate(words):
        r=re.sub("[^a-z']","",str(_u.romanize_string(w,lcode='ara')).lower())
        for ch in r:
            if ch in _v: toks.append(_v[ch]);idx.append(i)
    al,sc=forced_align(lp,torch.tensor([toks]),blank=0)
    sp=merge_tokens(al[0],sc[0].exp()); assert len(sp)==len(toks),(len(sp),len(toks))
    sec=len(x)/16000/lp.shape[1]; out=[]
    for i,w in enumerate(words):
        s=[sp[k] for k in range(len(sp)) if idx[k]==i]
        if s: out.append([w,round(s[0].start*sec,3),round(s[-1].end*sec,3),round(float(np.mean([z.score for z in s])),2)])
        else: out.append([w,None,None,0])
    return out
if __name__=="__main__":
    sys.path.insert(0,'/home/user/OpenMontage/video'); from script import PARAS
    for a in sys.argv[2:]:
        i=int(a); r=align(f"{sys.argv[1]}/p{i}.wav",PARAS[i]); json.dump(r,open(f"{sys.argv[1]}/p{i}.json","w"),ensure_ascii=False)
        print(i,"mean",np.mean([z[3] for z in r]).round(2)," ".join(f"{w}[{s:.1f}|{c}]" for w,s,e,c in r))
