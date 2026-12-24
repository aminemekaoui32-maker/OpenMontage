"""Post-render QA: frames every 20s, contact sheet of every shot, black bars/frames, loudness."""
import subprocess,pathlib,sys,re
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
import numpy as np
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'kanz'));from shots import SHOTS
V=R/'output/kanz.mp4';Q=R/'output/check_frames';Q.mkdir(exist_ok=True);S=pathlib.Path(sys.argv[1])
def g(a):subprocess.run(['ffmpeg','-y','-v','error','-ss',str(a[0]),'-i',str(V),'-frames:v','1','-q:v','3',str(a[1])],check=True);return a
T20=[1.5]+list(range(20,179,20));E=[s[0] for s in SHOTS]+[178.86]
TS=[(E[i]+.62*(E[i+1]-E[i])+.1) for i in range(len(SHOTS))]
def loud():return subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(V),'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr[-420:]
def black():return subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(V),'-an','-vf','fps=10,scale=320:180,blackdetect=d=0.1:pix_th=0.03:pic_th=0.995,freezedetect=n=0.0003:d=1.2','-f','null','-'],capture_output=True,text=True).stderr
with ThreadPoolExecutor(4) as ex:
    l=ex.submit(loud);b=ex.submit(black);list(ex.map(g,[(t,Q/f'frame_{int(t):03d}s.jpg') for t in T20]));fs=list(ex.map(g,[(t,S/f'q{i:02d}.jpg') for i,t in enumerate(TS)]))
    print(l.result());print([x for x in b.result().split('\n') if 'black_start' in x or 'freeze_' in x])
for k in(0,1):
    p=fs[k*34:k*34+34];im=Image.new('RGB',(4*480,9*288));d=ImageDraw.Draw(im)
    for n,(t,f) in enumerate(p):
        a=Image.open(f);im.paste(a.resize((476,268)),(n%4*480,n//4*288+18));d.text((n%4*480,n//4*288+3),f'{t:.1f}',fill='yellow')
    im.save(S/f'final{k}.jpg',quality=88)
