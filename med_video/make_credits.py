"""Write output/credits.txt from footage_credits.json + audio_credits.json (+ fonts, logo, voice)."""
import json, re
foot = json.load(open("med_video/footage_credits.json")); aud = json.load(open("med_video/audio_credits.json"))
used_audio = {"assets/music/music.mp3": "assets/music/cand2.mp3"}
L = ["CREDITS — med_60s.mp4 (البحر الأبيض المتوسط نشف!)", "=" * 60, ""]
L += ["VIDEO & IMAGES", "-" * 60]
for c in sorted(foot, key=lambda c: c["shot"]):
    L.append(f"[{c['shot']}] {c['source']}\n  URL: {c['url']}\n  Author: {c['author']}\n  License: {c['license']}"
             + (f" ({c['license_url']})" if c.get("license_url") else ""))
    if c["license"].upper().startswith("CC BY"):
        title = re.sub(r"^File:|\.\w+$", "", c["url"].rsplit("/", 1)[-1]).replace("_", " ")
        L.append(f"  Attribution: \"{title}\" by {c['author']}, {c['license']}, via Wikimedia Commons — {c['url']}")
    L.append("")
L += ["MUSIC & SOUND EFFECTS (Openverse)", "-" * 60]
for c in aud:
    role = "music candidate (not used: final mix has no background music)" if "music/" in c["file"] else "SFX (used)"
    L.append(f"[{role}] {c['file']}\n  Title: {c['title']}\n  Author: {c['creator']} ({c['source']})\n  URL: {c['url']}\n  License: {c['license']} ({c['license_url']})")
    if "BY" in c["license"]:
        L.append(f"  Attribution: \"{c['title']}\" by {c['creator']}, licensed under {c['license']} — {c['url']}")
    L.append("")
L += ["OTHER", "-" * 60,
      "Fonts: Cairo (Bold, Black) and Lalezar — Google Fonts, SIL Open Font License 1.1",
      "Logo & character: دكتور علاش — github.com/aminemekaoui32-maker/dr3lach-assets",
      "Maps: drawn for this video from Natural Earth data (public domain), see map entries above",
      "Sound design one-shots (sub drop, boom, swishes, pops, ticks, rumble, suck): synthesised for this video (med_video/sfx_synth.py)",
      "Background music: none",
      "Voice: ArabyVoice (voiceId 57e4df3d-1803-5cfb-9be6-84c9430275ea) , script v2 (med_video/script_v2.txt)", ""]
open("output/credits.txt", "w").write("\n".join(L)); print(len(L), "lines")
