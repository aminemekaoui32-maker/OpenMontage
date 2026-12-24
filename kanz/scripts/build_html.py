"""Generate the HyperFrames composition (kanz/hyperframes/index.html) from shots.py + timeline.json."""
import sys,json,pathlib,re,shutil,html
from PIL import Image
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'kanz'));from shots import SHOTS
H=R/'kanz/hyperframes';A=H/'assets';D=178.86;TL=json.load(open(R/'output/timeline.json'));W=TL['words'];at=lambda i:W[i]['s']
for f in('Filson_Pro_Arabic_Trial_Black.otf','Filson_Pro_Arabic_Trial_Bold.otf','CoFo_Sans_Pro_Arabic_Trial_Bold.ttf','Changa_ExtraBold.ttf'):shutil.copy(R/'assets/fonts'/f,A/f)
for f in('dr3lach-character.png','dr3lach-character-talking.png'):shutil.copy(R.parent/'dr3lach-assets'/f,A/f) if (R.parent/'dr3lach-assets'/f).exists() else None
shutil.copy(R/'output/mix.wav',A/'mix.wav')
B=[];J=[];r3=lambda x:round(x,3)
def clip(id,cls,s,e,track,inner,z,style=''):B.append(f'<div id="{id}" class="clip {cls}" data-start="{r3(s)}" data-duration="{r3(e-s)}" data-track-index="{track}" style="z-index:{z};{style}">{inner}</div>')
# ---------- brand pieces
svg=(R.parent/'dr3lach-assets/dr3lach-watermark.svg');svgs=(H/'logo.svg.txt')
if svg.exists():svgs.write_text(svg.read_text().replace('Lalezar, sans-serif','Title').replace('width="600" height="600"','width="100%" height="100%"'))
logo=svgs.read_text()
def person(p,cls=''):return f'<div class="person {cls}" id="{p}"><div class="disc"></div><img id="{p}_a" src="assets/dr3lach-character.png"><img id="{p}_b" class="talk" src="assets/dr3lach-character-talking.png"></div>'
def talk(p,s,e):
    for w in W:
        if w['s']<s or w['s']>e:continue
        t=w['s'];k=0
        while t<w['e']-.04:J.append(f'tl.set("#{p}_b",{{opacity:{1-k%2}}},{r3(t)});');t+=.11;k+=1
        J.append(f'tl.set("#{p}_b",{{opacity:0}},{r3(w["e"])});')
IC=dict(
 timer='<circle cx="32" cy="36" r="20"/><path d="M32 36V24M26 8h12M32 8v8M48 20l4-4"/>',
 money='<rect x="6" y="16" width="52" height="32" rx="4"/><circle cx="32" cy="32" r="8"/><path d="M14 32h2M48 32h2"/>',
 cuffs='<rect x="9" y="8" width="46" height="48" rx="4"/><path d="M20.5 8v48M32 8v48M43.5 8v48M9 32h46"/>',
 state='<path d="M8 26L32 10l24 16zM14 28v20M26 28v20M38 28v20M50 28v20M8 54h48"/>',
 horn='<path d="M10 26v12h8l24 12V14L18 26zM50 24c4 4 4 12 0 16M20 38l4 14h6l-3-11"/>',
 shake='<path d="M4 20l12-4 16 6 16-6 12 4v20l-8 2-18 12-6-2-14-10-10-2zM32 22l-10 10c4 4 8 2 12-2l16 14"/>')
ico=lambda k:f'<svg class="ico" viewBox="0 0 64 64">{IC[k]}</svg>'
# ---------- footage
for n,(t,k,src,o) in enumerate(SHOTS):
    end=SHOTS[n+1][0] if n+1<len(SHOTS) else D;ntr=SHOTS[n+1][3].get('tr','cut') if n+1<len(SHOTS) else 'cut'
    e=min(D,end+(.45 if ntr!='cut' else 0));id=f's{n:02d}';z=10+n;tr=n%2;d=e-t
    if k=='v':B.append(f'<video id="{id}" class="clip full" src="assets/{id}.mp4" data-start="{r3(t)}" data-duration="{r3(d)}" data-track-index="{tr}" muted playsinline style="z-index:{z}"></video>')
    elif k=='i':
        clip(id,'full',t,e,tr,f'<img id="{id}_i" class="fill" src="assets/{id}.jpg" style="transform-origin:{o["o"]}">',z)
        a,b=o['z'];J.append(f'tl.fromTo("#{id}_i",{{scale:{a}}},{{scale:{b},duration:{r3(d)},ease:"none"}},{r3(t)});')
    elif k=='card':
        im=Image.open(A/f'{id}.png') if (A/f'{id}.png').exists() else None;w=o['w'];h=round(w*im.height/im.width) if im else w
        x=o.get('x',960);y=478 if h>600 else 500
        hl=''
        if 'hl' in o:
            l,tp,ww,hh=o['hl'];hl=f'<div class="hl" id="{id}_h" style="left:{l}%;top:{tp}%;width:{ww}%;height:{hh}%"></div>'
            J.append(f'tl.fromTo("#{id}_h",{{scaleX:0}},{{scaleX:1,duration:.7,ease:"power2.inOut"}},{r3(t+.9)});')
        clip(id,'full',t,e,tr,f'<img id="{id}_b" class="fill" src="assets/{id}_bg.jpg"><div class="card" id="{id}_c" style="width:{w}px;height:{h}px;left:{x-w//2}px;top:{y-h//2}px"><img class="fill" src="assets/{id}.png">{hl}</div>',z)
        a,b=o['z'];J.append(f'tl.fromTo("#{id}_b",{{scale:1.05}},{{scale:1.14,duration:{r3(d)},ease:"none"}},{r3(t)});tl.fromTo("#{id}_c",{{scale:{a}}},{{scale:{b},duration:{r3(d)},ease:"none"}},{r3(t)});')
    elif src=='doc':
        clip(id,'full ink',t,e,tr,person('doc','mid'),z);talk('doc',t,29.6)
        J.append(f'tl.fromTo("#doc",{{y:120}},{{y:0,duration:.7,ease:"power3.out"}},{r3(t+.1)});tl.fromTo("#doc .disc",{{scale:.6}},{{scale:1,duration:.8,ease:"power3.out"}},{r3(t+.1)});')
    elif src=='khulasa':
        clip(id,'full ink',t,e,tr,'<div class="kh"><div id="kh1">علم السلطة،</div><div id="kh2">وما تبيع ما تشري</div></div>',z)
        J.append(f'tl.fromTo("#kh1",{{y:50,opacity:0}},{{y:0,opacity:1,duration:.45,ease:"power3.out"}},{r3(at(345)-.05)});tl.fromTo("#kh2",{{y:50,opacity:0}},{{y:0,opacity:1,duration:.45,ease:"power3.out"}},{r3(at(347)-.05)});tl.fromTo(".kh",{{scale:1}},{{scale:1.04,duration:{r3(d)},ease:"none"}},{r3(t)});')
    elif src=='cta':
        clip(id,'full ink',t,e,tr,person('cta','left')+'<div class="cta"><div id="bub"><span>كتب لينا ف الكومنتير</span><i></i></div><div id="btn">أبوني</div></div>',z);talk('cta',t,D)
        J.append(f'tl.fromTo("#cta",{{x:-160}},{{x:0,duration:.7,ease:"power3.out"}},{r3(t+.05)});tl.fromTo("#bub",{{scale:.7,opacity:0}},{{scale:1,opacity:1,duration:.5,ease:"back.out(1.4)"}},{r3(at(377)-.1)});tl.fromTo("#btn",{{y:60,opacity:0}},{{y:0,opacity:1,duration:.5,ease:"power3.out"}},{r3(at(378)+.1)});tl.to("#btn",{{scale:.93,duration:.12,yoyo:true,repeat:1,ease:"power2.inOut"}},{r3(at(381)+.6)});')
    m=o.get('tr','cut')
    if n and m=='fade':J.append(f'tl.fromTo("#{id}",{{opacity:0}},{{opacity:1,duration:.4,ease:"power1.inOut"}},{r3(t)});')
    if n and m=='whip':J.append(f'tl.fromTo("#{id}",{{x:-1920}},{{x:0,duration:.42,ease:"power3.inOut"}},{r3(t)});')
# ---------- law cards
def law(id,wins,num,ttl,sub,rows,seen):
    for q,(s,e) in enumerate(wins):
        c=f'{id}{q}';rw=''.join(f'<div class="row" id="{c}r{i}">{ico(k)}<div>{x}</div></div>' for i,(k,x,_) in enumerate(rows))
        clip(c+'w','full',s,e,4,f'<div class="law" id="{c}"><div class="lh"><b>{num}</b><div><h3>{ttl}</h3><p>{sub}</p></div></div>{rw}</div>',200)
        J.append(f'tl.fromTo("#{c}",{{x:120,opacity:0}},{{x:0,opacity:1,duration:.5,ease:"power3.out"}},{r3(s)});tl.to("#{c}",{{opacity:0,duration:.3}},{r3(e-.3)});')
        for i,(_,_,t) in enumerate(rows):
            if t>=s:J.append(f'tl.fromTo("#{c}r{i}",{{opacity:.16,x:24}},{{opacity:1,x:0,duration:.45,ease:"power2.out"}},{r3(t)});')
law('A',[(62.86,75.74)],'528','الفصل 528','القانون الجنائي',[('timer','تعلم السلطة ف 15 يوم',at(130)),('money','وإلا: غرامة',at(137)),('cuffs','خدا الكنز بلا إذن: حتى 6 شهور حبس',at(140))],0)
law('C',[(93.4,101.12),(103.93,118.5)],'33.22','القانون 33.22','حماية التراث (يونيو 2025)',[('state','الحاجة الأثرية: ملك للدولة',at(193)),('horn','علم على الفور، وما تحركش داكشي',at(196)),('cuffs','حتى 2 عام حبس، ولا غرامة حتى 20.000 درهم',at(218)),('shake','اللي لقاه: تعويض / مول الأرض: والو',at(234))],0)
# ---------- rolling counters (pure transforms, seek-safe)
def counter(id,s,e,num,lab,x=960,dim=True):
    ds='';
    for i,c in enumerate(num):
        n=10*(1 if i==0 else 2)+int(c);ds+=f'<div class="dg"><div class="st" id="{id}d{i}">'+''.join(f'<span>{j%10}</span>' for j in range(n+1))+'</div></div>'
        J.append(f'tl.fromTo("#{id}d{i}",{{y:0}},{{y:{-n*300},duration:{.75+.1*i:.2f},ease:"power3.out"}},{r3(s)});')
    clip(id,'full',s,e,5,('<div class="dim"></div>' if dim else '')+f'<div class="cn" id="{id}c" style="left:{x-600}px"><div class="num">{ds}</div><p>{lab}</p></div>',210)
    J.append(f'tl.fromTo("#{id}",{{opacity:0}},{{opacity:1,duration:.22}},{r3(s)});')
counter('n6',at(262)-.1,125.42,'6','رجال',1390,False);counter('n5000',128.16,129.93,'5000','درهم كفالة')
counter('n5',at(280)-.1,132.78,'5','سنين',1440,False);counter('n400',132.86,135.74,'400','حكم')
# ---------- title, labels
clip('ttl','full',0,2.86,6,'<div class="dim soft"></div><div class="tt"><div id="t1">لقيتي كنز فدارك…</div><div id="t2">واش ديالك؟</div></div>',220)
J.append('tl.fromTo("#t1",{y:40,opacity:0},{y:0,opacity:1,duration:.45,ease:"power3.out"},.05);tl.fromTo("#t2",{y:40,opacity:0},{y:0,opacity:1,duration:.45,ease:"power3.out"},.5);tl.to("#ttl",{opacity:0,duration:.25},2.6);')
for i,(s,e,x) in enumerate([(30.3,32.75,'يوليوز 2025 - بني ملال'),(32.95,35.2,'بن نسناس - يوتيوبر'),(120.0,122.8,'فبراير 2025 - الرحامنة'),(153.97,156.5,'زاكورة')]):
    clip(f'lb{i}','full',s,e,7,f'<div class="lab" id="lb{i}i">{x}</div>',230)
    J.append(f'tl.fromTo("#lb{i}i",{{x:60,opacity:0}},{{x:0,opacity:1,duration:.4,ease:"power3.out"}},{r3(s)});tl.to("#lb{i}i",{{opacity:0,duration:.25}},{r3(e-.25)});')
# ---------- subtitles
HIDE=[(0,2.87),(62.84,75.76),(93.42,101.14),(103.93,118.52),(123.93,125.44),(128.16,129.95),(131.47,135.76),(161.27,163.95),(173.6,D)]
n=0
for i,p in enumerate(TL['phrases']):
    s,e=p['start'],p['end']
    if any(s>=a-.03 and s<b-.03 for a,b in HIDE):continue
    for a,b in HIDE:
        if s<a<e:e=a
    x=html.escape(p['text'])
    if p['highlight']:x=x.replace(p['highlight'],f'<em>{p["highlight"]}</em>',1)
    clip(f'c{i}','sub',s,e,8,f'<div id="c{i}i">{x}</div>',240);n+=1
    J.append(f'tl.fromTo("#c{i}i",{{y:10,opacity:0}},{{y:0,opacity:1,duration:.12,ease:"power2.out"}},{r3(s)});')
css='''@font-face{font-family:Title;src:url(assets/Filson_Pro_Arabic_Trial_Black.otf)}@font-face{font-family:Body;src:url(assets/Filson_Pro_Arabic_Trial_Bold.otf)}@font-face{font-family:Sub;src:url(assets/CoFo_Sans_Pro_Arabic_Trial_Bold.ttf)}@font-face{font-family:Num;src:url(assets/Changa_ExtraBold.ttf)}
*{margin:0;padding:0;box-sizing:border-box}body{background:#17110c}#root{position:relative;width:1920px;height:1080px;overflow:hidden;direction:rtl;font-family:Body;color:#fff}
.full{position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:hidden}video.full,.fill{object-fit:cover}.fill{position:absolute;left:0;top:0;width:100%;height:100%;display:block}
.ink{background:#1f1711}.card{position:absolute;border-radius:24px;overflow:hidden;background:#fff;box-shadow:0 30px 80px rgba(0,0,0,.55)}
.hl{position:absolute;background:rgba(245,183,0,.42);mix-blend-mode:multiply;border-radius:8px;transform-origin:100% 50%}
#scrim{z-index:150;background:linear-gradient(to top,rgba(12,8,5,.74),rgba(12,8,5,.42) 15%,rgba(12,8,5,0) 32%),radial-gradient(ellipse at 50% 45%,rgba(0,0,0,0) 60%,rgba(8,5,3,.28) 100%)}
#logo{position:absolute;z-index:260;left:44px;top:34px;width:128px;height:128px}
.sub{position:absolute;left:160px;top:896px;width:1600px;height:110px;display:flex;align-items:center;justify-content:center;font-family:Sub;font-size:60px;line-height:1.35;text-align:center;white-space:nowrap;-webkit-text-stroke:7px rgba(15,10,6,.9);paint-order:stroke fill;text-shadow:0 4px 14px rgba(0,0,0,.6)}.sub em{font-style:normal;color:#ffc933}
.dim{position:absolute;inset:0;background:rgba(14,9,6,.6)}.dim.soft{background:rgba(14,9,6,.34)}
.tt{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;font-family:Title;font-size:150px;line-height:1.3;text-shadow:0 8px 40px rgba(0,0,0,.65)}#t2{color:#ffc933}
.lab{position:absolute;right:64px;top:58px;background:#c1272d;color:#fff;font-size:42px;line-height:1.3;padding:14px 30px 18px;border-radius:14px;box-shadow:0 10px 30px rgba(0,0,0,.4)}
.law{position:absolute;right:80px;top:50%;width:880px;margin-top:-20px;translate:0 -50%;background:#f7efdf;color:#1f1711;border-radius:28px;padding:38px 46px 30px;box-shadow:0 30px 90px rgba(0,0,0,.55)}
.lh{display:flex;align-items:center;gap:32px;padding-bottom:26px;border-bottom:3px solid #dccdb0}.lh b{font:400 118px/1 Num;color:#c1272d}.lh h3{font:400 46px/1.35 Title}.lh p{font-size:34px;line-height:1.4;color:#6a5743}
.row{display:flex;align-items:center;gap:26px;font-size:36px;line-height:1.45;padding:22px 0;white-space:nowrap}.row div{flex:1}.ico{width:62px;height:62px;flex:none;fill:none;stroke:#2f6b4f;stroke-width:4.5;stroke-linecap:round;stroke-linejoin:round}
.cn{position:absolute;top:240px;width:1200px;text-align:center;text-shadow:0 8px 40px rgba(0,0,0,.6)}.num{direction:ltr;display:flex;justify-content:center;height:300px;font-family:Num;font-size:290px;color:#ffc933}.dg{height:300px;overflow:hidden}.st span{display:block;height:300px;line-height:300px;text-align:center}.cn p{font-family:Title;font-size:92px;line-height:1.4;margin-top:20px}
.person{position:absolute;width:900px;height:900px;bottom:0}.person.mid{left:595px;bottom:auto;top:110px;width:730px;height:730px;border-radius:50%;overflow:hidden;background:#f5b700;border:12px solid #f7efdf}.person.mid img{top:6%}.person.left{left:90px;width:800px;height:800px}.person img{position:absolute;inset:0;width:100%;height:100%}.talk{opacity:0}.disc{position:absolute;left:7%;top:6%;width:86%;height:86%;border-radius:50%;background:#f5b700}
.kh{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:20px;font-family:Title;font-size:168px;line-height:1.35}#kh1{color:#ffc933}
.cta{position:absolute;right:120px;top:250px;width:900px;display:flex;flex-direction:column;align-items:center;gap:80px}#bub{position:relative;background:#f7efdf;color:#1f1711;font-family:Title;font-size:76px;line-height:1.4;padding:44px 56px 54px;border-radius:44px;white-space:nowrap}#bub i{position:absolute;left:70px;bottom:-34px;width:70px;height:70px;background:#f7efdf;transform:rotate(45deg);border-radius:10px}#btn{background:#c1272d;color:#fff;font-family:Title;font-size:84px;line-height:1.3;padding:20px 90px 32px;border-radius:26px}'''
B.append(f'<div id="scrim" class="clip full" data-start="0" data-duration="{D}" data-track-index="3"></div>')
B.append(f'<div id="logo" class="clip" data-start="0" data-duration="{D}" data-track-index="9">{logo}</div>')
B.append(f'<audio id="mix" src="assets/mix.wav" data-start="0" data-duration="{D}" data-track-index="20" data-volume="1"></audio>')
(H/'index.html').write_text(f'''<!doctype html><html lang="ar"><head><meta charset="UTF-8"><meta name="viewport" content="width=1920, height=1080"><title>kanz</title><script src="assets/gsap.min.js"></script><style>{css}</style></head><body>
<div id="root" data-composition-id="main" data-width="1920" data-height="1080" data-start="0" data-duration="{D}">
{chr(10).join(B)}
</div><script>
window.__timelines=window.__timelines||{{}};const tl=gsap.timeline({{paused:true}});
{chr(10).join(J)}
window.__timelines["main"]=tl;</script></body></html>''')
json.dump({"$schema":"https://hyperframes.heygen.com/schema/hyperframes.json"},open(H/'hyperframes.json','w'))
print('clips',len(B),'subs',n)
