"""Search Pixabay images and Wikimedia Commons (free licenses only) for still shots; save candidates + thumbs."""
import os, sys, json, time, requests
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); C = f"{H}/assets/footage/_candidates"
UA = {"User-Agent": "moqaddem-video-builder/1.0 (non-commercial news short; https://github.com/aminemekaoui32-maker/openmontage)"}
OK = ("public domain", "cc0", "cc by", "cc-by", "pd")
def pixabay(q, n=8):
    r = requests.get("https://pixabay.com/api/", params={"key": os.environ["PIXABAY_API_KEY"], "q": q, "image_type": "photo", "per_page": 20, "safesearch": "true"}, headers=UA, timeout=30).json()
    return [{"src": "pixabay", "id": h["id"], "page": h["pageURL"], "user": h["user"], "w": h["imageWidth"], "h": h["imageHeight"], "url": h["largeImageURL"], "thumb": h["webformatURL"], "license": "Pixabay Content License", "tags": h["tags"]} for h in r.get("hits", []) if min(h["imageWidth"], h["imageHeight"]) >= 1080][:n]
def commons(q, n=8):
    r = requests.get("https://commons.wikimedia.org/w/api.php", params={"action": "query", "format": "json", "generator": "search", "gsrsearch": f"filetype:bitmap {q}", "gsrnamespace": 6, "gsrlimit": 25, "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": 400}, headers=UA, timeout=30).json()
    out = []
    for p in sorted(r.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0)):
        ii = p["imageinfo"][0]; md = ii.get("extmetadata", {}); lic = md.get("LicenseShortName", {}).get("value", "")
        if not any(lic.lower().startswith(o) for o in OK) or "nc" in lic.lower() or "nd" in lic.lower(): continue
        if min(ii["width"], ii["height"]) < 1080: continue
        import re
        art = re.sub("<[^>]+>", "", md.get("Artist", {}).get("value", "")).strip()
        out.append({"src": "wikimedia", "id": p["title"], "page": ii["descriptionurl"], "user": art, "w": ii["width"], "h": ii["height"], "url": ii["url"], "thumb": ii["thumburl"], "license": lic, "tags": p["title"]})
    return out[:n]
shots = json.load(open(sys.argv[1])); res = {}
for shot, qs in shots.items():
    lst = []
    for kind, q in qs:
        try: lst += pixabay(q) if kind == "px" else commons(q)
        except Exception as e: print("ERR", shot, q, e)
        time.sleep(1.0)
    lst = lst[:10]
    for i, x in enumerate(lst):
        try: open(f"{C}/{shot}_{i}.jpg", "wb").write(requests.get(x["thumb"], headers=UA, timeout=30).content); time.sleep(0.3)
        except Exception as e: print("thumb", e)
    res[shot] = lst; print(shot, len(lst))
json.dump(res, open(f"{C}/{sys.argv[2]}", "w"), indent=1, ensure_ascii=False)
