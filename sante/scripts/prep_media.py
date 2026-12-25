"""Conform every shot to 1920x1080/30fps with one cool, clean grade. Owner photos are never graded or cropped oddly;
patient faces in the two emergency-room photos are blurred."""
import sys,pathlib,subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageFilter,ImageEnhance,ImageDraw
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'sante'));from shots import SHOTS,END
A=R/'sante/hyperframes/assets';F=R/'assets/footage';I=R/'assets/my_images/hd'
G="colorbalance=rs=-.03:bs=.03:rm=-.03:gm=.01:bm=.03,eq=contrast=1.03:saturation=.82"
FIX={'v144015':'eq=contrast=1.2,','i928653':'eq=gamma=1.25,','i5380238':'eq=gamma=1.15,','v40354':'eq=saturation=.7,','v15604':'eq=brightness=.0,','i1850170':'eq=gamma=1.1,','v26732':'','i453116':'eq=brightness=-.06,','v197974':'eq=brightness=-.07,'}
FACES={'15035_urgences_medicales':[(155,365,65,80),(375,630,55,50),(870,450,62,75),(975,435,62,70),(1425,300,62,62),(1675,415,52,62),(1765,350,48,58),(1890,335,50,70),(635,735,40,45)],
'15036_urgences_chirurgicales':[(1105,600,55,80),(1550,690,60,72),(1745,640,68,72)]}
def ff(*a):subprocess.run(['ffmpeg','-y','-v','error',*map(str,a)],check=True)
def owner(src):
    im=Image.open(I/f'{src}.jpg').convert('RGB')
    if src in FACES:
        m=Image.new('L',im.size,0);d=ImageDraw.Draw(m)
        for x,y,a,b in FACES[src]:d.ellipse((x-a,y-b,x+a,y+b),fill=255)
        s=im.resize((im.width//40,im.height//40),Image.BOX).resize(im.size,Image.BICUBIC).filter(ImageFilter.GaussianBlur(18))
        im=Image.composite(s,im,m.filter(ImageFilter.GaussianBlur(9)))
    return im
def one(a):
    n,(t,k,src,o)=a;end=SHOTS[n+1][0] if n+1<len(SHOTS) else END;d=end-t+.6;b=f's{n:03d}'
    if k=='v':
        ff('-ss',o['ss'],'-t',d+.3,'-i',F/f'{src}.mp4','-an','-vf',f"scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,{FIX.get(src,'')}{G},fps=30,tpad=stop_mode=clone:stop_duration=6,format=yuv420p",'-t',d,'-c:v','libx264','-crf',17,'-preset','fast','-g',15,'-keyint_min',15,'-sc_threshold',0,'-movflags','+faststart',A/f'{b}.mp4')
    elif k=='i':
        ff(*(['-ss',o['ss'],'-i',F/f'{src}.mp4','-frames:v',1] if src[0]=='v' else ['-i',F/f'{src}.jpg']),'-vf',f"scale=2208:1242:force_original_aspect_ratio=increase:flags=lanczos,crop=2208:1242,unsharp=5:5:.4,{FIX.get(src,'')}{G}",'-q:v',2,A/f'{b}.jpg')
    elif k=='my':
        im=owner(src);h=round(im.width*9/16)
        if h>im.height:w=round(im.height*16/9);x=(im.width-w)//2;im=im.crop((x,0,x+w,im.height))
        else:y=round((im.height-h)*o['y']);im=im.crop((0,y,im.width,y+h))
        im.resize((2208,1242),Image.LANCZOS).save(A/f'{b}.jpg',quality=93)
    elif k in('photo','card'):
        im=owner(src)
        if k=='card':
            bg=im.copy();r=max(480/bg.width,270/bg.height);bg=bg.resize((int(bg.width*r)+1,int(bg.height*r)+1));x,y=(bg.width-480)//2,(bg.height-270)//2
            bg=bg.crop((x,y,x+480,y+270)).filter(ImageFilter.GaussianBlur(14));ImageEnhance.Brightness(bg).enhance(.32).resize((1920,1080),Image.BICUBIC).save(A/f'{b}_bg.jpg',quality=90)
        if 'logo' in src:q=Image.new('RGB',(im.width+200,im.height+200),'white');q.paste(im,(100,100));im=q
        w=round(o['w']*1.1);im.resize((w,round(im.height*w/im.width)),Image.LANCZOS).save(A/f'{b}.jpg',quality=94,subsampling=0)
if __name__=='__main__':
    for p in A.glob('s[0-9][0-9][0-9]*'):p.unlink()
    with ThreadPoolExecutor(3) as ex:list(ex.map(one,enumerate(SHOTS)))
    print(len(SHOTS),'shots prepared')
