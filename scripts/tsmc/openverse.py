"""Openverse audio search (no key): commercial-use, CC0/CC-BY only."""
import json, sys, time, urllib.parse, urllib.request
UA = "OpenMontageTSMC/1.0 (https://github.com/aminemekaoui32-maker/openmontage)"
def search(q, page_size=20, **extra):
    p = {"q": q, "license_type": "commercial", "license": "cc0,by", "page_size": page_size, **extra}
    url = "https://api.openverse.org/v1/audio/?" + urllib.parse.urlencode(p)
    for i in range(6):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=40))["results"]
        except urllib.error.HTTPError as e:
            if e.code == 429: time.sleep(10 * (i + 1)); continue
            raise
    return []
if __name__ == "__main__":
    kind = sys.argv[1]
    for q in sys.argv[2:]:
        r = search(q)
        print(f"## {q}: {len(r)}")
        for x in r:
            d = (x.get("duration") or 0) / 1000
            if kind == "music" and d < 60: continue
            if kind == "sfx" and (d == 0 or d > 4): continue
            print(f"  {x['id'][:8]} {d:6.1f}s {x['license']:4} {x['source']:12} {x['filetype'] or '':4} {x['title'][:50]} | {x['creator']}")
        time.sleep(1)
