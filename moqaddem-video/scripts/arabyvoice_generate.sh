#!/usr/bin/env bash
# ONE-SHOT ArabyVoice generation via curl (Python's urllib UA is blocked by Cloudflare, error 1010).
# Refuses to run if output/voice_raw.wav exists. Key from $ARABYVOICE_API_KEY (never printed).
set -u; cd "$(dirname "$0")/.."
[ -e output/voice_raw.wav ] && { echo "voice_raw.wav exists, refusing"; exit 1; }
[ -e output/.arabyvoice_curl_called ] && { echo "already called, refusing"; exit 1; }
touch output/.arabyvoice_curl_called
python3 -c 'import json;print(json.dumps({"text":open("scripts/script.txt",encoding="utf-8").read().strip(),"voiceId":"57e4df3d-1803-5cfb-9be6-84c9430275ea","format":"wav","version":"latest"},ensure_ascii=False))' > output/request_body.json
curl -sS -m 600 -X POST https://api.arabyvoice.com/api/generate \
  -H "Authorization: Bearer $ARABYVOICE_API_KEY" -H "Content-Type: application/json" \
  --data-binary @output/request_body.json -D output/voice_response_headers.txt -o output/voice_response.bin \
  -w '{"http_code":%{http_code},"content_type":"%{content_type}","bytes":%{size_download}}\n' | tee output/arabyvoice_call_log2.json
if grep -qi 'audio' output/voice_response_headers.txt && head -c4 output/voice_response.bin | grep -q RIFF; then
  mv output/voice_response.bin output/voice_raw.wav; cp output/voice_raw.wav output/voice_raw_backup.wav
fi
