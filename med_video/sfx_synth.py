"""Synthesise the short sound-design one-shots used by mix.py (original, no licence needed).

Writes 48 kHz stereo 16-bit WAVs into assets/sfx/synth/:
  sub_drop    sine sweep 95->28 Hz with a click transient (big reveals)
  boom        short sub thump + noise crack (punchy hit under impacts)
  swish_a/b/c band-passed noise swipes, 3 colours (regular cuts)
  pop         pitched blip (caption highlight words)
  pop_hi      brighter blip + shimmer (end card, counter landing)
  tick        tiny click (counter steps)
  rumble      low tremolo brown noise (earthquake on "تحركات")
  suck        reversed noise swell that stops dead (silence before the climax hit)
Deterministic (fixed seed).
"""
import os, wave
import numpy as np

SR = 48000
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "sfx", "synth")
rng = np.random.default_rng(7)


def t(d): return np.arange(int(d * SR)) / SR


def onepole_lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); s = 0.0
    for i, v in enumerate(x): s = (1 - a) * v + a * s; y[i] = s
    return y


def bandpass_sweep(x, f0, f1):
    """state-variable band-pass whose centre sweeps f0->f1 (exponential)"""
    n = len(x); fc = f0 * (f1 / f0) ** (np.arange(n) / max(1, n - 1)); q = 1.6
    lo = bp = 0.0; y = np.empty_like(x)
    for i in range(n):
        f = 2 * np.sin(np.pi * fc[i] / SR)
        hi = x[i] - lo - bp / q; bp += f * hi; lo += f * bp; y[i] = bp
    return y


def norm(x, peak_db=-1.0):
    return x / (np.max(np.abs(x)) + 1e-9) * 10 ** (peak_db / 20)


def stereo(x, width=0.0):
    if width <= 0: return np.stack([x, x], 1)
    d = int(0.012 * SR * width)
    r = np.concatenate([np.zeros(d), x[:-d]]) if d else x
    return np.stack([x, 0.5 * (x + r)], 1)


def write(name, x):
    os.makedirs(OUT, exist_ok=True)
    x = np.clip(x, -1, 1); fade = min(len(x), int(0.004 * SR))
    x[-fade:] *= np.linspace(1, 0, fade)[:, None]
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())


def sub_drop():
    tt = t(1.8); f = 28 + (95 - 28) * np.exp(-tt * 3.2)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-tt * 1.6) * (1 - np.exp(-tt * 300))
    click = rng.standard_normal(len(tt)) * np.exp(-tt * 180) * 0.35
    return stereo(norm(np.tanh(1.6 * body) + onepole_lp(click, 2500)))


def boom():
    tt = t(0.9); f = 45 + 70 * np.exp(-tt * 25)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 5)
    crack = onepole_lp(rng.standard_normal(len(tt)), 3500) * np.exp(-tt * 40) * 0.8
    return stereo(norm(np.tanh(2.2 * body) + crack), 0.6)


def swish(f0, f1, d):
    tt = t(d); env = np.sin(np.pi * np.clip(tt / d, 0, 1)) ** 2.2
    x = bandpass_sweep(rng.standard_normal(len(tt)), f0, f1) * env
    return stereo(norm(x), 1.0)


def pop(f0=880, f1=330, d=0.12, bright=0.0):
    tt = t(d); f = f1 + (f0 - f1) * np.exp(-tt * 45)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 30)
    if bright:
        tt2 = t(0.5); sh = sum(np.sin(2 * np.pi * h * tt2) / k for k, h in enumerate((1760, 2637, 3520), 1)) * np.exp(-tt2 * 9)
        x = np.concatenate([x, np.zeros(len(tt2) - len(x))]) + bright * sh
    return stereo(norm(x), 0.3)


def tick():
    tt = t(0.035)
    x = np.sin(2 * np.pi * 2300 * tt) * np.exp(-tt * 260) + 0.4 * rng.standard_normal(len(tt)) * np.exp(-tt * 500)
    return stereo(norm(x))


def rumble():
    tt = t(1.6); n = np.cumsum(rng.standard_normal(len(tt))); n -= onepole_lp(n, 8)   # brown noise, DC removed
    x = onepole_lp(onepole_lp(n, 110), 110) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * tt))
    env = np.minimum(1, tt / 0.08) * np.exp(-tt * 1.4)
    return stereo(norm(np.tanh(1.5 * norm(x * env, 0))), 0.8)


def suck():
    tt = t(0.9); env = (tt / 0.9) ** 3
    x = bandpass_sweep(rng.standard_normal(len(tt)), 300, 4000) * env
    return stereo(norm(x), 1.0)


if __name__ == "__main__":
    write("sub_drop", sub_drop()); write("boom", boom())
    write("swish_a", swish(500, 5000, 0.32)); write("swish_b", swish(4200, 600, 0.28)); write("swish_c", swish(900, 3000, 0.36))
    write("pop", pop()); write("pop_hi", pop(1300, 650, 0.1, bright=0.35)); write("tick", tick())
    write("rumble", rumble()); write("suck", suck())
    print("synth sfx ->", OUT, sorted(os.listdir(OUT)))
