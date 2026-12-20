"""Compare model projections with surveyed building groups and draw a legible atlas.
Use the source data in this project, no map tiles or photographs are needed here."""
import sys,json,csv,math
from pathlib import Path
from functools import lru_cache
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
from ground import BASE,site,FENCE,CAMP
from survey import polys,lines
cv2.setNumThreads(1)
OUT=BASE/'output'
# The data includes combined complexes in the plan. These ID numbers stay internal.
lookup={0:'兰园1号 A、B座',1:'兰园2、3号',2:'兰园5号与超算中心',3:'兰园6号 · 管理学院',4:'兰园4号',5:'行政会议中心',6:'公共教学楼 A–E 座',7:'樱园1号 · 北学院楼',10:'筱园1号 · 化学与材料楼',12:'东校园图书馆',13:'筱园2号 · 南学院楼',14:'樱园2号及3号 · 环科与北实验楼',15:'筱园3号 · 传播与设计学院',16:'东田径场看台',17:'综合训练馆与游泳池',18:'体育馆',19:'筱园4号 · 南实验楼',21:'樱园4号 · 弧廊组团',26:'明德园4号 · 门诊部',29:'明德园6号 · 活动服务中心',34:'格致园2号',35:'格致园1号',36:'第一、第五食堂',37:'格致园3号',44:'第三、第四食堂及活动中心'}
for s,items in [('明德园',[(23,1),(24,2),(25,3),(27,5),(28,8),(30,7),(31,10),(32,9),(33,12)]),('至善园',[(39,1),(40,2),(43,3),(45,4),(46,5),(47,6),(49,7),(50,8),(53,9),(54,10)]),('慎思园',[(48,5),(52,6),(51,7),(55,8),(56,9),(57,10)])]:
    for k,v in items:lookup[k]=s+str(v)+'号'
# Comparison uses a half-metre grid. It tests for missing masses, not cadastral accuracy.
def coord(x,y):return (round((x+900)*2),round((690-y)*2))
def write_poly(mask,p):
    for q in polys(p):
        cv2.fillPoly(mask,[np.array([coord(*a) for a in q.exterior.coords],dtype=np.int32)],1)
        for hole in q.interiors:cv2.fillPoly(mask,[np.array([coord(*a) for a in hole.coords],dtype=np.int32)],0)
def measure():
    mask=np.zeros((3600,3000),np.uint8)
    roots=[BASE/'build/parts'/z for z in ['entry','north','plinth','west','dorm','study']]+[BASE/'build/maps/hero']
    assert len(list(roots[-1].glob('*.npz')))>60, 'Run src/guard.py --inspect footprints first'
    count=0
    for path in [p for root in roots for p in root.glob('*.npz')]:
        with np.load(path) as data:
            conf=json.loads(str(data['meta']));x,y,z=conf['origin'];a=conf['angle'];c,s=math.cos(a),math.sin(a)
            v=data['v'];ix=data['loops'];size=data['n'];xy=v[:,:2]@np.array([[c,-s],[-s,-c]],dtype=np.float32)
            xy=np.rint((xy+(x+900,690-y))*2).astype('i4')
            o=np.cumsum(size)-size
            enough=np.maximum.reduceat(v[ix,2],o)+z>=2.5
            px=xy[ix]
            # Skip all vertical faces and sub-cell elements.
            a1,b1,c1=px[o],px[o+1],px[o+2];u=b1-a1;w=c1-a1
            areas=u[:,0]*w[:,1]-u[:,1]*w[:,0]
            valid=enough & ((abs(areas)>0)|(size>4));count+=valid.sum()
            for start,n in zip(o[valid],size[valid]):cv2.fillConvexPoly(mask,px[start:start+n],1) if n<=4 else cv2.fillPoly(mask,[px[start:start+n]],1)
    cv2.imwrite(str(BASE/'build/maps/projected.png'),mask*255)
    D=site();real=D['real'];tab=[];sum0=sum1=0.
    assert set(lookup)==set(real)
    for i,p in sorted(real.items()):
        a=np.zeros_like(mask);write_poly(a,p);b0=a.sum();b1=(mask&a).sum()
        x,y=p.centroid.coords[0];pct=float(b1/b0)*100
        tab.append([lookup[i],'开放街图补轮廓' if i in (7,37) else '2026公示图轮廓',round(x,1),round(y,1),round(p.area),round(pct,1)])
        sum0+=p.area;sum1+=p.area*float(b1/b0)
    with open(OUT/'楼群投影核对.csv','w',encoding='utf-8-sig',newline='') as f:
        csv.writer(f).writerows([['建筑或连体组团','轮廓来源','东西位置 m','南北位置 m','参考外轮廓面积 ㎡','与模型上部投影重合的参考面积占比 %']]+tab)
    print('projected meshes',count,'matched',len(tab),'mean mask coverage',round(sum1/sum0*100,1),'smallest',sorted([(t[-1],t[0]) for t in tab])[:9])
@lru_cache(None)
def font(n,b=False,eng=False):
    return ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc' if eng else '/System/Library/Fonts/Hiragino Sans GB.ttc',n,index=((2 if b else 5) if eng else (2 if b else 0)))
def draw():
    W,H=2850,2480;ox,oy=87,239;scale=1.173;mw=int(1410*scale);mh=int(1725*scale)
    X0=-838;Y0=643
    D=site()
    img=Image.new('RGB',(W,H),'#f7f6f0')
    m=Image.new('RGB',(mw,mh),'#eeefe8');d=ImageDraw.Draw(m)
    def xy(p):return (round((p[0]-X0)*scale),round((Y0-p[1])*scale))
    def fill(geom,c,outline=None,w=1):
        layer=Image.new('L',(mw,mh),0);brush=ImageDraw.Draw(layer)
        for poly in sorted(polys(geom,.04),key=lambda p:-p.area):
            brush.polygon(list(map(xy,poly.exterior.coords)),fill=255)
            for hole in poly.interiors:
                if hole.length>2:brush.polygon(list(map(xy,hole.coords)),fill=0)
        m.paste(c,(0,0,mw,mh),layer)
        if outline:stroke(geom.boundary,outline,w)
    def stroke(geom,c,width):
        for l in lines(geom,.2):d.line(list(map(xy,l.coords)),fill=c,width=width,joint='curve')
    def letter(at,txt,sz,cl,bold=False,anchor='mm',en=False,fl=None):
        d.text(at,txt,font=font(sz,bold,en),fill=cl,anchor=anchor,stroke_width=3 if fl else 0,stroke_fill=fl)
    fill(CAMP,'#fbfaf5')
    fill(D['green'],'#d0dfc5')
    fill(D['water'],'#bad5db')
    stroke(D['road'].boundary,'#dfded3',2)
    fill(D['road'],'#ffffff')
    fill(D['sports'],'#edd7be')
    for cx,cy in [(190,-136.65),(-307,-314)]:
        x,y=xy((cx,cy));d.rounded_rectangle((x-54,y-103,x+54,y+103),radius=53,fill='#d29c7f');d.rounded_rectangle((x-42,y-91,x+42,y+91),radius=42,fill='#aec4a5')
    for cx,cy in [(190,-136.65),(-307,-314)]:
        x,y=xy((cx,cy))
        d.rectangle((x-34,y-61,x+34,y+61),outline='white',width=2);d.line((x-34,y,x+34,y),fill='white',width=2)
        d.ellipse((x-10,y-10,x+10,y+10),outline='white',width=1)
        for yy in [-61,44]:d.rectangle((x-19,y+yy,x+19,y+yy+17),outline='white',width=1)
    for l,w in D['bridges']:stroke(l,'#fffaf2',max(3,int(w*scale)))
    fill(FENCE,'#e5b989','#b96c45',2)
    proj=Image.open(BASE/'build/maps/projected.png')
    left,top=coord(X0,Y0);right,bottom=coord(X0+mw/scale,Y0-mh/scale)
    proj=proj.crop((left,top,right,bottom)).resize((mw,mh),Image.Resampling.LANCZOS)
    m.paste('#9a553f',(0,0,mw,mh),proj)
    for i,p in D['real'].items():
        stroke(p.boundary,'#153f3c',2)
    d.rectangle((0,0,mw-1,mh-1),outline='#d5d5c7',width=2)
    m.save(BASE/'build/maps/atlas-base.png',compress_level=5)
    # Printed navigation labels, kept away from the callout numbers.
    for tx,x,y,c in [('珠 江',-599,430,'#527f88'),('大学城外环东路',234,620,'#647773'),('活水来湖',114,380,'#335e65'),('大学城中环东路',108,-275,'#69807e'),('谷 河',-340,-52,'#416d77'),('中二横路',-28,-680,'#69807e'),('谷风路',-41,-768,'#69807e'),('月影坡',-534,-427,'#658059')]:
        letter(xy((x,y)),tx,19,c,True,fl='#f6f5ec' if '路' in tx else None)
    sec=[
    ('北门与中轴',[
        ('北门石牌坊与两侧门岗',(0,478)),('兰园 6 号 · 管理学院',(-139,383)),('兰园 1 号 · 电子信息、药学等',(160,527)),('兰园 2 至 4 号 · 科研楼群',(376,468)),('兰园 5 号与超算中心',(198,436)),('孙中山铜像、升旗台与逸仙大道',(0,249)),('行政会议中心 A、B 座',(-88,212)),('公共教学楼 A 至 E 座',(125,190)),('筱园 1 号 · 化学与材料楼',(235,117)),('东校园图书馆与馆前广场',(0,2))]),
    ('谷河两岸',[
        ('樱园 1 号 · 北学院楼',(-301,154)),('樱园 2、3 号 · 环科及北实验楼',(-517,-45)),('樱园 4 号 · 校徽塔与环廊',(-625,-275)),('筱园 2 号 · 南学院楼',(-184,-28)),('筱园 3 号 · 传播与设计学院',(-308,-115)),('筱园 4 号 · 南实验楼',(-412,-204))]),
    ('体育区与通道',[
        ('东田径场与看台',(191,-128)),('体育馆与室外球场',(0,-172)),('综合训练馆与游泳池',(-185,-160)),('西田径场',(-306,-320)),('过街天桥',(-104,-326)),('生活区与教学区间隧道',(-352,-524))]),
    ('生活区',[
        ('明德园宿舍与门诊部',(-126,-476)),('明德园 6 号 · 活动服务中心',(-268,-514)),('第一、第五食堂',(-111,-661)),('格致园与教职工公寓',(-357,-690)),('第三、第四食堂与学生活动中心',(-83,-785)),('至善园宿舍群',(66,-825)),('慎思园 5 至 10 号',(-142,-948)),('研究生公寓施工范围',(-222,-810))])]
    pts=[q for title,it in sec for _,q in it]
    for i,q in enumerate(pts):
        x,y=xy(q);rr=19
        d.ellipse((x-rr,y-rr,x+rr,y+rr),fill=('#9d4623' if i==29 else '#0e4640'),outline='#fffbeb',width=2)
        letter((x,y+1),f'{i+1:02}',17,'white',True,en=True)
    # Scale and orientation.
    x,y=mw-95,mh-137
    d.polygon([(x,y-79),(x-21,y-8),(x,y-24),(x+21,y-8)],fill='#17473f')
    letter((x,y-102),'N',21,'#17473f',True,en=True)
    for i in range(2):
        d.rectangle((55+i*117,mh-61,55+(i+1)*117,mh-53),fill='#244843' if i==0 else '#f9f6ed',outline='#244843')
    for i in range(3):letter((55+i*117,mh-82),str(i*100)+(' m' if i==2 else ''),17,'#244843',True,en=True)
    img.paste(m,(ox,oy));d=ImageDraw.Draw(img)
    land='#163d37';light='#576c61';rust='#91482e'
    def title(x,y,t,size,col=land,bold=False,en=False):letter((x,y),t,size,col,bold,'lm',en)
    title(86,81,'中山大学广州校区东校园',62,land,True)
    title(88,166,'2026     /     建筑与场地核对图',33,rust,True)
    title(1132,166,'SUN YAT-SEN UNIVERSITY    ·    EAST CAMPUS',21,light,True,True)
    title(1841,83,'三维模型与参考轮廓叠合',36,land,True)
    title(1842,151,'图书馆为坐标原点，北门在图上方。',25,light)
    d.line((88,202,W-88,202),fill='#7a958b',width=2)
    yy=257
    for j,((head,group),x,sy) in enumerate(zip(sec,[1841]*4,[258,931,1367,1805])):
        yy=sy;title(x,yy,head,32,land,True)
        d.line((x+286,yy,W-90,yy),fill='#a0b0a1',width=2);yy+=64
        for name,p in group:
            h=pts.index(p)+1;title(x,yy,f'{h:02}',24,rust,True,True);title(x+78,yy,name,26,land)
            yy+=56
    d.line((88,2303,W-88,2303),fill='#89a399',width=2)
    for i,(colour,label) in enumerate([('#9a553f','模型俯视投影'),('#153f3c','参考建筑轮廓'),('#d0dfc5','绿地'),('#bad5db','水域'),('#e5b989','在建范围')]):
        x=[88,437,780,998,1210][i];d.rectangle((x,2341,x+43,2366),fill=colour if i!=1 else None,outline=colour,width=3)
        title(x+57,2353,label,23,land)
    title(1841,2354,'轮廓按连体组团核对，楼层与立面另据实景估算。',23,light)
    title(88,2420,'资料来自广州市规划和自然资源局 2026 年 7 月批后公示图、中山大学东校园地图及 © OpenStreetMap contributors（ODbL）。',21,light)
    title(2400,2420,'场景示意 · 不作测绘用途',21,rust,True)
    img.save(OUT/'东校园建模核对图.png',compress_level=5)
    img.thumbnail((1320,1160));img.save(BASE/'checks/coverage.png')
if __name__=='__main__':
    if 'draw' not in sys.argv:measure()
    draw()
