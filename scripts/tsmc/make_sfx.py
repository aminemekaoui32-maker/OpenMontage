"""Synthesize SFX (whoosh, riser, impact, pop, power_down) - numpy DSP, finished with FFmpeg filters."""
import subprocess, numpy as np, wave
SR = 48000
rng = np.random.default_rng(7)
def env(n, a, r):  # attack/release envelope (seconds)
    t = np.arange(n) / SR; e = np.minimum(1, t / max(a, 1e-4)) * np.clip((t[-1] - t) / max(r, 1e-4), 0, 1); return e
def sweep_bp(x, f0, f1, q=2.0):  # time-varying 2-pole bandpass (state variable filter)
    n = len(x); f = np.geomspace(f0, f1, n); y = np.zeros(n); lp = bp = 0.0
    for i in range(n):
        g = 2 * np.sin(np.pi * f[i] / SR); hp = x[i] - lp - bp / q; bp += g * hp; lp += g * bp; y[i] = bp
    return y
def save(name, x, post):
    x = x / (np.abs(x).max() + 1e-9) * 0.9
    raw = f"output/sfx_raw_{name}.wav"
    with wave.open(raw, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", post + ",alimiter=limit=0.89", "-ar", "48000", "-ac", "2", f"assets/sfx/{name}.wav"], check=True)
    subprocess.run(["rm", "-f", raw])
# whoosh: noise through a band-pass sweeping up then down, 0.4 s
n = int(0.4 * SR); noise = rng.standard_normal(n)
w = np.concatenate([sweep_bp(noise[: n // 2], 300, 3500), sweep_bp(noise[n // 2:], 3500, 600)])
w *= np.sin(np.pi * np.arange(n) / n) ** 1.5
save("whoosh", w, "highpass=f=120,aecho=0.6:0.3:40:0.25,stereotools=mlev=1")
# riser: sine sweep 200->2000 Hz + rising filtered noise, 1.5 s, swells to the end
n = int(1.5 * SR); t = np.arange(n) / SR
f = 200 * (2000 / 200) ** (t / t[-1]); ph = 2 * np.pi * np.cumsum(f) / SR
r = 0.6 * np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.5 * sweep_bp(rng.standard_normal(n), 400, 6000, 1.5)
r *= (t / t[-1]) ** 2.2 * env(n, 0.05, 0.03)
save("riser", r, "aecho=0.7:0.4:60|120:0.3|0.2")
# impact: 50 Hz sine thump with pitch drop + decay + short noise burst
n = int(1.6 * SR); t = np.arange(n) / SR
thump = np.sin(2 * np.pi * np.cumsum(50 + 70 * np.exp(-t * 25)) / SR) * np.exp(-t * 3.2)
burst = sweep_bp(rng.standard_normal(n), 3000, 300, 0.8) * np.exp(-t * 18)
save("impact", 1.0 * thump + 0.55 * burst, "aecho=0.8:0.5:70|150:0.35|0.2,lowpass=f=9000")
# pop: 0.08 s sine with falling pitch
n = int(0.08 * SR); t = np.arange(n) / SR
p = np.sin(2 * np.pi * np.cumsum(np.geomspace(1400, 420, n)) / SR) * np.exp(-t * 40) * env(n, 0.002, 0.01)
save("pop", p, "highpass=f=150")
# power_down: sine 800 -> 60 Hz over 0.8 s with harmonics and fading amplitude
n = int(0.8 * SR); t = np.arange(n) / SR
f = 800 * (60 / 800) ** ((t / t[-1]) ** 0.7); ph = 2 * np.pi * np.cumsum(f) / SR
pd = (np.sin(ph) + 0.35 * np.sign(np.sin(ph)) * 0.5 + 0.2 * np.sin(3 * ph)) * (1 - t / t[-1]) ** 1.3 * env(n, 0.005, 0.05)
save("power_down", pd, "lowpass=f=6000,aecho=0.6:0.3:50:0.2")
print("ok")
