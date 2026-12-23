import sys
from PIL import Image, ImageFilter, ImageOps, ImageEnhance
W,H=1080,1920
def make(src,out):
    im=ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    bg=ImageOps.fit(im,(W//4,H//4),Image.LANCZOS).filter(ImageFilter.GaussianBlur(14)).resize((W,H),Image.BICUBIC)
    bg=ImageEnhance.Brightness(bg).enhance(0.72)
    fg=ImageOps.contain(im,(W,H-500),Image.LANCZOS)  # keeps 250px clear top and bottom for the app's own buttons
    bg.paste(fg,((W-fg.width)//2,(H-fg.height)//2))
    bg.save(out,"JPEG",quality=92)
    print(im.size,fg.size,bg.size)
make(sys.argv[1],sys.argv[2])
