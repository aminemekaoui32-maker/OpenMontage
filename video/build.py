"""timeline.json + shots.py -> hyperframes/index.html"""
import json,os,glob,html,subprocess
from shots import *
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));T=json.load(open(R+"/output/timeline.json"));H=R+"/video/hyperframes"
els=[];js=[]
for i,(t,s,fx,o) in enumerate(SHOTS):
    nx=SHOTS[i+1][0] if i+1<len(SHOTS) else END; d=round(min(nx+XF,END)-t,3); a=f'id="s{i:02d}" class="clip shot" data-start="{t}" data-duration="{d}" data-track-index="{i%2}" style="z-index:{i+1}"'
    if o.get("logo"):
        els.append(f'<div {a}><img class="full" src="assets/cardbg.jpg" alt=""><div class="card" id="c{i}"><img src="assets/{s[3:]}.png" alt=""></div></div>')
        js.append(f'tl.fromTo("#c{i}",{{scale:.86,y:40}},{{scale:1,y:0,duration:.45,ease:"back.out(1.4)"}},{t});')
    elif s[0]=='v': els.append(f'<video {a} src="assets/s{i:02d}.mp4" muted playsinline></video>')
    else: els.append(f'<img {a} src="assets/s{i:02d}.jpg" alt="">')
    if not o.get("logo"):
        z0,z1=((1.0,1.09) if i%2==0 else (1.10,1.01)) if s[0]!='v' else ((1.0,1.05) if i%2==0 else (1.06,1.0))
        js.append(f'tl.fromTo("#s{i:02d}",{{scale:{z0}}},{{scale:{z1},duration:{d},ease:"none"}},{t});')
    if i: js.append(f'tl.fromTo("#s{i:02d}",{{opacity:0}},{{opacity:1,duration:{XF},ease:"sine.inOut"}},{t});')
KEY=("الكلور","الجير","القوادس","قوادس","الخزان","الصدا")
def cap(txt):
    ws=txt.split();out=[];k=0
    if len(ws)>1 and ws[0]=="بزاف.": ws[0]="بزاف"
    while k<len(ws):
        core=ws[k].strip("،.؟:…")
        if [w.strip("،.") for w in ws[k:k+3]]==["جوج","مرات","فالعام"]: out.append('<b>جوج مرات فالعام</b>');k+=3;continue
        base=core[1:] if core[0] in "وفب" and core[1:].startswith("ال") else core
        if core=="فالقوادس": base="القوادس"
        out.append(f"<b>{ws[k]}</b>" if base in KEY or core in KEY else ws[k]);k+=1
    s=" ".join(out)
    return s.rstrip("،.:") if not s.endswith("</b>") else s.replace("،</b>","</b>").replace(".</b>","</b>")
for i,c in enumerate(T):
    d=round(c['end']-c['start']-.001,3)
    els.append(f'<div id="k{i}" class="clip cap" data-start="{c["start"]}" data-duration="{d}" data-track-index="10"><p id="kp{i}">{cap(c["text"])}</p></div>')
    js.append(f'tl.fromTo("#kp{i}",{{scale:.92,y:10}},{{scale:1,y:0,duration:.14,ease:"power2.out"}},{c["start"]});')
CH=[(61.35,4.2,"السبب 1","المذاق والريحة"),(73.32,4.2,"السبب 2","الجير"),(97.26,4.2,"السبب 3","القوادس"),(120.0,3.6,"","شنو دير؟")]
for i,(t,d,n,x) in enumerate(CH):
    els.append(f'<div id="h{i}" class="clip chap" data-start="{t}" data-duration="{d}" data-track-index="11"><div class="pill" id="hp{i}">'+(f'<span class="num">{n}:</span> ' if n else '')+f'<span>{x}</span></div></div>')
    js.append(f'tl.fromTo("#hp{i}",{{x:120,opacity:0}},{{x:0,opacity:1,duration:.4,ease:"power3.out"}},{t});tl.to("#hp{i}",{{opacity:0,y:-20,duration:.25}},{t+d-.27});')
els.append('<div id="title" class="clip" data-start="0" data-duration="3" data-track-index="12"><div id="tt"><span class="l1">واش ماء الروبيني</span><span class="l2">صالح؟</span></div></div>')
js.append('tl.fromTo("#tt",{scale:.94},{scale:1,duration:.5,ease:"back.out(1.6)"},0);tl.to("#tt",{opacity:0,y:-30,duration:.3,ease:"power2.in"},2.68);')
els.append(f'<div id="shade" class="clip" data-start="0" data-duration="{END}" data-track-index="8"></div><img id="logo" class="clip" src="assets/dr3lach-logo.png" alt="" data-start="0" data-duration="{END}" data-track-index="13">')
css='''@font-face{font-family:"Changa Owner";src:url("fonts/Changa_Bold.ttf") format("truetype");font-weight:700}
@font-face{font-family:"Changa Owner";src:url("fonts/Changa_ExtraBold.ttf") format("truetype");font-weight:800}
*{box-sizing:border-box}body{margin:0;background:#0c2a3a}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:"Changa Owner";color:#fff;direction:rtl}
.shot{position:absolute;top:0;left:0;width:1080px;height:1920px;object-fit:cover;transform-origin:50% 45%}
.full{position:absolute;inset:0;width:1080px;height:1920px}
.card{position:absolute;left:90px;top:560px;width:900px;height:600px;background:#fff;border-radius:44px;display:flex;align-items:center;justify-content:center;box-shadow:0 30px 80px rgba(0,20,40,.45)}
.card img{width:820px}
#shade{position:absolute;inset:0;z-index:200;background:linear-gradient(180deg,rgba(4,22,36,.30) 0,rgba(4,22,36,0) 17%,rgba(4,22,36,0) 60%,rgba(4,22,36,.55) 82%,rgba(4,22,36,.45) 100%)}
.cap{position:absolute;left:130px;width:820px;top:1310px;height:270px;display:flex;align-items:center;justify-content:center;z-index:300}
.cap p{margin:0;font-weight:700;font-size:74px;line-height:1.36;text-align:center;text-wrap:balance;-webkit-text-stroke:13px #000;paint-order:stroke fill;stroke-linejoin:round;text-shadow:0 6px 18px rgba(0,0,0,.45)}
.cap b{color:#F5B700;font-weight:800;font-size:86px}
.chap{position:absolute;left:0;width:1080px;top:330px;height:150px;display:flex;align-items:center;justify-content:center;z-index:310}
.pill{background:#0B4F7A;border-radius:34px;padding:8px 46px 14px;font-weight:800;font-size:68px;line-height:1.45;white-space:nowrap;box-shadow:0 14px 40px rgba(0,20,40,.4)}
.pill .num{color:#F5B700}
#title{position:absolute;left:0;width:1080px;top:640px;height:460px;z-index:320;display:flex;align-items:center;justify-content:center}
#tt{display:flex;flex-direction:column;align-items:center;font-weight:800;line-height:1.25;-webkit-text-stroke:20px #000;paint-order:stroke fill;stroke-linejoin:round;text-shadow:0 12px 40px rgba(0,0,0,.5)}
#tt .l1{font-size:112px;white-space:nowrap}#tt .l2{font-size:200px;color:#F5B700;line-height:1.15}
#logo{position:absolute;right:44px;top:120px;width:170px;height:170px;z-index:330}'''
nl="\n"
open(H+"/index.html","w").write(f'''<!doctype html>
<html lang="ar"><head><meta charset="UTF-8"><meta name="viewport" content="width=1080, height=1920"><title>واش ماء الروبيني صالح؟</title>
<script src="assets/gsap.min.js"></script><style>{css}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-width="1080" data-height="1920" data-duration="{END}">
{nl.join(els)}
<audio id="mix" src="assets/mix.wav" data-start="0" data-duration="{END}" data-track-index="20" data-volume="1"></audio>
</div>
<script>window.__timelines=window.__timelines||{{}};const tl=gsap.timeline({{paused:true}});
{nl.join(js)}
window.__timelines["main"]=tl;</script></body></html>''')
