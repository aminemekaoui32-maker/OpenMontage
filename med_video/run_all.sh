#!/usr/bin/env bash
# Full pipeline. With ArabyVoice credit:  med_video/run_all.sh voice
# Subtitle-only (no narration) cut:        med_video/run_all.sh novoice
set -euo pipefail
cd "$(dirname "$0")/.."
PY=.venv/bin/python
MODE=${1:-voice}
# assets (cached after the first run)
[ -f assets/footage/story_map.jpg ] || med_video/maps/build_maps.sh
[ -f assets/footage/hook_salt.mp4 ] || $PY med_video/fetch_footage.py "${TMPDIR:-/tmp}/med_raw"
[ -f assets/sfx/wind.mp3 ] || $PY med_video/fetch_audio.py          # SFX (music candidates are fetched but no longer used)
[ -f assets/sfx/synth/pop.wav ] || $PY med_video/sfx_synth.py       # synthesised sound-design one-shots
if [ "$MODE" = voice ]; then
  $PY med_video/tts_arabyvoice.py ${SCRIPT:-med_video/script_v2.txt} output/voice_raw.wav           # stage 1
  NF=$(ffmpeg -hide_banner -nostats -i output/voice_raw.wav -af astats=measure_overall=Noise_floor:measure_perchannel=0 -f null - 2>&1 | grep -oE "Noise floor dB: -?[0-9.inf]+" | awk '{print $4}')
  NR=12; [[ "$NF" == "-inf" ]] || awk "BEGIN{exit !($NF < -70)}" && NR=4                # clean TTS: gentle NR, no artifacts
  med_video/enhance.sh output/voice_raw.wav output/voice_clean.wav $NR               # stage 1.5
  $PY med_video/fit_duration.py output/voice_clean.wav output/voice_final.wav output/duration_report.json  # 1.6
  $PY med_video/timeline.py align ${SCRIPT:-med_video/script_v2.txt} output/voice_final.wav output/timeline.json        # 2
  VOICE="--voice output/voice_final.wav"
else
  $PY med_video/timeline.py estimate ${SCRIPT:-med_video/script_v2.txt} output/timeline.json --duration 58.5
  VOICE=""
fi
$PY med_video/build_composition.py output/timeline.json /dev/null --grade 2>/dev/null || true   # cuts.json for the mix
$PY med_video/mix.py output/timeline.json med_video/hf/cuts.json output/mix.wav $VOICE                  # 4+6
$PY med_video/build_composition.py output/timeline.json output/mix.wav                                    # 5
(cd med_video/hf && npx --yes hyperframes lint && npx --yes hyperframes render -o ../../output/med_raw.mp4 -f 30 --quality delivery)
med_video/finalize.sh output/med_raw.mp4 output/mix.wav output/med_60s.mp4                               # 7
$PY med_video/make_credits.py
med_video/verify.sh output/med_60s.mp4
