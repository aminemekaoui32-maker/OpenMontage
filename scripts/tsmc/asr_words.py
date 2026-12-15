"""Word-level timestamps of voice_clean.wav with faster-whisper (local)."""
import json, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
m = WhisperModel(sys.argv[3] if len(sys.argv) > 3 else "medium", device="cpu", compute_type="int8")
prompt = open("scripts/tsmc/narration_final.txt", encoding="utf-8").read()
pcm = subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True,check=True).stdout
audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768.0
segs, info = m.transcribe(audio, language="ar", word_timestamps=True, initial_prompt=prompt[:400], beam_size=5, vad_filter=False)
words = [{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)} for s in segs for w in s.words]
json.dump(words, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(words), "words;", " ".join(x["w"] for x in words))
