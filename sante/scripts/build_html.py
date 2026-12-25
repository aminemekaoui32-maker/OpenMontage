"""Generate the HyperFrames composition (sante/hyperframes/index.html) from shots.py + timeline.json."""
import sys,json,pathlib,shutil,html
from PIL import Image
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'sante'));from shots import SHOTS,END as D,P,W,PH,WD
H=R/'sante/hyperframes';A=H/'assets';at=lambda i:WD[i]['s'];r3=lambda x:round(x,3)
FONTS=dict(Title='Changa_ExtraBold.ttf',Body='Changa_Bold.ttf',Sub='Changa_SemiBold.ttf',Num='Changa_ExtraBold.ttf')
for f in set(FONTS.values()):shutil.copy(R/'assets/fonts'/f,A/f)
shutil.copy(R/'output/mix.wav',A/'mix.wav')
B=[];J=[]
def clip(id,cls,s,e,track,inner,z,style=''):B.append(f'<div id="{id}" class="clip {cls}" data-start="{r3(s)}" data-duration="{r3(e-s)}" data-track-index="{track}" style="z-index:{z};{style}">{inner}</div>')
def ft(sel,a,b,t):J.append(f'tl.fromTo("{sel}",{{{a}}},{{{b}}},{r3(t)});')
up=lambda sel,t,y=36,d=.45:ft(sel,f'y:{y},opacity:0',f'y:0,opacity:1,duration:{d},ease:"power3.out"',t)
def out(sel,t,d=.25):J.append(f'tl.to("{sel}",{{opacity:0,duration:{d}}},{r3(t)});')
logo=(H/'logo.svg.txt').read_text()
# ---------- presenter (owner's channel character)
def person(p,cls=''):return f'<div class="person {cls}" id="{p}"><div class="disc"></div><img id="{p}_a" src="assets/dr3lach-character.png"><img id="{p}_b" class="talk" src="assets/dr3lach-character-talking.png"></div>'
def talk(p,s,e):
    for w in WD:
        if w['s']<s or w['s']>e:continue
        t=w['s'];k=0
        while t<w['e']-.04:J.append(f'tl.set("#{p}_b",{{opacity:{1-k%2}}},{r3(t)});');t+=.11;k+=1
        J.append(f'tl.set("#{p}_b",{{opacity:0}},{r3(w["e"])});')
ECG='M0 200H420l30-60 40 130 50-250 50 320 40-170 30 30H1000l30-50 36 100 44-210 48 270 36-130 26 20H1920'
def ecg(id,t,d):
    J.append(f'tl.fromTo("#{id}",{{strokeDashoffset:4200}},{{strokeDashoffset:0,duration:{d},ease:"none"}},{r3(t)});');return f'<svg class="ecg" viewBox="0 0 1920 340"><path id="{id}" d="{ECG}"/></svg>'
# ---------- shots
for n,(t,k,src,o) in enumerate(SHOTS):
    end=SHOTS[n+1][0] if n+1<len(SHOTS) else D;ntr=SHOTS[n+1][3].get('tr','cut') if n+1<len(SHOTS) else 'cut'
    e=min(D,end+(.45 if ntr!='cut' else 0));id=f's{n:03d}';z=10+n;tr=n%2;d=e-t
    if k=='v':B.append(f'<video id="{id}" class="clip full" src="assets/{id}.mp4" data-start="{r3(t)}" data-duration="{r3(d)}" data-track-index="{tr}" muted playsinline style="z-index:{z}"></video>')
    elif k in('i','my'):
        clip(id,'full',t,e,tr,f'<img id="{id}_i" class="fill" src="assets/{id}.jpg" style="transform-origin:{o["o"]}">',z)
        a,b=o['z'];ft(f'#{id}_i',f'scale:{a}',f'scale:{b},duration:{r3(d)},ease:"none"',t)
    elif k in('photo','card'):
        im=Image.open(A/f'{id}.jpg');w=o['w'];h=round(w*im.height/im.width)
        if h>790:w=round(w*790/h);h=790
        y=66 if k=='photo' else max(40,(880-h)//2);hl=''
        if 'hl' in o:
            l,tp,ww,hh=o['hl'];hl=f'<div class="hl" id="{id}_h" style="left:{l}%;top:{tp}%;width:{ww}%;height:{hh}%"></div>';ft(f'#{id}_h','scaleX:0','scaleX:1,duration:.55,ease:"power2.inOut"',t+.45)
        bg=f'<img class="fill" src="assets/{id}_bg.jpg">' if k=='card' else '<div class="bgp"></div>'
        clip(id,'full',t,e,tr,f'{bg}<div class="card" id="{id}_c" style="width:{w}px;height:{h}px;left:{960-w//2}px;top:{y}px;transform-origin:{o.get("o","50% 50%")}"><img class="fill" src="assets/{id}.jpg">{hl}</div>',z)
        if not o.get('still'):
            a,b=o.get('z',(1,1.025));ft(f'#{id}_c',f'scale:{a}',f'scale:{b},duration:{r3(d)},ease:"none"',t)
    elif src in('doc','doc2'):
        clip(id,'full ink',t,e,tr,ecg(src+'e',t+.1,min(2.6,d))+person(src,'mid'),z);talk(src,t,end)
        up('#'+src,t+.05,110,.6)
    elif src=='shock':
        clip(id,'full ink',t,e,tr,ecg('she',t+.1,1.8)+'<div class="big" id="shq">؟</div>',z)
        ft('#shq','scale:.7,opacity:0','scale:1,opacity:1,duration:.4,ease:"back.out(1.5)"',at(412));ft('.big','y:0',f'y:-10,duration:{r3(d)},ease:"none"',t)
    elif src=='cta':
        clip(id,'full ink',t,e,tr,ecg('ctae',t+.1,2.4)+person('cta','left')+'<div class="cta"><div id="bub"><span>كتب ليا ف الكومنتير</span><i></i></div><div id="btn">أبوني</div></div>',z);talk('cta',t,D)
        ft('#cta','x:-160','x:0,duration:.7,ease:"power3.out"',t+.05);ft('#bub','scale:.7,opacity:0','scale:1,opacity:1,duration:.5,ease:"back.out(1.4)"',at(561)+.1);up('#btn',at(565)+.2,60,.5);J.append(f'tl.to("#btn",{{scale:.93,duration:.12,yoyo:true,repeat:1,ease:"power2.inOut"}},{r3(at(570))});')
    m=o.get('tr','cut')
    if n and m=='fade':ft('#'+id,'opacity:0','opacity:1,duration:.4,ease:"power1.inOut"',t)
    if n and m=='whip':ft('#'+id,'x:-1920','x:0,duration:.42,ease:"power3.inOut"',t)
HIDE=[(0,3.02)]
# ---------- title
clip('ttl','full',0,3.0,6,'<div class="dim"></div><div class="tt"><div id="t1"><em>47</em> إجراء جديد فالسبيطارات…</div><div id="t2">شنو تبدل ليك؟</div></div>',320)
up('#t1',.05,40);up('#t2',.45,40);out('#ttl',2.75)
# ---------- rolling counters
def counter(id,s,e,num,lab,pre=''):
    ds=''
    for i,c in enumerate(num):
        n=10*(1 if i==0 else 2)+int(c);ds+='<div class="dg"><div class="st" id="%sd%d">%s</div></div>'%(id,i,''.join(f'<span>{j%10}</span>' for j in range(n+1)))
        ft(f'#{id}d{i}','y:0',f'y:{-n*300},duration:{.7+.08*i:.2f},ease:"power3.out"',s)
    clip(id,'full',s,e,5,f'<div class="dim"></div><div class="cn"><p class="pre">{pre}</p><div class="num">{ds}</div><p>{lab}</p></div>',310);ft('#'+id,'opacity:0','opacity:1,duration:.22',s);HIDE.append((s,e))
counter('n47',P(6),P(7),'47','إجراء');counter('n9',P(41),P(42),'9','محاور');counter('n15',W(389),P(103),'15','سبيطار جديد')
counter('n2500',P(103),P(104),'2500','سرير','كتر من');counter('n137',P(105),P(106),'137','مركز صحي')
HIDE.append((P(102),P(103)))
# ---------- labels: beside intact photos (column) or as a corner pill
def lab(i,s,e,a,b,side=False):
    clip(f'lb{i}','full',s,e,7,f'<div class="{"side" if side else "lab"}" id="lb{i}i"><b>{a}</b><span>{b}</span></div>',330);ft(f'#lb{i}i','x:50,opacity:0','x:0,opacity:1,duration:.4,ease:"power3.out"',s);out(f'#lb{i}i',e-.25)
lab(0,W(83),W(83)+3,'14 دجنبر','المجلس الوزاري',True);lab(1,W(140),P(37),'17 دجنبر','الدورية')
lab(2,P(37)+.15,P(37)+2.95,'يونس بجيجو','وزير الصحة',True);lab(3,W(355),W(355)+3,'24 دجنبر','الرباط',True)
# ---------- five points
for i,(p,x) in enumerate([(44,'الاستقبال'),(58,'المواعيد'),(63,'الدوا'),(67,'الآلات'),(72,'المستعجلات')]):
    s=P(p)+.15;e=min(s+3.2,P(73)-.02) if p==72 else s+3.2;pt='side pt' if p==72 else 'lab pt'
    clip(f'pt{i}','full',s,e,7,f'<div class="{pt}" id="pt{i}i"><b>{i+1}.</b><span>{x}</span></div>',330);ft(f'#pt{i}i','x:50,opacity:0','x:0,opacity:1,duration:.4,ease:"power3.out"',s);out(f'#pt{i}i',e-.25)
# ---------- deadline timeline (right to left)
s,e=P(88)+.1,P(94);NODES=[(332,'72','ساعة','تقرير'),(340,'7','أيام','البرنامج'),(346,'30','يوم','الحصيلة اللولة'),(350,'3','شهور','الحصيلة الثانية')]
X=[1610,1177,743,310]
nd=''.join(f'<div class="nd" id="nd{i}" style="left:{x-210}px"><div class="nn">{n}</div><div class="nu">{u}</div><i></i><div class="nl">{l}</div></div>' for i,(x,(_,n,u,l)) in enumerate(zip(X,NODES)))
clip('tln','full',s,e,5,f'<div class="dim deep"></div><div class="rail"></div><div class="rail on" id="rail"></div>{nd}',310);HIDE.append((s,e));ft('#tln','opacity:0','opacity:1,duration:.3',s)
pv=0
for i,(w,*_) in enumerate(NODES):
    ft(f'#nd{i}','y:30,opacity:0','y:0,opacity:1,duration:.45,ease:"power3.out"',at(w))
    q=(1610-X[i])/1300;J.append(f'tl.fromTo("#rail",{{scaleX:{pv}}},{{scaleX:{q:.4f},duration:.6,ease:"power2.inOut",immediateRender:{"true" if i==0 else "false"}}},{r3(max(s,at(w)-.35))});');pv=round(q,4)
# ---------- "no number"
s,e=P(111),P(112);e=P(113)
clip('nonum','full',s,e,5,'<div class="dim deep"></div><div class="no" id="noi">ما كاينش <em>رقم</em></div>',310);HIDE.append((s,e));ft('#nonum','opacity:0','opacity:1,duration:.2',s);ft('#noi','scale:.86,opacity:0','scale:1,opacity:1,duration:.4,ease:"power3.out"',s+.05)
# ---------- checklist
s,e=P(126),P(135);IT=[(128,'شوف الاستقبال'),(129,'شوف البادج'),(131,'سوّل على الآلة'),(132,'دير الشكاية')]
rows=''.join(f'<div class="row" id="ck{i}"><svg viewBox="0 0 64 64"><rect x="4" y="4" width="56" height="56" rx="16"/><path id="ckp{i}" d="M18 33l10 11 19-23"/></svg><div>{x}</div></div>' for i,(_,x) in enumerate(IT))
clip('ckl','full',s,e,5,f'<div class="sh"></div><div class="ck" id="ckc"><h3>شنو تقدر دير نتا؟</h3>{rows}</div>',310);HIDE.append((s,e));ft('#ckc','x:140,opacity:0','x:0,opacity:1,duration:.5,ease:"power3.out"',s+.2)
for i,(p,_) in enumerate(IT):
    ft(f'#ck{i}','opacity:.22,x:20','opacity:1,x:0,duration:.4,ease:"power2.out"',P(p));ft(f'#ckp{i}','strokeDashoffset:60','strokeDashoffset:0,duration:.35,ease:"power2.out"',P(p)+.25)
HIDE.append((P(144)-.1,D+1))
# ---------- subtitles
n=0;FULLHIDE=[]
for i,p in enumerate(PH):
    s,e=p['start'],p['end']
    for a,b in HIDE:
        if a-.08<=s<b-.08:s=min(e,b) if b<e-.9 else e
        elif s<a<e:e=a
    if e-s<.35:continue
    x=html.escape(p['text'],quote=False)
    if p['highlight']:h=html.escape(p['highlight'],quote=False);assert h in x;x=x.replace(h,f'<em>{h}</em>',1)
    clip(f'c{i}','sub',s,e,8,f'<div id="c{i}i"><span dir="rtl">{x}</span></div>',340);n+=1;ft(f'#c{i}i','y:10,opacity:0','y:0,opacity:1,duration:.12,ease:"power2.out"',s)
css=''.join(f'@font-face{{font-family:{k};src:url(assets/{v})}}' for k,v in FONTS.items())+'''
*{margin:0;padding:0;box-sizing:border-box}body{background:#0a2230}#root{position:relative;width:1920px;height:1080px;overflow:hidden;direction:rtl;font-family:Body;color:#fff}em{font-style:normal;color:#6fe7c8}
.full{position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:hidden}video.full,.fill{object-fit:cover}.fill{position:absolute;left:0;top:0;width:100%;height:100%;display:block}
.ink,.bgp{background:radial-gradient(ellipse at 50% 38%,#17506a 0%,#0e3346 52%,#0a2230 100%)}.bgp{position:absolute;inset:0}
.card{position:absolute;border-radius:22px;overflow:hidden;background:#fff;box-shadow:0 24px 70px rgba(0,10,20,.5)}
.hl{position:absolute;border:7px solid #ffd54a;border-radius:12px;transform-origin:100% 50%}
.ecg{position:absolute;left:0;top:360px;width:1920px;height:340px;fill:none;stroke:#6fe7c8;stroke-width:6;opacity:.3;stroke-linejoin:round}.ecg path{stroke-dasharray:4200}
#scrim{z-index:150;background:linear-gradient(to top,rgba(4,18,28,.78),rgba(4,18,28,.45) 15%,rgba(4,18,28,0) 31%)}
#logo{position:absolute;z-index:360;left:44px;top:34px;width:128px;height:128px}
.sub{position:absolute;left:160px;top:900px;width:1600px;height:110px;display:flex;align-items:center;justify-content:center;font-family:Sub;font-size:62px;line-height:1.3;text-align:center;white-space:nowrap;-webkit-text-stroke:7px rgba(4,18,28,.9);paint-order:stroke fill;text-shadow:0 4px 14px rgba(0,0,0,.5)}
.dim{position:absolute;inset:0;background:rgba(6,26,38,.66)}.dim.deep{background:rgba(8,32,46,.88)}
.tt{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;font-family:Title;font-size:120px;line-height:1.45;text-shadow:0 8px 40px rgba(0,0,0,.5)}#t2{color:#6fe7c8;font-size:138px}
.lab{position:absolute;right:64px;top:56px;background:#0f6f86;font-size:44px;line-height:1.3;padding:10px 32px 14px;border-radius:16px;box-shadow:0 10px 30px rgba(0,0,0,.3);display:flex;gap:18px;align-items:center}.lab b{font-weight:400;font-family:Num}.lab span{border-right:3px solid rgba(255,255,255,.5);padding-right:18px}
.pt b{color:#6fe7c8;font-size:52px}.lab.pt span{border:0;padding:0;font-size:52px}
.side{position:absolute;right:26px;top:110px;width:310px;display:flex;flex-direction:column;font-size:40px;line-height:1.4;border-right:7px solid #6fe7c8;padding:4px 20px 8px 0}.side b{font:400 48px/1.4 Num;color:#6fe7c8;white-space:nowrap}.side span{white-space:nowrap}
.side.pt{flex-direction:row;gap:12px;align-items:baseline}.side.pt b{font-size:44px}.cn{position:absolute;left:260px;top:170px;width:1400px;text-align:center;text-shadow:0 8px 40px rgba(0,0,0,.45)}.num{direction:ltr;display:flex;justify-content:center;height:300px;font-family:Num;font-size:290px;color:#6fe7c8}.dg{height:300px;overflow:hidden}.st span{display:block;height:300px;line-height:300px;text-align:center}.cn p{font-family:Title;font-size:96px;line-height:1.4;margin-top:16px}.cn .pre{height:100px;font-size:64px;margin:0}
.rail{position:absolute;left:310px;top:566px;width:1300px;height:8px;border-radius:4px;background:rgba(255,255,255,.18)}.rail.on{background:#6fe7c8;transform-origin:100% 50%}
.nd{position:absolute;top:240px;width:420px;height:560px;text-align:center}.nn{font:400 190px/210px Num;color:#6fe7c8}.nu{font:400 60px/76px Body}.nd i{position:absolute;left:188px;top:308px;width:44px;height:44px;border-radius:50%;background:#fff;border:10px solid #12a58c}.nl{position:absolute;left:0;right:0;top:390px;font:400 54px/1.4 Body}
.no{position:absolute;inset:0;display:flex;gap:40px;align-items:center;justify-content:center;font-family:Title;font-size:210px}
.big{position:absolute;inset:0 0 150px;display:flex;align-items:center;justify-content:center;font-family:Title;font-size:560px;line-height:1;color:#6fe7c8}
.sh{position:absolute;inset:0;background:linear-gradient(to left,rgba(6,26,38,.72),rgba(6,26,38,.2) 60%,rgba(6,26,38,0))}
.ck{position:absolute;right:96px;top:170px;width:800px;background:#f4fafa;color:#0a2230;border-radius:30px;padding:40px 56px 44px;box-shadow:0 30px 90px rgba(0,10,20,.45)}.ck h3{font:400 62px/1.4 Title;color:#0f6f86;padding-bottom:18px;border-bottom:3px solid #cfe3e6}.row{display:flex;align-items:center;gap:30px;font-size:56px;line-height:1.4;padding:22px 0 8px}.row svg{width:70px;height:70px;fill:#d8f3ec;stroke:#0f8f78;stroke-width:7;stroke-linecap:round;stroke-linejoin:round}.row rect{stroke:none}.row path{fill:none;stroke-dasharray:60}
.person{position:absolute}.person.mid{left:595px;top:110px;width:730px;height:730px;border-radius:50%;overflow:hidden;background:#12a58c;border:12px solid #f4fafa}.person.mid img{top:6%}.person.left{left:90px;bottom:0;width:800px;height:800px}.person img{position:absolute;inset:0;width:100%;height:100%}.person .talk{opacity:0}.disc{position:absolute;left:7%;top:6%;width:86%;height:86%;border-radius:50%;background:#12a58c}
.cta{position:absolute;right:120px;top:250px;width:900px;display:flex;flex-direction:column;align-items:center;gap:80px}#bub{position:relative;background:#f4fafa;color:#0a2230;font-family:Title;font-size:78px;line-height:1.4;padding:40px 56px 48px;border-radius:44px;white-space:nowrap}#bub i{position:absolute;left:70px;bottom:-30px;width:70px;height:70px;background:#f4fafa;transform:rotate(45deg);border-radius:10px}#btn{background:#12a58c;font-family:Title;font-size:84px;line-height:1.3;padding:16px 90px 26px;border-radius:26px}'''
# no scrim over the intact photos of the council: the subtitle sits below them on the plain brand background
B.append(f'<div id="scrim" class="clip full" data-start="0" data-duration="{D}" data-track-index="3"></div>')
for n,(t,k,src,o) in enumerate(SHOTS):
    if o.get('still'):ft('#scrim','opacity:1','opacity:0,duration:.3',t);J.append(f'tl.to("#scrim",{{opacity:1,duration:.3}},{r3(SHOTS[n+1][0])});')
B.append(f'<div id="logo" class="clip" data-start="0" data-duration="{D}" data-track-index="9">{logo}</div>')
B.append(f'<audio id="mix" src="assets/mix.wav" data-start="0" data-duration="{D}" data-track-index="20" data-volume="1"></audio>')
(H/'index.html').write_text(f'''<!doctype html><html lang="ar"><head><meta charset="UTF-8"><meta name="viewport" content="width=1920, height=1080"><title>sante</title><script src="assets/gsap.min.js"></script><style>{css}</style></head><body>
<div id="root" data-composition-id="main" data-width="1920" data-height="1080" data-start="0" data-duration="{D}">
{chr(10).join(B)}
</div><script>
window.__timelines=window.__timelines||{{}};const tl=gsap.timeline({{paused:true}});
{chr(10).join(J)}
window.__timelines["main"]=tl;</script></body></html>''')
json.dump({"$schema":"https://hyperframes.heygen.com/schema/hyperframes.json"},open(H/'hyperframes.json','w'))
print('clips',len(B),'subs',n)
