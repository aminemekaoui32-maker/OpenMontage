"""CTC forced alignment (MMS_FA) of the ORIGINAL script words against each narration part -> word times."""
import sys,json,pathlib,re,wave,numpy as np,torch
from torchaudio.pipelines import MMS_FA as B
import torchaudio.functional as F
sys.path.insert(0,str(pathlib.Path(__file__).parent)); from tts import T,R
torch.set_num_threads(4)
M=dict(zip('ابتثجحخدذرزسشصضطظعغفقكلمنهويىةءأإآؤئ',['a','b','t','th','j','h','kh','d','d','r','z','s','ch','s','d','t','d',"'",'gh','f','q','k','l','m','n','h','w','y','a','a',"'",'a','i','a',"w","y"]))
# how digits are spoken in Darija/Arabic
NUM={'2025':'alfayn w khamsa w achrin','528':'khamsmya w tmanya w achrin','33.22':'tlata w tlatin fasila tnayn w achrin','400':'arbamyat'}
def rom(w):
    k=w.strip('،؟.:…'); 
    if k in NUM: return NUM[k].replace(' ','')
    return ''.join(M.get(c,'') for c in w)
def load(p):
    w=wave.open(str(p)); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype('f4')/32768; sr=w.getframerate()
    n=int(len(a)*16000/sr); return torch.tensor(np.interp(np.arange(n)*sr/16000,np.arange(len(a)),a),dtype=torch.float32)[None],len(a)/sr
if __name__=='__main__':
    model=B.get_model(); D=B.get_dict(); out=[]
    for i,t in enumerate(T):
        x,dur=load(R/f'kanz/voice_parts/p{i}.wav'); words=t.split(); ids=[[D[c] for c in rom(w) if c in D] for w in words]
        x=(x-x.mean())/x.std()
        with torch.inference_mode(): e,_=model(x)
        e=torch.log_softmax(e,-1); star=torch.zeros(1,e.shape[1],1) if e.shape[-1]==28 else None
        flat=[a for w in ids for a in w]; al,sc=F.forced_align(e,torch.tensor([flat])); sp=F.merge_tokens(al[0],sc[0].exp()); r=dur/e.shape[1]; k=0; o=[]
        for w,d in zip(words,ids):
            s=sp[k:k+len(d)];k+=len(d); o.append(dict(w=w,s=round(s[0].start*r,3),e=round(s[-1].end*r,3),p=round(float(sum(a.score*(a.end-a.start) for a in s)/sum(a.end-a.start for a in s)),2)))
        out.append(dict(part=i,dur=dur,words=o)); print(i,round(dur,2),'mean score',round(np.mean([a['p'] for a in o]),2),'low',[(a['w'],a['s'],a['p']) for a in o if a['p']<.25],flush=True)
    json.dump(out,open(R/'kanz/align_parts.json','w'),ensure_ascii=False,indent=0)
