"""Generate tsmc/index.html (HyperFrames, 1080x1920 @30fps) from shots.json + output/timeline.json."""
import html, json, re

SHOTS = json.load(open("scripts/tsmc/shots.json"))
TL = json.load(open("output/timeline.json"))
DUR = round(TL["duration"] + 0.5, 3)
MAP = json.load(open("assets/footage/map_china_taiwan.json"))
YELLOW = "#F5B700"
# section cuts that get a whip transition (+ whoosh in the mix)
WHIPS = [10.12, 20.25, 26.58, 32.48, 40.70, 48.66, 51.56]
HL = re.compile(r"(TSMC|تايوان|73|63\.5%|17|مليار|دولار|أريزونا)")
NUM = re.compile(r"(73|63\.5%|17)")

def r(x):
    return f"{x:.3f}"

els, js = [], []
# ---------- shots ----------
for i, s in enumerate(SHOTS):
    t, d = s["t"], round(s["end"] - s["t"], 3)
    if i == len(SHOTS) - 1:
        d = round(DUR - t, 3)
    sid = f"shot-{s['id']}"
    kind = s.get("kind", "video")
    track = i % 2
    if kind == "video":
        els.append(f'<video id="{sid}" class="clip shot" src="assets/shots/{s["id"]}.mp4" data-start="{r(t)}" '
                   f'data-duration="{r(d)}" data-track-index="{track}" muted playsinline></video>')
    elif kind == "image":
        els.append(f'<img id="{sid}" class="clip shot img" src="assets/shots/{s["id"]}.jpg" data-start="{r(t)}" '
                   f'data-duration="{r(d)}" data-track-index="{track}" alt="" />')
    else:  # vector map scene
        tx, ty = MAP["taiwan_px"]
        cx, cy = MAP["china_label_px"]
        els.append(f'''<div id="{sid}" class="clip shot map" data-start="{r(t)}" data-duration="{r(d)}" data-track-index="{track}">
  <div id="{sid}-zoom" class="map-zoom" style="transform-origin:{tx:.0f}px {ty:.0f}px">
    <img class="map-img" src="assets/map/map_china_taiwan.svg" alt="" />
    <div id="{sid}-ring" class="ring" style="left:{tx - 90:.0f}px;top:{ty - 90:.0f}px"></div>
    <div id="{sid}-ring2" class="ring" style="left:{tx - 90:.0f}px;top:{ty - 90:.0f}px"></div>
  </div>
  <div id="{sid}-tw" class="pill pill-y" style="left:{tx + 70:.0f}px;top:{ty - 250:.0f}px">تايوان</div>
  <div id="{sid}-cn" class="pill pill-r" style="left:{cx - 40:.0f}px;top:{cy - 40:.0f}px">الصين</div>
</div>''')
    # Ken Burns (alternating zoom-in / zoom-out, small drift)
    zin = i % 2 == 0
    drift = 24 if i % 4 < 2 else -24
    if kind == "map":
        z = f"#{sid}-zoom"
        if s["id"] == "s08":
            js.append(f'tl.fromTo("{z}",{{scale:1.0}},{{scale:1.9,duration:{r(d)},ease:"power2.inOut"}},{r(t)});')
        else:
            js.append(f'tl.fromTo("{z}",{{scale:2.1}},{{scale:2.35,duration:{r(d)},ease:"none"}},{r(t)});')
        js.append(f'tl.fromTo("#{sid}-ring",{{scale:0.3,opacity:0.9}},{{scale:1.6,opacity:0,duration:1.1,ease:"power1.out"}},{r(t + 0.3)});')
        js.append(f'tl.fromTo("#{sid}-ring2",{{scale:0.3,opacity:0.9}},{{scale:1.6,opacity:0,duration:1.1,ease:"power1.out"}},{r(t + 0.9)});')
        js.append(f'tl.fromTo("#{sid}-tw",{{scale:0.4,opacity:0}},{{scale:1,opacity:1,duration:0.35,ease:"back.out(2.2)"}},{r(t + 0.35)});')
        js.append(f'tl.fromTo("#{sid}-cn",{{scale:0.4,opacity:0}},{{scale:1,opacity:1,duration:0.35,ease:"back.out(2.2)"}},{r(t + 0.15)});')
    else:
        a, b = (1.0, 1.08) if zin else (1.08, 1.0)
        if kind == "image":
            a, b = (1.0, 1.07) if zin else (1.07, 1.0)
        js.append(f'tl.fromTo("#{sid}",{{scale:{a},x:{-drift / 2}}},{{scale:{b},x:{drift / 2},duration:{r(d)},ease:"none"}},{r(t)});')
    if round(t, 2) in WHIPS:
        js.append(f'tl.from("#{sid}",{{xPercent:-22,duration:0.26,ease:"expo.out"}},{r(t)});')

# ---------- whip streaks ----------
for k, w in enumerate(WHIPS):
    els.append(f'<div id="whip-{k}" class="clip whip" data-start="{r(w - 0.06)}" data-duration="0.34" data-track-index="5"><div id="whip-{k}-in" class="whip-in"></div></div>')
    js.append(f'tl.fromTo("#whip-{k}-in",{{xPercent:60,opacity:0}},{{xPercent:-60,opacity:0.85,duration:0.17,ease:"power2.in"}},{r(w - 0.06)});')
    js.append(f'tl.to("#whip-{k}-in",{{opacity:0,duration:0.15,ease:"power1.out"}},{r(w + 0.11)});')

# ---------- phone switch-off (s02) ----------
els.append('''<div id="crt" class="clip crt" data-start="3.700" data-duration="0.700" data-track-index="6">
  <div id="crt-top" class="crt-half crt-top"></div><div id="crt-bot" class="crt-half crt-bot"></div><div id="crt-line" class="crt-line"></div>
</div>''')
js.append('tl.fromTo("#crt-top",{scaleY:0},{scaleY:1,duration:0.22,ease:"power3.in"},3.70);')
js.append('tl.fromTo("#crt-bot",{scaleY:0},{scaleY:1,duration:0.22,ease:"power3.in"},3.70);')
js.append('tl.fromTo("#crt-line",{scaleX:1,opacity:0},{scaleX:1,opacity:1,duration:0.02},3.90);')
js.append('tl.to("#crt-line",{scaleX:0.0,scaleY:0.4,duration:0.28,ease:"power2.in"},3.94);')

# ---------- ISS labels ----------
for sid, t, cn, tw in (("s09", 14.40, (110, 1020), (690, 560)),):
    els.append(f'<div id="lbl-{sid}" class="clip" data-start="{r(t + 0.15)}" data-duration="{r(1.49)}" data-track-index="7">'
               f'<div id="lbl-{sid}-cn" class="pill pill-r" style="left:{cn[0]}px;top:{cn[1]}px">الصين</div>'
               f'<div id="lbl-{sid}-tw" class="pill pill-y" style="left:{tw[0]}px;top:{tw[1]}px">تايوان</div></div>')
    js.append(f'tl.from("#lbl-{sid}-cn",{{scale:0.4,opacity:0,duration:0.3,ease:"back.out(2.2)"}},{r(t + 0.15)});')
    js.append(f'tl.from("#lbl-{sid}-tw",{{scale:0.4,opacity:0,duration:0.3,ease:"back.out(2.2)"}},{r(t + 0.35)});')

# ---------- stat cards with counters ----------
dots = "".join(f'<i id="dot-{n}" class="dot"></i>' for n in range(100))
els.append(f'''<div id="stat73" class="clip stat" data-start="23.880" data-duration="2.700" data-track-index="8">
  <div id="stat73-card" class="card">
    <div class="big"><span id="c73" class="num">0</span><span class="of">/100</span></div>
    <div class="grid">{dots}</div>
    <div class="cap">من كل 100 درهم ديال الشرائح</div>
  </div>
</div>''')
js.append('tl.from("#stat73-card",{y:60,opacity:0,duration:0.3,ease:"power3.out"},23.88);')
js.append('(function(){const o={v:0};tl.to(o,{v:73,duration:0.75,ease:"power1.out",onUpdate:()=>{document.getElementById("c73").textContent=Math.round(o.v);}},24.05);})();')
js.append('tl.fromTo(".dot:nth-child(-n+73)",{backgroundColor:"rgba(255,255,255,0.16)"},{backgroundColor:"' + YELLOW + '",duration:0.04,stagger:0.0098},24.05);')
js.append('tl.fromTo("#c73",{scale:1},{scale:1.25,duration:0.1,yoyo:true,repeat:1,ease:"power2.out"},24.80);')

els.append('''<div id="stat63" class="clip stat" data-start="34.680" data-duration="2.960" data-track-index="8">
  <div id="stat63-card" class="card bare">
    <div class="lbl">المبيعات ديال نونبر</div>
    <div class="big"><span class="arrow">▲</span><span id="c63" class="num">0%</span></div>
    <div class="cap">على العام اللي فات</div>
  </div>
</div>''')
js.append('tl.from("#stat63-card",{y:60,opacity:0,duration:0.3,ease:"power3.out"},34.70);')
js.append('(function(){const o={v:0};tl.to(o,{v:63.5,duration:1.25,ease:"power1.out",onUpdate:()=>{document.getElementById("c63").textContent=o.v.toFixed(1)+"%";}},35.0);})();')
js.append('tl.fromTo("#c63",{scale:1},{scale:1.25,duration:0.1,yoyo:true,repeat:1,ease:"power2.out"},36.30);')

els.append('''<div id="stat17" class="clip stat" data-start="37.640" data-duration="3.060" data-track-index="8">
  <div id="stat17-card" class="card bare">
    <div class="big"><span id="c17" class="num">0</span></div>
    <div class="unit">مليار دولار</div>
    <div class="cap">فشهر واحد</div>
  </div>
</div>''')
js.append('tl.from("#stat17-card",{y:60,opacity:0,duration:0.3,ease:"power3.out"},37.66);')
js.append('(function(){const o={v:0};tl.to(o,{v:17,duration:0.95,ease:"power1.out",onUpdate:()=>{document.getElementById("c17").textContent=Math.round(o.v);}},38.0);})();')
js.append('tl.fromTo("#c17",{scale:1},{scale:1.25,duration:0.1,yoyo:true,repeat:1,ease:"power2.out"},38.95);')

# ---------- title (0-3 s) ----------
els.append('<div id="title" class="clip title" data-start="0" data-duration="3.000" data-track-index="9"><h1 id="title-h">شركة وحدة<br/>كتحكم فالعالم</h1></div>')
js.append('tl.fromTo("#title-h",{scale:1.18},{scale:1,duration:0.35,ease:"back.out(1.6)"},0);')
js.append('tl.to("#title-h",{scale:1.04,duration:2.3,ease:"none"},0.4);')
js.append('tl.to("#title-h",{opacity:0,y:-30,duration:0.25,ease:"power2.in"},2.72);')

# ---------- outro logo ----------
els.append('<div id="outro" class="clip outro" data-start="54.900" data-duration="' + r(DUR - 54.9) + '" data-track-index="10">'
           '<div id="outro-card" class="outro-card"><img src="assets/brand/dr3lach-logo.svg" alt="دكتور علاش" /></div></div>')
js.append('tl.fromTo("#outro-card",{scale:0.6,opacity:0},{scale:1,opacity:1,duration:0.45,ease:"back.out(1.8)"},54.9);')

# ---------- corner logo ----------
els.append(f'<img id="logo" class="clip logo" src="assets/brand/dr3lach-watermark.svg" data-start="0" data-duration="{r(DUR)}" data-track-index="11" alt="" />')

# ---------- lower-third legibility gradient ----------
els.append(f'<div id="lt-grad" class="clip lt-grad" data-start="0" data-duration="{r(DUR)}" data-track-index="12"></div>')

# ---------- subtitles ----------
words = TL["words"]
wi = 0
for k, p in enumerate(TL["phrases"]):
    n = len(p["text"].split())
    ws = words[wi:wi + n]; wi += n
    start = p["start"]
    end = TL["phrases"][k + 1]["start"] if k + 1 < len(TL["phrases"]) else DUR
    end = min(end, p["end"] + 0.6) if k + 1 < len(TL["phrases"]) else min(DUR, p["end"] + 0.6)
    spans = []
    for j, (txt, w) in enumerate(zip(p["text"].split(), ws)):
        cls = "w"
        if HL.search(txt): cls += " hl"
        wid = f"sub-{k}-{j}"
        spans.append(f'<span id="{wid}" class="{cls}">{html.escape(txt)}</span>')
        if NUM.search(txt):
            js.append(f'tl.fromTo("#{wid}",{{scale:1.6}},{{scale:1,duration:0.35,ease:"back.out(3)"}},{r(max(start, w["start"]))});')
    els.append(f'<div id="sub-{k}" class="clip sub" data-start="{r(start)}" data-duration="{r(end - start)}" data-track-index="13">'
               f'<p id="sub-{k}-p" dir="rtl">{" ".join(spans)}</p></div>')
    if start > 0.01:
        js.append(f'tl.from("#sub-{k}-p",{{y:22,opacity:0,duration:0.12,ease:"power2.out"}},{r(start)});')

# ---------- audio ----------
els.append(f'<audio id="mix" src="assets/audio/mix.wav" data-start="0" data-duration="{r(DUR)}" data-track-index="20" data-volume="1"></audio>')

CSS = f"""
@font-face {{ font-family: "Cairo"; font-weight: 700; src: url("assets/fonts/Cairo-Bold.ttf") format("truetype"); }}
@font-face {{ font-family: "Cairo"; font-weight: 900; src: url("assets/fonts/Cairo-Black.ttf") format("truetype"); }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1080px; height:1920px; overflow:hidden; background:#000; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; font-family:"Cairo", sans-serif; }}
#bg {{ position:absolute; inset:0; background:#05080d; }}
.shot {{ position:absolute; left:0; top:0; width:1080px; height:1920px; object-fit:cover; }}
.shot.img {{ left:-81px; top:-144px; width:1242px; height:2208px; }}
.map {{ overflow:hidden; background:#050b14; }}
.map-zoom {{ position:absolute; left:0; top:0; width:1080px; height:1920px; }}
.map-img {{ position:absolute; left:0; top:0; width:1080px; height:1920px; }}
.ring {{ position:absolute; width:180px; height:180px; border-radius:50%; border:6px solid {YELLOW}; opacity:0; }}
.pill {{ position:absolute; padding:6px 30px 12px; border-radius:999px; font-weight:900; font-size:60px; line-height:1.25;
        color:#111; box-shadow:0 10px 30px rgba(0,0,0,.55); white-space:nowrap; }}
.pill-y {{ background:{YELLOW}; }}
.pill-r {{ background:#e2484f; color:#fff; }}
.whip {{ position:absolute; inset:0; overflow:hidden; }}
.whip-in {{ position:absolute; left:-40%; top:0; width:180%; height:100%;
  background: repeating-linear-gradient(180deg, rgba(255,255,255,0) 0px, rgba(255,255,255,.55) 3px, rgba(255,255,255,0) 18px, rgba(220,235,255,.25) 46px, rgba(255,255,255,0) 70px); }}
.crt {{ position:absolute; inset:0; }}
.crt-half {{ position:absolute; left:0; width:1080px; height:960px; background:#000; }}
.crt-top {{ top:0; transform-origin:50% 0%; }}
.crt-bot {{ top:960px; transform-origin:50% 100%; }}
.crt-line {{ position:absolute; left:0; top:954px; width:1080px; height:12px; background:#eaf6ff; box-shadow:0 0 30px 8px rgba(190,225,255,.9); opacity:0; }}
.stat {{ position:absolute; inset:0; }}
.card {{ position:absolute; left:140px; top:330px; width:800px; padding:40px 50px 46px; border-radius:36px; text-align:center;
        background:rgba(6,10,18,.72); border:2px solid rgba(255,255,255,.12); box-shadow:0 30px 80px rgba(0,0,0,.6); }}
.card.bare {{ background:rgba(6,10,18,.55); }}
.big {{ direction:ltr; font-weight:900; color:{YELLOW}; font-size:230px; line-height:1.0; text-shadow:0 8px 30px rgba(0,0,0,.6); }}
.big .num {{ display:inline-block; }}
.big .of {{ font-size:90px; color:#fff; opacity:.9; margin-left:10px; }}
.big .arrow {{ font-size:110px; vertical-align:middle; margin-right:16px; color:#3ddc84; }}
.unit {{ font-weight:900; font-size:92px; color:{YELLOW}; line-height:1.1; margin-top:4px; }}
.lbl {{ font-weight:700; font-size:52px; color:#fff; opacity:.92; margin-bottom:6px; }}
.cap {{ font-weight:700; font-size:46px; color:#fff; opacity:.9; margin-top:18px; }}
.grid {{ direction:rtl; display:grid; grid-template-columns:repeat(10, 40px); gap:10px; justify-content:center; margin-top:26px; }}
.dot {{ display:block; width:40px; height:40px; border-radius:50%; background:rgba(255,255,255,.16); }}
.title {{ position:absolute; inset:0; display:flex; align-items:center; justify-content:center; }}
.title h1 {{ direction:rtl; text-align:center; font-weight:900; font-size:124px; line-height:1.3; color:#fff; margin-top:-220px;
            text-shadow:0 8px 0 #000, 0 0 40px rgba(0,0,0,.85), 0 14px 40px rgba(0,0,0,.9); -webkit-text-stroke:4px #000; paint-order:stroke fill; }}
.outro {{ position:absolute; inset:0; }}
.outro-card {{ position:absolute; left:110px; top:560px; width:860px; padding:46px 40px; border-radius:40px; background:#fffaf0;
              border:8px solid #1a1a1a; box-shadow:0 30px 90px rgba(0,0,0,.7); }}
.outro-card img {{ display:block; width:780px; height:auto; }}
.logo {{ position:absolute; left:52px; top:132px; width:150px; height:150px; opacity:.95; filter:none; }}
.lt-grad {{ position:absolute; left:0; top:1080px; width:1080px; height:840px; background:linear-gradient(180deg, rgba(0,0,0,0) 0%, rgba(0,0,0,.42) 38%, rgba(0,0,0,.42) 70%, rgba(0,0,0,.1) 100%); }}
.sub {{ position:absolute; left:130px; top:1290px; width:820px; display:flex; justify-content:center; }}
.sub p {{ text-align:center; font-weight:700; font-size:82px; line-height:1.32; color:#fff;
         -webkit-text-stroke:12px #000; paint-order:stroke fill; text-shadow:0 6px 20px rgba(0,0,0,.65); }}
.sub .w {{ display:inline-block; }}
.sub .hl {{ color:{YELLOW}; font-size:1.16em; }}
"""

page = f"""<!doctype html>
<html lang="ar">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>TSMC — شركة وحدة كتحكم فالعالم</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>{CSS}</style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{r(DUR)}" data-width="1080" data-height="1920" data-fps="30">
      <div id="bg"></div>
      {chr(10).join('      ' + e for e in els)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
{chr(10).join('      ' + j for j in js)}
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
"""
open("tsmc/index.html", "w").write(page)
print("duration", DUR, "elements", len(els), "tweens", len(js))
