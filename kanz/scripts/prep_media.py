"""Grade + conform every shot to 1920x1080/30fps; build owner-image cards and blurred backgrounds."""
import sys,pathlib,subprocess,hashlib
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageFilter,ImageEnhance
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'kanz'));from shots import SHOTS
A=R/'kanz/hyperframes/assets';F=R/'assets/footage';I=R/'assets/my_images';END=178.86
G=dict(warm="colorbalance=rs=.04:bs=-.06:rm=.05:bm=-.06:rh=.03:bh=-.04,eq=contrast=1.04:brightness=0:saturation=.92",
 cool="colorbalance=rs=-.03:bs=.04:rm=-.03:bm=.03,eq=contrast=1.04:brightness=-.015:saturation=.74",
 law="eq=contrast=1.02:brightness=-.05:saturation=.85",
 sober="colorbalance=bs=.03:rm=-.02,eq=contrast=1.03:brightness=-.02:saturation=.62")
FIX={'v38137':'colorlevels=rimax=.55:gimax=.55:bimax=.55,gblur=sigma=2,eq=gamma=1.15,','v198886':'eq=brightness=-.12,','v174006':'eq=brightness=-.12,','v172894':'eq=brightness=-.14,','v144573':'eq=gamma=1.4,','v155596':'eq=gamma=1.45,','i2842668':'eq=gamma=1.5,','v13498':'eq=gamma=1.35,','v46284':'eq=brightness=-.1,'}
def ff(*a):subprocess.run(['ffmpeg','-y','-v','error',*map(str,a)],check=True)
def name(n,s):return f's{n:02d}'
def one(a):
    n,(t,k,src,o)=a;end=SHOTS[n+1][0] if n+1<len(SHOTS) else END;d=end-t+.6;b=name(n,src)
    if k=='v':
        ff('-ss',o['ss'],'-t',d+.3,'-i',F/f'{src}.mp4','-an','-vf',f"scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,{FIX.get(src,'')}{G[o['g']]},fps=30,tpad=stop_mode=clone:stop_duration=2,format=yuv420p",'-t',d,'-c:v','libx264','-crf',17,'-preset','fast','-g',15,'-keyint_min',15,'-sc_threshold',0,'-movflags','+faststart',A/f'{b}.mp4')
    elif k=='i':
        ff('-i',F/f'{src}.jpg','-vf',f"scale=2304:1296:force_original_aspect_ratio=increase:flags=lanczos,crop=2304:1296,unsharp=5:5:.5,{FIX.get(src,'')}{G[o['g']]}",'-q:v',2,A/f'{b}.jpg')
    elif k=='card':
        p=next(I.glob(src+'.*'));im=Image.open(p).convert('RGBA');bgw=Image.new('RGBA',im.size,'white');im=Image.alpha_composite(bgw,im).convert('RGB')
        bg=im.copy();r=max(480/bg.width,270/bg.height);bg=bg.resize((int(bg.width*r)+1,int(bg.height*r)+1));x,y=(bg.width-480)//2,(bg.height-270)//2
        bg=bg.crop((x,y,x+480,y+270)).filter(ImageFilter.GaussianBlur(14));bg=ImageEnhance.Brightness(bg).enhance(.26 if o.get('pad') else .38).resize((1920,1080),Image.BICUBIC);bg.save(A/f'{b}_bg.jpg',quality=90)
        if o.get('crop'):im=im.crop(o['crop'])
        if o.get('pad'):q=Image.new('RGB',(im.width+int(im.width*.12),im.height+int(im.width*.12)),'white');q.paste(im,(int(im.width*.06),)*2);im=q
        w=int(o['w']*1.08);s=w/im.width;im=im.resize((w,round(im.height*s)),Image.LANCZOS)
        if s>1:im=im.filter(ImageFilter.UnsharpMask(1.6,70,2))
        im.save(A/f'{b}.png')
if __name__=='__main__':
    ids=[int(x) for x in sys.argv[1:]] or range(len(SHOTS))
    with ThreadPoolExecutor(2) as ex:list(ex.map(one,[(i,SHOTS[i]) for i in ids]))
    print(len(SHOTS),'shots; lengths',[round((SHOTS[i+1][0] if i+1<len(SHOTS) else END)-SHOTS[i][0],1) for i in range(len(SHOTS))])
