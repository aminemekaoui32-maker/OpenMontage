"""Polite Wikimedia Commons client: one request at a time, backoff on 429 (honours Retry-After)."""
import sys, time, json, requests
UA = {"User-Agent": "MedVideoBot/1.0 (educational short video; contact via github.com/aminemekaoui32-maker)"}
API = "https://commons.wikimedia.org/w/api.php"
OK_LIC = ("public domain", "pd", "cc0", "cc by", "cc-by")
def get(params, tries=8):
    for a in range(tries):
        r = requests.get(API, headers=UA, timeout=40, params={"format": "json", "maxlag": 5, **params})
        if r.status_code == 200 and r.text.startswith("{"): return r.json()
        wait = int(r.headers.get("Retry-After", 0) or 0) or 30 * (a + 1)
        print(f"  [{r.status_code}] waiting {wait}s", file=sys.stderr); time.sleep(wait)
    raise RuntimeError("commons unavailable")
def search(q, n=10):
    d = get({"action": "query", "generator": "search", "gsrsearch": q, "gsrnamespace": 6, "gsrlimit": n,
             "prop": "imageinfo", "iiprop": "url|size|extmetadata|mime", "iiurlwidth": 2400})
    out = []
    for p in sorted(d.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0)):
        ii = p["imageinfo"][0]; m = ii.get("extmetadata", {})
        lic = m.get("LicenseShortName", {}).get("value", "")
        out.append({"title": p["title"], "w": ii["width"], "h": ii["height"], "mime": ii["mime"], "license": lic,
                    "license_url": m.get("LicenseUrl", {}).get("value", ""), "artist": m.get("Artist", {}).get("value", ""),
                    "page": ii.get("descriptionurl"), "url": ii.get("thumburl") or ii["url"], "orig": ii["url"],
                    "ok": any(lic.lower().startswith(k) for k in OK_LIC)})
    return out
if __name__ == "__main__":
    for q in sys.argv[1:]:
        print("##", q)
        for x in search(q): print(f"  {'✓' if x['ok'] else '✗'} {x['title'][:75]} | {x['w']}x{x['h']} | {x['license']}")
        time.sleep(8)

def info(titles):
    d = get({"action": "query", "titles": "|".join(titles), "prop": "imageinfo",
             "iiprop": "url|size|extmetadata|mime", "iiurlwidth": 2400})
    out = []
    for p in d.get("query", {}).get("pages", {}).values():
        if "imageinfo" not in p: continue
        ii = p["imageinfo"][0]; m = ii.get("extmetadata", {})
        lic = m.get("LicenseShortName", {}).get("value", "")
        out.append({"title": p["title"], "w": ii["width"], "h": ii["height"], "mime": ii["mime"], "license": lic,
                    "license_url": m.get("LicenseUrl", {}).get("value", ""), "artist": m.get("Artist", {}).get("value", ""),
                    "page": ii.get("descriptionurl"), "url": ii.get("thumburl") or ii["url"], "orig": ii["url"],
                    "ok": any(lic.lower().startswith(k) for k in OK_LIC)})
    return out
def category(cat, n=40):
    d = get({"action": "query", "list": "categorymembers", "cmtitle": "Category:" + cat, "cmtype": "file", "cmlimit": n})
    return [m["title"] for m in d.get("query", {}).get("categorymembers", [])]
