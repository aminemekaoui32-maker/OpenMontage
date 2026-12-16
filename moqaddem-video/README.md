# moqaddem-video — «الداخلية كتحيد الطابع للمقدمين»

Final video: `output/moqaddem.mp4` (1080x1920, 30 fps, 51.94 s, H.264 yuv420p + AAC 192k, faststart, -14.0 LUFS / TP -1.5 dB).

Pipeline (all reproducible, no keys in files; keys come from env vars):
1. `scripts/arabyvoice_generate.sh` - ONE-SHOT ArabyVoice call (refuses to run if `output/voice_raw.wav` exists).
2. `scripts/enhance_voice.sh` - studio enhance -> `output/voice_clean.wav`.
3. `scripts/align.py` - whisper + real pauses -> `output/timeline.json` (3-5 word cues, original script text).
4. `scripts/search_pixabay.py`, `scripts/search_images.py`, `scripts/prepare_footage.py` (+ `scripts/shotlist.json`) - footage, graded vertical clips.
5. `scripts/mix_audio.sh` - music bed + SFX + ducking + loudnorm -> `output/final_mix.wav`.
6. `scripts/build_composition.py` -> `index.html` (HyperFrames), then:
   `npx hyperframes@0.10.46 render -o output/render_raw.mp4 -f 30 -q delivery` and mux with `final_mix.wav` (see summary).

Credits: `output/credits.txt`.
