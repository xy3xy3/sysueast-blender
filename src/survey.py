"""Read published AutoCAD layers from Guangzhou's 2026-07-27 campus plan.
Local metric grid, Y north. All dimensions inferred from the sheet's scale bar.
Run outside Blender, using the project venv.
"""
import collections, gzip, os, sys, json, math
from pathlib import Path
import pymupdf as fitz
import numpy as np
from shapely import ops, geometry as g, affinity
import shapely as sh
from PIL import Image, ImageDraw, ImageFont
BASE=Path(__file__).resolve().parent.parent
SCALE=360/(1440-1296.84)
def project(p):
    return (round((round(p[0],3)-1069.80)*SCALE,3),round((473.76-round(p[1],3))*SCALE,3))
def bezier(p0,p1,p2,p3):
    A,B,C,D=np.array([p0,p1,p2,p3])
    count=max(3,min(36,int(np.linalg.norm(A-D)*3)+2))
    return [(1-t)**3*A+3*t*(1-t)**2*B+3*t*t*(1-t)*C+t**3*D for t in np.linspace(0.,1.,count)]
def parse():
    doc=fitz.open(BASE/'references/maps/plan.pdf')
    page=doc[0]
    labels=[(*project((x,y)),s) for x,y,a,b,s,i,j,k in page.get_text('words') if 710<x<1280 and 209<y<910]
    data=collections.defaultdict(list)
    for v in page.get_drawings():
        rect=v['rect']
        if not (680<rect.x0<1291 and 198<rect.y0<955):continue
        layer=v['layer'].split('$')[-1]
        typ=v['type']+str(tuple(round(c*255) for c in (v['color'] or ())))
        shapes=[];cur=[]
        for it in v['items']:
            if it[0]=='l': pts=[project(p) for p in it[1:]]
            elif it[0]=='c':pts=[project(p) for p in bezier(*it[1:])]
            elif it[0]=='qu':
                q=it[1];pts=[project(p) for p in (q.ul,q.ur,q.lr,q.ll,q.ul)]
            elif it[0]=='re':
                q=it[1];pts=[project(p) for p in (q.tl,q.tr,q.br,q.bl,q.tl)]
            else: raise ValueError(it)
            if cur and cur[-1]!=pts[0]:
                if len(cur)>1: shapes.append(cur)
                cur=[]
            for p in pts:
                if not cur or p!=cur[-1]: cur.append(p)
        if len(cur)>1:shapes.append(cur)
        if shapes:data[layer].append((typ,shapes))
    with gzip.open(BASE/'build/maps/layers.json.gz','wt') as f:json.dump(data,f,ensure_ascii=False,separators=(',',':'))
    with open(BASE/'build/maps/labels.json','w') as f:json.dump(labels,f,ensure_ascii=False)
    return data,labels
def load():
    if not (BASE/'build/maps/layers.json.gz').exists():return parse()
    with gzip.open(BASE/'build/maps/layers.json.gz','rt') as f:data=json.load(f)
    return data,json.load(open(BASE/'build/maps/labels.json'))
def polys(geo, minarea=.0):
    if geo.is_empty:return []
    if geo.geom_type=='Polygon':return [geo] if geo.area>=minarea else []
    return [p for a in getattr(geo,'geoms',[]) for p in polys(a,minarea)]
def lines(geo,minlen=.0):
    if geo.is_empty: return []
    if geo.geom_type in ['LineString','LinearRing']:return [geo] if geo.length>=minlen else []
    return [p for a in getattr(geo,'geoms',[]) for p in lines(a,minlen)]
def readlayer(data,name,t=''):
    return [g.LineString(p) for typ,shapes in data.get(name,[]) if typ.startswith(t) for p in shapes if len(p)>1]
class Map:
    def __init__(self,bb=(-910,-1090,580,690),scale=1.25):
        self.bb=bb;self.scale=scale
        x,y,u,v=bb;self.im=Image.new('RGB',(int((u-x)*scale),int((v-y)*scale)), '#faf9f3')
        self.draw=ImageDraw.Draw(self.im)
    def xy(self,p):return (round((p[0]-self.bb[0])*self.scale),round((self.bb[3]-p[1])*self.scale))
    def show(self,geo,c,line=None,w=1):
        if type(geo) in (tuple,list):
            for a in geo:self.show(a,c,line,w)
            return
        if geo.geom_type=='Polygon':
            self.draw.polygon(list(map(self.xy,geo.exterior.coords)),fill=c,outline=line,width=w)
            for h in geo.interiors:self.draw.polygon(list(map(self.xy,h.coords)),fill='#faf9f3',outline=line,width=w)
        elif geo.geom_type in ('LineString','LinearRing'):
            self.draw.line(list(map(self.xy,geo.coords)),fill=c,width=w)
        elif geo.geom_type=='Point':
            self.draw.ellipse([self.xy((geo.x-1,geo.y+1)),self.xy((geo.x+1,geo.y-1))],fill=c)
        else:
            for a in geo.geoms:self.show(a,c,line,w)
    def txt(self,xy,s,c='#142d38',size=14):
        self.draw.text(self.xy(xy),str(s),font=ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc',size),fill=c,anchor='mm',stroke_width=1,stroke_fill='#ffffff')
    def end(self,filename):
        self.im.save(BASE/filename)
def buildings(data):
    strokes=readlayer(data,'现状建筑','fs')
    fill=sh.union_all([g.Polygon(l.coords).buffer(0) for l in strokes if len(l.coords)>=3])
    merged=fill.buffer(.24,join_style=2)
    return sorted([p.buffer(-.36,join_style=2).simplify(.305) for p in polys(sh.union_all([g.Polygon(p.exterior) for p in polys(merged)]),15)],key=lambda a:-a.centroid.y)
def overview(data,labels):
    m=Map(scale=1.1)
    for k,c,t in [('GZ_BJT_绿地','#e1e4cd','s'),('NEW-河涌','#0985d0','s'),('NEW-小市政道路中心线','#c50050','s'),('NEW-小市政道路边线','#aa978a','s'),('道路中线','#f3af5c','s'),('规划道路','#be9470','s'),('NEW-步行道','#93908e','s')]:
        m.show(readlayer(data,k,t),c)
    buildings0=buildings(data)
    print('footprints',len(buildings0),round(sum(a.area for a in buildings0)))
    for i,p in enumerate(buildings0):
        m.show(p,'#83bac8','#315e68')
        m.txt(p.representative_point().coords[0],i,size=13)
    m.end('build/maps/guide.png')
    for k in ('现状建筑','NEW-河涌','GZ_BJT_绿地','NEW-小市政道路中心线'):
        ll=readlayer(data,k)
        print(k,len(ll),collections.Counter(typ for typ,_ in data[k]),len([x for x in ll if x.is_closed]))
if __name__=='__main__':
    overview(*parse())
