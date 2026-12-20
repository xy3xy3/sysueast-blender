"""Place small groups of travelling students and vehicles along actual campus paths.
Baked data for the editable film. Only object and rigid-limb transforms are animated.
"""
from meshkit import *
from ground import site
from sequence import SHOTS,FPS
from shapely.ops import substring
import geo
ZONE='travellers';GROUP='31  动态 · 骑行与通勤'
def rider(label,shirt,trousers,bag,skin):
    # Keep the rider's centre of mass over the rear half, leaning to the handlebar.
    m=Mesh(ZONE,label+' · 身体',GROUP,prototype=True)
    m.ball(-.217,0,1.001,.146,.169,.138,trousers,10,5)
    m.tube((-.218,0,1.025),(-.002,0,1.329),.137,shirt,10,.181,True,True)
    m.ball(-.047,0,1.311,.148,.211,.134,shirt,12,7)
    m.tube((-.006,0,1.345),(.064,0,1.476),.066,skin,9)
    m.ball(.084,0,1.546,.11,.097,.131,skin,12,7)
    m.ball(.066,0,1.603,.12,.099,.093,'#282421',12,7)
    m.ball(-.233,0,1.271,.118,.156,.207,bag,15,11)
    for yy in (-1,1):
        m.tube((-.294,yy*.107,1.126),(-.323,yy*.116,1.36),.007,'#42352e',6)
        m.ball(-.22,yy*.139,1.215,.069,.039,.106,bag,9,7)
        m.tube((-.23,yy*.155,1.169),(-.19,yy*.155,1.311),.033,'#50595b',8,.038,True,True)
        m.box(-.239,yy*.158,1.227,.089,.022,.065,bag)
    m.tube((-.25,-.067,1.458),(-.24,0,1.51),.011,'#4c3222',7)
    m.tube((-.24,0,1.51),(-.24,.067,1.46),.011,'#4c3222',7)
    m.ball(-.019,0.,1.547,.065,.09,.087,'#231e19',11,7)
    m.ball(-.338,0.,1.23,.047,.136,.112,bag,13,7)
    m.box(-.377,0.,1.248,.014,.073,.019,'#c9b699')
    m.tube((-.334,-.098,1.322),(-.333,.092,1.322),.008,'#2e2921',6)
    m.box(-.356,.081,1.305,.016,.011,.042,'#e1e0d8')
    for s in (-1,1):
        m.ball(.04,.094*s,1.54,.025,.017,.032,skin,9,6)
        m.tube((-.202,.123*s,1.37),(-.046,.187*s,1.389),.028,bag,5)
        sh=(-.019,.162*s,1.346);el=(.137,.204*s,1.121);hand=(.374,.271*s,1.058)
        m.tube(sh,el,.067,shirt,8,.051)
        m.tube(el,hand,.048,skin,8,.036)
        m.ball(*sh,.079,.071,.079,shirt)
        m.ball(*hand,.046,.042,.046,skin,8,4)
    m.save()
    m=Mesh(ZONE,label+' · 大腿',GROUP,prototype=True)
    m.cyl(0,0,0,.089,1.,trousers,12,.069);m.ball(0,0,.945,.071,.072,.2,trousers,12,6);m.save()
    m=Mesh(ZONE,label+' · 小腿',GROUP,prototype=True)
    m.cyl(0,0,0,.071,1.,trousers,12,.046);m.cyl(0,0,.25,.068,.30,trousers,12,.062);m.save()
    m=Mesh(ZONE,label+' · 鞋',GROUP,prototype=True)
    m.ball(.014,0,0,.124,.057,.071,'cream',8,5);m.box(.017,0,-.044,.197,.101,.025,'rubber');m.box(.048,0,-.078,.115,.121,.031,'frame');m.save()
def plan(D):
    tracks=[]
    def add(key,name,path,start,end,z=.04,s=1.,rider=None):
        if not isinstance(path,Line):path=Line(path)
        tracks.append(dict(key=key,name=name,start=start,end=end,points=[list(q) for q in path.coords],z=z,scale=s,rider=rider))
    def frame(n):return SHOTS[n-1]['start']
    # One cyclist skims the library paving, two travel in the shade along the lawn.
    add('单车车架 1','骑行 01 · 图书馆前坪',[(-31.,72.81),(31.,72.81)],frame(7)-101,frame(7)+247,.062,.99,'浅蓝')
    add('单车车架 0','骑行 02 · 公教楼前',[(24.92,195),(24.92,310)],frame(4)-23,frame(8)+99,.002,.97,'浅灰')
    add('单车车架 2','骑行 03 · 行政楼前',[(-25.16,239.4),(-25.16,133.52)],frame(6)-350,frame(6)+231,.002,.95,'浅蓝')
    add('单车车架 1','骑行 04 · 谷河栈桥',D['bridges'][9][0].offset_curve(-.55),frame(11)-148,frame(11)+274,.104,.96,'浅灰')
    add('单车车架 3','骑行 05 · 筱园路',[(-95,-82.05),(40,-82.05)],frame(8)-238,frame(10)+247,.012,.96,'浅蓝')
    add('私家车 1','逸仙大道 · 入校',[(-18.21,424),(-18.21,361)],frame(3)-17,frame(5)+53,.03)
    add('私家车 6','逸仙大道 · 出校',[(18.43,363),(18.43,427)],frame(3)-40,frame(4)+144,.03)
    add('单车车架 0','骑行 06 · 图书馆西侧栈桥',[(-164.,74.19),(-65.,74.19)],frame(8)-231,frame(8)+277,.104,.98,'浅蓝')
    # Keep the wheels equidistant from the two railings, with passing room on both sides.
    k=Line(D['bridges'][1][0].coords[::-1])
    add('单车车架 1','骑行 07 · 谷河中段',k,frame(15)-25,frame(15)+167,.104,.953,'浅灰')
    add('单车车架 2','骑行 08 · 明德园校道',[(-66.,-477.),(-83.4,-312.5)],frame(19)-81,frame(21)+449,.004,1.,'浅灰')
    # Motorists and a campus coach on the external and service rings.
    num=0
    for path,w,kind,tag in D['centers']:
        if path.length>1000 and kind=='local' and not any(i['key']=='校车 · 岐关' for i in tracks):
            line=Line([(-321,-197),(-245,-137),(-216,-119),(-163,-98),(-130,-89),(-97,-84.74),(50,-84.1),(84,-76),(111,-59),(134,-35),(148,-2),(220,226)])
            inner=line.offset_curve(-2.017,quad_segs=4)
            add('校车 · 岐关','校车 · 经化材楼至兰园',inner,-18,2619,.024)
            add('私家车 8','筱园 · 西行',Line(line.offset_curve(1.86,quad_segs=4).coords[::-1]),-10,2646,.031)
        if kind!='trunk' or not tag in ('大学城中环东路','大学城外环东路','大学城广外西路'):continue
        if path.length<433 or path.distance(Point(0,0))>800:continue
        num+=1
        scale=1 if tag=='大学城外环东路' else .8
        for j,sign in enumerate((-1,1)):
            p=path.offset_curve(sign*w*.204,quad_segs=3)
            if p.geom_type!='LineString':continue
            length=p.length;start=-1-j*490
            stop=start+int(length/(9.57*scale)*24)
            add('私家车 '+str((j*4+num*5)%9),f'道路 {num:02}.{j}',p.simplify(.186),start,stop,.026,.96)
    (BASE/'src/data/traffic.json').write_text(json.dumps(tracks,ensure_ascii=False,separators=(',',':')))
    print('Travel routes',len(tracks))
if __name__=='__main__':
    reset(ZONE)
    rider('浅蓝','#89acc0','#434953','#5a3e2d','#dcab88')
    rider('浅灰','#e2e1d8','#283644','#333e3e','#d6a687')
    plan(site())
