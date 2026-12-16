"""Search Pixabay videos for each shot query; save candidate metadata + thumbnails for review.
Key from PIXABAY_API_KEY (never printed). Usage: python3 search_pixabay.py shots.json"""
import os, sys, json, time, requests
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAND = os.path.join(HERE, "assets", "footage", "_candidates"); os.makedirs(CAND, exist_ok=True)
UA = {"User-Agent": "moqaddem-video-builder/1.0 (educational news short; contact via repo)"}
shots = json.load(open(sys.argv[1]))
out = {}
for shot, queries in shots.items():
    res = []
    for q in queries:
        r = requests.get("https://pixabay.com/api/videos/", params={"key": os.environ["PIXABAY_API_KEY"], "q": q, "per_page": 12, "safesearch": "true"}, timeout=30, headers=UA)
        if r.status_code != 200: print(shot, q, r.status_code); continue
        for h in r.json().get("hits", []):
            v = h["videos"]; best = max((v[k] for k in ("large", "medium") if v.get(k) and v[k].get("url")), key=lambda x: x["width"] * x["height"], default=None)
            if not best or min(best["width"], best["height"]) < 1080: continue
            res.append({"id": h["id"], "q": q, "page": h["pageURL"], "user": h["user"], "dur": h["duration"], "w": best["width"], "h": best["height"], "url": best["url"], "thumb": best.get("thumbnail", ""), "tags": h["tags"]})
        time.sleep(0.4)
    seen = set(); res = [x for x in res if not (x["id"] in seen or seen.add(x["id"]))][:8]
    for i, x in enumerate(res):
        p = os.path.join(CAND, f"{shot}_{i}.jpg")
        if x["thumb"] and not os.path.exists(p):
            try: open(p, "wb").write(requests.get(x["thumb"], timeout=30, headers=UA).content)
            except Exception as e: print("thumb fail", e)
    out[shot] = res; print(shot, len(res))
json.dump(out, open(os.path.join(CAND, sys.argv[2] if len(sys.argv) > 2 else "pixabay_candidates.json"), "w"), indent=1)
