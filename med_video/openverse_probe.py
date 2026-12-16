import sys, time, requests
UA = {"User-Agent": "MedVideoBot/1.0 (educational short video)"}
for q in sys.argv[1:]:
    for a in range(5):
        r = requests.get("https://api.openverse.org/v1/audio/", headers=UA, timeout=30,
            params={"q": q, "license_type": "commercial", "license": "cc0,by", "page_size": 12})
        if r.status_code == 429: time.sleep(10*(a+1)); continue
        break
    print("##", q, r.status_code)
    for h in r.json().get("results", []):
        d = (h.get("duration") or 0)/1000
        print(f"  {h['id'][:8]} {d:6.1f}s {h['license']:4} {h.get('source')} | {h['title'][:50]} | {h.get('creator','')[:20]} | {','.join(t['name'] for t in (h.get('tags') or [])[:5])[:60]} | {h.get('filetype')}")
    time.sleep(2)
