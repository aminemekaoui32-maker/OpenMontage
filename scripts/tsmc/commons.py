"""Wikimedia Commons search (no key) with licence filtering and backoff."""
import json, re, sys, time, urllib.parse, urllib.request
UA = "OpenMontageTSMC/1.0 (https://github.com/aminemekaoui32-maker/openmontage) python-urllib"
OK_LIC = re.compile(r"^(public domain|pd|cc0|cc[- ]by(-sa)?[- ]?\d)", re.I)
def api(params, tries=6):
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({**params, "format": "json"})
    for i in range(tries):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=30))
        except urllib.error.HTTPError as e:
            if e.code == 429: time.sleep(10 * (i + 1)); continue
            raise
    raise RuntimeError("commons rate limited")
def search(q, n=20, minw=1080):
    d = api({"action": "query", "generator": "search", "gsrsearch": f"{q} filetype:bitmap", "gsrnamespace": 6, "gsrlimit": n,
             "prop": "imageinfo", "iiprop": "url|size|extmetadata|mime", "iiurlwidth": 2400})
    out = []
    for p in (d.get("query", {}).get("pages", {}) or {}).values():
        ii = p["imageinfo"][0]; md = ii.get("extmetadata", {})
        lic = md.get("LicenseShortName", {}).get("value", "")
        art = re.sub("<[^>]+>", "", md.get("Artist", {}).get("value", "")).strip()
        if not OK_LIC.match(lic) or "nc" in lic.lower() or "nd" in lic.lower(): continue
        if min(ii["width"], ii["height"]) < minw: continue
        out.append({"title": p["title"], "w": ii["width"], "h": ii["height"], "lic": lic, "artist": art[:80],
                    "url": ii["url"], "thumb": ii.get("thumburl"), "page": ii["descriptionurl"]})
    return out
if __name__ == "__main__":
    for q in sys.argv[1:]:
        r = search(q); print(f"## {q}: {len(r)}")
        for x in r[:8]: print(f"  {x['w']}x{x['h']} {x['lic']} | {x['artist'][:40]} | {x['title'][:80]}")
        time.sleep(2)
