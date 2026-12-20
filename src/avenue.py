"""North entrance pavilions, hand-laid forecourts, boulevard and the two ring crossings."""
from buildingkit import *
from ground import site
ZONE='entry';GATE='08  北门 · 牌坊广场';LIB='09  图书馆 · 前坪与亲水平台'
def lantern(f,x,y,z,r0):
    f.cyl(x,y,z,r0*.24,.121,'blackmetal',8,r0*.57)
    f.cyl(x,y,z+.113,r0*.48,r0*1.66,'sunlit',6,r0*.94)
    f.cyl(x,y,z+.112+r0*1.62,r0*1.27,r0*.44,'blackmetal',6,r0*.43)
    f.ball(x,y,z+.121+r0*2.16,r0*.179,r0*.179,r0*.277,'blackmetal',8,4)
    for t in np.linspace(0,tau,6,endpoint=False):
        a,b=cos(t)*r0,sin(t)*r0
        f.tube((x+a*.43,y+b*.43,z+.08),(x+a*.941,y+b*.941,z+.113+r0*1.68),.019,'blackmetal',5)
def vintage(m,x,y,h=4.43,ornate=True):
    m.cyl(x,y,.065,.219,.27,'blackmetal',12,.17)
    m.cyl(x,y,.32,.151,.65,'blackmetal',12,.103)
    m.cyl(x,y,.92,.081,h-.89,'blackmetal',10,.057)
    f=m.localframe(x,y,0,h)
    for z in (-.58,-.25,.04):f.cyl(0,0,z,.121,.093,'blackmetal',10)
    lantern(f,0,0,.11,.26 if ornate else .216)
    if not ornate:return
    for j in range(4):
        ff=f.part(0,0,j*pi*.5)
        for seq in [[(0,-.51),(.32,-.62),(.53,-.51),(.652,-.294)],[(0,-.21),(.22,-.11),(.374,-.31),(.661,-.4)]]:
            for A,B in zip(seq,seq[1:]):ff.tube((A[0],0,A[1]),(B[0],0,B[1]),.031,'blackmetal',6)
        lantern(ff,.652,0,-.354,.223)
def guardroof(m,x,y,z,w=8.7,d=7.1):
    """Hipped-gable upturned green ceramic roof. Walkable passage beneath."""
    f=m.localframe(x,y,0,z)
    f.block(0,0,0,w-1.93,d-1.74,.51,'redshade')
    f.block(0,0,.46,w-1.52,d-1.42,.188,'pale')
    f.block(0,0,.61,w-1.18,d-1.18,.114,'red')
    def pt(s,t,q):
        # q = 0 ridge, q = 1 eaves.
        edge=w/2-1.47*max(0,1-q*2.1)
        x0=t*edge;y0=s*d*.5*q
        z0=.97+1.78*(1-q)**1.45+.49*abs(t)**4.5*q**3.2+.13*abs(t)**4.6
        return (x0,y0,z0)
    for s in (-1,1):
        for j in range(12):
            a=j/12;b=(j+1)/12
            for q in range(22):
                t=-1+q/11;u=t+1/11
                f.face([pt(s,t,a),pt(s,u,a),pt(s,u,b),pt(s,t,b)],'tealroof',flip=s<0)
        for t in np.linspace(-1,1,46):
            for u in range(7):
                A=pt(s,t,u/7);B=pt(s,t,(u+1)/7)
                f.tube(A,B,.059,'tealroof',6)
            A=pt(s,t,1.)
            f.tube(A,(A[0],A[1]+s*.141,A[2]-.026),.068,'leaf_264836',8,cap=True)
        for q in range(30):
            A=pt(s,-1+q/15,1);B=pt(s,-1+(q+1)/15,1)
            f.tube((A[0],A[1],A[2]-.094),(B[0],B[1],B[2]-.094),.127,'cream',6)
        # Stepped gable with white verge.
        gable=w/2-1.48
        f.face([(s*gable,-2.32,.828),(s*gable,2.32,.828),(s*gable,0,2.78)],'brick')
        for sy in (-1,1):
            f.tube((s*(gable+.03),0,2.82),(s*(gable+.03),sy*2.27,1.193),.104,'white',7)
        for j in range(12):
            a=j/12;b=(j+1)/12
            topx=s*(w/2-1.47);bottomx=s*w/2
            def side(u,t):
                return (mix(topx,bottomx,u),d*.5*t*(.48+.52*u),.94+.64*(1-u)**1.3+.573*abs(t)**4)
            f.face([side(a,-1),side(a,1),side(b,1),side(b,-1)],'tealroof',flip=s>0)
            for t in np.linspace(-1,1,23):f.tube(side(a,t),side(b,t),.056,'tealroof',6)
        for sy in (-1,1):
            for q in range(7):
                A=pt(sy,s,.43+.57*q/7);B=pt(sy,s,.43+.57*(q+1)/7)
                f.tube(A,B,.136,'pale',7)
            xx=s*w*.5
            f.tube((xx,sy*d*.5,1.58),(xx+s*.39,sy*(d*.5+.24),2.02),.142,'cream',8,.073)
    f.tube((-w/2+1.38,0,2.84),(w/2-1.38,0,2.84),.169,'tealroof',12)
    for s in (-1,1):f.tube((s*(w/2-1.42),0,2.84),(s*(w/2-.93),0,3.09),.166,'pale',9,.091)
def gatehouses():
    for s,tag in [(-1,'西'),(1,'东')]:
        m=Mesh(ZONE,'北门'+tag+'侧 · 绿瓦门岗与门禁',GATE)
        cx=s*33.32;cy=488.32
        m.block(s*35.58,488.19,.001,12.72,19.54,.092,'square')
        guardroof(m,cx,cy,4.68)
        for xx in (-2.68,2.68):
            for yy in (-1.92,1.92):
                f=m.localframe(cx+xx,cy+yy,0)
                f.block(0,0,.097,.96,.96,.623,'ashlar')
                f.block(0,0,.713,1.02,1.02,.167,'limestone')
                f.block(0,0,.88,.751,.751,3.8,'red')
                f.block(0,0,4.45,.9,.9,.211,'cream')
                f.block(0,0,4.624,1.03,1.03,.19,'redshade')
        for sy in (-1,1):
            m.block(cx,cy+sy*1.91,4.17,6.1,.78,.71,'red')
            m.block(cx,cy+sy*1.91,4.06,6.44,.829,.131,'ivory')
            f=m.localframe(cx,cy+sy*2.31,pi if sy>0 else 0)
            f.box(0,-.042,4.588,4.72,.139,.61,'green')
            inscription(f,0,4.58,'中山大学',.34,1.67,-.141,'cream')
        pavilion(m,s*38.43,488.29,.136,4.26,5.31,3.43,1,0,'red','glass')
        m.block(s*38.43,488.29,3.78,5.42,6.12,.35,'tealroof')
        m.block(s*38.43,488.29,4.09,4.91,5.98,.156,'tealroof')
        # Stainless steel pedestrian gates.
        for i in range(5):
            xx=cx+(i-2)*.974
            m.block(xx,cy,.11,.245,1.98,.916,'metal')
            m.block(xx,cy,1.03,.234,1.95,.081,'blackmetal')
            for sy in (-1,1):
                m.cyl(xx,cy+sy*.65,1.109,.038,.52,'metal',7)
                m.box(xx,cy+sy*.65,1.59,.184,.094,.309,'blackmetal')
                m.box(xx,cy+sy*.702,1.587,.131,.031,.193,'green')
            if i!=4:m.box(xx+.29,cy,.75,.37,.065,.532,'cool')
        for xx in [20.02,24.52,28.41]:
            x=s*xx
            m.block(x,cy-.1,.05,.313,.43,1.229,'orange')
            m.block(x,cy-.1,1.264,.33,.49,.109,'dark')
            m.cyl(x,cy+.39,.01,.037,2.14,'metal',8)
            m.box(x,cy+.39,2.071,.24,.472,.187,'white')
            m.box(x,cy+.642,2.072,.193,.062,.135,'ink')
        for xx in (22.16,26.59):
            m.box(s*xx,cy-.23,1.08,4.06,.091,.129,'white')
            for x0 in interval(-1.84,1.84,.62):m.box(s*xx+x0,cy-.238,1.082,.282,.112,.138,'signal')
        for xx in (19.65,29.01):
            for y0 in interval(483.23,493.53,1.57):
                m.cyl(xx*s,y0,.076,.078,.77,'blackmetal',9)
                for z in (.48,.71):m.cyl(xx*s,y0,z,.081,.065,'yellow',9)
        # Northern balustrade. Plinths leave a clear break beside the centre lawn.
        for xx in [7.29,12.79,18.43]:
            m.block(xx*s,498.36,.05,.63,.61,1.29,'ashlar')
            m.block(xx*s,498.36,1.34,.73,.71,.168,'pale')
            m.ball(xx*s,498.36,1.595,.185,.185,.195,'pale')
        for xx in interval(7.57,18.31,.227):m.block(xx*s,498.35,.11,.044,.072,1.19,'metal')
        for z in (.21,1.13,1.27):m.box(12.95*s,498.35,z,11.89,.079,.077,'rail')
        vintage(m,18.71*s,477.24,4.43);vintage(m,18.71*s,493.74,4.43)
        m.save()
def sidewalks():
    m=Mesh(ZONE,'北门石广场 · 花箱与灰麻嵌条',GATE)
    m.block(0,487.37,.012,38.19,24.14,.031,'square')
    for y in interval(477.54,497.57,6.74):m.block(0,y,.044,38.09,.868,.009,'taupe')
    for x in interval(-18.08,18.08,6.031):
        m.block(x,487.04,.046,.892,22.38,.009,'taupe')
        for y in interval(477.54,497.57,6.74):m.block(x,y,.055,.97,.97,.008,'dark')
    for s in (-1,1):
        for y in (480,485.4,490.8,496.1):
            m.cyl(s*18.63,y,.053,.489,.31,'ashlar',16,.68)
            m.cyl(s*18.63,y,.344,.731,.102,'ivory',16)
            m.cyl(s*18.63,y,.449,.64,.03,'soil',16)
        m.block(s*23.92,392.6,.02,4.77,78.62,.069,'walk')
        for y in np.arange(356.47,427.,8.1):
            m.block(s*25.25,y+4.32,.092,1.48,7.86,.485,'redshade')
            m.block(s*25.25,y+4.32,.54,1.58,7.94,.11,'pale')
            m.block(s*25.25,y+4.32,.655,1.36,7.56,.066,'soil')
        for y in interval(355.06,432.,2.32):m.cyl(26.31*s,y,.08,.051,.99,'rail',6)
        for z in (.31,.67,1.08):m.box(26.31*s,393.53,z,.1,77.1,.084,'rail')
        for y in interval(357.16,429.,17.92):vintage(m,22.14*s,y,4.16,False)
        for y in interval(94.,335.1,23.09):
            if min(abs(y-n) for n in (212,249,283))<6:continue
            vintage(m,s*21.95,y+(14.74 if s<0 and 160<y<174 else 6.51 if s<0 and 189<y<197 else 0),3.74,False)
        for x in (10.61,21.56,29.14):m.block(s*x,429.78,.066,.124,1.31,.144,'pale')
    m.save()
    # Bands and borders in the sandstone and granite paving, preserving the shallow mirror pools.
    m=Mesh(ZONE,'琥珀石广场 · 拼花与水洗面收边',LIB)
    p=rect(-67.4,65.02,67.4,87.76).union(rect(-21.28,54.68,21.28,65.12)).union(rect(-11.62,53.98,11.62,66.2))
    p=p.union(rect(-111.61,66.6,-60.,85.1)).union(rect(61.,74.,85.,79.6))
    m.prism(p,.012,.049,'plaza')
    for A,B,L,a in edge_pairs(p):
        if L>4:m.rail(A,B,.059,.28,.012,'line')
    def trim(seg):
        for width,z,k in [(1.16,.055,'line'),(.719,.059,'taupe'),(.448,.062,'line')]:
            m.slab(chain(seg,width).intersection(p),z,k)
    for s in (-1,1):
        for i in (7.65,13.93,20.42,33.07,46.03,58.25):
            trim(Line([(s*i,55.2),(s*i,88.2)]))
        for j in range(3):
            vintage(m,s*(29.+j*14.9),65.12,4.31,False)
        vintage(m,s*20.64,55.42,4.06,False)
    for y in (60.15,66.5,75.28,85.37):trim(Line([(-112.,y),(86.,y)]))
    for x in (-97,-85,-73):trim(Line([(x,66.6),(x,85.1)]))
    for x in (-58.25,-46.,-33.,-20.42,-13.93,-7.65,7.65,13.93,20.42,33.,46.,58.25):
        for y in (66.51,75.29,85.37):
            m.block(x,y,.063,.714,.71,.009,'taupe')
            m.block(x,y,.075,.386,.39,.009,'pale')
    for x in (-75.,73.):
        for yy in (75.52,80.61):
            for k in range(4):m.block(x+k*.436,yy,.125,.36,.59,.117,'pale')
    m.save()
def tunnel(D):
    m=Mesh(ZONE,'中环东路 · 教学区与生活区地下通道','23A  通勤与市政道路')
    # Ground and hardscape cutouts are generated by ground.py at both mouths.
    route=[(-383,-430,0.07),(-383.4,-455,-1.93),(-383.83,-464.1,-2.68),(-382.2,-480.3,-4.07),(-373.7,-496.23,-5.41),(-322.7,-549.8,-5.41),(-308.5,-569.59,-3.93),(-301.42,-585.31,-2.69),(-290.25,-609.8,-.63),(-284.9,-616.1,.059)]
    def linepos(i):
        x1,y1,_=route[max(0,i-1)];x2,y2,_=route[min(len(route)-1,i+1)]
        return atan2(y2-y1,x2-x1)
    def p(i,v,z=0):
        x,y,h=route[i];a=linepos(i)
        return (x-sin(a)*v,y+cos(a)*v,h+z)
    def surface(i,v0,h0,v1,h1,s):
        m.face([p(i,v0,h0),p(i+1,v0,h0),p(i+1,v1,h1),p(i,v1,h1)],s)
    for i in range(len(route)-1):
        surface(i,-5.16,0,5.16,0,'asphalt')
        surface(i,-.107,.035,.107,.035,'yellow')
        covered=i==4
        if covered:
            surface(i,-7.2,4.69,7.2,4.69,'grey')
            for j in range(9):
                A=p(i,-4.,4.48);B=p(i+1,-4.,4.48)
                m.box(*[mix(x,y,(j+.5)/9) for x,y in zip(A,B)],1.8,.26,.11,'sunlit',-.819)
        for s in (-1,1):
            surface(i,s*5.16,.0,s*5.16,.187,'curb')
            surface(i,s*5.16,.187,s*7.2,.187,'square')
            surface(i,s*4.92,.036,s*4.8,.036,'paint')
            surface(i,s*7.15,-.2,s*7.15,4.6 if covered else .39,'stonebank')
            a0=p(i,s*7.16,.08);a1=p(i+1,s*7.16,.08)
            m.face([a0,a1,(*a1[:2],.51),(*a0[:2],.51)],'concrete')
            m.rail(a0,a1,.46,.41,.29,'pale')
            if not covered:
                for z in (.79,1.24):m.rail(a0,a1,z,.065,.069,'rail')
                for xy in resample(Line([a0[:2],a1[:2]]),2.57):m.cyl(*xy,.49,.047,.78,'rail',6)
    for t in (4,5):
        m.rail(p(t,-7.44),p(t,7.44),.01,1.08,1.34,'concrete')
        m.rail(p(t,-7.57),p(t,7.57),.69,1.22,.12,'edge')
        f=m.localframe(*route[t][:2],.753 if t==4 else .753+pi)
        for x in range(-7,8):
            f.box(x,0,1.24,.11,.11,.959,'rail')
            f.box(x,-.56,.264,.45,.162,.31,'yellow',.25)
        f.box(0,0,1.75,15.,.16,.104,'rail')
    m.save()
if __name__=='__main__':
    reset(ZONE);gatehouses();sidewalks();tunnel(site())
