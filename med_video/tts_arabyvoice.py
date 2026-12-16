"""Generate narration with ArabyVoice (POST https://api.arabyvoice.com/api/generate).
Key is read from ARABYVOICE_API_KEY and never printed or written."""
import base64, json, os, re, sys, time, requests

API = "https://api.arabyvoice.com/api/generate"
VOICE = "57e4df3d-1803-5cfb-9be6-84c9430275ea"

def spoken_text(path):
    lines = [l.strip() for l in open(path, encoding="utf-8")]
    return "\n".join(l for l in lines if l and not re.fullmatch(r"\[.*\]", l))

def generate(text, out):
    key = os.environ["ARABYVOICE_API_KEY"]
    for attempt in range(1, 6):
        try:
            r = requests.post(API, timeout=300,
                headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                data=json.dumps({"text": text, "voiceId": VOICE, "format": "wav",
                                 "version": "latest", "response_format": "json"}))
            if r.status_code == 200:
                body = r.json()
                b64 = next((v for k, v in body.items() if isinstance(v, str) and len(v) > 1000), None)
                meta = {k: v for k, v in body.items() if not (isinstance(v, str) and len(v) > 1000)}
                print("response keys/meta:", json.dumps(meta, ensure_ascii=False)[:1500])
                open(out, "wb").write(base64.b64decode(b64.split(",")[-1]))
                json.dump(meta, open(out + ".meta.json", "w"), ensure_ascii=False, indent=1)
                return
            print(f"attempt {attempt}: HTTP {r.status_code} {r.text[:300]}")
        except requests.RequestException as e:
            print(f"attempt {attempt}: {type(e).__name__}")
        time.sleep(5 * attempt)
    sys.exit("ArabyVoice failed after 5 attempts")

if __name__ == "__main__":
    t = spoken_text(sys.argv[1])
    print(len(t.split()), "words")
    generate(t, sys.argv[2])
