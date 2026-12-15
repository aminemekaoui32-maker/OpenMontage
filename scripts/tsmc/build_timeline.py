"""Align the exact narration text to ASR word timings (char-level) and emit short subtitle phrases."""
import json, re, difflib

ref_text = open("scripts/tsmc/narration_final.txt", encoding="utf-8").read().strip()
asr = json.load(open("output/asr_words.json", encoding="utf-8"))

def norm_char(c):
    c = {"أ": "ا", "إ": "ا", "آ": "ا", "ة": "ه", "ى": "ي", "ؤ": "و", "ئ": "ي"}.get(c, c)
    return c.lower()
KEEP = re.compile(r"[\w%]", re.U)
STRIP = re.compile(r"[ً-ْـ]")  # harakat, tatweel

def chars(tokens):
    out = []  # (normchar, token_index, frac)
    for i, t in enumerate(tokens):
        t2 = STRIP.sub("", t)
        cs = [c for c in t2 if KEEP.match(c)]
        for k, c in enumerate(cs):
            out.append((norm_char(c), i, (k + 0.5) / max(1, len(cs))))
    return out

ref_words = ref_text.split()
rc = chars(ref_words)
ac = chars([w["w"] for w in asr])
sm = difflib.SequenceMatcher(None, [c for c, _, _ in rc], [c for c, _, _ in ac], autojunk=False)
tmap = {}
for a, b, n in sm.get_matching_blocks():
    for k in range(n):
        _, ai, frac = ac[b + k]
        w = asr[ai]
        tmap.setdefault(rc[a + k][1], []).append(w["s"] + (w["e"] - w["s"]) * frac)

words = []
for i, w in enumerate(ref_words):
    ts = tmap.get(i)
    words.append({"text": w, "start": min(ts) if ts else None, "end": max(ts) if ts else None})
# word bounds: extend to ASR word edges where matched; interpolate gaps
for i, w in enumerate(words):
    if w["start"] is None:
        prev = next((words[j]["end"] for j in range(i - 1, -1, -1) if words[j]["end"] is not None), 0.0)
        nxt = next((words[j]["start"] for j in range(i + 1, len(words)) if words[j]["start"] is not None), prev + 0.4)
        w["start"], w["end"] = prev, nxt
missing = [w["text"] for i, w in enumerate(words) if i not in tmap]
# snap starts/ends to ASR word boundaries containing them
def snap(t, key):
    for x in asr:
        if x["s"] - 0.001 <= t <= x["e"] + 0.001:
            return x[key]
    return t
for i, w in enumerate(words):
    if i in tmap:
        w["start"], w["end"] = snap(w["start"], "s"), snap(w["end"], "e")
    w["start"], w["end"] = round(w["start"], 3), round(w["end"], 3)

for i in range(len(words) - 1):  # monotonic, non-overlapping word times
    if words[i]["end"] > words[i + 1]["start"]:
        words[i]["end"] = words[i + 1]["start"]
# Phrase breaks pinned by hand (3-5 words each, never across a sentence) for natural reading.
SPLIT = [5, 4, 3, 3, 3, 4, 3, 3, 4, 5, 5, 4, 3, 3, 5, 4, 4, 4, 3, 4, 4, 3, 5, 4, 4, 4, 4, 3, 4, 5]
assert sum(SPLIT) == len(words), (sum(SPLIT), len(words))
phrases, i = [], 0
for n in SPLIT:
    phrases.append(words[i:i + n]); i += n
clean = lambda s: re.sub(r"[،,.…:]+$", "", s).replace('"', "")
out = {"audio": "output/voice_clean.wav", "duration": None, "words": words, "phrases": []}
for p in phrases:
    out["phrases"].append({"text": " ".join(clean(w["text"]) if j == len(p) - 1 else w["text"].replace('"', "") for j, w in enumerate(p)),
                           "start": p[0]["start"], "end": p[-1]["end"]})
import subprocess
out["duration"] = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out["audio"]], capture_output=True, text=True).stdout)
json.dump(out, open("output/timeline.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("unmatched words:", missing)
for p in out["phrases"]:
    print(f'{p["start"]:6.2f}-{p["end"]:6.2f}  {len(p["text"].split())}w  {p["text"]}')
