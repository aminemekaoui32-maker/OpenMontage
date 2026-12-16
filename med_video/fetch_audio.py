"""Download music + SFX from Openverse (CC0 / CC-BY, commercial). Writes assets/* and a JSON credits list."""
import json, os, sys, time, requests
UA = {"User-Agent": "MedVideoBot/1.0 (educational short video)"}
API = "https://api.openverse.org/v1/audio/"
WANT = {  # name -> (query, id prefix or None=best match, min_dur, max_dur)
  "music/cand1": ("dramatic build", "2bf72b89", 60, 999),
  "music/cand2": ("epic drums", "beeb91cc", 60, 999),
  "music/cand3": ("Epic Trailer Background Music", "22dfb5af", 60, 999),
  "sfx/whoosh": ("whoosh", None, 0.3, 2.5),
  "sfx/impact": ("cinematic impact", None, 1, 6),
  "sfx/riser": ("riser", None, 1.2, 6),
  "sfx/water_rush": ("waterfall roar", None, 4, 60),
  "sfx/wind": ("wind desert", None, 5, 60),
}
def search(q):
    for a in range(6):
        r = requests.get(API, headers=UA, timeout=30, params={"q": q, "license_type": "commercial", "license": "cc0,by", "page_size": 20})
        if r.status_code == 429: time.sleep(15 * (a + 1)); continue
        r.raise_for_status(); return r.json()["results"]
    raise RuntimeError("openverse 429")
ONLY=set(sys.argv[1:])
try: credits=[c for c in json.load(open("med_video/audio_credits.json")) if not any(c["file"].startswith("assets/"+n+".") for n in (ONLY or WANT))]
except FileNotFoundError: credits=[]
for name, (q, pref, lo, hi) in WANT.items():
    if ONLY and name not in ONLY: continue
    res = search(q); time.sleep(3)
    pick = None
    for h in res:
        d = (h.get("duration") or 0) / 1000
        if pref and h["id"].startswith(pref): pick = h; break
        if not pref and lo <= d <= hi and h.get("filetype") in ("mp3", "wav", "ogg", "flac"): pick = h; break
    if not pick: print("NOT FOUND", name); continue
    ext = pick.get("filetype") or "mp3"
    out = f"assets/{name}.{ext}"
    data = requests.get(pick["url"], headers=UA, timeout=120).content
    open(out, "wb").write(data)
    lic = ("CC0" if pick["license"] == "cc0" else "CC " + pick["license"].upper()) + " " + (pick.get("license_version") or "")
    credits.append({"file": out, "title": pick["title"], "creator": pick.get("creator"), "source": pick.get("source"),
                    "url": pick.get("foreign_landing_url"), "license": lic, "license_url": pick.get("license_url"),
                    "attribution": pick.get("attribution")})
    print(f"OK {out} {len(data)//1024}KB {pick['title']} | {pick.get('creator')} | {lic}")
json.dump(credits, open("med_video/audio_credits.json", "w"), ensure_ascii=False, indent=1)
