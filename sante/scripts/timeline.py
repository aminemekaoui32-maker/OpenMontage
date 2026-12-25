"""Phrase timeline from forced alignment. Text is asserted identical to the script."""
import json,pathlib,wave
R=pathlib.Path(__file__).resolve().parents[2]
al=json.load(open(R/'sante/align_parts.json'));of=json.load(open(R/'sante/parts_offsets.json'))
W=[dict(w=w['w'],s=round(w['s']+o['offset'],3),e=round(w['e']+o['offset'],3)) for p,o in zip(al,of) for w in p['words']]
raw=(R/'sante/phrases.txt').read_text(); script=(R/'sante/script.txt').read_text().split()
assert raw.replace('*','').replace('|',' ').split()==script==[w['w'] for w in W],'text differs from script'
D=wave.open(str(R/'output/voice.wav')).getnframes()/48000
P=[];k=0
for c in raw.split('|'):
    c=' '.join(c.split());
    if not c: continue
    hl=c.split('*')[1] if '*' in c else None; t=c.replace('*','');n=len(t.split());P.append(dict(text=t,highlight=hl,start=W[k]['s'],end=W[k+n-1]['e'],i=k,n=n));k+=n
for a,b in zip(P,P[1:]+[None]):
    lim=(b['start']-.02) if b else D; a['end']=round(min(a['end']+.35,lim),3) if not(b and b['start']-a['end']<.5) else round(lim,3)
json.dump(dict(duration=round(D,3),phrases=P,words=W),open(R/'output/timeline.json','w'),ensure_ascii=False,indent=1)
for a in P:print(a['i'],a['start'],a['end'],a['text'])
