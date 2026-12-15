"""Download chosen Pixabay videos by id; record metadata for credits."""
import json, os, sys, time, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(__file__)); from pixabay_search import usable
ids = [int(x) for x in sys.argv[1:]]
meta_path = "output/pixabay_meta.json"
meta = json.load(open(meta_path)) if os.path.exists(meta_path) else {}
for vid in ids:
    out = f"assets/footage/px_{vid}.mp4"
    if os.path.exists(out) and str(vid) in meta: continue
    url = "https://pixabay.com/api/videos/?" + urllib.parse.urlencode({"key": os.environ["PIXABAY_API_KEY"], "id": vid})
    h = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "OpenMontageTSMC/1.0"}), timeout=30))["hits"][0]
    k, w, ht, u = usable(h)
    for i in range(5):
        try:
            data = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "OpenMontageTSMC/1.0"}), timeout=300).read(); break
        except Exception as e:
            print("retry", vid, e); time.sleep(5 * (i + 1))
    open(out, "wb").write(data)
    meta[str(vid)] = {"file": out, "page": h["pageURL"], "user": h["user"], "w": w, "h": ht, "tags": h["tags"], "duration": h["duration"]}
    print(vid, w, ht, len(data) // 1024, "KB")
    json.dump(meta, open(meta_path, "w"), indent=1)
