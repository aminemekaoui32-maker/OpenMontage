import sys, time, requests
UA = {"User-Agent": "MedVideoBot/1.0 (educational short video; contact via github.com/aminemekaoui32-maker)"}
API = "https://commons.wikimedia.org/w/api.php"
for q in sys.argv[1:]:
    r = requests.get(API, headers=UA, timeout=30, params={"action": "query", "format": "json", "generator": "search",
        "gsrsearch": q, "gsrnamespace": 6, "gsrlimit": 8, "prop": "imageinfo", "iiprop": "url|size|extmetadata|mime"}).json()
    print("##", q)
    for p in sorted(r.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0)):
        ii = p["imageinfo"][0]; m = ii.get("extmetadata", {})
        lic = m.get("LicenseShortName", {}).get("value", "?")
        print(f"  {p['title'][:80]} | {ii['width']}x{ii['height']} {ii['mime']} | {lic}")
    time.sleep(6)
