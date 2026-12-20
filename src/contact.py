"""One-page contact sheet, using only the clean stills exported by the editor."""
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw,ImageOps
from sequence import SHOTS,ROOT,FPS
from guide import NAMES
from functools import lru_cache
OUT=ROOT/'output'
W=1920;X=42;G=20;COLS=4;tw=(W-2*X-G*(COLS-1))//COLS;th=round(tw*9/16);row=th+72;H=2*X+row*6-13
bg='#f6f5ee';ink='#153e36';rust='#9e482d';grey='#446760'
pic=Image.new('RGB',(W,H),bg);draw=ImageDraw.Draw(pic)
@lru_cache(None)
def font(key,size):
    file,n={'regular':('Hiragino Sans GB.ttc',0),'bold':('Hiragino Sans GB.ttc',2),'latin':('Avenir Next.ttc',2),'title':('Supplemental/Songti.ttc',1)}[key]
    return ImageFont.truetype('/System/Library/Fonts/'+file,size,index=n)
def line(x,y,m,k,size,fill=ink,anchor='lm'):
    draw.text((x,y),m,font=font(k,size),fill=fill,anchor=anchor)
def grid(i):return X+i%COLS*(tw+G),X+i//COLS*row
def main():
    draw.rectangle((X,X,X+tw-1,X+th-1),fill=ink)
    line(X+28,X+41,'SUN YAT-SEN UNIVERSITY','latin',18,'#d4e3d1')
    draw.line((X+29,X+76,X+92,X+76),fill='#dabc7a',width=3)
    line(X+26,X+125,'广州校区东校园','title',47,'#fffdf6')
    line(X+30,X+201,'2026    /    23 个镜头    /    01′48″','regular',21,'#e7d5ad')
    line(X,X+th+29,'中山大学','bold',21)
    line(X+tw,X+th+29,'BLENDER    /    1080P','latin',17,grey,'rm')
    for item,title in zip(SHOTS,NAMES):
        k=item['number'];x,y=grid(k)
        src=next((OUT/'剧照').glob(f'{k:02} · *.png'))
        with Image.open(src) as im:
            tile=ImageOps.fit(im.convert('RGB'),(tw,th),method=Image.Resampling.LANCZOS)
            pic.paste(tile,(x,y))
        tick=(item['start']-1)/FPS
        tm=f'{int(tick//60):02}:{int(tick%60):02}'+('.5' if tick%1 else '')
        line(x+1,y+th+29,f'{k:02}','latin',21,rust)
        line(x+44,y+th+28,title,'regular',21,ink)
        line(x+tw-1,y+th+29,tm,'latin',18,grey,'rm')
    pic.save(OUT/'镜头一览.jpg',quality=93,subsampling=0,optimize=True)
    print('Contact sheet',pic.size)
if __name__=='__main__':main()
