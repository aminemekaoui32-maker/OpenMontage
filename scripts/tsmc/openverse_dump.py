"""One Openverse query per call; caches JSON results so throttling never costs a repeat."""
import json, os, sys, urllib.parse, urllib.request
q = sys.argv[1]; extra = dict(a.split("=", 1) for a in sys.argv[2:])
cache = f"output/openverse_cache/{q.replace(' ', '_')}_{'_'.join(f'{k}-{v}' for k, v in extra.items())}.json"
os.makedirs("output/openverse_cache", exist_ok=True)
if not os.path.exists(cache):
    p = {"q": q, "license_type": "commercial", "license": "cc0,by", "page_size": 50, **extra}
    url = "https://api.openverse.org/v1/audio/?" + urllib.parse.urlencode(p)
    try:
        d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "OpenMontageTSMC/1.0 (https://github.com/aminemekaoui32-maker/openmontage)"}), timeout=40))
    except urllib.error.HTTPError as e:
        print("HTTP", e.code, e.read()[:150].decode()); sys.exit(2)
    json.dump(d, open(cache, "w"))
d = json.load(open(cache))
print(f"## {q} {extra}: {d['result_count']} total")
for x in d["results"]:
    dur = (x.get("duration") or 0) / 1000
    print(f"  {x['id']} {dur:6.1f}s {x['license']:3} {x['source']:10} {x.get('filetype') or '':4} {x['title'][:45]} | {x['creator'][:25]}")
