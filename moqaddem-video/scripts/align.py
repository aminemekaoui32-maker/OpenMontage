"""Timeline from the real voice.
1) whisper (hyperframes transcribe, model medium; output/whisper_transcript_raw.json) is aligned char-by-char to the
   ORIGINAL script -> rough time per script word (whisper.cpp timings are coarse, ~0.5 s).
2) every real pause in voice_clean.wav (silencedetect -38 dB, >=0.18 s) is assigned to the script word boundary
   whose rough time is closest (punctuation boundaries preferred) -> exact anchors.
3) between anchors, words get speech time in proportion to their letters.
Output: output/timeline.json (3-5 word cues, text = original script)."""
import json, re, difflib, subprocess, os
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOICE = f"{H}/output/voice_clean.wav"
words = open(f"{H}/scripts/script.txt", encoding="utf-8").read().split()
ww = json.load(open(f"{H}/output/whisper_transcript_raw.json"))
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", VOICE], capture_output=True, text=True).stdout)
def norm(s):
    s = re.sub(r"[ً-ْـ]", "", s); s = re.sub(r"[^؀-ۿ]", "", s)
    return s.translate(str.maketrans("أإآةىؤئ", "اااهيوي"))
def chars(ws):
    o, own = [], []
    for i, w in enumerate(ws):
        for c in norm(w): o.append(c); own.append(i)
    return "".join(o), own
sc, so = chars(words); wc, wo = chars([w["text"] for w in ww])
m = {}
for a, b, n in difflib.SequenceMatcher(None, sc, wc, autojunk=False).get_matching_blocks():
    for k in range(n): m.setdefault(so[a + k], set()).add(wo[b + k])
rough = [None] * len(words)
for i in m: rough[i] = (ww[min(m[i])]["start"], ww[max(m[i])]["end"])
for i in range(len(words)):  # interpolate unmatched
    if rough[i] is None:
        p = next((rough[j][1] for j in range(i - 1, -1, -1) if rough[j]), 0.0)
        nj, nt = next(((j, rough[j][0]) for j in range(i + 1, len(words)) if rough[j]), (len(words), dur))
        n = sum(1 for k in range(i, nj) if rough[k] is None); s = (nt - p) / (n + 1)
        rough[i] = (p + s * 0.5, p + s)
log = subprocess.run(["ffmpeg", "-hide_banner", "-i", VOICE, "-af", "silencedetect=n=-38dB:d=0.18", "-f", "null", "-"], capture_output=True, text=True).stderr
st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]; en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
sil = list(zip(st, en + [dur] * (len(st) - len(en))))
lead = sil[0][1] if sil[0][0] < 0.05 else 0.0
tail = sil[-1][0] if sil[-1][1] > dur - 0.05 else dur
inner = [s for s in sil if s[0] > lead + 0.05 and s[1] < tail - 0.05]
merged = []
for a, b in inner:  # pauses separated by a tiny blip are one breath
    if merged and a - merged[-1][1] < 0.15: merged[-1] = (merged[-1][0], b)
    else: merged.append((a, b))
inner = merged
punct = [bool(re.search(r"[.،,؟?:]$", w)) for w in words]
# boundary k = between word k and k+1; rough time
tb = [(rough[k][1] + rough[k + 1][0]) / 2 for k in range(len(words) - 1)]
# DP over pauses -> increasing boundaries, cost = time distance - punctuation bonus
S, B = len(inner), len(tb)
def c(j, k): return abs(tb[k] - (inner[j][0] + inner[j][1]) / 2) - (0.9 if punct[k] else 0.0)
INF = 1e9; dp = [[INF] * B for _ in range(S)]; bk = [[-1] * B for _ in range(S)]
for k in range(B): dp[0][k] = c(0, k)
for j in range(1, S):
    best, arg = INF, -1
    for k in range(B):
        if k > 0 and dp[j - 1][k - 1] < best: best, arg = dp[j - 1][k - 1], k - 1
        dp[j][k] = best + c(j, k); bk[j][k] = arg
k = min(range(B), key=lambda k: dp[S - 1][k]); assign = [k]
for j in range(S - 1, 0, -1): k = bk[j][k]; assign.append(k)
assign.reverse()
keep = [(p, k) for p, k in zip(inner, assign) if punct[k] or (p[1] - p[0]) >= 0.3]
inner, assign = [p for p, k in keep], [k for p, k in keep]
# anchors: segments of words with fixed start/end
segs, w0, t0 = [], 0, lead
for (a, b), k in zip(inner, assign):
    segs.append((w0, k, t0, a)); w0, t0 = k + 1, b
segs.append((w0, len(words) - 1, t0, tail))
def L(w): return len(norm(w)) + 1.2
wt = {}
for a, b, s0, s1 in segs:
    tot = sum(L(words[k]) for k in range(a, b + 1)); acc = 0
    for k in range(a, b + 1):
        s = s0 + (s1 - s0) * acc / tot; acc += L(words[k]); e = s0 + (s1 - s0) * acc / tot
        wt[k] = (round(s, 3), round(e, 3))
phr, cur = [], []
for i, w in enumerate(words):
    cur.append(i)
    if punct[i]: phr.append(cur); cur = []
if cur: phr.append(cur)
mp = []
for ph in phr:  # very short phrase (<3 words) joins the next one when the result stays <=5 words
    if mp and len(mp[-1]) < 3: mp[-1] = mp[-1] + ph
    else: mp.append(ph)
if len(mp) > 1 and len(mp[-1]) < 2: mp[-2] += mp.pop()
import math
fixed = []
for ph in mp:
    n = len(ph); c = max(1, math.ceil(n / 5)); base, extra = divmod(n, c); i0 = 0
    for j in range(c):
        sz = base + (1 if j < extra else 0); fixed.append(ph[i0:i0 + sz]); i0 += sz
out = [{"text": " ".join(words[k] for k in cq), "start": wt[cq[0]][0], "end": wt[cq[-1]][1],
        "words": [{"w": words[k], "start": wt[k][0], "end": wt[k][1]} for k in cq]} for cq in fixed]
for a, b in zip(out, out[1:]): a["hold_until"] = b["start"]
out[-1]["hold_until"] = round(dur, 3)
json.dump({"voice": "output/voice_clean.wav", "voice_duration": dur, "speech_start": lead, "speech_end": tail,
           "pauses": [{"pause": [a, b], "after_word": words[k]} for (a, b), k in zip(inner, assign)], "cues": out},
          open(f"{H}/output/timeline.json", "w"), ensure_ascii=False, indent=1)
for (a, b), k in zip(inner, assign): print(f"pause {a:6.2f}-{b:6.2f} after «{words[k]}» (whisper~{tb[k]:.2f})")
for cq in out: print(f'{cq["start"]:6.2f}-{cq["end"]:6.2f} {cq["text"]}')
