"""Stage 1.6: keep narration <= 60 s without touching a word.
Usage: fit_duration.py <voice_clean.wav> <out.wav> <report.json>
 1. pauses longer than 0.35 s (silencedetect, -38 dB) are shortened to 0.20 s
 2. ArabyVoice has no speed parameter (documented API: text, voiceId, format, response_format, version) -> skipped
 3. atempo up to 1.08 (pitch-preserving)
 4. still > 60 s: keep it and report."""
import json, re, subprocess, sys
LIMIT = 60.0
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
def ff(*a): subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *a], check=True)
src, out, rep = sys.argv[1:4]
report = {"before": round(dur(src), 3), "steps": []}
cur = src
if report["before"] > LIMIT:
    log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", src, "-af", "silencedetect=noise=-38dB:d=0.35", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    keep, t = [], 0.0
    for s, e in zip(st, en):
        if s < 0.05: continue                 # leading silence handled by keeping 0.1 s
        keep.append((t, s + 0.10)); t = e - 0.10   # 0.1 + 0.1 = 0.2 s pause
    keep.append((t, dur(src)))
    parts = "".join(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS[p{i}];" for i, (a, b) in enumerate(keep))
    ff("-i", src, "-filter_complex", parts + "".join(f"[p{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=0:a=1[o]",
       "-map", "[o]", "-c:a", "pcm_s16le", out + ".pauses.wav")
    cur = out + ".pauses.wav"
    report["steps"].append({"step": "shorten pauses >0.35s to 0.2s", "pauses": len(keep) - 1, "after": round(dur(cur), 3)})
    report["steps"].append({"step": "ArabyVoice speed 1.05", "skipped": "API has no speed parameter"})
if dur(cur) > LIMIT:
    f = min(1.08, dur(cur) / LIMIT + 0.002)
    ff("-i", cur, "-af", f"atempo={f:.4f}", "-c:a", "pcm_s16le", out + ".tempo.wav"); cur = out + ".tempo.wav"
    report["steps"].append({"step": f"atempo {f:.4f}", "after": round(dur(cur), 3)})
ff("-i", cur, "-c:a", "pcm_s16le", out)
report["after"] = round(dur(out), 3); report["over_limit"] = report["after"] > LIMIT
json.dump(report, open(rep, "w"), indent=1); print(json.dumps(report, ensure_ascii=False))
