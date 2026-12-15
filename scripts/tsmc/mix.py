"""Final mix: voice + sidechain-ducked music + SFX cues, two-pass loudnorm to -14 LUFS / -1.5 dBTP."""
import json, re, subprocess, sys
DUR = round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "output/voice_clean.wav"],
                                 capture_output=True, text=True).stdout) + 0.5, 3)
MUSIC_IN, MUSIC_GAIN = 1.8, -13.5
# (file, start seconds, gain dB) - whooshes are centred on the section cuts
CUES = [("impact", 0.05, -10), ("power_down", 3.45, -17),
        ("whoosh", 10.12 - 0.22, -8), ("whoosh", 20.25 - 0.22, -8), ("whoosh", 31.98, -8),
        ("whoosh", 40.70 - 0.22, -8), ("whoosh", 48.66 - 0.22, -12), ("whoosh", 51.56 - 0.22, -8),
        ("riser", 24.98, -15), ("whoosh", 26.58 - 0.22, -8),
        ("pop", 21.18, 0), ("pop", 24.80, 0), ("pop", 36.30, 0), ("pop", 38.95, 0)]
def graph(stem=None):
    ins = ["-i", "output/voice_clean.wav", "-ss", str(MUSIC_IN), "-i", "assets/music/Decisions.mp3"]
    for f, _, _ in CUES: ins += ["-i", f"assets/sfx/{f}.wav"]
    fc = [f"[0:a]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={DUR},asplit=3[v][vsc][vsc2]",
          f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{DUR},asetpts=PTS-STARTPTS,volume={MUSIC_GAIN}dB,"
          f"afade=t=in:st=0:d=1,afade=t=out:st={DUR - 2}:d=2[m]",
          "[m][vsc]sidechaincompress=threshold=0.02:ratio=4:attack=30:release=400:makeup=1[md]"]
    sfx = []
    for i, (f, t, g) in enumerate(CUES):
        ms = int(t * 1000)
        lp = ",lowpass=f=1800" if f == "power_down" else ""
        fc.append(f"[{i + 2}:a]aresample=48000,aformat=channel_layouts=stereo{lp},volume={g}dB,adelay={ms}|{ms},apad=whole_dur={DUR}[s{i}]")
        sfx.append(f"[s{i}]")
    fc.append("".join(sfx) + f"amix=inputs={len(sfx)}:normalize=0[sfxraw]")
    fc.append("[sfxraw][vsc2]sidechaincompress=threshold=0.015:ratio=6:attack=5:release=180[sfx]")
    if stem == "voice": fc.append("[v]anull[out]"); fc.append("[md]anullsink"); fc.append("[sfx]anullsink")
    elif stem == "music": fc.append("[md]anull[out]"); fc.append("[v]anullsink"); fc.append("[sfx]anullsink")
    elif stem == "sfx": fc.append("[sfx]anull[out]"); fc.append("[v]anullsink"); fc.append("[md]anullsink")
    else: fc.append("[v][md][sfx]amix=inputs=3:normalize=0,atrim=0:" + str(DUR) + "[out]")
    return ins, ";".join(fc)
def run(stem, out, post=None):
    ins, fc = graph(stem)
    if post: fc = fc.replace("[out]", "[pre]") + f";[pre]{post}[out]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-map", "[out]", "-ar", "48000", "-c:a", "pcm_s24le", out], check=True)
if __name__ == "__main__":
    for st in ("voice", "music", "sfx"): run(st, f"output/stem_{st}.wav")
    run(None, "output/mix_premaster.wav")
    m = subprocess.run(["ffmpeg", "-hide_banner", "-i", "output/mix_premaster.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
          f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "output/mix_premaster.wav", "-af", ln, "-ar", "48000", "-c:a", "pcm_s24le", "output/mix_master.wav"], check=True)
    print("duration", DUR, "premaster", j["input_i"], j["input_tp"])
