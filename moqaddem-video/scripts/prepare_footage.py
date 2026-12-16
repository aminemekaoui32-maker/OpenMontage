"""Download each chosen shot and render it as a graded vertical 1080x1920@30 clip of exactly its slot length.
News grade (same for every shot): slight contrast, -15% saturation, cool shadows / warm highlights, soft vignette."""
import json, os, subprocess, requests
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = f"{H}/assets/footage"; C = f"{F}/_candidates"
UA = {"User-Agent": "moqaddem-video-builder/1.0 (non-commercial news short)"}
shots = json.load(open(f"{H}/scripts/shotlist.json")); cache = {}
GRADE = "eq=contrast=1.08:saturation=0.85:brightness=-0.015,colorbalance=rs=-0.04:gs=0.0:bs=0.05:rh=0.04:bh=-0.03,vignette=angle=PI/5"
credits = []
for s in shots:
    fn, key, idx = s["src"]
    if fn not in cache: cache[fn] = json.load(open(f"{C}/{fn}"))
    m = cache[fn][key][idx]; still = fn.startswith("image")
    ext = os.path.splitext(m["url"].split("?")[0])[1] or (".jpg" if still else ".mp4")
    raw = f"{F}/raw_{s['id']}{ext}"
    if not os.path.exists(raw):
        r = requests.get(m["url"], headers=UA, timeout=300); r.raise_for_status(); open(raw, "wb").write(r.content)
    dur = round(s["t1"] - s["t0"], 3); out = f"{F}/{s['id']}.mp4"
    cx = s.get("cx", 0.5)  # horizontal framing of the vertical crop (0 = left, 1 = right)
    cover = f"scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920:(iw-1080)*{cx}:(ih-1920)/2"
    if still:
        cmd = ["ffmpeg", "-y", "-v", "error", "-loop", "1", "-framerate", "30", "-i", raw, "-t", str(dur), "-vf", f"{cover},{GRADE},format=yuv420p", "-r", "30", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-an", out]
    else:
        src_dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", raw], capture_output=True, text=True).stdout)
        ss = s["ss"] if "ss" in s else max(0.0, min(1.0, src_dur - dur - 0.1))  # skip the first second (often a fade-in) when the clip is long enough
        speed = 1.0 if src_dur - ss >= dur else (src_dur - ss) / dur  # slow down only if the source is too short
        vf = f"{cover},{'setpts=PTS/%.4f,' % speed if speed < 1 else ''}fps=30,{GRADE},format=yuv420p"
        cmd = ["ffmpeg", "-y", "-v", "error", "-ss", str(ss), "-i", raw, "-t", str(dur), "-vf", vf, "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-an", out]
    subprocess.run(cmd, check=True)
    got = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out], capture_output=True, text=True).stdout)
    print(s["id"], dur, round(got, 3), m["w"], "x", m["h"], m["page"])
    credits.append({"shot": s["id"], "time": f"{s['t0']:.2f}-{s['t1']:.2f}", "desc": s["desc"], "source": "Pixabay" if m.get("src", "pixabay") == "pixabay" else "Wikimedia Commons",
                    "url": m["page"], "author": m["user"], "license": m.get("license", "Pixabay Content License")})
json.dump(credits, open(f"{F}/footage_credits.json", "w"), indent=1, ensure_ascii=False)
