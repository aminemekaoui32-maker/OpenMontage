"""Generate the HyperFrames project (med_video/hf/) from output/timeline.json + graded footage.

Usage: build_composition.py <timeline.json> <mix_audio> [--grade]
  --grade  (re)build colour-graded 1080x1920 copies of every shot into hf/assets/footage/
"""
import html, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
HF = os.path.join(HERE, "hf")
W, H = 1080, 1920

# shot -> (anchor chunk index, media offset seconds, ken-burns move, focus_x for stills)
SHOTS = [  # anchored on the chunks of script v2 (output/timeline.json)
    ("hook_walk", 0, 0.5, "out"), ("hook_salt", 1, 0.0, "in"), ("hook_space", 2, 0, "out"),
    ("climax_gibaerial", 3, 0.0, "in"), ("story_crust", 4, 0.0, "left"),
    ("story_map", 5, 0, "in"), ("climax_gibiss", 6, 0, "out"), ("climax_waves", 7, 0.0, "in"),
    ("story_maprif", 8, 0, "rif"), ("story_rif", 10, 0.0, "in"), ("story_canal", 11, 0, "in"),
    ("story_sun", 12, 0.0, "in"), ("story_cracked", 13, 0.0, "out"), ("story_seabed", 14, 0.0, "left"),
    ("story_drymap", 15, 0, "in"),
    ("hook2_storm", 16, 0.0, "in"), ("hook2_wave", 17, 0.0, "in"),
    ("climax_floodmap", 18, 0, "in"), ("climax_breakers", 19, 0.0, "in"), ("climax_torrent", 20, 0.0, "in"),
    ("climax_falls", 21, 0.0, "out"), ("climax_niagara", 22, 0.0, "in"), ("hook2_wave", 23, 3.0, "out"),
    ("hook_space", 24, 0, "in"),
    ("climax_gibspace", 25, 0, "out"), ("climax_gibaerial", 27, 3.0, "out"), ("climax_coast", 28, 1.0, "left"),
    ("outro_swim", 29, 0.0, "in"), ("outro_sunset", 31, 0.0, "out"),
]
WHIP_AT_SECTIONS = True
# used only if a Wikimedia still could not be downloaded (rate limits): nearest-meaning substitute
FALLBACK = {"climax_tangier": "climax_coast"}
GRADE = ("eq=contrast=1.08:saturation=1.12:gamma=0.97,"
         "colorbalance=rs=-0.03:bs=0.04:rh=0.04:bh=-0.04,"
         "vignette=angle=PI/5")


def sh(*a): subprocess.run(a, check=True)


def grade_assets(credits):
    out = os.path.join(HF, "assets", "footage"); os.makedirs(out, exist_ok=True)
    for c in credits:
        src = os.path.join(REPO, c["file"]); name = os.path.basename(src)
        if not os.path.exists(src): continue
        dst = os.path.join(out, name)
        if os.path.exists(dst) and os.path.getmtime(dst) > os.path.getmtime(src): continue
        if name.endswith(".mp4"):
            sh("ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src, "-vf", GRADE + ",format=yuv420p",
               "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-g", "15", "-an", dst)
        else:
            fx = c.get("focus_x", .5)
            # crop a 9:16 window around focus_x out of the 2400px-tall still (keeps room for Ken Burns)
            sh("ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src, "-vf",
               f"scale=-2:2400,crop='min(iw,ih*9/16*1.25)':ih:'max(0,min(iw-min(iw,ih*9/16*1.25),{fx}*iw-min(iw,ih*9/16*1.25)/2))':0,"
               f"scale=1350:2400:force_original_aspect_ratio=increase,crop=1350:2400," + GRADE, "-q:v", "2", dst)


def fonts_css(prefix="assets/fonts/"):
    return (f"@font-face{{font-family:'Cairo';font-weight:700;src:url('{prefix}Cairo-Bold.ttf')}}"
            f"@font-face{{font-family:'Cairo';font-weight:900;src:url('{prefix}Cairo-Black.ttf')}}"
            f"@font-face{{font-family:'Lalezar';src:url('{prefix}Lalezar-Regular.ttf')}}")


def shots_scene(tl, D):
    chunks = tl["chunks"]
    starts = [0.0 if i == 0 else round(chunks[a]["start"] - 0.08, 3) for i, (_, a, _, _) in enumerate(SHOTS)]
    ends = starts[1:] + [D]
    section_starts = [s["start"] for s in tl["sections"][1:]]
    whips = set()
    for ss in section_starts:  # the shot whose start is nearest a section start gets a whip-in
        k = min(range(len(starts)), key=lambda i: abs(starts[i] - (ss - 0.08)))
        if abs(starts[k] - (ss - 0.08)) < 0.6 and k > 0: whips.add(k)
    els, js = [], []
    for i, ((shot, _, moff, move), s, e) in enumerate(zip(SHOTS, starts, ends)):
        dur = round(e - s, 3)
        have = lambda n: [e for e in ("mp4", "jpg") if os.path.exists(os.path.join(HF, "assets/footage", f"{n}.{e}"))]
        if not have(shot) and shot in FALLBACK:
            print(f"  ! {shot} missing -> substitute {FALLBACK[shot]}"); shot = FALLBACK[shot]; moff = 1.0
        ext = have(shot)[0]
        src = f"assets/footage/{shot}.{ext}"
        z = 10 + i
        media = (f'<video id="v{i}" class="clip media" src="{src}" data-start="{s}" data-duration="{dur}" '
                 f'data-media-start="{moff}" data-hf-media-start-basis="local" data-track-index="0" muted playsinline></video>' if ext == "mp4" else
                 f'<img id="v{i}" class="clip media" src="{src}" data-start="{s}" data-duration="{dur}" data-hf-media-start-basis="local" data-track-index="0" alt="">')
        els.append(f'<div id="kb{i}" class="kb" style="z-index:{z}"><div id="wp{i}" class="wp">{media}</div></div>')
        # Ken Burns (on the untimed wrapper)
        a, b = {"in": ((1.04, 0, 0), (1.16, 0, -20)), "out": ((1.16, 0, -20), (1.04, 0, 0)),
                "left": ((1.14, 40, 0), (1.14, -40, 0)), "right": ((1.14, -40, 0), (1.14, 40, 0)),
                "rif": ((1.05, 0, 0), (1.75, 0, 0))}[move]
        origin = ',transformOrigin:"22% 56%"' if move == "rif" else ""
        ease = "power2.inOut" if move == "rif" else "none"
        js.append(f'tl.fromTo("#kb{i}",{{scale:{a[0]},x:{a[1]},y:{a[2]}{origin}}},{{scale:{b[0]},x:{b[1]},y:{b[2]}{origin},duration:{dur},ease:"{ease}"}},{s});')
        if i in whips:  # whip: outgoing smears left, incoming lands blurred from the right and sharpens
            js.append(f'tl.fromTo("#wp{i-1}",{{x:0,filter:"blur(0px)"}},{{x:-260,filter:"blur(18px)",duration:0.16,ease:"power3.in",immediateRender:false}},{round(s-0.16,3)});')
            js.append(f'tl.fromTo("#wp{i}",{{x:260,filter:"blur(18px)"}},{{x:0,filter:"blur(0px)",duration:0.22,ease:"expo.out",immediateRender:false}},{s});')
    # earthquake shake on "الأرض تحركات" and impact punch on "تسدات"
    def chunk_with(word):
        return next(c for c in chunks if word in c["text"])
    t_move = chunk_with("تحركات")["words"][-1]["start"]
    t_close = chunk_with("تسدات")["words"][-1]["start"]
    js.append(f'(function(){{const o={{p:0}};tl.fromTo(o,{{p:0}},{{p:1,duration:0.7,ease:"none",immediateRender:false,onUpdate:function(){{'
              f'const a=(1-o.p)*14;gsap.set("#shake",{{x:Math.sin(o.p*70)*a,y:Math.cos(o.p*53)*a*0.6}});}}}},{t_move});}})();')
    js.append(f'tl.fromTo("#shake",{{scale:1.08}},{{scale:1,duration:0.35,ease:"expo.out",immediateRender:false}},{t_close});')
    js.append(f'tl.set("#shake",{{x:0,y:0}},{round(t_move + 0.72, 3)});')
    body = "\n".join(els)
    return f"""<template>
<style>
#root{{position:absolute;inset:0;overflow:hidden;background:#000}}
#shake{{position:absolute;inset:0}}
.kb{{position:absolute;inset:0;transform-origin:50% 45%}}
.wp{{position:absolute;inset:0}}
.media{{position:absolute;left:0;top:0;width:{W}px;height:{H}px;object-fit:cover}}
</style>
<div id="root" data-composition-id="shots" data-width="{W}" data-height="{H}">
<div id="shake">
{body}
</div>
</div>
<script>
const tl = gsap.timeline({{paused:true}});
{chr(10).join(js)}
window.__timelines["shots"] = tl;
</script>
</template>""", whips, starts


def caption_size(words, max_w=840, base=84, floor=56):
    """font px so the chunk fits on ONE line (measured with Cairo Bold + raqm shaping); None -> wrap at 70px"""
    from PIL import ImageFont
    f = ImageFont.truetype(os.path.join(REPO, "assets/fonts/Cairo-Bold.ttf"), 100, layout_engine=ImageFont.Layout.RAQM)
    w = sum(f.getlength(x["text"], direction="rtl") * (1.16 if x.get("hl") else 1) for x in words)
    w += f.getlength(" ") * (len(words) - 1) + 22   # + text-stroke
    size = min(base, int(100 * max_w / w))
    return size if size >= floor else None


def captions_scene(tl, D):
    els, js = [], []
    for i, c in enumerate(tl["chunks"]):
        s = round(max(0.1, c["start"] - 0.06), 3)
        nxt = tl["chunks"][i + 1]["start"] - 0.06 if i + 1 < len(tl["chunks"]) else D
        e = round(min(nxt, max(c["end"] + 0.25, s + 0.8)), 3) if i + 1 < len(tl["chunks"]) else round(D, 3)
        fs = caption_size(c["words"])
        style = f"font-size:{fs}px;white-space:nowrap" if fs else "font-size:70px"
        spans = []
        for j, w in enumerate(c["words"]):
            cls = "w hl" if w.get("hl") else "w"
            txt = html.escape(w["text"])
            if "counter" in w:
                tc = round(max(s, w["start"] - 0.05), 3)   # count up as the number is spoken (shows 0 until then)
                spans.append(f'<span class="{cls} num" id="n{i}_{j}" data-to="{w["counter"]}">0</span>')
                js.append(f'(function(){{const el=document.getElementById("n{i}_{j}");const o={{v:0}};'
                          f'tl.fromTo(o,{{v:0}},{{v:{w["counter"]},duration:0.6,ease:"power2.out",onUpdate:function(){{el.textContent=Math.round(o.v);}}}},{tc});'
                          f'tl.set(el,{{scale:1}},{s});tl.fromTo(el,{{scale:1.6}},{{scale:1,duration:0.45,ease:"back.out(2)",immediateRender:false}},{tc});}})();')
            elif w.get("hl"):
                spans.append(f'<span class="{cls}" id="h{i}_{j}">{txt}</span>')
                tw = round(max(s, w["start"] - 0.05), 3)   # full size in white until spoken, then pops to yellow (no layout gap)
                js.append(f'tl.set("#h{i}_{j}",{{color:"#ffffff",scale:1}},{s});')
                js.append(f'tl.fromTo("#h{i}_{j}",{{scale:1.3,color:"#F5B700"}},{{scale:1,color:"#F5B700",duration:0.35,ease:"back.out(2.2)",immediateRender:false}},{tw});')
            else:
                spans.append(f'<span class="{cls}">{txt}</span>')
        els.append(f'<div id="c{i}" class="clip cap" data-start="{s}" data-duration="{round(e - s, 3)}" data-track-index="1">'
                   f'<div class="line" id="l{i}" style="{style}">{" ".join(spans)}</div></div>')
        js.append(f'tl.fromTo("#l{i}",{{scale:0.9,opacity:0}},{{scale:1,opacity:1,duration:0.14,ease:"expo.out"}},{s});')
    return f"""<template>
<style>
{fonts_css()}
#root{{position:absolute;inset:0}}
.cap{{position:absolute;left:0;right:0;top:1270px;text-align:center;direction:rtl;overflow:visible}}
.line{{display:inline-block;max-width:900px;font-family:'Cairo';font-weight:700;line-height:1.35;color:#fff;
  -webkit-text-stroke:11px #000;paint-order:stroke fill;text-shadow:0 6px 18px rgba(0,0,0,.55)}}
.w{{display:inline-block}}
.hl{{color:#F5B700;font-size:1.16em}}
</style>
<div id="root" data-composition-id="captions" data-width="{W}" data-height="{H}" data-layout-allow-caption-zone>
{chr(10).join(els)}
</div>
<script>
const tl = gsap.timeline({{paused:true}});
{chr(10).join(js)}
window.__timelines["captions"] = tl;
</script>
</template>"""


def overlay_scene(tl, D, logo_svg):
    end_t = round(tl["chunks"][-2]["start"] - 0.1, 3)   # end card from "كنتي عارف؟"
    return f"""<template>
<style>
{fonts_css()}
#root{{position:absolute;inset:0}}
#ov-title{{position:absolute;left:0;right:0;top:600px;text-align:center;direction:rtl}}
#ov-title .t{{display:inline-block;font-family:'Cairo';font-weight:900;font-size:128px;line-height:1.15;color:#fff;
  text-shadow:0 8px 0 #000,0 0 40px rgba(0,0,0,.85),0 14px 50px rgba(0,0,0,.7);max-width:960px}}
#ov-logo{{position:absolute;right:44px;top:140px;width:210px;height:210px}}
#ov-logo svg{{width:100%;height:100%}}
#ov-dim{{position:absolute;inset:0;background:#000}}
#ov-char{{position:absolute;left:240px;top:520px;width:600px;height:600px}}
#ov-char img{{width:100%;height:100%}}
</style>
<div id="root" data-composition-id="overlay" data-width="{W}" data-height="{H}">
  <div id="ov-title" class="clip" data-start="0" data-duration="3" data-track-index="2"><span class="t" id="ov-tt">البحر الأبيض المتوسط نشف!</span></div>
  <div id="ov-dim" class="clip" data-start="{end_t}" data-duration="{round(D - end_t, 3)}" data-track-index="2" style="opacity:0"></div>
  <div id="ov-char" class="clip" data-start="{end_t}" data-duration="{round(D - end_t, 3)}" data-track-index="3"><img id="ov-chimg" src="assets/brand/dr3lach-character-talking.png" alt=""></div>
  <div id="ov-logo" class="clip" data-start="0" data-duration="{D}" data-track-index="4"><div id="ov-lg">{logo_svg}</div></div>
</div>
<script>
const tl = gsap.timeline({{paused:true}});
tl.fromTo("#ov-tt",{{opacity:0,scale:1.25,filter:"blur(14px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.35,ease:"expo.out"}},0.05);
tl.to("#ov-tt",{{opacity:0,filter:"blur(10px)",duration:0.2,ease:"power2.in"}},2.75);
tl.fromTo("#ov-dim",{{opacity:0}},{{opacity:0.45,duration:0.4,ease:"power2.out"}},{end_t});
tl.fromTo("#ov-chimg",{{opacity:0,scale:0.6,y:60}},{{opacity:1,scale:1,y:0,duration:0.6,ease:"back.out(1.6)"}},{end_t});
tl.fromTo("#ov-lg",{{opacity:0,scale:0.7}},{{opacity:0.95,scale:1,duration:0.5,ease:"back.out(1.8)"}},0.3);
window.__timelines["overlay"] = tl;
</script>
</template>"""


def main():
    tl = json.load(open(sys.argv[1])); mix = sys.argv[2]
    D = round(tl["duration"] + 0.5, 3)
    credits = json.load(open(os.path.join(HERE, "footage_credits.json")))
    os.makedirs(os.path.join(HF, "compositions"), exist_ok=True)
    if "--grade" in sys.argv: grade_assets(credits)
    for sub in ("fonts", "brand"):
        d = os.path.join(HF, "assets", sub); os.makedirs(d, exist_ok=True)
        for f in os.listdir(os.path.join(REPO, "assets", sub)): shutil.copy(os.path.join(REPO, "assets", sub, f), d)
    os.makedirs(os.path.join(HF, "assets", "audio"), exist_ok=True)
    shutil.copy(mix, os.path.join(HF, "assets", "audio", "mix.wav"))
    logo = open(os.path.join(REPO, "assets/brand/dr3lach-watermark.svg"), encoding="utf-8").read()
    logo = logo.replace('<svg xmlns="http://www.w3.org/2000/svg" width="600" height="600"', '<svg xmlns="http://www.w3.org/2000/svg"')
    shots_html, whips, starts = shots_scene(tl, D)
    open(os.path.join(HF, "compositions/shots.html"), "w").write(shots_html)
    open(os.path.join(HF, "compositions/captions.html"), "w").write(captions_scene(tl, D))
    open(os.path.join(HF, "compositions/overlay.html"), "w").write(overlay_scene(tl, D, logo))
    index = f"""<!doctype html>
<html lang="ar">
<head><meta charset="utf-8"><title>med_60s</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>html,body{{margin:0;background:#000}} #root{{position:relative;width:{W}px;height:{H}px;overflow:hidden;background:#000}}</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{D}" data-width="{W}" data-height="{H}">
  <div id="shots" data-composition-id="shots" data-composition-src="compositions/shots.html" data-start="0" data-duration="{D}" data-track-index="0" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:1"></div>
  <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{D}" data-track-index="1" data-track-kind="captions" data-width="{W}" data-height="{H}" style="z-index:3"></div>
  <div id="overlay" data-composition-id="overlay" data-composition-src="compositions/overlay.html" data-start="0" data-duration="{D}" data-track-index="2" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:2"></div>
  <audio id="mix" class="clip" src="assets/audio/mix.wav" data-start="0" data-duration="{D}" data-track-index="5" data-volume="1"></audio>
</div>
<script>
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = gsap.timeline({{ paused: true }});
</script>
</body>
</html>"""
    open(os.path.join(HF, "index.html"), "w").write(index)
    json.dump({"duration": D, "whip_shots": sorted(whips), "shot_starts": starts,
               "whip_times": [starts[k] for k in sorted(whips)]}, open(os.path.join(HF, "cuts.json"), "w"), indent=1)
    print(f"composition built: {D}s, {len(SHOTS)} shots, whips at {[starts[k] for k in sorted(whips)]}")


if __name__ == "__main__":
    main()
