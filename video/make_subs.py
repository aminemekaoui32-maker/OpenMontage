"""words.json -> timeline.json (3-6 words per line, never crossing a sentence end)"""
import json,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));W=json.load(open(R+"/output/words.json"))
END=tuple("،.؟:…");runs=[];cur=[]
for i,w in enumerate(W):
    cur.append(w)
    last=i==len(W)-1 or W[i+1]['p']!=w['p']
    if last or w['w'].endswith(END): runs.append(cur);cur=[]
def L(r): return len(" ".join(x['w'] for x in r))
def hard(r): return r[-1]['w'][-1] in ".؟"
# spoken as "بزاف ديال الناس" : the voice pauses before بزاف
fix=[]
for r in runs:
    fix.append(r)
for k,r in enumerate(fix):
    if r[-1]['w']=="بزاف." and r[0]['w']=="الأمور": b=r.pop(); fix[k+1].insert(0,b)
# merge short clauses
m=[]
for r in fix:
    if m and m[-1][-1]['p']==r[0]['p'] and not hard(m[-1]) and len(m[-1])+len(r)<=6 and L(m[-1])+L(r)<=30 and r[0]['s']-m[-1][-1]['e']<.55 and (len(r)<3 or len(m[-1])<3): m[-1]=m[-1]+r
    else: m.append(r)
# split long ones at the largest pause near the middle
o=[]
def split(r):
    if len(r)<=6 and L(r)<=30: o.append(r);return
    n=len(r);best=max(range(2,n-1),key=lambda k:(r[k]['s']-r[k-1]['e'])*2-abs(L(r[:k])-L(r[k:]))*.03-(.5 if r[k-1]['w'] in('من','ما','اللي','فيه','على','ديال','ولا','هو','شي','كل','ملي','واحد','بحال') else 0))
    split(r[:best]);split(r[best:])
for r in m: split(r)
# hand-tuned line breaks: each entry re-splits the words it covers
FORCE='''واش الماء اللي كتشرب من الروبيني
بحال المكتب الوطني|ديال الكهربا والماء|والشركات الجهوية،
هو اللي كيخلي|داك البياض يلصق فالمقراج.
وكاين ديور فيهم|الخزان ديال الماء فالسطح،
يعني الماء يقدر يخرج|نقي من المحطة…
بزاف. ديال الناس كيشربو|الماء من الآبار،
وإلا عندك الخزان ديال الماء فالسطح،
نقيه جوج مرات فالعام|على الأقل.
وإلا شفتي الماء تبدل اللون ديالو،
ولا جات فيه ريحة غريبة|ماشي ريحة الكلور،
داك الكلور اللي كيقتل الميكروبات،
إذن، واش الماء ديال الروبيني صالح؟
ولكن النقاوة ديال الماء|اللي كيوصلك،
كتتعلق بزاف|بالقوادس ديال الحومة،'''
flat=[x for r in o for x in r];cuts={0};k=0
for r in o: k+=len(r);cuts.add(k)
txt=[x['w'] for x in flat]
for line in FORCE.split('\n'):
    ps=[p.split() for p in line.split('|')];full=sum(ps,[])
    i=next(i for i in range(len(txt)) if txt[i:i+len(full)]==full)
    cuts-={c for c in cuts if i<c<i+len(full)};cuts|={i,i+len(full)}
    for p in ps: cuts.add(i);i+=len(p)
c=sorted(cuts);o=[flat[a:b] for a,b in zip(c,c[1:])]
T=[]
for i,r in enumerate(o):
    s=max(0,r[0]['s']-.06); nx=o[i+1][0]['s']-.06 if i<len(o)-1 else 1e9
    e=min(nx,r[-1]['e']+.35); 
    if nx-e<.25: e=nx
    T.append(dict(start=round(s,3),end=round(e,3),text=" ".join(x['w'] for x in r)))
T[-1]['end']=round(W[-1]['e']+.4,3)
json.dump(T,open(R+"/output/timeline.json","w"),ensure_ascii=False,indent=1)
from script import PARAS
assert " ".join(t['text'] for t in T).split()==" ".join(PARAS).split(); print("text == script OK",len(T))
for i,t in enumerate(T): print(i,t['start'],round(t['end']-t['start'],2),t['text'])
