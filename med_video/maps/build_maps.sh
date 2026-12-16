#!/usr/bin/env bash
# Draw the 5 Messinian maps (Arabic labels) into assets/footage/*.jpg
set -euo pipefail
cd "$(dirname "$0")"; [ -d node_modules ] || npm i --silent
T=$(mktemp -d); node gen_maps.mjs "$PWD/node_modules" "$T/html" "$PWD/../../assets/fonts"; mkdir -p "$T/png"
node render_maps.mjs "$T/html" "$T/png"
for n in story_map story_maprif story_canal story_drymap climax_floodmap; do ffmpeg -hide_banner -loglevel error -y -i "$T/png/$n.png" -q:v 2 "../../assets/footage/$n.jpg"; done
