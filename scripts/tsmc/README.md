# TSMC short (dr3lach) — build steps

Final video: `output/tsmc_60s.mp4` (1080x1920, 30 fps, H.264 + AAC 192k, -14 LUFS).

1. `python3 scripts/tsmc/tts_arabyvoice.py <text> <out.wav>` (needs `ARABYVOICE_API_KEY`), narration text in `scripts/tsmc/narration_final.txt`
   (generated in two chunks `output/voice_parts/p1.txt`, `p2.txt`, joined into `output/voice_raw.wav`; `python3 scripts/tsmc/voice_master.py` → `output/voice_clean.wav`, broadcast-mic chain).
2. `python3 scripts/tsmc/asr_words.py output/voice_clean.wav output/asr_words.json` then `python3 scripts/tsmc/build_timeline.py` → `output/timeline.json`.
3. Footage: `scripts/tsmc/pixabay_get.py <ids>` (needs `PIXABAY_API_KEY`), NASA images (see `output/credits.txt`), `scripts/tsmc/make_map.py`.
   `python3 scripts/tsmc/prep_shots.py` crops/grades into `tsmc/assets/shots/`.
4. `python3 scripts/tsmc/make_sfx.py`; music `assets/music/Decisions.mp3`; `python3 scripts/tsmc/mix.py` → `output/mix_master.wav`.
5. `python3 scripts/tsmc/build_comp.py` → `tsmc/index.html`; `cd tsmc && npx hyperframes lint && npx hyperframes render`.
6. Mux: `ffmpeg -i render.mp4 -i output/mix_master.wav -map 0:v -map 1:a -c:v libx264 -crf 19 -preset slow -c:a aac -b:a 192k -movflags +faststart output/tsmc_60s.mp4`.
