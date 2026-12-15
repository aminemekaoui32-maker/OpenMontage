"""Search Pixabay videos; list candidates usable for 1080x1920 (vertical >=1080w, or landscape >=2160h)."""
import json, os, sys, time, urllib.parse, urllib.request
def search(q, n=40):
    url = "https://pixabay.com/api/videos/?" + urllib.parse.urlencode({"key": os.environ["PIXABAY_API_KEY"], "q": q, "per_page": n, "safesearch": "true"})
    for i in range(5):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "OpenMontageTSMC/1.0"}), timeout=30))["hits"]
        except Exception as e:
            time.sleep(3 * (i + 1))
    return []
def usable(h):
    best = None
    for k in ("large", "medium"):
        v = h["videos"].get(k) or {}
        w, ht = v.get("width", 0), v.get("height", 0)
        if not v.get("url"): continue
        if (ht > w and w >= 1080) or (w >= ht and ht >= 2160):
            best = best or (k, w, ht, v["url"])
    return best
if __name__ == "__main__":
    for q in sys.argv[1:]:
        hits = search(q)
        ok = [(h, usable(h)) for h in hits if usable(h)]
        print(f"## {q}: {len(hits)} hits, {len(ok)} usable")
        for h, (k, w, ht, u) in ok[:8]:
            print(f"  {h['id']} {w}x{ht} {h['duration']}s by {h['user']} | {h['tags'][:90]}")
