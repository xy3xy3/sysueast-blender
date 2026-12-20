"""The north shore of 活水来湖. Survey frame preserved on each building."""
from buildingkit import *
from ground import site
ZONE='north';BIZ='13  兰园 · 管理学院';SCI='14  兰园 · 科研组团'
def terrace_panels(m,p,z,step=6.1):
    x,y,u,v=p.bounds;roof=p.buffer(-1.32,join_style=2)
    for i in np.arange(x+.36,u-.83,step):
        for j in np.arange(y+.69,v-.62,step*.74):
            q=roof.intersection(rect(i,j,i+step-.67,j+step*.74-.63))
            if q.area>1.:m.prism(q,z+.01,z+.188,r.choice(['turf','meadow','grass','meadow']))
def business(D):
    p0=D['real'][3];x,y,w,d,a=oriented(p0)
    m=Mesh(ZONE,'兰园6号 · 管理学院与湖边弧廊',BIZ,(x,y,0),a)
    H=25.45
    outer=rect(-74.86,-28.38,-16.83,28.42)
    gardenpat=rect(-60.56,-15.33,-30.42,14.21)
    p=outer.difference(gardenpat)
    deck(m,p,H-.67,'red','roof',par=.66)
    terrace_panels(m,p,H-.63)
    front=m.localframe(-45.86,-28.38)
    glazing(front,4.32,9.67,24.63,18.95,1.28,3.44,'deepglass','frame',.086,.23,trans=True,rand=True)
    for xx in (-3.98,5.04,14.07):
        front.cyl(xx,-1.02,.19,.524,18.52,'white',20,.486)
        front.cyl(xx,-1.02,18.26,.53,.62,'ivory',18,.79)
        front.cyl(xx,-1.02,.11,.653,.23,'grey',16)
    for xx in interval(-7.6,15.6,3.16):
        for zz in (20.14,23.17):
            front.box(xx,-.187,zz,1.81,.394,1.81,'cream')
            front.box(xx,-.427,zz,1.492,.12,1.497,'deepglass')
            front.box(xx,-.5,zz,.067,.054,1.48,'metal')
    for dx in (-14.2,20):
        for k in range(5):fen(front,dx,k*4+2.38,1.03,1.63,split=1,trans=0,blind=False,sill=False)
    for k in range(5):
        for start,end in [(-28,-8.29),(16.82,28.8)]:
            front.box((start+end)/2,-.04,3.81+k*4.09,end-start,.16,.112,'pale')
    for s in (-1,1):
        front.box(27.82*s,-.137,12.3,.74,.37,24.63,'glass3')
        front.box(s*25.89,-.19,1.56,4.98,.42,2.33,'redshade')
    # Punched courtyards and alternating glazed circulation strips.
    for A,B,L,t in edge_pairs(gardenpat):
        panel_wall(m.localframe(*B,t+pi),L,24.48,6,'wing',t=4.26)
    def grille(x,y,L,az,sign=False):
        f=m.localframe(x,y,az)
        panel_wall(f,L,23.95,6,'lab',t=4.9)
        f.box(L*.5,-.27,11.4,L*.53,.49,19.5,'deepglass')
        for q in interval(L*.239,L*.761,2.2):f.box(q,-.82,11.5,.54,1.76,20.5,'brick')
        for k in range(5):f.box(L*.5,-.16,4.37+k*4.16,L+.1,.34,.135,'pale')
        for t in [2.,L-2.]:f.box(t,-.35,12.36,2.11,.9,24.76,'red')
        if sign:
            f.box(L*.5,-.67,23.67,28.9,.42,2.98,'redshade')
            inscription(f,L*.5,23.78,'中山大学管理学院',1.56,1.35,-.927,'white')
    grille(-17.02,28.43,57.42,pi)
    grille(-74.87,28.31,56.68,-pi/2)
    # Two-storey-deep upper beam around the second patio.
    nose=arcline(66.51,19.79,8.57,-pi/2,pi/2,19)
    top=Poly([(-19,28.4),(-17.6,27.32),(-3.95,19.04),(5,28.37),(66.51,28.37),*nose[::-1],(54.4,11.15),(51.,6.62),(46.6,1.1),(33.7,-9.34),(23.35,-12.9),(15.45,-13.4),(-14.32,-12.6),(-18.56,-18.7)])
    top=top.buffer(0).difference(Poly([(-4.6,14.18),(10.36,17.54),(44.,17.54),(35.2,6.14),(22.93,.71),(-3.3,.71)]))
    # Lake-facing bow is glazed across every storey, with a recessed public arcade below it.
    path=[(-16.9,-23.63),(-7,-24.1),(9.8,-24.28),(17.4,-23.71),(24.9,-22.01),(30.42,-18.87),(35.8,-15.47),(40.72,-10.38),(48.05,-.92),(55.21,10.92)]
    arc=resample(Line(path),1.49)
    base=Poly([*path,(66.51,11.15),(66.51,28.29),(5,28.29),(-3.92,19.41),(-17.,27)])
    base=base.buffer(0).difference(Poly([(-4.6,14.18),(10.36,17.54),(44.,17.54),(35.2,6.14),(22.93,.71),(-3.3,.71)]))
    m.prism(base,3.5,19.57,'deepglass','roof',True)
    m.prism(base.buffer(-2),.12,3.54,'glass3','roof')
    bendwall(m,arc,3.77,19.68,9,'deepglass','frame',True,.099,.095)
    for z in (4.31,8.32,12.28,16.22,19.68):
        for A,B in zip(arc,arc[1:]):m.rail(A,B,z,.54,.24,'frame',.059)
    for x0,y0 in resample(Line(path).offset_curve(1.53),6.45):
        m.cyl(x0,y0,.09,.285,3.48,'grey',14)
    deck(m,top,H-.69,'red','roof',base=19.54,par=.7)
    gardenTop=base.difference(top).buffer(-1.03)
    for p in polys(gardenTop,3):
        m.prism(p,19.7,19.94,'pale','grass')
        for t in resample(p.exterior,3.5):m.ball(*t,20.18,.48,.48,.53,'hedge',6,4)
    terrace_panels(m,top,H-.67,6.55)
    for A,B,L,t in edge_pairs(top):
        if L<3.88 or A[1]>24 or B[1]>24:continue
        f=m.localframe(*A,t)
        for q,sw in fitspan(0,L,3.79,.46):
            f.box(q,-.109,22.1,1.54,.24,1.54,'cream')
            f.box(q,-.283,22.1,1.28,.156,1.28,'deepglass')
    m.cyl(66.51,19.79,.1,8.53,24.5,'green',48)
    bendwall(m,nose,.65,22.98,6,'glass','ivory',True,.134,.37,start=2.37)
    for z in (4.46,8.09,11.89,15.58,19.3,23.):
        for A,B in zip(nose,nose[1:]):m.rail(A,B,z,.48,.29,'ivory',.12)
    grille(66.,28.38,60.68,pi,True)
    for pt in [(-4.27,18.7),(-15.,23.81)]:
        m.cyl(*pt,.21,4.85,22.9,'green',32)
        for z in range(4,24,4):m.cyl(*pt,z,5.,.27,'pale',32)
    for x0,y0,xx,yy in [(-69,-21,9,11),(-23.7,21,8,11),(58.8,20,8.72,9.12),(-67,21.64,8,8)]:
        boxhouse(m,x0,y0,24.8,xx,yy,2.61,mat='brick')
        acbank(m,x0,y0,27.71,3,.69)
    for y0 in (-21.7,21.1):acbank(m,-54.18,y0,24.95,3,.8)
    # Stepped sloping promenade and hard-stone parapet following the water's edge.
    for s,z,w0 in [(4.05,.06,5.2),(7.21,.021,1.06)]:
        pp=Line([(-68,-28.51),(-26,-28.51),(-17,-28.51),*path,(66,11.31)]).offset_curve(-s,join_style=1)
        m.prism(chain(pp,w0),-.22,z,'stonebank','square')
        if s>6:
            for u0,v0 in resample(pp,3.1):m.cyl(u0,v0,.0,.058,1.03,'rail',8)
            for A,B in zip(pp.coords[:-1],pp.coords[1:]):m.rail(A,B,1.02,.072,.082,'rail')
    m.save()
def cupola(m,x,y,z):
    # White stair tower with an open lantern, actual landmark visible left of the gate from the north.
    base=roundrect(x,y,21.43,17.33,1.89)
    m.prism(base,z,z+9.9,'ivory','roof')
    for k in (0.,.23,9.41,9.93):ledge(m,base,z+k,'pale',.34,.24)
    for u,v,L,a in edge_pairs(base):
        if L<6:continue
        f=m.localframe(*u,a,z)
        for q,w in fitspan(0,L,3.36,1.31):
            fen(f,q,4.6,1.52,3.27,frame='ivory',pane='glass3',split=2,blind=False)
            f.box(q,-.084,7.87,1.09,.21,1.04,'glass3')
    m.cyl(x,y,z+10.1,6.6,.51,'grey',12)
    m.cyl(x,y,z+10.6,5.77,.67,'ivory',12)
    m.cyl(x,y,z+11.22,5.02,.62,'pale',20)
    m.cyl(x,y,z+11.78,3.68,6.74,'glass4',24)
    for a in np.linspace(0,tau,15)[:-1]:
        xx=x+4.37*cos(a);yy=y+4.37*sin(a)
        m.cyl(xx,yy,z+11.79,.364,6.87,'ivory',10,.33)
        for dz in (11.84,18.19):m.cyl(xx,yy,z+dz,.43,.36,'cream',10)
    for dz,rr,h,mat in [(18.47,5.28,.35,'ivory'),(18.81,5.41,.22,'pale'),(19.01,4.91,.41,'ivory'),(19.41,3.96,.89,'glass3'),(20.24,4.27,.26,'pale'),(20.47,4.11,.23,'white')]:
        m.cyl(x,y,z+dz,rr,h,mat,40)
    m.cyl(x,y,z+20.71,.038,3.87,'metal',7)
def compute(D):
    m=Mesh(ZONE,'兰园5号 · 实验楼和白色塔亭',SCI)
    p=rect(91.64,422.38,173.37,464.83)
    deck(m,p,18.10,'brick','roof',par=.81)
    for A,B,L,a in edge_pairs(p):
        f=m.localframe(*A,a)
        if A[0]>170 and B[0]>170:
            f.block(L/2,-.19,.14,L,.53,17.84,'ivory')
            panel_wall(f.part(0,-.44),L,17.6,4,'flat',t=4.72)
        else:panel_wall(f,L,17.46,4,'brick',t=4.33)
    m.block(140.,422.04,9.3,66.48,.93,.62,'ivory')
    glazing(m.localframe(153,421.88),0,10.64,39.6,3.07,1.83,3.42,'green','frame',.07,.17,trans=True)
    m.block(152.79,414.58,8.95,41.3,15.82,.91,'ivory')
    m.block(152.79,414.58,.11,39.95,14.38,8.84,'glass3')
    caproof(m,lbox(152.79,414.58,41.3,15.82),9.88,'ivory','pale',.49)
    for x in interval(133.5,172.,5.43):m.cyl(x,407.44,.12,.259,8.82,'ivory',12)
    for x in interval(95,126,5.15):m.block(x,421.98,.01,.67,1.,11.48,'pale')
    m.block(89.84,443.61,.07,5.1,20.03,17.76,'white')
    for k in range(2):
        for q in range(3):fen(m.localframe(87.28,443.61,-pi*.5),(q-1)*4.7,3.2+7.31*k,1.93,4.8,split=2,frame='pale',pane='green')
    cupola(m,102.03,444.5,18.07)
    garden(m,130.,426.89,18.17,65.,6.2,1,9)
    solar(m,142.8,442.23,18.15,43.1,12.86)
    acbank(m,152,457.4,18.2,9,.97)
    acbank(m,124.1,453.,18.2,5,1.09,a=pi*.5)
    for x in (124,165.52):boxhouse(m,x,443,18.12,7.72,9.36,3.09,mat='ivory')
    # Two elevated connecting wings to the supercomputing hall.
    for xx,yy,az,w,d,h in [(185.88,440.2,0,26.38,21.69,9.91),(187.8,455.64,0,17.,5.,9.94),(187.8,424.8,0,17.,5.,9.94)]:
        p=lbox(xx,yy,w,d)
        m.prism(p,4.67,h,'pale','roof',True)
        for sx in (-1,1):glazing(m.localframe(xx,yy+d*.5*sx,pi if sx>0 else 0),0,7.43,w,3.08,1.59,3.34,'green','frame')
        for s in (-1,1):
            for u in (-1,1):m.cyl(xx+w*.33*s,yy+u*d*.36,.09,.31,4.82,'pale',9)
    garden(m,186.4,440.2,9.96,22.52,18.24,3,4)
    m.save()
    m=Mesh(ZONE,'国家超级计算广州中心 · 天河二号',SCI)
    p=D['osm'][1388144104].simplify(1.45)
    m.prism(p,4.03,23.78,'brick','roof',True)
    m.prism(p.buffer(-3.1,join_style=2),.0,4.14,'deepglass')
    caproof(m,p,23.92,'brick','roof',.49)
    for A,B,L,a in edge_pairs(p):
        f=m.localframe(*A,a);out=L>6
        if not out:continue
        pillars(f,L,4.1,max(2,round(L/6.4)),rad=.404,off=1.04)
        for j in range(4):
            z=6.47+4.44*j
            glazing(f,L/2,z,L-.36,2.53,1.62,3.14,'glass3','frame',.077,.154,trans=True,rand=False)
            f.box(L/2,-.19,z-1.68,L,.52,.59,'red')
        for x0 in interval(.46,L-.46,5.93):f.block(x0,-.21,4.02,.67,.59,16.65,'brick')
        for x0 in interval(.55,L-.55,2.72):f.box(x0,-.066,22.87,.87,.21,.8,'pale')
    f=m.localframe(240.66,381.61)
    glazing(f,0,12.7,41.32,22.76,2.06,4.21,'green','alu',.142,.341,-.76,True,False,True)
    for sx in (-1,1):
        f.block(sx*20.44,-2.03,.1,2.58,5.59,22.77,'ivory')
        f.block(sx*14.86,-2.04,.24,1.06,4.,19.96,'ivory')
    for xx in interval(-12.63,12.63,2.05):f.block(xx,-1.39,8.62,.368,1.55,11.5,'ivory')
    f.block(0,-2.04,19.23,44.6,5.79,3.77,'white')
    f.block(0,-6.45,7.18,33.9,10.87,.78,'ivory')
    for t in interval(-15.39,15.39,5.13):f.box(t,-6.43,8.09,.236,10.33,.42,'alu')
    inscription(f,0,21.25,'国家超级计算广州中心',1.57,2.15,-4.982,'ink')
    for k in range(5):f.block(0,-8-k*.52,.05,40.42,8.31,(5-k)*.14,'pale')
    garden(m,240.33,432.56,24.01,68.14,85.6,7,6)
    m.block(240.33,432.56,24.23,31.7,80.06,.13,'grass')
    m.block(240.33,432.56,24.41,12.53,72.02,.59,'glass')
    for x in interval(234.29,246.4,1.13):m.block(x,432.56,25.,.073,72.,.058,'alu')
    for yy in interval(396.56,468.56,2.51):m.block(240.33,yy,25.,12.6,.067,.091,'metal')
    for sx in (-1,1):
        for yy in (402,428.3,452.12):
            boxhouse(m,240.3+sx*31.27,yy,24.01,6.15,4.09,2.34,mat='brick')
            acbank(m,240.3+sx*24.94,yy+3.,24.01,4,.84,a=pi/2)
    m.save()
def labone(D):
    m=Mesh(ZONE,'兰园1号 · 电子与信息工程学院',SCI)
    # Rounded corners on opposite diagonals and two large open courts.
    for idx,(cx,cy,W,T) in enumerate([(125.35,519.68,82.28,55.95),(234.38,553.3,79.6,55.72)]):
        x0=cx-W/2;x1=cx+W/2;y0=cy-T/2;y1=cy+T/2
        shell=roundrect(cx,cy,W,T,11.3)
        for sx in (-1,1):
            shell=shell.union(lbox(cx+sx*(W/2-9.3),cy+sx*(T/2-8.),18.6,16.))
        patio=lbox(cx,cy,42.5 if idx==0 else 36.14,24.03)
        plate=shell.difference(patio)
        deck(m,plate,28.45,'brick','roof',par=.68)
        for z in (1.18,5.61,10.13,14.61,19.11,23.54,28.31):ledge(m,shell,z,mat='pale' if z==5.61 else 'redlight',depth=.143,h=.146)
        for A,B,L,az in edge_pairs(shell):
            f=m.localframe(*A,az)
            if L<5.9:
                for j in range(5):f.box(L/2,-.15,3.23+4.53*j,L+.016,.36,3.48,'green')
                f.box(0,-.324,11.9,.132,.193,23.1,'alu')
                for j in range(5):f.box(L/2,-.3,1.23+j*4.53,L+.053,.29,.248,'pale')
            else:
                for j in [1,4]:glazing(f,L/2,2.69+j*4.51,L-.88,3.06,1.91,3.,'glass','frame',.113,.23,-.2,True)
                for j in (0,2,3):
                    for xx,sw in fitspan(0,L,2.8,.96):fen(f,xx,2.77+j*4.51,sw*.51,3.46,frame='redshade',pane='deepglass',split=1,trans=0,blind=False,sill=False)
                for xx,sw in fitspan(0,L,2.91,.95):
                    f.box(xx,-.07,25.62,.66,.244,1.61,'redshade')
        for A,B,L,az in edge_pairs(patio):panel_wall(m.localframe(*B,az+pi),L,27.6,6,'wing',detail=0)
        terrace_panels(m,plate,28.53,9.)
        for s in (-1,1):
            boxhouse(m,cx+s*(W/2-9.9),cy+s*(T/2-6.96),28.5,14.11,8.98,3.66)
            acbank(m,cx+s*28.1,cy,28.7,7,.88,a=pi/2)
        acbank(m,cx+4.82,cy+20.8,28.74,9,.97)
        if idx==0:
            f=m.localframe(84.14,514.4,-pi/2)
            f.box(-3,-.871,14.25,31.35,1.84,27.94,'brick')
            glazing(f,-8.5,11.26,16.02,20.79,1.31,4.12,'deepglass','frame',.112,.16,-1.89)
            for i in (-14,-9,-4):
                f.block(i,-3.4,.13,1.42,2.04,8.69,'red')
                f.cyl(i,-3.4,8.82,.509,11.72,'cream',15)
            for j in (.39,9.21,20.86):
                f.block(-8.5,-3.53,j,19.19,6.7,.49,'pale')
            f.block(-8.5,-3.53,21.21,19.19,6.7,3.12,'red')
            inscription(f,6.5,17.69,'电子与信息工程学院',1.245,1.26,-1.863,'ink',True)
            for k in range(6):
                for t in (11.3,13.1):
                    fen(f,t,2.92+4.48*k,1.63,3.39,frame='red',pane='glass',split=2,sill=False,y=-1.8)
    p=Poly([(159.48,515.22),(172.,515.22),(194.93,524.78),(202.13,524.78),(202.13,543.71),(158.71,543.71)])
    deck(m,p,13.04,'pale',base=6.02,par=.47)
    for A,B,L,az in edge_pairs(p):
        if L>10:glazing(m.localframe(*A,az),L/2,9.8,L-1.05,3.52,1.59,3.2,'glass','frame',.082,.22,trans=True)
    garden(m,180.48,532.,13.08,23.46,13.2,2,4)
    m.save()
def biosci(D):
    m=Mesh(ZONE,'兰园2、3号 · 生命科学与光电材料实验楼',SCI)
    for idx,(cx,cy,w,d,ang,h,n) in enumerate([(358.8,524.41,81.55,60.04,0.,30.1,6),(412.93,437.92,81.44,51.69,math.radians(60.26),36.1,7)]):
        p=lbox(cx,cy,w,d,ang)
        court=lbox(cx,cy,w-39,d-33,ang)
        plate=p.difference(court)
        deck(m,plate,h-.67,'red','roofgray')
        for A,B,L,a in edge_pairs(plate):
            f=m.localframe(*A,a)
            panel_wall(f,L,h-1.29,n,'labred',t=4.81,detail=0)
            f.box(L/2,-.29,h-1.35,L,.79,.47,'red')
            if L>45:
                f.block(L*.5,-1.,.18,L*.31,2.34,11.84,'red')
                glazing(f,L*.5,5.7,L*.26,10.82,1.92,5.41,'green','frame',.17,.31,-2.29,True)
                f.block(L*.5,-2.22,8.22,L*.35,5.65,.51,'ivory')
                for q in [-1,1]:f.block(L*.5+q*L*.15,-3.22,.08,.87,1.11,8.19,'pale')
        for s in (-1,1):
            x,y=tr((s*(w*.5-8.12),s*(d*.5-6.65)),ang,cx,cy)
            boxhouse(m,x,y,h-.66,11.3,9.21,4.47,ang)
            x,y=tr((0,s*(d*.5-7.3)),ang,cx,cy)
            acbank(m,x,y,h-.66,17,1.16,ang)
            x,y=tr((-s*(w*.5-8.3),0),ang,cx,cy)
            solar(m,x,y,h-.61,24.84,12.25,ang+pi/2)
        terrace_panels(m,plate,h-.63,10.)
    p=Poly([(329.,491.),(388.5,490.),(405.,478.),(383.,429.),(358.,444.)])
    generic(m,p,12.75,3,'red','flat',det=0)
    m.save()
    m=Mesh(ZONE,'兰园4号 · 实验动物中心',SCI)
    p=D['real'][4].simplify(.66)
    generic(m,p,15.54,3,'brick','clinic',t=4.44,terrace=.46)
    for A,B,L,az in edge_pairs(p):
        if L>20:
            f=m.localframe(*A,az)
            f.box(L*.5,-.36,3.09,L,.96,.31,'cream')
            f.box(L*.5,-.16,11.86,L,.53,.14,'ivory')
    for u,v in [(322,338),(335,371),(380,352),(347,320)]:
        if p.buffer(4).contains(Point(u,v)):acbank(m,u,v,15.67,3,.87,.52)
    m.save()
if __name__=='__main__':
    reset(ZONE);data=site();business(data);compute(data);labone(data);biosci(data)
