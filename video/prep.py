"""crop to 9:16, unify the grade (cool, clean), write hyperframes/assets/sNN.(jpg|mp4)"""
import subprocess,sys,os,glob
from concurrent.futures import ThreadPoolExecutor
from shots import *
S=sys.argv[1];R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));O=R+"/video/hyperframes/assets";os.makedirs(O,exist_ok=True)
GR="eq=contrast=1.05:saturation=1.05:gamma=1.02,colorbalance=rs=-.035:bs=.045:rm=-.02:bm=.025:bh=.02"
TINT="colorchannelmixer=rr=.62:rg=.42:rb=.1:gr=.38:gg=.34:gb=.06:br=.14:bg=.12:bb=.1,eq=gamma=1.25:contrast=1.05"  # rusty-water look
def size(f): return tuple(map(int,subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height","-of","csv=p=0:s=x",f],text=True).strip().split("\n")[0].rstrip('x').split("x")[:2]))
def one(i):
    t,s,fx,o=SHOTS[i]; nxt=SHOTS[i+1][0] if i+1<len(SHOTS) else END; D=nxt-t+XF+.1
    if o.get("logo"): return
    if s[0]=="v": f=f"{S}/raw/{s}.mp4"
    elif s[0]=="p": f=f"{S}/up2/{s}.jpg"
    else: f=(glob.glob(f"{S}/up/{s[3:]}.jpg") or glob.glob(f"{R}/assets/my_images/{s[3:]}.*"))[0]
    w,h=size(f); z=o.get("z",1); ch=h/z; cw=ch*9/16
    if cw>w/z: cw=w/z; ch=cw*16/9
    x=min(max(fx*w-cw/2,0),w-cw); y=min(max(o.get("fy",.5)*h-ch/2,0),h-ch)
    crop=f"crop={int(cw)}:{int(ch)}:{int(x)}:{int(y)}"
    if s[0]=="v":
        c=["ffmpeg","-v","error","-y","-ss",str(o.get("ss",0)),"-t",f"{D:.2f}","-i",f,"-an","-vf",f"{crop},scale=1080:1920:flags=lanczos,unsharp=5:5:.5,{TINT if o.get("tint") else GR},fps=30,format=yuv420p","-c:v","libx264","-crf","16","-preset","veryfast","-g","15","-keyint_min","15","-sc_threshold","0","-movflags","+faststart",f"{O}/s{i:02d}.mp4"]
    else:
        c=["ffmpeg","-v","error","-y","-i",f,"-vf",f"{crop},scale=1296:2304:flags=lanczos,unsharp=5:5:.35,{GR}","-q:v","2","-frames:v","1",f"{O}/s{i:02d}.jpg"]
    r=subprocess.run(c,capture_output=True,text=True)
    if r.returncode or r.stderr: print(i,s,r.stderr[:200])
idx=[int(a) for a in sys.argv[2:]] or range(len(SHOTS))
with ThreadPoolExecutor(2) as ex: list(ex.map(one,idx))
