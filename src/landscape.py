"""Courtyard planting, water edges and foreground ground cover. Metric, +Y north."""
from meshkit import *
from ground import site,FENCE,height
from scipy.spatial import cKDTree
from shapely import prepared
from collections import defaultdict
PARK='06  绿荫 · 花园'
ZONE='grove'
def branches(m,seed,fork,r0,ht,bark,hubs):
    """Sculpted buttress roots, old aerial roots and smaller twigs inside the crowns."""
    rng=random.Random(seed+6571);R=rng.uniform
    def root(a,r,h,cx,cy,t,lean=0):
        return (cx+cos(a)*r+lean*sin(t*5+a),cy+sin(a)*r+lean*cos(4*t+a),h)
    for j in range(9):
        a=j*tau/9+R(-.22,.22);l=R(2.6,5.9)*r0;phase=R(-.35,.35)
        size=R(.64,1.21)*r0;h=R(.63,1.55)
        prev=None
        for i,(u,v,rad) in enumerate([(.12,1.1,.72),(.171,.82,.81),(.242,.48,.71),(.314,.29,.59),(.487,.135,.471),(.66,.064,.302),(.78,.032,.217),(1.,-.066,.076)]):
            pos=root(a+u*phase,u*l,h*v,fork[0]*v*h/fork[2],fork[1]*v*h/fork[2],u,.054)
            if prev:
                m.tube(prev,pos,pr,bark,7,size*rad)
                m.ball(*pos,size*rad*1.01,size*rad*1.01,size*rad*1.21,bark,7,4)
            prev=pos;pr=size*rad
    # Tapering secondary branches catch sunlight between the main forks.
    for k,(hub,theta) in enumerate(hubs):
        x,y,z=hub
        for j in range(4):
            u=R(-.8,1.32);a=theta+R(-1.34,1.54);rr=R(.31,1.54)
            q=(x+cos(a)*rr,y+sin(a)*rr,z+u)
            m.tube(hub,q,.031,bark,5,.011)
            for r in range(3):
                v=a+R(-1.34,1.34)
                p=(q[0]+R(.4,.88)*cos(v),q[1]+R(.42,.96)*sin(v),q[2]+R(-.38,.55))
                m.tube(q,p,.014,bark,4,.003)
        if k%7==3 and (seed%4)!=0:
            for j in range(rng.randrange(2,7)):
                p=(x+R(-.08,.05),y+R(-.13,.1),z)
                h=R(max(2.67,z-4.6),max(3.1,z-1.22))
                r=R(.004,.018)
                for t in (.21,.51,.79,1.):
                    q=(p[0]+R(-.052,.059),p[1]+R(-.078,.074),mix(z,h,t))
                    m.tube(p,q,r,bark,4,r*.736);r*=.736;p=q
def clump():
    """Real folded strips for the very near grass edges."""
    rng=random.Random(360);U=rng.uniform
    for n in range(3):
        m=Mesh(ZONE,'麦冬草 '+str(n),PARK,prototype=True)
        for i in range(135):
            a=U(0,tau);x=U(-.19,.19);y=U(-.18,.18);h=U(.076,.298);w=U(.008,.022);l=U(.04,.245)
            mat=rng.choice(['leaf_394f25','leaf_496626','leaf_5f772e','leaf_768938','leaf_475923','leaf_698336'])
            c=cos(a);s=sin(a)
            def v(t,b):return (x+t**1.64*l*c-b*s*w*(1.-.92*t),y+t**1.64*l*s+b*c*w*(1.-.92*t),-.023+h*(1.92*t-1.21*t*t))
            for j in range(3):m.face([v(j/3,1),v(j/3,-1),v((j+1)/3,-1),v((j+1)/3,1)],mat)
        m.save()
    for n in range(2):
        m=Mesh(ZONE,'草尖 '+str(n),PARK,prototype=True)
        for i in range(810):
            a=U(0,tau);x=U(-.57,.57);y=U(-.57,.57);h=U(.019,.072);w=U(.003,.01);l=U(.008,.057)
            mat=rng.choice(['leaf_486224','leaf_556b29','leaf_547529','leaf_5f772e','leaf_768938','leaf_667d35','leaf_91a756'])
            c=cos(a);s=sin(a)
            m.face([(x-s*w,y+c*w,-.007),(x+s*w,y-c*w,-.007),(x+c*l,y+s*l,h)],mat)
        m.save()
def improve(D,inst,tree,bush):
    """Break up empty paving using the planting patterns visible on the aerial references."""
    clump()
    r=random.Random(710);U=r.uniform;C=r.choice
    beds=Mesh(ZONE,'树池、花坛与湖岸收边',PARK)
    lake=D['lake'];grass=D['green'];road=D['road'];built=D['built']
    footprint=sh.union_all([D['water'].buffer(.71),built.buffer(2.42),road.buffer(.94),FENCE.buffer(1.3),
       Line([(-383,-430),(-383.83,-464.1),(-382.2,-480.3),(-373.7,-496.23),(-322.7,-549.8),(-308.5,-569.59),(-301.42,-585.31),(-290.25,-609.8),(-284.9,-616.1)]).buffer(8.81),
       rect(-55,-917,-33,-858),rect(-136,-379,-74,-275),D['sports'].buffer(1.4)])
    sh.prepare(footprint);sh.prepare(grass)
    def add(x,y,k=.91,lod=1,planter=True):
        if sh.contains_xy(footprint,x,y):return False
        if not tree(x,y,k,lod,C([0,0,1,2,2,3]),U(.98,1.17)):return False
        if planter and not sh.contains_xy(grass,x,y) and height(x,y)<.25:
            a=circle(x,y,1.079,7)
            beds.prism(a,.009,.142,'stonebank','pale')
            beds.prism(a.buffer(-.14),.142,.155,'soil','grass')
        return True
    # Double rows either side of the hostel slabs. Leave their ground-floor portals clear.
    for i,p in D['real'].items():
        if i<23:continue
        x,y,L,W,az=oriented(p)
        for s in (-1,1):
            for u in interval(-L*.51,L*.51,7.84):
                xx,yy=tr((u+U(-.6,.55),s*(W*.5+U(3.73,5.12))),az,x,y)
                if add(xx,yy,U(.68,1.02)):
                    if sh.contains_xy(grass,xx,yy):
                        for j in range(4):bush(xx+U(-1.6,1.4),yy+U(-1.6,1.4),U(.44,1.36),U(.44,1.36),C((0,1,2,3)))
    # Verge planting at the living-area roundabout and along the inner island road.
    for a,b in [((-470,-606),(-293,-448)),((-424,-652),(-298,-529)),((-292,-631),(-205,-723)),
                ((-54,-714),(-31,-962)),((26,-683),(131,-694)),((-199,-921),(-57,-1042)),
                ((-220,-717),(-179,-731)),((-367,-380),(-335,-463)),((-407,-425),(-394,-476)),
                ((-427,-458),(-323,-371)),((-305,-433),(-168,-345)),((-398,-509),(-280,-411)),
                ((-300,-442),(-169,-349)),((-285,-490),(-152,-361)),((-446,-542),(-301,-408)),
                ((-139,-349),(-74,-319)),((-318,-495),(-205,-370)),((16,-706),(46,-957)),
                ((-668,-303),(-547,-331)),((-618,-234),(-552,-289)),((-548,-278),(-422,-179)),
                ((308,338),(145,302)),((54,478),(77,328)),((48,510),(295,504)),
                ((65,328),(213,307)),((295,279),(235,47)),((262,30),(245,-239))]:
        for x,y in resample(Line([a,b]),7.61):
            add(x+U(-.55,.53),y+U(-.51,.53),U(.73,1.1),1)
    # The lake-facing forecourt at Lingnan's business building, retaining the central entry.
    x,y,L,W,az=oriented(D['real'][3])
    f=beds.localframe(x,y,az)
    def pt(u,v):return tr((u,v),az,x,y)
    street=Line([pt(-81,-40),pt(-4,-40),pt(26,-35)])
    for i in range(9):
        q=street.offset_curve(i*1.7-7)
        g=q.buffer(.11).difference(D['lake']).difference(D['road']).difference(D['built'])
        beds.slab(g,.032,'taupe' if i%2 else 'pale')
    for xx,yy,L0,W0 in [(-69,-37,15.63,4.33),(-69,-44.2,15.23,3.22),(-22,-40,19.28,4.54),(-22,-48,18.89,4.43),(-5,-42,5.44,3.21)]:
        p=lbox(*pt(xx,yy),L0,W0,az)
        if p.intersects(D['lake']) or p.intersects(road):continue
        beds.prism(p,.04,.439,'stonebank','pale')
        beds.prism(p.buffer(-.23),.438,.481,'soil','grass')
        for u in interval(-L0*.43,L0*.43,6.12):
            tx,ty=pt(xx+u,yy)
            if not sh.contains_xy(footprint,tx,ty):tree(tx,ty,U(.56,.75),2,C((0,1,3)),1.14,z=.39)
        for _ in range(int(L0*3)):
            tx,ty=pt(xx+U(-.44,.44)*L0,yy+U(-.36,.36)*W0);bush(tx,ty,U(.4,.81),U(.5,.98),C((0,0,3,6)),.43)
    for xx in (-78,-64,-52,-26,-15,-4,8):
        if sh.contains_xy(lake,*pt(xx,-32.41)):continue
        f.cyl(xx,-32.41,.08,.094,4.51,'frame',9,.053)
        f.box(xx,-32.41,4.58,.48,.48,.09,'metal')
    for i in range(16):
        xx=-51.7+i*1.43
        for yy in (-32.9,-40.21):f.cyl(xx,yy,.04,.071,.87,'metal',8)
    # Low raised planters at the computer centre approach.
    for xx,yy in [(208,363),(273,364),(209,351),(267,352),(120,412),(120,401)]:
        for side in (-1,1):
            add(xx+3.4*side,yy,.72,2)
        a=lbox(xx,yy,13.7,3.85).difference(footprint)
        beds.prism(a,.02,.32,'grey','grass')
        for k in range(18):
            u=xx+U(-6.52,6.5);v=yy+U(-1.59,1.59)
            if sh.contains_xy(a,u,v):bush(u,v,U(.47,1.02),U(.51,1.),C((0,3,5)),.27)
    # The waterline is visible from the low tracking shot. Protect against empty flat walls.
    reach=rect(-592,-276,-320,-55).union(rect(-201,56,-53,132)).union(rect(-202,318,-39,418))
    bank=lake.buffer(.011).difference(lake.buffer(-.113)).intersection(reach).difference(D['road'])
    beds.prism(bank,-1.82,-1.51,'bank','stonebank')
    beds.prism(bank,-.27,-.18,'stonebank','grey')
    beds.prism(bank,-.96,-.917,'stonebank','grey')
    for shore in lines(lake.boundary.intersection(reach)):
        for q in resample(shore,2.84):
            if r.random()>.47:continue
            for j in range(10):
                xx=q[0]+U(-2.85,2.85);yy=q[1]+U(-2.85,2.85)
                if not sh.contains_xy(grass,xx,yy) or not .21<lake.distance(Point(xx,yy))<2.1:continue
                if -549<xx<-368 or r.random()<.25:
                    inst.add('麦冬草 '+str(r.randrange(3)),xx,yy,.10,U(0,tau),U(.95,2.21))
                else:bush(xx,yy,U(.62,1.05),U(.44,.93),C((1,2,6)))
    # Camera-side grass, a granular planting edge, service covers, fallen leaves.
    for yy in np.arange(101,206,.91):
        for lane in range(19):
            xx=-21.66+.915*lane+U(-.15,.15)
            if lane>=4 and r.random()<.087*(lane-3):continue
            if sh.contains_xy(grass,xx,yy):
                weight=max(.04,.68-.044*lane)
                inst.add('草尖 '+str(r.randrange(2)),xx,yy+U(-.22,.22),.098,C((0.,pi/2,pi,pi*1.5)),(U(.94,1.08),U(.92,1.06),weight*U(.58,1.21)))
        for xx in (-27.53,-27.91):
            if sh.contains_xy(grass,xx,yy):
                for off in (.1,.55):inst.add('麦冬草 '+str(r.randrange(3)),xx,yy+off,.112,U(0,tau),U(.73,1.42))
    for s in (-1,1):
        for y in interval(95,336,13.16):
            if abs(y-221)<5 or abs(y-249)<5 or abs(y-283)<5:continue
            x=s*26.43
            beds.cyl(x,y,.002,.365,.018,'frame',20)
            beds.cyl(x,y,.02,.325,.009,'rail',20)
            for u in np.arange(-.25,.25,.057):
                beds.box(x+u,y,.033,.018,2*sqrt(.3**2-u*u),.013,'dark')
        for k in range(1470):
            x=s*U(22.5,27.35);y=U(95,307)
            if 158<y<196 and r.random()<.35:continue
            t=U(0,tau);l=U(.047,.154);w=l*U(.16,.42);z=.014 if not sh.contains_xy(grass,x,y) else .111
            beds.face([(x+l*cos(t),y+l*sin(t),z),(x-w*sin(t),y+w*cos(t),z+.006),(x-.22*l*cos(t),y-.22*l*sin(t),z+.0005),(x+w*sin(t),y-w*cos(t),z+.003)],C(['#83673e','#765a30','#ab8156','#8d872d','#6f7535']))
    beds.save()

def trunk(m,seed,fork,r,bark):
    rng=random.Random(seed*47);U=rng.uniform;x,y,H=fork
    n=27;vx=[];faces=[];kink=U(.05,.21);a=U(0.,tau)
    for k,(t,s) in enumerate([(-.06,1.36),(.04,1.36),(.14,1.21),(.22,1.14),(.32,1.05),(.5,1.),(.63,.96),(.8,.93),(.937,1.01),(1.,1.04),(1.06,.87),(1.08,.59),(1.1,.27)]):
        cx=x*t+cos(a)*sin(pi*t)*kink;cy=y*t+sin(a)*sin(pi*t)*kink
        for j in range(n):
            u=tau*j/n+t*.125
            q=r*s*(1.+.057*cos(4*u+2*t)+.068*sin(11*u+t*2.7)+.052*cos(8*u+t*1.37)+.049*sin(18*u-t)+U(-.015,.015))
            vx.append((cx+cos(u)*q,cy+sin(u)*q,t*H))
            if k:
                p=(k-1)*n+j;v=(k-1)*n+(j+1)%n;faces.append((p,v,v+n,p+n))
    m.emit(vx,faces,bark,True);m.face(vx[-n:],bark)
