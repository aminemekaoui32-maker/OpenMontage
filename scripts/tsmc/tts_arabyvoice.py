"""Generate narration with ArabyVoice (/api/generate). Key read from ARABYVOICE_API_KEY; never printed."""
import json, os, sys, time, urllib.request, urllib.error

API = "https://api.arabyvoice.com/api/generate"
VOICE = "57e4df3d-1803-5cfb-9be6-84c9430275ea"

def generate(text, out, attempts=5):
    body = json.dumps({"text": text, "voiceId": VOICE, "format": "wav", "version": "latest"}).encode()
    for i in range(1, attempts + 1):
        req = urllib.request.Request(API, data=body, method="POST", headers={
            "Authorization": "Bearer " + os.environ["ARABYVOICE_API_KEY"],
            "Content-Type": "application/json",
            "User-Agent": "openmontage-tts/1.0 (+https://github.com/openmontageinc/openmontage)",
            "Accept": "audio/wav, application/json"})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                data = r.read()
            open(out, "wb").write(data)
            print(f"ok {out} {len(data)} bytes")
            return
        except urllib.error.HTTPError as e:
            msg = e.read()[:300].decode("utf-8", "replace")
            print(f"attempt {i}: HTTP {e.code} {msg}")
            if e.code in (400, 401, 402, 404) or (e.code == 403 and "1010" not in msg):
                sys.exit(1)
        except Exception as e:
            print(f"attempt {i}: {type(e).__name__} {e}")
        time.sleep(5 * i)
    sys.exit(1)

if __name__ == "__main__":
    generate(open(sys.argv[1], encoding="utf-8").read().strip(), sys.argv[2])
