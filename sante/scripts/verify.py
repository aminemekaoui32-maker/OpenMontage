"""Post-render QA: frames every 20s, contact sheets of every shot, black/frozen frames, loudness. usage: verify.py <scratch dir>"""
import subprocess,pathlib,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'sante'));from shots import SHOTS,END
V=R/'output/sante.mp4';Q=R/'output/check_frames';Q.mkdir(exist_ok=True);S=pathlib.Path(sys.argv[1]);S.mkdir(exist_ok=True)
def g(a):subprocess.run(['ffmpeg','-y','-v','error','-ss',str(a[0]),'-i',str(V),'-frames:v','1','-q:v','3',str(a[1])],check=True);return a
E=[s[0] for s in SHOTS]+[END];TS=[E[i]+.62*(E[i+1]-E[i])+.1 for i in range(len(SHOTS))]
def loud():return subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(V),'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr[-420:]
def black():return subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(V),'-an','-vf','fps=10,scale=320:180,blackdetect=d=0.1:pix_th=0.03:pic_th=0.995,freezedetect=n=0.0003:d=1.5','-f','null','-'],capture_output=True,text=True).stderr
with ThreadPoolExecutor(4) as ex:
    l=ex.submit(loud);b=ex.submit(black);list(ex.map(g,[(t,Q/f'frame_{int(t):03d}s.jpg') for t in [1.5]+list(range(20,int(END),20))]));fs=list(ex.map(g,[(t,S/f'q{i:03d}.jpg') for i,t in enumerate(TS)]))
    print(l.result());print([x for x in b.result().split('\n') if 'black_start' in x or 'freeze_' in x])
for k in range(0,len(fs),28):
    im=Image.new('RGB',(4*480,7*288));d=ImageDraw.Draw(im)
    for n,(t,f) in enumerate(fs[k:k+28]):im.paste(Image.open(f).resize((476,268)),(n%4*480,n//4*288+18));d.text((n%4*480,n//4*288+3),f'#{k+n} {t:.1f}',fill='yellow')
    im.save(S/f'final{k//28}.jpg',quality=88)
