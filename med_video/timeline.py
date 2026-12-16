"""Build output/timeline.json: short caption chunks (3-5 words) with start/end, in the exact script wording.

  timeline.py estimate <script.txt> <out.json> [--duration 58.5]
      No narration audio available: times come from a reading-pace model (char-weighted words
      + punctuation pauses), scaled to the target duration.
  timeline.py align <script.txt> <voice.wav> <out.json>
      Forced-alignment: Whisper word timestamps (npx hyperframes transcribe, Arabic) mapped onto
      the script words with difflib; transcription mistakes are replaced by the original words,
      unmatched words are interpolated between their matched neighbours.
"""
import difflib, json, os, re, subprocess, sys, tempfile

HIGHLIGHTS = ["ستة مليون سنة", "600 ألف عام", "ألف نهر أمازون", "عشر أمتار", "جبل طارق", "المغرب"]
COUNTERS = {"ستة": 6, "600": 600, "عشر": 10}  # number tokens that count up (spoken-word numbers are shown as digits)


def read_script(path):
    words, sections, cur = [], [], None
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        m = re.fullmatch(r"\[(.*)\]", line)
        if m:
            cur = m.group(1); sections.append({"name": cur, "first_word": len(words)}); continue
        for i, w in enumerate(line.split()):
            words.append({"text": w, "section": cur, "line_end": i == len(line.split()) - 1})
    return words, sections


def norm(w):
    w = re.sub(r"[ً-ْـ]", "", w)            # tashkeel, tatweel
    w = re.sub(r"[^\w]", "", w)
    w = w.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ى", "ي").replace("ة", "ه")
    return w


def pause_after(w):
    t = w["text"]
    if t.endswith("…"): return 0.55
    if t.endswith(("؟", "?", ".")) or w["line_end"]: return 0.40
    if t.endswith(("،", ",")): return 0.18
    return 0.0


def estimate(words, duration, start=0.35):
    weights = [len(norm(w["text"])) + 1.5 for w in words]   # syllable-ish weight per word
    pauses = [pause_after(w) for w in words]
    pauses[-1] = 0
    speak = duration - start - sum(pauses)
    k = speak / sum(weights)
    t = start
    for w, wt, p in zip(words, weights, pauses):
        w["start"] = round(t, 3); t += wt * k; w["end"] = round(t, 3); t += p
    return words


def align(words, wav):
    with tempfile.TemporaryDirectory() as d:
        import shutil; local = os.path.join(d, "voice.wav"); shutil.copy(wav, local)   # transcript.json lands next to the audio
        subprocess.run(["npx", "--yes", "hyperframes", "transcribe", local, "--model", "small",
                        "--language", "ar", "--json"], cwd=d, check=True, stdout=subprocess.DEVNULL)
        tr = json.load(open(os.path.join(d, "transcript.json")))
    tw = tr if isinstance(tr, list) else tr.get("words", tr.get("segments", []))
    tw = [x for x in tw if x.get("text", "").strip()]
    a = [norm(w["text"]) for w in words]; b = [norm(x["text"]) for x in tw]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    for blk in sm.get_opcodes():
        tag, i1, i2, j1, j2 = blk
        if tag == "equal" or (tag == "replace" and i2 - i1 == j2 - j1):
            for k in range(i2 - i1):
                words[i1 + k]["start"] = tw[j1 + k]["start"]; words[i1 + k]["end"] = tw[j1 + k]["end"]
        elif tag == "replace" and j2 > j1:   # spread the span's time over the script words
            s, e = tw[j1]["start"], tw[j2 - 1]["end"]; n = i2 - i1
            for k in range(n):
                words[i1 + k]["start"] = s + (e - s) * k / n; words[i1 + k]["end"] = s + (e - s) * (k + 1) / n
    # interpolate leftovers
    known = [i for i, w in enumerate(words) if "start" in w]
    for i, w in enumerate(words):
        if "start" in w: continue
        lo = max([k for k in known if k < i], default=None); hi = min([k for k in known if k > i], default=None)
        s = words[lo]["end"] if lo is not None else 0.0
        e = words[hi]["start"] if hi is not None else s + 0.4
        gap = [j for j in range(i, (hi if hi is not None else len(words)))]
        n = len(gap); idx = gap.index(i)
        w["start"] = s + (e - s) * idx / n; w["end"] = s + (e - s) * (idx + 1) / n
    matched = sum(1 for t in sm.get_opcodes() if t[0] == "equal" for _ in range(t[2] - t[1]))
    print(f"aligned: {matched}/{len(words)} words matched exactly", file=sys.stderr)
    return words


def chunk(words):
    """3-5 word chunks; break after punctuation / line end; never split a highlight phrase."""
    hl_spans = []
    toks = [w["text"] for w in words]
    for h in HIGHLIGHTS:
        hw = h.split()
        for i in range(len(toks) - len(hw) + 1):
            if [norm(t) for t in toks[i:i + len(hw)]] == [norm(x) for x in hw]:
                hl_spans.append((i, i + len(hw)))
    in_hl = {}
    for s, e in hl_spans:
        for i in range(s, e): in_hl[i] = (s, e)
    # 1) phrases: split at clause punctuation / line end / section change
    phrases, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        if pause_after(w) >= 0.18 or i + 1 == len(words) or words[i + 1]["section"] != w["section"]:
            phrases.append(cur); cur = []
    # 2) split each phrase into balanced 3-5 word chunks, never cutting a highlight phrase
    import math
    chunks = []
    for ph in phrases:
        n = len(ph); m = max(1, math.ceil(n / 5))
        if n >= 6 and m == 1: m = 2
        cuts, acc = [], 0
        for k in range(m - 1):
            acc += round((n - acc) / (m - k)); c = ph[0] + acc
            while c in in_hl and in_hl[c][0] < c: c += 1      # move cut after the highlight
            cuts.append(c)
        bounds = [ph[0]] + cuts + [ph[-1] + 1]
        for x, y in zip(bounds, bounds[1:]):
            if y > x: chunks.append(list(range(x, y)))
    # merge a lone word into its neighbour inside the same sentence
    merged = []
    for c in chunks:
        if len(c) == 1 and merged and pause_after(words[merged[-1][-1]]) < 0.4: merged[-1] += c
        else: merged.append(c)
    chunks = merged
    out = []
    for c in chunks:
        toks_out = []
        for i in c:
            t = {"text": words[i]["text"], "start": round(words[i]["start"], 3), "end": round(words[i]["end"], 3)}
            if i in in_hl: t["hl"] = True
            if words[i]["text"] in COUNTERS: t["counter"] = COUNTERS[words[i]["text"]]
            toks_out.append(t)
        out.append({"text": " ".join(t["text"] for t in toks_out), "start": toks_out[0]["start"],
                    "end": toks_out[-1]["end"], "section": words[c[0]]["section"], "words": toks_out})
    return out


def main():
    mode = sys.argv[1]
    words, sections = read_script(sys.argv[2])
    if mode == "estimate":
        out = sys.argv[3]; dur = float(sys.argv[sys.argv.index("--duration") + 1]) if "--duration" in sys.argv else 58.5
        words = estimate(words, dur); source = "estimate"
    else:
        wav, out = sys.argv[3], sys.argv[4]; words = align(words, wav); source = "whisper-forced-alignment"
    chunks = chunk(words)
    secs = [{"name": s["name"], "start": round(words[s["first_word"]]["start"], 3)} for s in sections]
    json.dump({"source": source, "duration": round(words[-1]["end"], 3), "sections": secs, "chunks": chunks},
              open(out, "w"), ensure_ascii=False, indent=1)
    print(f"{len(chunks)} chunks, speech ends at {words[-1]['end']:.2f}s ({source})")
    for c in chunks: print(f"  {c['start']:6.2f}-{c['end']:6.2f} [{len(c['words'])}] {c['text']}")


if __name__ == "__main__":
    main()
