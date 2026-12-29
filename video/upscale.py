"""4x AI upscale (realesr-general-x4v3) of the owner's small photos"""
import sys,os,glob,numpy as np,torch
from PIL import Image
from huggingface_hub import hf_hub_download
from spandrel import ModelLoader
w=None
for repo,f in [("leonelhs/realesrgan","realesr-general-x4v3.pth"),("Comfy-Org/Real-ESRGAN_repackaged","RealESRGAN_x4plus.safetensors"),("lllyasviel/Annotators","RealESRGAN_x4plus.pth")]:
    try: w=hf_hub_download(repo,f);print(repo,f);break
    except Exception as e: print(repo,str(e)[:80])
m=ModelLoader().load_from_file(w).eval(); torch.set_num_threads(4)
os.makedirs(sys.argv[1],exist_ok=True)
for f in sys.argv[2:]:
    im=Image.open(f).convert("RGB"); x=torch.from_numpy(np.asarray(im).copy()).permute(2,0,1)[None].float()/255
    with torch.inference_mode(): y=m(x).clamp(0,1)
    y=Image.fromarray((y[0].permute(1,2,0).numpy()*255).astype('uint8')); 
    # blend some of the plain lanczos back in to keep natural texture
    y=Image.blend(y,im.resize(y.size,Image.LANCZOS),.25); y.save(f"{sys.argv[1]}/{os.path.splitext(os.path.basename(f))[0]}.jpg",quality=93); print(f,y.size,flush=True)
