# واش ماء الروبيني صالح؟ - reel source
Order: `script.py` (text) -> `tts.py` (Gemini TTS, Mako) -> `build_voice.py` -> `enhance_voice.sh` -> `make_timeline.py` -> `make_subs.py` -> `fetch.py` / `upscale.py` / `prep.py` -> `mix.sh` -> `build.py` -> `npx hyperframes render` in `hyperframes/`.
`fetch.py` reads cached Pixabay API search results (one JSON per query).
