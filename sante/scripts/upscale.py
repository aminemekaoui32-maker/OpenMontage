"""Owner images -> hd/. Real-ESRGAN x4plus only where there are no real faces; Lanczos + light unsharp otherwise."""
import sys,torch,pathlib,numpy as np
import torch.nn as nn,torch.nn.functional as F
from PIL import Image,ImageFilter
R=pathlib.Path('/home/user/OpenMontage') if len(sys.argv)<3 else pathlib.Path(sys.argv[2])
O=R/'assets/my_images/original';H=R/'assets/my_images/hd'
AI={'15026_ministry_building','15033_tower_wide','15034_tower','15037_smur','15039_construction_a','15040_construction_b','15030_ministry_logo'}
class RDB(nn.Module):
    def __init__(s,n=64,g=32):
        super().__init__()
        for i in range(5):setattr(s,f'conv{i+1}',nn.Conv2d(n+i*g,g if i<4 else n,3,1,1))
    def forward(s,x):
        f=[x]
        for i in range(4):f.append(F.leaky_relu(getattr(s,f'conv{i+1}')(torch.cat(f,1)),.2))
        return s.conv5(torch.cat(f,1))*.2+x
class RR(nn.Module):
    def __init__(s):
        super().__init__();s.rdb1,s.rdb2,s.rdb3=RDB(),RDB(),RDB()
    def forward(s,x):return s.rdb3(s.rdb2(s.rdb1(x)))*.2+x
class Net(nn.Module):
    def __init__(s):
        super().__init__();c=lambda a,b:nn.Conv2d(a,b,3,1,1)
        s.conv_first=c(3,64);s.body=nn.Sequential(*[RR() for _ in range(23)]);s.conv_body=c(64,64);s.conv_up1=c(64,64);s.conv_up2=c(64,64);s.conv_hr=c(64,64);s.conv_last=c(64,3)
    def forward(s,x):
        l=lambda y:F.leaky_relu(y,.2);u=lambda y:F.interpolate(y,scale_factor=2,mode='nearest')
        f=s.conv_first(x);f=f+s.conv_body(s.body(f));f=l(s.conv_up1(u(f)));f=l(s.conv_up2(u(f)));return s.conv_last(l(s.conv_hr(f)))
def load(p):
    im=Image.open(p)
    if im.mode!='RGB':
        im=im.convert('RGBA');im=Image.alpha_composite(Image.new('RGBA',im.size,'white'),im).convert('RGB')
    return im
def ai(net,im,t=160,p=12):
    x=torch.from_numpy(np.asarray(im).copy()).permute(2,0,1)[None].float()/255;_,_,h,w=x.shape;o=torch.zeros(1,3,h*4,w*4)
    for a in range(0,h,t):
        for b in range(0,w,t):
            y0,x0=max(0,a-p),max(0,b-p);y1,x1=min(h,a+t+p),min(w,b+t+p);q=net(x[:,:,y0:y1,x0:x1]);ye,xe=min(h,a+t),min(w,b+t)
            o[:,:,a*4:ye*4,b*4:xe*4]=q[:,:,(a-y0)*4:(ye-y0)*4,(b-x0)*4:(xe-x0)*4]
    return Image.fromarray((o[0].clamp(0,1).permute(1,2,0).numpy()*255).round().astype('uint8'))
if __name__=='__main__':
    torch.set_num_threads(3);net=Net().eval();net.load_state_dict(torch.load(sys.argv[1],weights_only=True)['params_ema'])
    H.mkdir(exist_ok=True)
    for p in sorted(O.iterdir(),key=lambda p:p.stem in AI):
        im=load(p);w,h=im.size;s=max(1,1920/w)
        if s==1:m='kept'
        elif p.stem in AI:
            with torch.inference_mode():im=ai(net,im)
            im=im.resize((round(w*s),round(h*s)),Image.LANCZOS) if w*4>1920 else im;m='AI'
            if im.width<1920:im=im.resize((1920,round(h*1920/w)),Image.LANCZOS)
        else:im=im.resize((round(w*s),round(h*s)),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.8,45,2));m='lanczos'
        im.save(H/(p.stem+'.jpg'),quality=95,subsampling=0);print(p.stem,(w,h),im.size,m,flush=True)
