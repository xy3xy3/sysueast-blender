import sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
path=Path(sys.argv[1]);w=int(sys.argv[2]) if len(sys.argv)>=3 else 424
h=round(w*9/16)
cols=int(sys.argv[3]) if len(sys.argv)>=4 else 3
items=sorted(path.glob('[0-9]*.png'))
ft=ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc',16,index=2)
for k in range(0,len(items),cols*5):
    subset=items[k:k+cols*5]
    out=Image.new('RGB',(cols*w,h*((len(subset)+cols-1)//cols)),'#22362f')
    dr=ImageDraw.Draw(out)
    for j,src in enumerate(subset):
        col=j%cols;row=j//cols;x=col*w;y=row*h
        with Image.open(src) as a:
            a=a.convert('RGB');a.thumbnail((w-2,h-2));out.paste(a,(x,y))
        dr.rectangle((x,y,x+56,y+24),fill='#24312f')
        dr.text((x+5,y+1),src.stem,font=ft,fill='white')
    out.save(path/f'contact{k//(cols*5)+1}.jpg',quality=94,subsampling=0)
