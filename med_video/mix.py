"""Final audio mix -> output/mix.wav (48 kHz stereo), -14 LUFS integrated, -1.5 dBTP.

Usage: mix.py <timeline.json> <cuts.json> <out.wav> [--voice output/voice_final.wav]

Music: assets/music/music.mp3 from MUSIC_OFFSET, fade-in 1 s, fade-out 2 s.
  With a voice: music sits ~24 dB under the voice and is sidechain-ducked by it.
  Without a voice (subtitle-only cut): music is the lead bed.
SFX: wind under the hook, impact on "تسدات", riser into "ولكن الحاجة", water rush on
"المحيط الأطلسي هجم", whooshes (3 pitched takes) on section whips. SFX are kept under the voice.
"""
import json, re, subprocess, sys

MUSIC_OFFSET = 12.0


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr[-3000:])
    return r.stderr


def word_time(tl, needle, which="first"):
    for c in tl["chunks"]:
        if needle in c["text"]:
            for w in c["words"]:
                if needle.split()[0] in w["text"]: return w["start"]
            return c["start"]
    raise KeyError(needle)


def measure_I(path, pre=""):
    out = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", (pre + "," if pre else "") + "ebur128", "-f", "null", "-"])
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", out)[-1])


def gain_to(path, target, pre=""):
    """static gain (dB) that brings the (pre-processed) file to `target` LUFS — keeps its dynamics"""
    return round(target - measure_I(path, pre), 2)


def loudnorm_two_pass(src, dst, I=-14, TP=-1.5):
    """Static gain to the target + oversampled peak limiter (keeps the music's build, unlike dynamic loudnorm).
    Two iterations so the limiter's level loss is compensated."""
    g = I - measure_I(src)
    for _ in range(3):
        run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src, "-af",
             f"volume={g:.2f}dB,aresample=192000,alimiter=limit={10 ** ((TP - 0.4) / 20):.4f}:attack=2:release=60:level=false,aresample=48000",
             "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", dst])
        got = measure_I(dst)
        if abs(got - I) <= 0.2: break
        g += I - got


def main():
    tl = json.load(open(sys.argv[1])); cuts = json.load(open(sys.argv[2])); out = sys.argv[3]
    voice = sys.argv[sys.argv.index("--voice") + 1] if "--voice" in sys.argv else None
    D = cuts["duration"]
    t_close = word_time(tl, "تسدات")
    t_hook2 = next(s["start"] for s in tl["sections"] if s["name"] == "الهوك الثاني")
    t_rush = word_time(tl, "والمحيط الأطلسي")
    t_story = next(s["start"] for s in tl["sections"] if s["name"] == "القصة")

    inputs, chains, labels = [], [], []
    def add(path, chain, label):
        inputs.extend(["-i", path]); n = len(inputs) // 2 - 1
        chains.append(f"[{n}:a]{chain}[{label}]"); labels.append(label)

    music_gain = -10 if voice else -1.5          # dB after the music is normalised to -16 LUFS
    add("assets/music/music.mp3",
        f"atrim=start={MUSIC_OFFSET}:duration={D},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
        f"volume={gain_to('assets/music/music.mp3', -16 + music_gain, f'atrim=start={MUSIC_OFFSET}:duration={D}')}dB,afade=t=in:d=1,afade=t=out:st={D - 2}:d=2", "music")
    sfx_db = -6 if voice else -3
    add("assets/sfx/wind.mp3", f"atrim=duration={t_story + 0.6},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
        f"volume={gain_to('assets/sfx/wind.mp3', -24 + sfx_db - 4)}dB,afade=t=in:d=0.6,afade=t=out:st={t_story - 0.6}:d=1.2", "wind")
    add("assets/sfx/impact.mp3", f"aresample=48000,aformat=channel_layouts=stereo,volume={gain_to('assets/sfx/impact.mp3', -18 + sfx_db)}dB,"
        f"adelay={int(t_close * 1000 + 33)}|{int(t_close * 1000 + 33)}", "impact")
    # riser: its loudest point is the hit -> align its end with the second hook
    rdur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                 "assets/sfx/riser.mp3"], capture_output=True, text=True).stdout)
    r0 = max(0, t_hook2 - rdur)
    add("assets/sfx/riser.mp3", f"aresample=48000,aformat=channel_layouts=stereo,volume={gain_to('assets/sfx/riser.mp3', -20 + sfx_db)}dB,"
        f"afade=t=out:st={rdur - 0.15}:d=0.15,adelay={int(r0 * 1000)}|{int(r0 * 1000)}", "riser")
    add("assets/sfx/water_rush.mp3", f"atrim=start=1:duration=5,asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
        f"volume={gain_to('assets/sfx/water_rush.mp3', -20 + sfx_db, 'atrim=start=1:duration=5')}dB,afade=t=in:d=0.25,afade=t=out:st=3.2:d=1.8,"
        f"adelay={int(t_rush * 1000)}|{int(t_rush * 1000)}", "rush")
    for k, t in enumerate(cuts["whip_times"]):
        rate = [1.0, 0.89, 1.12][k % 3]
        d = int(max(0, t - 0.18) * 1000)
        add("assets/sfx/whoosh.mp3", f"aresample=48000,asetrate={int(48000 * rate)},aresample=48000,aformat=channel_layouts=stereo,"
            f"volume={gain_to('assets/sfx/whoosh.mp3', -20 + sfx_db - 2)}dB,adelay={d}|{d}", f"wh{k}")
    sfx = [l for l in labels if l != "music"]
    graph = ";".join(chains)
    graph += f";{''.join('[' + s + ']' for s in sfx)}amix=inputs={len(sfx)}:normalize=0:duration=longest[sfxbus]"
    if voice:
        inputs.extend(["-i", voice]); n = len(inputs) // 2 - 1
        graph += (f";[{n}:a]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={D},asplit=3[vo][vsc][vsc2]"
                  f";[music][vsc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350:makeup=1[mduck]"
                  f";[sfxbus][vsc2]sidechaincompress=threshold=0.05:ratio=3:attack=10:release=250[sduck]"
                  f";[vo][mduck][sduck]amix=inputs=3:normalize=0:duration=first[pre]")
    else:
        graph += ";[music][sfxbus]amix=inputs=2:normalize=0:duration=first[pre]"
    graph += f";[pre]atrim=duration={D},alimiter=limit=0.89:level=false[out]"
    tmp = out + ".pre.wav"
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *inputs, "-filter_complex", graph, "-map", "[out]",
         "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", tmp])
    loudnorm_two_pass(tmp, out)
    print(f"mix -> {out} ({'voice' if voice else 'no voice'}); impact {t_close:.2f}s riser {r0:.2f}-{t_hook2:.2f}s "
          f"rush {t_rush:.2f}s whooshes {cuts['whip_times']}")


if __name__ == "__main__":
    main()
