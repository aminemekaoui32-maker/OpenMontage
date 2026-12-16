"""Final audio mix -> output/mix.wav (48 kHz stereo), -14 LUFS integrated, -1.5 dBTP.

Usage: mix.py <timeline.json> <cuts.json> <out.wav> [--voice output/voice_final.wav]

No background music: voice + sound design only (synth one-shots from med_video/sfx_synth.py
plus the Openverse/freesound SFX in assets/sfx/). Everything is placed on the word timings of
timeline.json and the cuts of cuts.json:
  open        sub drop + reversed whoosh as the title slams in
  beds        desert wind under the hook and the dry era; water roar from "هجم" through the flood;
              a soft low-passed surf under the outro
  cuts        quiet swishes (3 colours) on every cut, big pitched whooshes on section whips
  words       rumble on "تحركات", impact+boom on "تسدات", pop on each highlight, ticks + bright pop on
              the counters, riser through the second hook -> suck -> impact+sub drop on the climax,
              water rush + boom on "هجم", bright pop on the end card
Beds are ducked hard under the voice, one-shots lightly, so speech always stays on top.
"""
import json, re, subprocess, sys, wave
import numpy as np

SR = 48000


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr[-3000:])
    return r.stderr


def load(path, start=0.0, dur=None, af=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start), "-i", path] + (["-t", str(dur)] if dur else []) + \
          (["-af", af] if af else []) + ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, "<f4").reshape(-1, 2).copy()


def db(x): return 10 ** (x / 20)


def peak_norm(x, peak_db): return x / (np.abs(x).max() + 1e-9) * db(peak_db)


def rms_norm(x, rms_db): return x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * db(rms_db)


def measure_I(path):
    out = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128", "-f", "null", "-"])
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", out)[-1])


def loudnorm_two_pass(src, dst, I=-14, TP=-1.5):
    """Static gain to the target + 4x-oversampled peak limiter, iterated so the limiter's loss is made up."""
    g = I - measure_I(src)
    for _ in range(3):
        run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src, "-af",
             f"volume={g:.2f}dB,aresample=192000,alimiter=limit={10 ** ((TP - 0.4) / 20):.4f}:attack=2:release=60:level=false,aresample=48000",
             "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", dst])
        got = measure_I(dst)
        if abs(got - I) <= 0.2: break
        g += I - got


def fade(x, fin=0.0, fout=0.0):
    n = len(x)
    if fin: k = min(n, int(fin * SR)); x[:k] *= np.linspace(0, 1, k)[:, None]
    if fout: k = min(n, int(fout * SR)); x[n - k:] *= np.linspace(1, 0, k)[:, None]
    return x


class Bus:
    def __init__(self, D): self.buf = np.zeros((int(D * SR) + SR, 2), np.float32)

    def put(self, x, at):
        i = int(round(at * SR))
        if i < 0: x = x[-i:]; i = 0
        n = min(len(x), len(self.buf) - i)
        if n > 0: self.buf[i:i + n] += x[:n]


def envelope(v, attack=0.008, release=0.22):
    """voice envelope (fast attack, slow release), scaled 0..1 against its 90th percentile"""
    m = np.abs(v).max(1); hop = 240; frames = m[: len(m) // hop * hop].reshape(-1, hop).max(1)
    ea, er = np.exp(-hop / SR / attack), np.exp(-hop / SR / release); e = np.empty_like(frames); s = 0.0
    for i, f in enumerate(frames):
        c = ea if f > s else er; s = c * s + (1 - c) * f; e[i] = s
    env = np.repeat(e, hop); env = np.concatenate([env, np.full(len(m) - len(env), env[-1] if len(env) else 0)])
    ref = np.percentile(env[env > 1e-4], 90) if (env > 1e-4).any() else 1
    return np.clip(env / ref, 0, 1)


def main():
    tl = json.load(open(sys.argv[1])); cuts = json.load(open(sys.argv[2])); out = sys.argv[3]
    voice = sys.argv[sys.argv.index("--voice") + 1] if "--voice" in sys.argv else None
    D = cuts["duration"]; chunks = tl["chunks"]
    sec = {s["name"]: s["start"] for s in tl["sections"]}
    words = [w for c in chunks for w in c["words"]]

    def wt(needle):  # start of the first word containing needle
        return next(w["start"] for w in words if needle in w["text"])

    S = "assets/sfx/"; Y = S + "synth/"
    sfx = {n: load(Y + n + ".wav") for n in ("sub_drop", "boom", "swish_a", "swish_b", "swish_c", "pop", "pop_hi", "tick", "rumble", "suck")}
    whoosh, impact, riser = load(S + "whoosh.mp3"), load(S + "impact.mp3"), load(S + "riser.mp3")
    beds, hits = Bus(D), Bus(D)
    log = []

    def hit(x, at, peak, name):
        hits.put(peak_norm(x, peak), at); log.append(f"{name}@{at:.2f}")

    t_story, t_hook2, t_climax, t_outro = sec["القصة"], sec["الهوك الثاني"], sec["الذروة"], sec["الختام"]
    t_rush = wt("والمحيط")
    # --- opening: title slam
    hit(sfx["sub_drop"], 0.0, -10, "sub_drop"); hit(whoosh[::-1].copy(), 0.0, -20, "rev-whoosh")
    # --- beds
    wind = rms_norm(fade(load(S + "wind.mp3", 0, t_hook2 + 0.5), 0.4, 1.5), -33)
    wind[: int(t_story * SR)] *= db(1.5)                      # stronger under the hook, then sits back
    beds.put(wind, 0.0)
    roar = fade(rms_norm(load(S + "water_rush.mp3", 1.0, t_outro - t_rush + 1.0), -32), 0.3, 2.0)
    beds.put(roar, t_rush - 0.1)
    surf = fade(rms_norm(load(S + "water_rush.mp3", 8.0, D - t_outro + 0.5, "lowpass=f=700,lowpass=f=700"), -36), 1.5, 2.0)
    beds.put(surf, t_outro - 0.5)
    # --- cuts: quiet swish on every cut, big pitched whoosh on section whips
    whips = set(round(x, 3) for x in cuts["whip_times"])
    for k, s0 in enumerate(cuts["shot_starts"][1:]):
        if round(s0, 3) in whips: continue
        sw = sfx[("swish_a", "swish_b", "swish_c")[k % 3]]
        hit(sw, s0 - len(sw) / SR * 0.6, -23, "swish")
    for k, s0 in enumerate(cuts["whip_times"]):
        rate = [1.0, 0.89, 1.12, 0.95][k % 4]
        w = whoosh[np.clip((np.arange(int(len(whoosh) / rate)) * rate).astype(int), 0, len(whoosh) - 1)]
        hit(w, s0 - 0.18, -13, "whoosh")
    # --- story words
    t_move, t_close = wt("تحركات"), wt("تسدات")
    hit(sfx["rumble"], t_move - 0.05, -15, "rumble")
    hit(impact, t_close + 0.03, -8, "impact"); hit(sfx["boom"], t_close + 0.03, -10, "boom")
    # highlights: pop on the first word of each highlight span; counters tick along their count-up
    for c in chunks:
        ws = c["words"]
        for j, w in enumerate(ws):
            if "counter" in w:
                s0 = max(max(0.1, c["start"] - 0.06), w["start"] - 0.05); T = 0.6   # same start as the visual count-up
                for p in np.linspace(0.1, 0.99, 9):            # power2.out: t = T(1 - sqrt(1 - p))
                    hit(sfx["tick"], s0 + T * (1 - np.sqrt(1 - p)), -27, "tick")
                hit(sfx["pop_hi"], s0 + T, -19, "pop_hi")
            elif w.get("hl") and not (j and ws[j - 1].get("hl")):
                hit(sfx["pop"], w["start"] - 0.02, -21, "pop")
    # --- second hook: riser ends at the climax, a suck into a beat of silence, then the hit
    r_end = t_climax - 0.12; span = r_end - t_hook2 + 1.0
    r = riser[-int(span * SR):] if len(riser) / SR > span else riser
    hits.put(fade(peak_norm(r.copy(), -14), 0.4, 0.05), r_end - len(r) / SR); log.append(f"riser->{r_end:.2f}")
    hit(sfx["suck"], r_end - len(sfx["suck"]) / SR, -17, "suck")
    hit(impact, t_climax - 0.04, -10, "impact"); hit(sfx["sub_drop"], t_climax - 0.04, -11, "sub_drop")
    # --- climax words
    hit(sfx["boom"], wt("هجم"), -13, "boom")
    hit(fade(load(S + "water_rush.mp3", 1.0, 3.5), 0.15, 1.5), t_rush, -12, "rush")
    hit(sfx["sub_drop"], wt("أمازون") - 0.4, -13, "sub_drop")
    # --- end card
    t_end = chunks[-2]["start"] - 0.1
    hit(sfx["swish_c"], t_end - 0.2, -20, "swish"); hit(sfx["pop_hi"], t_end, -15, "pop_hi")

    mix = np.zeros_like(beds.buf)
    if voice:
        v = load(voice); n = min(len(v), len(mix)); mix[:n] += v[:n]
        env = np.zeros(len(mix)); env[:n] = envelope(v[:n])
        beds.buf *= (1 - 0.72 * env)[:, None]                 # beds ~ -11 dB under speech
        hits.buf *= (1 - 0.35 * env)[:, None]                 # one-shots ~ -4 dB under speech
    mix += beds.buf + hits.buf
    mix = mix[: int(D * SR)]
    k = int(1.5 * SR); mix[-k:] *= (np.linspace(1, 0, k) ** 0.5)[:, None]
    pk = np.abs(mix).max()
    if pk > 0.98: mix *= 0.98 / pk
    pre = out + ".pre.wav"
    with wave.open(pre, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
    np.save(out + ".stems.npy", np.stack([beds.buf[: len(mix)], hits.buf[: len(mix)]]).astype(np.float16))  # for QA only
    loudnorm_two_pass(pre, out)
    print(f"mix -> {out} ({'voice' if voice else 'no voice'}), no music; {len(log)} sfx events:", " ".join(log))


if __name__ == "__main__":
    main()
