import os, sys, json, requests
K = os.environ["PIXABAY_API_KEY"]
for q in sys.argv[1:]:
    r = requests.get("https://pixabay.com/api/videos/", params={"key": K, "q": q, "per_page": 8, "safesearch": "true"}, timeout=30).json()
    print(f"## {q}: {r.get('totalHits')}")
    for h in r.get("hits", [])[:8]:
        L = h["videos"]["large"]
        print(f"  {h['id']} {L['width']}x{L['height']} {h['duration']}s | {h['tags'][:90]}")
