"""Broadcast-mic voice chain: voice_raw.wav -> voice_clean.wav.

Same head/tail trim as before (timing and subtitles stay identical), then:
proximity warmth, de-box, presence, de-ess, harmonic air (source is 24 kHz TTS,
nothing above 12 kHz), two-stage compression, limiter, two-pass linear loudnorm -16 LUFS.
"""
import json, subprocess, sys

SRC = sys.argv[1] if len(sys.argv) > 1 else "output/voice_raw.wav"
DST = sys.argv[2] if len(sys.argv) > 2 else "output/voice_clean.wav"

TRIM = ("adeclip,"
        "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse,"
        "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.15,areverse,"
        "aresample=48000:resampler=soxr:precision=28")

PRE = ",".join([
    "highpass=f=70:poles=2",                         # rumble
    "equalizer=f=115:t=q:w=0.9:g=2.5",               # proximity / chest
    "equalizer=f=340:t=q:w=1.1:g=-3.5",              # boxiness
    "equalizer=f=850:t=q:w=1.4:g=-1.2",              # honk
    "equalizer=f=3000:t=q:w=0.9:g=2.8",              # presence / intelligibility
    "equalizer=f=4800:t=q:w=1.4:g=1.0",              # fill the TTS dip at 4-6 kHz
    "equalizer=f=7200:t=q:w=1.2:g=-3.5",             # vocoder fizz / sibilance
])

# split-band de-esser (ffmpeg's deesser filter sprays broadband clicks): compress 4.5-12 kHz only
DEESS = ("acrossover=split=4500 12000:order=4th[lo][sib][hi];"
         "[sib]acompressor=threshold=-34dB:ratio=5:attack=4:release=90:knee=4[sibc];"
         "[lo][sibc][hi]amix=inputs=3:normalize=0")

POST = ",".join([
    "aexciter=amount=0.8:drive=5:blend=0:freq=6500:ceil=16000",  # synthesize air above 12 kHz
    "highshelf=f=11000:g=1.5",
    "acompressor=threshold=-24dB:ratio=2.5:attack=10:release=140:knee=6:makeup=4",   # leveler
    "acompressor=threshold=-12dB:ratio=4:attack=2:release=50:knee=3",               # peak catcher
    "agate=threshold=0.0035:range=0.3:ratio=1.8:attack=15:release=250:knee=6",  # soft expander: keep the floor down after makeup gain
    "alimiter=limit=0.84:attack=3:release=40:level=disabled",
])


def run(args):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-y", *args], capture_output=True, text=True)


pre = f"[0:a]{TRIM},{PRE}[d];[d]{DEESS}[e];[e]{POST}"
r = run(["-i", SRC, "-filter_complex", f"{pre},loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"])
m = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
ln = (f"loudnorm=I=-16:TP=-1.5:LRA=11:linear=true:measured_I={m['input_i']}:measured_TP={m['input_tp']}"
      f":measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}")
r = run(["-i", SRC, "-filter_complex", f"{pre},{ln},aresample=48000", "-c:a", "pcm_s16le", DST])
if r.returncode:
    sys.exit(r.stderr[-2000:])
print("wrote", DST)
