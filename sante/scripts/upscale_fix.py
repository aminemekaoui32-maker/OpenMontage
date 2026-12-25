"""After comparing before/after: the AI redrew small lettering on two photos. Go back to Lanczos there."""
import pathlib
from PIL import Image,ImageFilter,ImageDraw
H=pathlib.Path(__file__).resolve().parents[2]/'assets/my_images/hd';O=H.parent/'original'
def lz(n):
    im=Image.open(O/f'{n}.jpg').convert('RGB');s=1920/im.width
    return im.resize((1920,round(im.height*s)),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.8,45,2))
lz('15026_ministry_building').save(H/'15026_ministry_building.jpg',quality=95,subsampling=0)
a=Image.open(H/'15037_smur.jpg');m=Image.new('L',a.size,0);ImageDraw.Draw(m).rectangle((1548,175,1740,345),fill=255)
Image.composite(lz('15037_smur'),a,m.filter(ImageFilter.GaussianBlur(6))).save(H/'15037_smur.jpg',quality=95,subsampling=0)
