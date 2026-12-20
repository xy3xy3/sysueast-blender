"""Pearl River, Xiaoguwei, Guangzhou International Bio Island, neighbours and skyline.
Urban context is progressively simplified with distance from East Campus.
"""
from buildingkit import *
from ground import site,CAMP,FENCE
import geo,random
from shapely.strtree import STRtree
from shapely.prepared import prep
ZONE='city';EDGE='24  小谷围岛 · 邻里';BANK='25  珠江与生物岛';TOWN='26  远景 · 广州'
rng=random.Random(182);R=rng.uniform;C=rng.choice
NEUTRAL=['#c0b9a9','#a6a7a5','#a4a7a0','#999e9e','#bba898','#b6aa9e','#b6ae9a','#ccc5b9','#ae9380']
TOWER=['#777e82','#849090','#8e989a','#a4a8a3','#908985','#7c8287','#69797b','#5e727c','#7b878b']
WIN=['#495a62','#4b555e','#425359','#475357','#546368','#566365']
def mass(m,p,h,n,mat,detail=1,style='boxes',roof='roofgray'):
    if p.area<23:return
    p=p.simplify(.48 if detail else 1.17)
    m.prism(p,-.42,h,mat,roof)
    if not detail:return
    if detail>=2:
        m.rim(p,h,.26,.55,'pale')
    for A,B,L,a in edge_pairs(p):
        if L<6.6:continue
        f=m.localframe(*A,a)
        w=C(WIN)
        if style=='tower':
            f.box(L*.5,-.083,h*.501,L-.71,.213,h-.94,w)
            f.box(L*.5,-.199,h*.93,L,.31,.68,mat)
            if detail==2:
                for x in interval(.51,L-.51,4.2):f.box(x,-.18,h*.493,.49,.42,h-.38,mat)
            for z in interval(h*.09,h*.95,max(h/17,5.4)):f.box(L*.5,-.21,z,L,.35,.48,mat)
        else:
            for j in range(min(n,19)):
                hh=h/min(n,19)
                f.face([(.93,-.101,hh*(j+.23)),(L-.93,-.101,hh*(j+.23)),(L-.93,-.101,hh*(j+.78)),(.93,-.101,hh*(j+.78))],w)
            if L>13 and detail>1:
                for x in interval(1.3,L-1.3,4.5):f.box(x,-.179,h*.5,.58,.43,h+.22,mat)
            if style=='college' and detail>1:
                f.box(L*.5,-.33,h-.65,L+.63,1.24,.56,'pale')
                f.box(L*.5,-.25,h*.3,L+.23,.8,.32,'pale')
    if detail>1 and p.area>650:
        pt=p.representative_point();x,y=pt.coords[0]
        m.block(x,y,h,7.49,5.99,R(2.21,3.98),mat)
        m.block(x+5.75,y,h,3.32,2.67,1.87,'grey')
def fields(m,x,y,w,d,a,racetrack):
    if w>d:a+=pi*.5;w,d=d,w
    ff=m.localframe(x,y,a)
    if racetrack:
        p=world(roundrect(0,0,w+23.,d+55.,(w+23.)*.49),x,y,a)
        m.prism(p,-.32,.023,'#a6624f')
        m.slab(p.buffer(-8.41),.051,'#658249')
    for j in range(10):ff.box(0,-d/2+(j+.5)*d/10,.077,w,d/10,0,'#6d8646' if j%2 else '#708e4d')
    for side in (-1,1):
        ff.box(0,d*.5*side,.108,w,.189,.02,'paint')
        ff.box(w*.5*side,0,.108,.19,d,.02,'paint')
    ff.box(0,0,.102,w,.149,.027,'paint')
    p=circle(x,y,9.16);m.slab(p.difference(p.buffer(-.23)),.119,'paint')
def neighbours(D):
    m=Mesh(ZONE,'大学城 · 院校与街坊',EDGE)
    count=0;footprints=[]
    roads=prep(D['road'].buffer(.75));camp=prep(CAMP.buffer(4));water=prep(D['water'])
    for i,t,p in geo.ways():
        if p.geom_type not in ('Polygon','MultiPolygon'):continue
        if t.get('building')=='train_station':continue
        x,y=p.centroid.coords[0];dist=hypot(x+35,y+120)
        if i in [240895594,496351278,1389756844,1389756836,306978558]:footprints.append(p);continue
        if i==1387819180 or (-160<x<145 and -1000<y<-686) or (-192<x<-49 and -624<y<-335):continue
        if dist>2540 or camp.contains(p.centroid) or water.contains(p.centroid):continue
        if t.get('leisure')=='pitch' and 4900<p.area<16200 and dist<1720:
            X,Y,L,T,a=oriented(p)
            fields(m,X,Y,T,L,a-pi/2,i in (1389756837,));footprints.append(p);continue
        if not 'building' in t or p.area<31 or t['building']=='roof':continue
        footprints.append(p)
        try:n=int(t.get('building:levels',0))
        except:n=0
        if n==0:n=C([4,5,5,6,7]) if p.area>490 else C([2,2,3,4,6])
        n=min(35,n);style='boxes'
        if t.get('building') in ('university','dormitory','school'):
            col=C(['#ac745d','#bf8d75','#bf9779','#b0adaa','#c3a17d','#b4a88f','#ccc3ae']);style='college'
        else:col=C(NEUTRAL)
        if n>=14:style='tower';col=C(TOWER)
        h=n*(4.16 if style=='college' else R(3.05,3.8))
        if i in [1388577528,1388577530,1388577527]:h=16.52
        mass(m,p,h,n,col,2 if dist<1390 else (1 if dist<1900 else 0),style)
        count+=1
        if len(m.n)>51000:m.save();m=Mesh(ZONE,f'大学城 · 街区 {count}',EDGE)
    m.save()
    # Beigang urban village. Close lanes follow the axes of the OSM road network.
    m=Mesh(ZONE,'贝岗村与商业街',EDGE)
    mall=Poly([(-3,-301),(219,-283),(276,-314),(369,-650),(140,-689),(84,-657),(-22,-650)])
    existing=prep(sh.union_all([p for p in footprints if p.intersects(mall)]).buffer(2.4))
    lanearea=prep(mall.buffer(-8.6))
    for row in range(22):
        for col in range(17):
            x0=(col-8)*19.27;y0=(row-11)*17.15
            x,y=tr((x0,y0),.101,156,-469)
            w=R(11.2,17.2);d=R(9.22,15.67);a=.098+R(-.014,.017)
            p=lbox(x,y,w,d,a)
            if not lanearea.covers(p) or existing.intersects(p) or roads.intersects(p) or rng.random()<.09:continue
            n=C([3,4,4,5,5,6,6,6,7,8]);h=n*R(2.88,3.32);wall=C(NEUTRAL)
            mass(m,p,h,n,wall,2 if col<6 or row>17 else 1,roof=C(['roofgray','grey','redshade','slate']))
            if rng.random()<.62:
                mat=C(['#bd563f','#885b4b','#607d80','#949694','#4d6779','#a84132'])
                f=m.localframe(x,y,a,h+.52)
                for s in (-1,1):
                    f.face([(-w/2-.23,s*d/2,0),(w/2+.23,s*d/2,0),(w/2+.23,0,1.22),(-w/2-.23,0,1.22)],mat,flip=s>0)
            else:
                m.cyl(x,y,h,.74,1.87,'metal',9);m.block(x-2,y+1,h,4.02,3.41,2.36,'grey',a)
    # Shaded commercial frontage with individual store signs.
    for x,y,L in [(-28.8,-397.77,93.3),(-13.59,-537.,162.5)]:
        f=m.localframe(x,y,-1.486)
        for u,w in fitspan(-L/2,L/2,9.1):
            f.block(u,2.96,.05,w-.15,5.59,11.32,C(NEUTRAL))
            f.block(u,.05,.22,w-.72,.27,4.26,'green')
            f.block(u,-.12,4.42,w-.03,.43,1.23,C(['red','yellow','green','blue','brick','ivory']))
            f.block(u,-.53,5.61,w,.79,4.9,C(['#be8060','#674e47','#5592a8','#a4b395','#e6c29c','#a58591']))
            for j in (-1,0,1):f.block(u+w*.21*j,-.987,7.83,w*.159,.075,1.19,'white')
    m.save()
    m=Mesh(ZONE,'广外体育馆与阶梯看台',EDGE)
    for cx,cy,rx,ry,angle in [(494,312,48.,42.1,-.33),(585,211,17.,60.2,-.38)]:
        f=m.localframe(cx,cy,angle)
        for j in range(40):
            def pt(v,k):return (rx*cos(v)*(1+.09*k),ry*sin(v)*(1+.09*k),12.2*k)
            a=tau*j/40;b=tau*(j+1)/40
            f.face([pt(a,0),pt(b,0),pt(b,1),pt(a,1)],'ivory')
            f.tube(pt(a,0),pt(a,1),.21,'pale',6)
        for j in range(52):
            def top(t,q):return (rx*1.136*cos(t)*q,ry*1.136*sin(t)*q,12.42+10.55*(1-q*q))
            a=tau*j/52;b=tau*(j+1)/52
            for t in range(7):
                q=t/7;v=(t+1)/7
                f.face([top(a,q),top(a,v),top(b,v),top(b,q)],'pale',sm=True)
                if j%4==1:f.tube(top(a,q),top(a,v),.17,'white',6)
        f.face([top(a,1.) for a in np.linspace(0,tau,66,endpoint=False)],'pale')
    m.save()
def arena():
    m=Mesh(ZONE,'大学城体育中心 · 椭圆看台与双侧张弦顶',EDGE)
    x,y=-45.,-1258.;a=-.11
    fields(m,x,y,68,105,a,True)
    f=m.localframe(x,y,a)
    def point(t,k,z):return (cos(t)*k*.82,sin(t)*k,z)
    for i in range(80):
        t=i*tau/80;t1=(i+1)*tau/80
        for j in range(17):
            rr=89.+j*3.24;h=j*.94
            f.face([point(t,rr,h),point(t,rr+3.24,h+.94),point(t1,rr+3.24,h+.94),point(t1,rr,h)],'#5b8376' if j%4 else '#9ca58d')
        for j in range(7):
            h0=j*2.21
            f.face([point(t,147.,h0),point(t1,147.,h0),point(t1,148.,h0+2.15),point(t,148.,h0+2.15)],'glass4')
        f.tube(point(t,147.,.0),point(t,147.,17.5),.57,'pale',6)
    for s in (1,-1):
        def ceil(t,u):
            return (s*(1-.265*u)*121*cos(t),151*sin(t),18.8+25.81*cos(t)**2+9.2*sin(u*pi*.73))
        for i in range(54):
            t=-1.395+i*2.79/54;t1=t+2.79/54
            for j in range(6):
                u=j/6;v=(j+1)/6
                f.face([ceil(t,u),ceil(t1,u),ceil(t1,v),ceil(t,v)],'white' if s>0 else '#7d9b73',sm=True,flip=s<0)
            if i%4==0:
                top=ceil(t,0)
                f.tube((top[0],top[1],.03),(top[0],top[1],top[2]+14.41),.51,'cream',9)
                for side in (-.13,.13):f.tube((top[0],top[1],top[2]+14.21),ceil(t+side,.89),.148,'white',6)
                for u in (0,.55,1.):f.tube(ceil(t,u),ceil(t1,u),.52,'pale',7)
        for j in range(41):
            t=-1.4+j*.07;f.tube(ceil(t,1.0),ceil(t+.07,1.),.83,'white',8)
    m.save()
def island():
    m=Mesh(ZONE,'生物岛 · 叠层露台与科研园',BANK)
    # The stepped horizontal tower, most visible above the gate in reverse.
    for i in range(19):
        z=4.52*i;d=88.-max(0,i-5)*1.98;w=125.-max(0,i-5)*3.28
        p=world(roundrect(0,0,w,d,min(24.,d*.42)),-542-i*.52,744+i*.81,.275)
        m.prism(p,z-.23,z+4.08,'glass3','roofgray')
        m.prism(p.buffer(2.11),z+3.53,z+4.54,'ivory','pale')
    for i in range(5):
        p=world(roundrect(0,0,195.,68.,22.),-607.,728.,.283)
        m.prism(p,i*4.5,(i+1)*4.5,'glass3')
        m.prism(p.buffer(1.57),(i+1)*4.5-.82,(i+1)*4.5+.06,'pale')
    # West island office towers and the scalloped river facade.
    for j,(x,y,w,d,h,a) in enumerate([(-1040,557,39,47,143,.19),(-1191,503,53,49,178,.18),(-1164,396,57,48,138,.19),(-960,547,65,49,78,.17)]):
        q=lbox(x,y,w,d,a)
        mass(m,q,h,int(h/4.14),'#7c8389',2,'tower')
        for z in interval(9.42,h,8.17):ledge(m,q,z,'metal',.42,.36)
        m.prism(q.buffer(13),-.05,17.08,'grey','pale')
    for k in range(4):
        x,y=tr((0,k*46),.244,-949.,303.)
        f=m.localframe(x,y,-1.269)
        for j in range(26):
            t=pi*j/26;t1=t+pi/26
            def arch(q,z,idx):return (20.41*cos(q)*z,idx,25.3+41.66*sin(q)*z)
            f.face([arch(t,1,0),arch(t1,1,0),arch(t1,1,43),arch(t,1,43)],'glass4')
            f.face([(0,0,25.3),arch(t,1.,0),arch(t1,1.,0)],'glass3')
            for q in (.74,.85,1.01):f.tube(arch(t,q,-.85),arch(t1,q,-.85),.41,'ivory',7)
        f.block(0,21.,2.,41.33,44.,23.61,'glass3')
        for u in interval(-20,20,5.):f.block(u,-.21,.21,.67,.99,25.19,'pale')
    m.save()
def bridge(D):
    m=Mesh(ZONE,'新化快速跨江桥与江上船只',BANK)
    for i,t,p in geo.ways('river'):
        if t.get('name') not in ('新化快速','广州环城高速','科韵南路') or not t.get('bridge') or not p.intersects(rect(-2320,-1030,1930,3030)):continue
        line=Line(resample(p.simplify(1.15),39))
        if line.length<11:continue
        H=16.18 if t.get('name')=='新化快速' else 12.67
        m.prism(chain(line,13.87),H-1.62,H,'concrete','asphalt',True)
        for s in (-1,1):
            m.prism(chain(line.offset_curve(6.74*s),.49),H,H+.73,'pale')
            m.slab(chain(line.offset_curve(1.75*s),.18),H+.04,'line')
        for j,pt in enumerate(resample(line,57)):
            m.cyl(*pt,-3.7,1.41,H+1.62,'pale',10,1.29)
            m.cyl(*pt,H-2.21,1.29,.71,'grey',10,3.71)
            if j%2==0:m.cyl(*pt,-3.58,2.71,2.68,'stonebank',10)
    for xx,yy,aa,sz in [(80,1101,.23,.99),(-298,942,.31,.76),(565,1328,.32,1.14),(-721,257,.93,.59),(-1378,-287,.97,.75)]:
        if not D['ocean'].contains(Point(xx,yy)):continue
        f=m.localframe(xx,yy,aa,-3.11)
        f.block(0,0,-1.36,64*sz,12.7*sz,3.34,'redshade')
        f.block(0,0,1.96,65*sz,12.72*sz,.98,'dark')
        for dx in (-13.,5.,19.):f.block(dx*sz,0,3,12.1*sz,10.6*sz,.96,C(['slate','grey','redlight']))
        f.block(-25*sz,0,2.97,10.3*sz,10.3*sz,5.4,'ivory')
        f.block(-25*sz,0,7.19,10.5*sz,10.51*sz,.73,'glass3');f.cyl(-26*sz,0,8.17,.137,3.72,'metal',7)
    m.save()
def skyline(D):
    m=Mesh(ZONE,'广州城区 · 琶洲与珠江天际线',TOWN)
    water=prep(D['water'].buffer(15))
    for i,t,p in geo.ways('city'):
        if not 'building' in t or not p.is_valid or (p.area<300) or not p.geom_type=='Polygon':continue
        x,y=p.centroid.coords[0]
        if y<2150 or abs(x)>6200:continue
        try:h=float(t.get('height',float(t.get('building:levels',rng.choice([8,9,15,23])))*3.62))
        except:h=58
        if p.area>32000:h=34.
        mass(m,p.simplify(1.62),h,max(1,int(h/4.)),C(TOWER),1 if h>91 else 0,'tower')
    skylinecentres=[(-3344.,3081.,970.,399.,84.,100),(-4290,3940,1070,441,159,120),(-1100,3897,1840,512.,123,139),(1917,3665,1800,550.,109,67),(3670,2170,1260.,649,116,83),
         (2898,-329,721,961,48,83),(-2756,-537,782,760,97,96),(-2210,-1848,658,498,72,95),
         (125,-2609,1696,462,55,166),(2274,-1802,426,887,85,69),(-990,2663,624,463,71,68)]
    for tx,ty,rx,ry,hh,qty in skylinecentres:
        for j in range(qty):
            x=tx+R(-rx,rx);y=ty+R(-ry,ry)
            if water.contains(Point(x,y)):continue
            w=R(22,56);d=R(21,51);h=R(.25,1.28)*hh
            p=lbox(x,y,w,d,rng.choice([.22,.17,-.13,.03,0.0]))
            mat=C(TOWER if h>81 else NEUTRAL)
            mass(m,p,h,int(h/3.55),mat,1 if h>106 and rng.random()<.45 else 0,'tower')
            m.block(x,y,h,w*.65,d*.64,h*R(.017,.09),C(TOWER))
            if rng.random()<.31:m.cyl(x,y,h,.45,h*.19,'metal',6)
    # Slender distant Canton Tower profile, 7+ km from this campus.
    x,y=-6834.,4130.
    for j in range(16):
        h=j*28.3;h1=(j+1)*28.3
        r0=17+33*((j-9.)/9.)**2;r1=17+33*((j+1-9.)/9.)**2
        m.cyl(x,y,h,r0,h1-h,'metal',26,r1)
        for a in np.linspace(0,tau,12,endpoint=False):
            m.tube((x+r0*cos(a),y+r0*sin(a),h),(x+r1*cos(a+.23),y+r1*sin(a+.23),h1),1.46,'pale',5)
    m.cyl(x,y,452,5.1,148,'pale',10,.82)
    m.save()
    m=Mesh(ZONE,'远岫 · 白云山脉与林带',TOWN)
    # Broken distant hill surface extending behind the last line of architecture.
    for j in range(3):
        rr=(5930,8440,11320)[j]
        vs=[];fs=[];n=315
        for i in range(n):
            a=tau*i/n;h=R(4,44)+110+j*69+85*sin(7*a+j*.81)+42*cos(23*a-.4*j)+23*sin(46*a)
            h=max(12,h)
            for q in range(3):
                r0=rr+q*600+R(-130,130)
                vs.append((cos(a)*r0,sin(a)*r0,(h if q==1 else -4)))
        for i in range(n):
            for q in range(2):
                u=3*i+q;v=3*((i+1)%n)+q;fs.append((u,u+1,v+1,v))
        m.emit(vs,fs,['#4a6259','#4d6266','#607584'][j],True)
    m.save()
if __name__=='__main__':
    reset(ZONE);site0=site();neighbours(site0);arena();island();bridge(site0);skyline(site0)
