"""Generate index.html (HyperFrames composition) from scripts/shotlist.json + output/timeline.json.
Every timed element is written statically into the HTML (editable in the HyperFrames app)."""
import json, os, re, html

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TL = json.load(open(f"{H}/output/timeline.json", encoding="utf-8"))
SHOTS = json.load(open(f"{H}/scripts/shotlist.json"))
DUR = round(TL["voice_duration"] + 0.5, 2)          # 51.94
RED, YEL = "#C1272D", "#F5B700"
WHIPS = [6.40, 15.93, 23.82, 28.13, 38.34, 42.01, 47.73]   # big section changes (whoosh in the mix)

KEYWORDS = {"شهادة", "السكنى", "الطابع", "المقدمين", "الشيوخ", "المجلس", "التأديبي", "العزل", "العدالة"}
def is_kw(tok):
    t = re.sub(r"[^\u0621-\u064A]", "", tok)
    variants = {t}
    if t.startswith("و"): variants.add(t[1:])
    if t.startswith("لل"): variants.add("ال" + t[2:])
    return bool(variants & KEYWORDS)

def word_time(word):
    for c in TL["cues"]:
        for w in c["words"]:
            if re.sub(r"[^\u0621-\u064A]", "", w["w"]) == word: return w["start"]
    raise KeyError(word)

T_HESPRESS = word_time("هسبريس")
T_CASA = word_time("جهة")
T_MARR = word_time("مراكش")
T_AZL = word_time("للعزل")
T_ADALA = word_time("للعدالة")
T_DIR = word_time("دير")
T_ABONI = word_time("أبوني")
T_YOUSLAK = word_time("يوصلك")

out = []
A = out.append
A(f"""<!doctype html>
<html lang="ar" dir="rtl" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="assets/vendor/gsap.min.js"></script>
<style>
@font-face {{ font-family: "Lalezar"; src: url("assets/fonts/Lalezar-Regular.ttf") format("truetype"); font-weight: 400; }}
@font-face {{ font-family: "Tajawal"; src: url("assets/fonts/Tajawal-ExtraBold.ttf") format("truetype"); font-weight: 800; }}
@font-face {{ font-family: "Tajawal"; src: url("assets/fonts/Tajawal-Black.ttf") format("truetype"); font-weight: 900; }}
@font-face {{ font-family: "Alexandria"; src: url("assets/fonts/Alexandria-VF.ttf") format("truetype"); font-weight: 100 900; }}
:root {{ --red: {RED}; --yellow: {YEL}; --ink: #ffffff; }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
#root {{ position: relative; width: 100%; height: 100%; overflow: hidden; background: #000; direction: rtl; }}
.kb {{ position: absolute; inset: 0; overflow: hidden; }}
.kb video {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; }}
#shade-top {{ position: absolute; left: 0; top: 0; width: 1080px; height: 420px; z-index: 40;
  background: linear-gradient(to bottom, rgba(0,0,0,.55), rgba(0,0,0,0)); }}
#shade-bottom {{ position: absolute; left: 0; bottom: 0; width: 1080px; height: 900px; z-index: 40;
  background: linear-gradient(to top, rgba(0,0,0,.62) 0%, rgba(0,0,0,.35) 55%, rgba(0,0,0,0) 100%); }}
#logo {{ position: absolute; top: 120px; right: 56px; width: 150px; height: 150px; z-index: 90; }}
/* title card */
#title {{ position: absolute; left: 0; top: 640px; width: 1080px; z-index: 70; text-align: center; }}
#title .t-in {{ display: block; padding: 0 90px; font-family: "Lalezar"; font-size: 132px; line-height: 1.18; color: #fff;
  text-shadow: 0 6px 0 #000, 0 10px 28px rgba(0,0,0,.85), 0 0 2px #000; }}
#title .red {{ color: var(--red); }}
/* lower third */
#lt {{ position: absolute; right: 90px; top: 1010px; z-index: 72; }}
#lt .lt-bar {{ display: inline-block; background: var(--red); padding: 16px 34px 20px; border-radius: 6px;
  box-shadow: 0 8px 24px rgba(0,0,0,.45); transform-origin: right center; }}
#lt .lt-txt {{ display: block; font-family: "Alexandria"; font-weight: 800; font-size: 46px; color: #fff; line-height: 1.2; }}
/* region labels */
.region {{ position: absolute; right: 90px; top: 330px; z-index: 72; }}
.region .r-in {{ display: inline-flex; align-items: center; gap: 16px; background: rgba(10,10,10,.78);
  border-right: 10px solid var(--red); padding: 14px 28px 16px; border-radius: 6px; }}
.region .r-dot {{ width: 18px; height: 18px; border-radius: 50%; background: var(--yellow); }}
.region .r-txt {{ font-family: "Alexandria"; font-weight: 800; font-size: 40px; color: #fff; }}
/* big stamped words */
.bigword {{ position: absolute; left: 0; top: 600px; width: 1080px; z-index: 75; text-align: center; }}
.bigword .bw-in {{ display: inline-block; font-family: "Lalezar"; font-size: 210px; line-height: 1.1; color: var(--red);
  padding: 10px 60px 0; border: 14px solid var(--red); border-radius: 18px; background: rgba(255,255,255,.88);
  box-shadow: 0 0 0 6px rgba(255,255,255,.88), 0 20px 50px rgba(0,0,0,.6); }}
/* captions */
#captions {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; z-index: 80; pointer-events: none; }}
.cap {{ position: absolute; left: 130px; width: 820px; bottom: 520px; text-align: center; }}
.cap .c-in {{ display: block; font-family: "Tajawal"; font-weight: 800; font-size: 76px; line-height: 1.32; color: #fff;
  -webkit-text-stroke: 10px #000; paint-order: stroke fill; text-shadow: 0 6px 18px rgba(0,0,0,.55); }}
.cap .w {{ display: inline-block; margin: 0 6px; }}
.cap .kw {{ margin: 0 22px; }}
.cap .kw {{ color: var(--yellow); font-weight: 900; font-size: 1.16em; }}
/* call to action */
#cta {{ position: absolute; left: 0; top: 700px; width: 1080px; z-index: 78; text-align: center; }}
#cta .cta-row {{ display: inline-flex; align-items: center; gap: 30px; direction: rtl; }}
#cta .btn {{ display: inline-block; background: var(--red); color: #fff; font-family: "Lalezar"; font-size: 118px; line-height: 1;
  padding: 34px 70px 22px; border-radius: 26px; box-shadow: 0 12px 0 #7d151a, 0 24px 50px rgba(0,0,0,.55); }}
#cta .bell {{ width: 150px; height: 150px; transform-origin: 50% 10%; }}
#notif {{ position: absolute; left: 70px; top: 360px; width: 940px; z-index: 85; }}
#notif .n-in {{ display: flex; align-items: center; gap: 26px; background: rgba(250,250,250,.96); border-radius: 34px;
  padding: 26px 34px; box-shadow: 0 18px 50px rgba(0,0,0,.5); direction: rtl; }}
#notif .n-txt, #notif .n-t1, #notif .n-t2 {{ display: block; }}
#notif .n-ico {{ display: block; width: 96px; height: 96px; border-radius: 22px; background: #111; flex: none; overflow: hidden; }}
#notif .n-ico img {{ display: block; width: 96px; height: 96px; }}
#notif .n-t1 {{ font-family: "Alexandria"; font-weight: 800; font-size: 34px; color: #111; }}
#notif .n-t2 {{ font-family: "Tajawal"; font-weight: 800; font-size: 38px; color: #333; margin-top: 4px; }}
#flash {{ position: absolute; inset: 0; background: #fff; opacity: 0; z-index: 60; pointer-events: none; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
""")
# --- footage
for i, s in enumerate(SHOTS):
    d = round(s["t1"] - s["t0"], 3)
    A(f'  <div class="kb" id="kb-{s["id"]}" style="z-index:{i + 1}"><video id="{s["id"]}" class="clip" src="assets/footage/{s["id"]}.mp4" '
      f'data-start="{s["t0"]}" data-duration="{d}" data-track-index="0" muted playsinline></video></div>\n')
A('  <div id="flash"></div>\n  <div id="shade-top"></div>\n  <div id="shade-bottom"></div>\n')
A(f'  <img id="logo" class="clip" src="assets/logo/dr3lach-watermark.png" data-start="0" data-duration="{DUR}" data-track-index="1" alt="" />\n')
# --- title 0-3 s
A('  <div id="title" class="clip" data-start="0" data-duration="3" data-track-index="2"><span class="t-in" id="title-in">'
  'الداخلية كتحيد <span class="red">الطابع</span> للمقدمين</span></div>\n')
# --- lower third
lt0 = round(T_HESPRESS - 0.15, 2)
A(f'  <div id="lt" class="clip" data-start="{lt0}" data-duration="3.4" data-track-index="2"><span class="lt-bar" id="lt-bar">'
  f'<span class="lt-txt" id="lt-txt">حسب هسبريس</span></span></div>\n')
# --- region labels
for rid, t, txt, dur in [("casa", T_CASA, "الدار البيضاء - سطات", 2.35), ("marr", T_MARR - 0.2, "مراكش - آسفي", 2.2)]:
    A(f'  <div id="lbl-{rid}" class="region clip" data-start="{round(t, 2)}" data-duration="{dur}" data-track-index="3">'
      f'<span class="r-in" id="lbl-{rid}-in"><span class="r-dot"></span><span class="r-txt">{txt}</span></span></div>\n')
# --- stamped big words
for bid, t, txt in [("azl", T_AZL, "العزل"), ("adala", T_ADALA, "العدالة")]:
    A(f'  <div id="bw-{bid}" class="bigword clip" data-start="{round(t - 0.05, 2)}" data-duration="1.45" data-track-index="2">'
      f'<span class="bw-in" id="bw-{bid}-in">{txt}</span></div>\n')
# --- CTA + notification
cta0 = round(T_DIR - 0.1, 2)
A(f'''  <div id="cta" class="clip" data-start="{cta0}" data-duration="{round(DUR - cta0, 2)}" data-track-index="2">
    <span class="cta-row" id="cta-row">
      <span class="btn" id="cta-btn">أبوني</span>
      <svg class="bell" id="cta-bell" viewBox="0 0 100 100"><path d="M50 8c-4 0-7 3-7 7v3c-13 3-22 15-22 29v18l-8 10v4h74v-4l-8-10V47c0-14-9-26-22-29v-3c0-4-3-7-7-7z" fill="{YEL}" stroke="#111" stroke-width="5" stroke-linejoin="round"/><path d="M38 83c1 7 6 11 12 11s11-4 12-11" fill="{YEL}" stroke="#111" stroke-width="5"/></svg>
    </span>
  </div>
  <div id="notif" class="clip" data-start="{round(T_YOUSLAK - 0.1, 2)}" data-duration="{round(DUR - T_YOUSLAK + 0.1, 2)}" data-track-index="3">
    <span class="n-in" id="notif-in"><span class="n-ico"><img src="assets/logo/dr3lach-watermark.png" alt="" /></span>
      <span class="n-txt"><span class="n-t1">دكتور علاش · دابا</span><span class="n-t2">جديد: شكون غادي يعوض المقدمين؟</span></span></span>
  </div>
''')
# --- captions
A('  <div id="captions" data-track-kind="captions">\n')
cues = TL["cues"]
for k, c in enumerate(cues):
    st = max(0.1, round(c["start"] - 0.06, 3))
    en = round(cues[k + 1]["start"] - 0.06, 3) if k + 1 < len(cues) else DUR
    # never hold a caption across a long pause (>0.6 s): close 0.25 s after the last word
    en = min(en, round(c["end"] + 0.45, 3)) if k + 1 < len(cues) and cues[k + 1]["start"] - c["end"] > 0.6 else en
    words = " ".join(f'<span class="w{" kw" if is_kw(w["w"]) else ""}" id="c{k}w{j}">{html.escape(w["w"])}</span>' for j, w in enumerate(c["words"]))
    A(f'    <div class="cap clip" id="cap{k}" data-start="{st}" data-duration="{round(en - st, 3)}" data-track-index="4"><span class="c-in" id="cap{k}-in">{words}</span></div>\n')
A('  </div>\n')
A(f'  <audio id="mix" class="clip" src="assets/audio/final_mix.wav" data-start="0" data-duration="{DUR}" data-track-index="5" data-volume="1"></audio>\n')
A("</div>\n<script>\nconst tl = gsap.timeline({ paused: true });\n")
# Ken Burns on the untimed wrappers (scale only; alternate push-in / pull-out)
for i, s in enumerate(SHOTS):
    d = round(s["t1"] - s["t0"], 3)
    a, b = (1.0, 1.09) if i % 2 == 0 else (1.09, 1.0)
    A(f'tl.fromTo("#kb-{s["id"]}", {{ scale: {a} }}, {{ scale: {b}, duration: {d}, ease: "sine.inOut" }}, {s["t0"]});\n')
# whip-in on big section changes + white flash frame
for n, t in enumerate(WHIPS):
    ir = "" if n == 0 else ", immediateRender: false"
    sid = next(s["id"] for s in SHOTS if abs(s["t0"] - t) < 0.01)
    A(f'tl.fromTo("#{sid}", {{ x: 260 }}, {{ x: 0, duration: 0.28, ease: "expo.out" }}, {t});\n')
    A(f'tl.fromTo("#flash", {{ opacity: 0.55 }}, {{ opacity: 0, duration: 0.16, ease: "power2.out"{ir} }}, {t});\n')
# title: on screen at frame 0 (thumbnail), settles, then blurs out
A('tl.fromTo("#title-in", { scale: 1.08 }, { scale: 1, duration: 0.7, ease: "expo.out" }, 0);\n')
A('tl.to("#title-in", { opacity: 0, filter: "blur(10px)", duration: 0.22, ease: "power2.in" }, 2.72);\n')
# lower third wipe
A(f'tl.fromTo("#lt-bar", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.35, ease: "expo.out" }}, {lt0});\n')
A(f'tl.fromTo("#lt-txt", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.2 }}, {lt0 + 0.18});\n')
A(f'tl.to("#lt-bar", {{ opacity: 0, x: 60, duration: 0.2, ease: "power2.in" }}, {lt0 + 3.15});\n')
for rid, t, dur in [("casa", T_CASA, 2.35), ("marr", T_MARR - 0.2, 2.2)]:
    t = round(t, 2)
    A(f'tl.fromTo("#lbl-{rid}-in", {{ opacity: 0, x: 80 }}, {{ opacity: 1, x: 0, duration: 0.35, ease: "expo.out" }}, {t});\n')
    A(f'tl.to("#lbl-{rid}-in", {{ opacity: 0, duration: 0.18 }}, {round(t + dur - 0.2, 2)});\n')
# stamp effect: slams in from large, tiny overshoot, frame shake, then fades
for bid, t in [("azl", T_AZL), ("adala", T_ADALA)]:
    t0 = round(t - 0.05, 2)
    A(f'tl.fromTo("#bw-{bid}-in", {{ scale: 2.4, opacity: 0, rotation: -14 }}, {{ scale: 1, opacity: 1, rotation: -7, duration: 0.14, ease: "power4.in" }}, {t0});\n')
    A(f'tl.fromTo("#bw-{bid}-in", {{ scale: 1 }}, {{ scale: 1.05, duration: 0.08, yoyo: true, repeat: 1, ease: "power1.out", immediateRender: false }}, {t0 + 0.14});\n')
    sid = next(s["id"] for s in SHOTS if s["t0"] <= t < s["t1"])
    A(f'tl.fromTo("#kb-{sid}", {{ x: -14, y: 10 }}, {{ x: 0, y: 0, duration: 0.3, ease: "elastic.out(1, 0.35)" }}, {t0 + 0.14});\n')
    A(f'tl.to("#bw-{bid}-in", {{ opacity: 0, scale: 0.94, duration: 0.2, ease: "power2.in" }}, {t0 + 1.2});\n')
# captions: group pops in; keywords pop on their own word
for k, c in enumerate(cues):
    st = max(0.1, round(c["start"] - 0.06, 3))
    A(f'tl.fromTo("#cap{k}-in", {{ opacity: 0, scale: 0.92, y: 14 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.14, ease: "back.out(2)" }}, {st});\n')
    for j, w in enumerate(c["words"]):
        if is_kw(w["w"]):
            A(f'tl.fromTo("#c{k}w{j}", {{ scale: 1 }}, {{ scale: 1.12, duration: 0.13, yoyo: true, repeat: 1, ease: "power2.out" }}, {max(st, round(w["start"] - 0.03, 3))});\n')
# CTA: button pops on "دير", presses on "أبوني", bell rings on "يوصلك"
A(f'tl.fromTo("#cta-row", {{ scale: 0.4, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.38, ease: "back.out(2.2)" }}, {cta0});\n')
A(f'tl.fromTo("#cta-btn", {{ scale: 1 }}, {{ scale: 0.9, duration: 0.09, yoyo: true, repeat: 1, ease: "power2.out" }}, {round(T_ABONI, 2)});\n')
A(f'tl.to("#cta-btn", {{ backgroundColor: "#3a3a3a", boxShadow: "0 12px 0 #1d1d1d, 0 24px 50px rgba(0,0,0,.55)", duration: 0.12 }}, {round(T_ABONI + 0.1, 2)});\n')
A(f'tl.fromTo("#cta-bell", {{ rotation: 0 }}, {{ keyframes: {{ rotation: [0, 22, -20, 16, -12, 8, -4, 0] }}, duration: 0.9, ease: "none" }}, {round(T_YOUSLAK - 0.05, 2)});\n')
A(f'tl.fromTo("#notif-in", {{ y: -260, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.45, ease: "expo.out" }}, {round(T_YOUSLAK - 0.1, 2)});\n')
A('window.__timelines["main"] = tl;\n</script>\n</body>\n</html>\n')
open(f"{H}/index.html", "w", encoding="utf-8").write("".join(out))
print("index.html written; duration", DUR, "cues", len(cues), "shots", len(SHOTS))
