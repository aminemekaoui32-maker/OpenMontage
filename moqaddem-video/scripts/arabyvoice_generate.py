"""ONE-SHOT ArabyVoice generation. Refuses to run if output/voice_raw.wav (or a lock) exists.
Docs: https://arabyvoice.com/docs  POST https://api.arabyvoice.com/api/generate
Key is read from ARABYVOICE_API_KEY (never printed / written)."""
import os, sys, json, shutil, urllib.request, urllib.error
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "output"); os.makedirs(OUT, exist_ok=True)
raw = os.path.join(OUT, "voice_raw.wav"); lock = os.path.join(OUT, ".arabyvoice_called")
if os.path.exists(raw) or os.path.exists(lock):
    sys.exit("voice_raw.wav or call-lock exists: refusing to call ArabyVoice again")
open(lock, "w").write("called\n")  # written BEFORE the call so a crash can never cause a 2nd call
text = open(os.path.join(HERE, "scripts", "script.txt"), encoding="utf-8").read().strip()
body = {"text": text, "voiceId": "57e4df3d-1803-5cfb-9be6-84c9430275ea", "format": "wav", "version": "latest"}
# NOTE: the public API documents no speed/rate parameter, so none is sent.
req = urllib.request.Request("https://api.arabyvoice.com/api/generate", data=json.dumps(body).encode(),
    headers={"Authorization": "Bearer " + os.environ["ARABYVOICE_API_KEY"], "Content-Type": "application/json"}, method="POST")
log = {}
try:
    with urllib.request.urlopen(req, timeout=600) as r:
        data = r.read(); log = {"status": r.status, "headers": {k: v for k, v in r.headers.items() if k.lower() != "set-cookie"}}
        ctype = r.headers.get("Content-Type", "")
        if "json" in ctype:
            open(os.path.join(OUT, "voice_response.json"), "wb").write(data)
        else:
            open(raw, "wb").write(data); shutil.copy(raw, os.path.join(OUT, "voice_raw_backup.wav"))
except urllib.error.HTTPError as e:
    log = {"status": e.code, "body": e.read().decode("utf-8", "replace")[:2000]}
except Exception as e:
    log = {"exception": repr(e)}
json.dump(log, open(os.path.join(OUT, "arabyvoice_call_log.json"), "w"), ensure_ascii=False, indent=1)
print(json.dumps(log, ensure_ascii=False))
