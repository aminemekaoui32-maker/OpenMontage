"""Rough music fitness check: tempo/pulse strength, loudness curve, and energy in the speech band (1-4 kHz)."""
import subprocess, sys, numpy as np
def load(f, sr=22050, dur=70):
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-t", str(dur), "-i", f, "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(pcm, np.int16).astype(np.float32) / 32768, sr
for f in sys.argv[1:]:
    y, sr = load(f)
    n, hop = 2048, 512
    frames = np.lib.stride_tricks.sliding_window_view(y, n)[::hop] * np.hanning(n)
    S = np.abs(np.fft.rfft(frames, axis=1)); freqs = np.fft.rfftfreq(n, 1 / sr)
    flux = np.maximum(np.diff(np.log1p(S), axis=0), 0).sum(1); flux -= flux.mean()
    ac = np.correlate(flux, flux, "full")[len(flux) - 1:]; fps = sr / hop
    lags = np.arange(int(fps * 60 / 180), int(fps * 60 / 60)); best = lags[np.argmax(ac[lags])]
    pulse = ac[best] / ac[0]
    rms = np.sqrt((y[: len(y) // sr * sr].reshape(-1, sr) ** 2).mean(1)); db = 20 * np.log10(rms + 1e-9)
    speech = S[:, (freqs > 1000) & (freqs < 4000)].sum() / S.sum()
    print(f"{f}: tempo~{60 * fps / best:.0f}bpm pulse={pulse:.2f} speechband={speech:.2f} "
          f"loud(dBFS per 10s)={[round(float(db[i:i+10].mean()),1) for i in range(0, 60, 10)]} silent_start={(db[:3] < -45).sum()}s")
