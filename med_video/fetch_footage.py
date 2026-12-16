"""Download footage (Pixabay videos + Wikimedia Commons stills), make vertical 1080x1920 clips, write credits JSON.
Raw downloads go to a scratch dir (argv[1]); processed shots to assets/footage/."""
import json, os, subprocess, sys, time, requests
sys.path.insert(0, os.path.dirname(__file__)); import commons
RAW = sys.argv[1]; os.makedirs(RAW, exist_ok=True); OUT = "assets/footage"; os.makedirs(OUT, exist_ok=True)
K = os.environ["PIXABAY_API_KEY"]
# shot -> ("px", id, start_s, focus_x 0..1) | ("wm", "File:...", focus_x)
SHOTS = {
 "hook_salt": ("px", 128114, 1, .5), "hook_walk": ("px", 290118, 1, .5),
 "hook_space": ("wm", "File:Mediterranean Sea 16.61811E 38.99124N.jpg", .45),
 "story_map": ("wm", "File:Messinian salinity crisis 6.5 mya stage.jpg", .2),
 "story_rif": ("px", 149735, 0, .5), "story_rif2": ("wm", "File:Cordillera del Rif.JPG", .5),
 "story_canal": ("wm", "File:Messinian salinity crisis 6 mya stage - last canal.jpg", .2),
 "story_sun": ("px", 34623, 3, .5), "story_cracked": ("px", 89771, 2, .5),
 "story_drymap": ("wm", "File:Messinian salinity crisis 5.96 mya stage - drying.jpg", .35),
 "story_crystals": ("px", 251905, 1, .5), "story_crust": ("px", 314358, 4, .5), "story_seabed": ("px", 128689, 1, .5),
 "hook2_wave": ("px", 201766, 2, .5), "hook2_storm": ("px", 215347, 2, .5),
 "climax_floodmap": ("wm", "File:Messinian salinity crisis 5.3 mya stage - flooding.jpg", .2),
 "climax_falls": ("px", 76681, 2, .5), "climax_torrent": ("px", 333338, 5, .5), "climax_niagara": ("px", 28707, 0, .5),
 "climax_waves": ("px", 191093, 2, .5), "climax_breakers": ("px", 160767, 1, .5),
 "climax_gibspace": ("nasa", "iss071e414110", .55),
 "climax_gibiss": ("nasa", "iss074e0425752", .6), "climax_gibaerial": ("px", 119181, 2, .5),
 "climax_tangier": ("wm", "File:Man Looks Out on Tangier Bay - Tangier - Morocco.jpg", .62),
 "climax_coast": ("px", 31926, 3, .5),
 "outro_swim": ("px", 263305, 3, .5), "outro_sunset": ("px", 223459, 2, .5),
}
def ff(*a): subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *a], check=True)
def dl(url, path, headers=None):
    if os.path.exists(path) and os.path.getsize(path) > 10000: return
    for a in range(8):
        try:
            with requests.get(url.split("?")[0], headers=headers, stream=True, timeout=120) as r:
                if r.status_code == 429:
                    w = int(r.headers.get("Retry-After") or 0) or 60 * (a + 1)
                    print(f"  429, waiting {w}s"); time.sleep(w); continue
                r.raise_for_status()
                with open(path + ".part", "wb") as f:
                    for c in r.iter_content(1 << 20): f.write(c)
            os.replace(path + ".part", path); return
        except Exception as e:
            print("  retry", a, type(e).__name__); time.sleep(10 * (a + 1))
    raise RuntimeError("download failed " + url)
p = "med_video/footage_credits.json"
credits = json.load(open(p)) if os.path.exists(p) else []
only = set(sys.argv[2:])
def save(): json.dump(credits, open(p, "w"), ensure_ascii=False, indent=1)
for shot, spec in SHOTS.items():
    if only and shot not in only: continue
    if not only and any(c["shot"] == shot for c in credits): continue
    credits = [c for c in credits if c["shot"] != shot]

    if spec[0] == "px":
        _, vid, start, fx = spec
        h = requests.get("https://pixabay.com/api/videos/", params={"key": K, "id": vid}, timeout=30).json()["hits"][0]
        v = h["videos"]["large"] if h["videos"]["large"]["url"] else h["videos"]["medium"]
        raw = f"{RAW}/px_{vid}.mp4"; dl(v["url"], raw)
        W, H = v["width"], v["height"]
        cw = min(W, round(H * 9 / 16)); x = max(0, min(W - cw, round(fx * W - cw / 2)))
        ff("-ss", str(start), "-i", raw, "-t", "7", "-an", "-vf",
           f"crop={cw}:{H}:{x}:0,scale=1080:1920:flags=lanczos,fps=30,setsar=1", "-c:v", "libx264", "-crf", "17",
           "-preset", "medium", "-pix_fmt", "yuv420p", f"{OUT}/{shot}.mp4")
        credits.append({"shot": shot, "file": f"{OUT}/{shot}.mp4", "source": "Pixabay", "url": h["pageURL"],
                        "author": h["user"], "license": "Pixabay Content License", "license_url": "https://pixabay.com/service/license-summary/",
                        "orig_res": f"{W}x{H}"})
    elif spec[0] == "nasa":
        _, nid, fx = spec
        meta = requests.get(f"https://images-api.nasa.gov/search?nasa_id={nid}", timeout=30).json()["collection"]["items"][0]["data"][0]
        raw = f"{RAW}/nasa_{nid}.jpg"; dl(f"https://images-assets.nasa.gov/image/{nid}/{nid}~orig.jpg", raw)
        ff("-i", raw, "-vf", "scale=-2:2400:flags=lanczos", "-q:v", "2", f"{OUT}/{shot}.jpg")
        credits.append({"shot": shot, "file": f"{OUT}/{shot}.jpg", "source": "NASA Image and Video Library",
                        "url": f"https://images.nasa.gov/details/{nid}", "author": "NASA" + (f" / {meta.get('photographer') or meta.get('center') or ''}".rstrip(" /")),
                        "license": "Public domain (NASA media usage guidelines)", "license_url": "https://www.nasa.gov/nasa-brand-center/images-and-media/",
                        "focus_x": fx, "title": meta.get("title")})
    else:
        _, title, fx = spec
        x = commons.info([title])[0]; assert x["ok"], x
        ext = ".png" if x["url"].lower().endswith(".png") else ".jpg"
        raw = f"{RAW}/wm_{shot}{ext}"; dl(x["url"], raw, commons.UA); time.sleep(3)
        # still: scale to 2400px tall (cover), keep focus; Ken Burns happens in the composition
        ff("-i", raw, "-vf", "scale=-2:2400:flags=lanczos", "-q:v", "2", f"{OUT}/{shot}.jpg")
        import re
        artist = re.sub(r"<[^>]+>", "", x["artist"]).strip() or "Unknown"
        credits.append({"shot": shot, "file": f"{OUT}/{shot}.jpg", "source": "Wikimedia Commons", "url": x["page"],
                        "author": artist, "license": x["license"], "license_url": x["license_url"], "focus_x": fx,
                        "orig_res": f"{x['w']}x{x['h']}"})
    print("OK", shot, credits[-1]["license"], credits[-1]["author"][:40]); save()
