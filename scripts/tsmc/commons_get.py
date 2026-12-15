"""Download Commons files politely: standard-size thumbnails (2560px) when larger, else original; long backoff on 429."""
import json, os, time, urllib.request, urllib.parse
meta = json.load(open("output/commons_meta.json"))
want = {"File:12-inch silicon wafer.jpg": "wm_wafer12.jpg", "File:Silicon Wafer 20190210.jpg": "wm_wafer_macro.jpg",
        "File:Semiconductor clean room.jpg": "wm_cleanroom.jpg", "File:Clean room.jpg": "wm_cleanroom_workers.jpg",
        "File:The Taiwan Strait separates China's southeast coast from Taiwan (iss072e435710).jpg": "wm_iss_taiwan_strait.jpg",
        "File:ISS-40 Taiwan and part of mainland China at night.jpg": "wm_iss_taiwan_night.jpg",
        "File:China edcp relief location map.jpg": "wm_map_china_taiwan.jpg"}
UA = "OpenMontageTSMC/1.0 (https://github.com/aminemekaoui32-maker/openmontage; one-off video credits) python-urllib"
for t, fn in want.items():
    out = "assets/footage/" + fn
    if os.path.exists(out) and os.path.getsize(out) > 10000: print("have", fn); continue
    m = meta[t]; url = m["url"]
    if max(m["w"], m["h"]) > 2560 and m["w"] > 2560:
        base, name = url.rsplit("/", 1)
        url = base.replace("/commons/", "/commons/thumb/") + "/" + name + "/2560px-" + name
    for i in range(8):
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120).read()
            open(out, "wb").write(data); print(fn, len(data), url[-60:], flush=True); break
        except Exception as e:
            print(fn, "retry", i, str(e)[:60], flush=True); time.sleep(20 * (i + 1))
    time.sleep(8)
