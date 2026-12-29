import sys,glob,subprocess
from PIL import Image,ImageDraw
from shots import SHOTS
O="hyperframes/assets/";C=14;W,H=135,240
im=Image.new('RGB',(C*W,(len(SHOTS)+C-1)//C*H));d=ImageDraw.Draw(im)
for i in range(len(SHOTS)):
    try:
        f=glob.glob(f"{O}s{i:02d}.*")[0]
        if f.endswith('mp4'): subprocess.run(["ffmpeg","-v","error","-y","-ss","0.6","-i",f,"-frames:v","1","/tmp/_t.jpg"]);f="/tmp/_t.jpg"
        t=Image.open(f).convert('RGB').resize((W,H))
        im.paste(t,(i%C*W,i//C*H))
    except Exception as e: pass
    d.text((i%C*W+3,i//C*H+2),f"{i} {SHOTS[i][1][:16]}",fill='yellow')
im.save(sys.argv[1],quality=88)
