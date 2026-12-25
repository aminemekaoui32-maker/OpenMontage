"""Independent sync check: Whisper word times vs timeline.json."""
import json,re,pathlib,statistics as st,difflib
from faster_whisper import WhisperModel
R=pathlib.Path(__file__).resolve().parents[2]
n=lambda s:re.sub(r'[^\w]','',re.sub('[ًٌٍَُِّْ]','',s)).replace('أ','ا').replace('إ','ا').replace('آ','ا').replace('ة','ه').replace('ى','ي')
import subprocess,numpy as np
A=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(R/'output/mix.wav'),'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,'f4').copy()
m=WhisperModel('small',compute_type='int8',cpu_threads=2)
s,_=m.transcribe(A,language='ar',word_timestamps=True,beam_size=1,vad_filter=True)
H=[(n(w.word),w.start) for x in s for w in x.words];W=json.load(open(R/'output/timeline.json'))['words']
S=difflib.SequenceMatcher(None,[n(w['w']) for w in W],[h[0] for h in H],autojunk=False)
d=[(W[a+i]['w'],W[a+i]['s'],round(H[b+i][1],2)) for a,b,k in S.get_matching_blocks() for i in range(k) if len(n(W[a+i]['w']))>3]
print('matched',len(d),'median offset',round(st.median(y-x for _,x,y in d),2),'p90 abs',round(sorted(abs(y-x) for _,x,y in d)[int(.9*len(d))],2))
for q in d[::max(1,len(d)//12)]:print(q)
