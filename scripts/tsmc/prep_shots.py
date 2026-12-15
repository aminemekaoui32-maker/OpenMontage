"""Cut, crop to 9:16, grade (contrast+, slightly cool) and conform every shot for the HyperFrames comp."""
import json, subprocess
GRADE = "eq=contrast=1.08:saturation=0.92:brightness=-0.012,colorbalance=rs=-0.035:bs=0.05:rm=-0.02:bm=0.03:rh=-0.01:bh=0.02"
HANDLE = 0.4
import sys
ONLY = set(sys.argv[1:])
for s in json.load(open("scripts/tsmc/shots.json")):
    if ONLY and s["id"] not in ONLY: continue
    if s.get("kind") == "map": continue
    src = "assets/footage/" + s["src"]
    if s.get("kind") == "image":
        # oversize 1.15x for Ken Burns headroom
        W, H = 1242, 2208
        vf = (f"crop='ih*9/16':'ih':'max(0,min(iw-ih*9/16,iw*{s['fx']}-ih*9/32))':0,scale={W}:{H}:flags=lanczos,{GRADE}"
              + (",gblur=sigma=18,eq=brightness=-0.18" if s.get("blur") else ""))
        out = f"tsmc/assets/shots/{s['id']}.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", vf, "-q:v", "2", out], check=True)
    else:
        dur = s["end"] - s["t"] + HANDLE
        vf = ((s["pre"] + ",") if s.get("pre") else "") + (f"crop='min(iw,ih*9/16)':'min(ih,iw*16/9)':'max(0,min(iw-ow,iw*{s['fx']}-ow/2))':'(ih-oh)/2',"
              f"scale=1080:1920:flags=lanczos,fps=30,{GRADE},format=yuv420p")
        out = f"tsmc/assets/shots/{s['id']}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(s["in"]), "-i", src, "-t", f"{dur:.3f}", "-an", "-vf", vf,
                        "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-g", "15", "-movflags", "+faststart", out], check=True)
    print(s["id"], out, flush=True)
