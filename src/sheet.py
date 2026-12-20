from pathlib import Path
import sys
from PIL import Image,ImageDraw,ImageFont
from sequence import ROOT,SHOTS
base=ROOT/sys.argv[1];mode=sys.argv[2] if len(sys.argv)>2 else 'middle'
W=int(sys.argv[3]) if len(sys.argv)>3 else 432
H=round(W*9/16)
cols=3 if mode=='boards' else 4
groups=5 if mode=='boards' else len(SHOTS)
for k in range(0,len(SHOTS),groups):
    rows=min(groups,len(SHOTS)-k) if mode=='boards' else (len(SHOTS)+cols-1)//cols
    pic=Image.new('RGB',(W*cols,H*rows),'#222e28');draw=ImageDraw.Draw(pic)
    ft=ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc',17,index=2)
    for j,s in enumerate(SHOTS[k:k+groups]):
        items=[s['start'],(s['start']+s['end'])//2,s['end']] if mode=='boards' else [(s['start']+s['end'])//2]
        for ii,f in enumerate(items):
            r=j*len(items)+ii;x=r%cols*W;y=r//cols*H;src=base/f'{f:04}.png'
            if src.exists():
                im=Image.open(src).convert('RGB');im.thumbnail((W-2,H-2));pic.paste(im,(x,y))
            draw.rectangle((x,y,x+88,y+22),fill='#142827')
            draw.text((x+4,y+1),f"{s['number']:02}   {f:04}",font=ft,fill='white')
    pic.save(base/f'{mode}_{k//groups+1}.jpg',quality=93)
