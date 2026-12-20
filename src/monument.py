"""Fixed bronze monument, carved stone terrace and flag platform on the campus axis.
The monument is a static part of the site, modelled in the round from its silhouettes.
"""
from buildingkit import *
ZONE='plinth'
GROUP='07  逸仙大道 · 纪念广场'
Y=249.1
P='limestone';Q='ashlar';R='granite';B='bronze';D='oxide';C='patina'
def course(m,x,y,z,w,d,h,s,lip=.0):
    m.block(x,y,z,w,d,h,s)
    if lip:m.block(x,y,z+h-.022,w+.02,d+.02,.026,lip)
def terrace():
    m=Mesh(ZONE,'01 四向石阶、栏板与基座',GROUP,origin=(0,Y,0))
    footprint=rect(-8.5,-9.2,8.5,9.2).union(rect(-10.5,-7.5,10.5,7.5))
    m.prism(footprint,0.,.153,'edge',P)
    for k in range(-12,13):
        y=k*.72
        for j in range(-9,10):
            x=j*1.11+(k%2)*.555
            if abs(x)<3 and abs(y)<3:continue
            if (abs(x)<7.96 or abs(y)<7.18) and abs(x)<10.02:
                m.block(x,y,.15,1.098,.709,.016,r.choice([P,P,P,Q,'pave','square']))
    m.rim(footprint,.165,.109,.014,'line')
    for x in (-8.1,8.1):
        for y in (-9.58,9.58):
            m.cyl(x,y,.062,.169,.272,'blackmetal',8)
            m.tube((x,y,.243),(x*.986,y*.987,.319),.172,'rail',12,.184,True,True)
            m.tube((x*.985,y*.986,.326),(x*.984,y*.985,.332),.156,'ivory',12,cap=True)
    for t in (-1,1):m.block(t*16.38,0,.121,13.84,1.56,.046,Q)
    for z,w,h,mat in [(.16,6.75,.14,Q),(.3,6.57,.122,P),(.422,6.45,.093,R),(.515,6.21,.68,Q),(1.195,6.42,.102,P),(1.297,6.57,.12,Q),(1.417,6.65,.111,P)]:
        m.block(0,0,z,w,w,h,mat)
    top=1.528
    for a in (0,pi/2,pi,1.5*pi):
        f=m.localframe(0,0,a)
        for j in range(9):
            d=(j+.5)*.333+3.0
            f.block(0,-d,.158,2.45,.356,(9-j)*.1523,Q if j%3 else P)
            f.block(0,-d-.166,.161+(9-j)*.1523-.059,2.47,.047,.057,P)
        def post(x,y,z,k=1.0):
            for dz,w,h,c in [(0,.309,.083,R),(.083,.293,.121,P),(.204,.247,.79,Q),(.993,.307,.082,P),(1.075,.269,.052,R),(1.127,.288,.088,P),(1.215,.231,.05,Q)]:
                f.block(x,y,z+dz*k,w*k,w*k,h*k,c)
            for ang in range(4):
                f2=f.part(x,y,ang*pi/2,z)
                f2.box(0,-.124*k,.59*k,.14*k,.02*k,.615*k,P)
                f2.box(0,-.138*k,.59*k,.085*k,.016*k,.535*k,Q)
                f2.box(0,-.148*k,.606*k,.023*k,.013*k,.352*k,P)
            f.ball(x,y,z+1.24*k,.162*k,.162*k,.161*k,P,12,7)
            f.cyl(x,y,z+1.365*k,.087*k,.078*k,P,9,.025*k)
        for sign in (-1,1):
            x=sign*1.348
            post(x,-5.91,.16,.88);post(x,-4.61,.812,.845);post(x,-3.04,top)
            f.block(x,-4.45,.16,.29,2.98,.12,Q)
            f.face([(x-.149,-5.93,.277),(x-.149,-3.03,.277),(x-.149,-3.03,top),(x-.149,-5.93,.38)],Q)
            f.face([(x+.149,-3.03,.277),(x+.149,-5.93,.277),(x+.149,-5.93,.38),(x+.149,-3.03,top)],Q)
            for off,wid in [(.115,.163),(.364,.077),(.759,.062),(.875,.095)]:
                f.tube((x,-5.925,.214+off),(x,-3.04,top+off),wid,P,6)
            for tt in (.18,.26,.63,.78):
                f.block(x,-5.925+tt*2.885,.28+tt*1.317,.123,.123,.75,Q)
            # Decorative interlaced diamonds and paired lozenges on the stone balustrade.
            for px,py in [(1.35,3.035),(3.03,3.035)]:
                if px>3:post(px*sign,-py,top)
            f.box(sign*2.18,-3.035,top+.16,1.53,.18,.24,Q)
            f.box(sign*2.18,-3.035,top+.902,1.53,.23,.174,P)
            f.box(sign*2.18,-3.035,top+.282,1.56,.233,.082,P)
            for xx in (1.72,2.21,2.68):
                f.cyl(sign*xx,-3.035,top+.31,.105,.55,Q,8,.081)
                f.cyl(sign*xx,-3.035,top+.715,.085,.119,P,8,.147)
                f.cyl(sign*xx,-3.035,top+.294,.154,.111,P,8,.095)
            for j in range(5):
                shift=sign*(1.632+.32*j)
                pts=[(shift,-3.12,top-.83),(shift+.13,-3.12,top-.657),(shift,-3.12,top-.484),(shift-.13,-3.12,top-.657),(shift,-3.12,top-.83)]
                for u,v in zip(pts,pts[1:]):f.tube(u,v,.023,P,5)
        f.block(0,-3.11,top-.043,2.44,.39,.064,P)
    # Stepped stone pedestal.
    for z,w,d,h,mat in [(0,1.79,1.8,.104,R),(.104,1.65,1.66,.121,P),(.225,1.5,1.52,.074,Q),(.299,1.42,1.45,.098,P),(.397,1.26,1.25,1.26,Q),(1.657,1.386,1.378,.074,P),(1.731,1.493,1.5,.097,Q),(1.828,1.625,1.62,.188,R),(2.016,1.437,1.448,.132,P),(2.148,1.28,1.28,.091,Q),(2.239,.87,.867,.084,B)]:
        m.block(0,0,top+z,w,d,h,mat)
    for a in (0,pi/2,pi,1.5*pi):
        f=m.localframe(0,0,a,top)
        for side in (-1,1):
            f.block(.553*side,-.634,.457,.049,.029,1.14,P)
        for z in (.45,1.59):f.box(0,-.64,z,1.07,.05,.047,P)
        for x in interval(-.64,.64,.087):
            f.ball(x,-.688,1.764,.05,.064,.065,P,7,4)
    # Engraved appearance on the narrow frontal recess.
    inscription(m.localframe(0,0,pi,top),0,1.035,'孫中山先生',.155,1.29,-.645,'sand_796a56',True)
    m.save()
    return top+2.312
def cast(base):
    m=Mesh(ZONE,'02 孙中山先生铜像 · 朝北',GROUP,origin=(0,Y,base))
    # Anatomical model described in 1.8 metre units, scaled to the larger-than-life casting.
    def loft(sections,mat=B,N=28,flutes=0,power=1.0):
        vs=[];fs=[]
        for j,row in enumerate(sections):
            z,x,y,rx,ry=row[:5];angle=row[5] if len(row)>5 else 0
            for i in range(N):
                a=tau*i/N
                k=1.+flutes*(.6*sin(11*a+.8*z)+.42*sin(7*a+1.5*z)+.13*sin(19*a-.3*z))
                u=math.copysign(abs(cos(a))**power,cos(a))*rx*k
                v=math.copysign(abs(sin(a))**power,sin(a))*ry*k
                vs.append((x+u*cos(angle)-v*sin(angle),y+u*sin(angle)+v*cos(angle),z))
        for j in range(len(sections)-1):
            for i in range(N):
                a=j*N+i;b=j*N+(i+1)%N;fs.append((a,b,b+N,a+N))
        m.emit(vs,fs,mat,True)
        m.face(vs[:N],mat,flip=True);m.face(vs[-N:],mat)
    for side in (-1,1):
        x=.085*side;off=.072 if side==1 else -.055
        loft([(0,x,off+.033,.058,.149),(.021,x,off+.033,.062,.147),(.042,x,off+.037,.062,.143),(.058,x,off+.021,.058,.132),(.096,x,off-.014,.052,.072),(.143,x,off-.022,.053,.063)],D,23,power=.75)
        loft([(.09,x,off-.014,.076,.086),(.11,x,off+.001,.081,.09),(.13,x,off-.013,.072,.084),(.224,x,off-.011,.072,.082),(.386,x,off+.002,.069,.079),(.457,x,off+.011,.075,.079),(.519,x,off+.014,.073,.082),(.545,x,off+.006,.071,.085),(.61,x,off*.72,.077,.086),(.767,x,off*.51,.087,.109),(.949,x,.0,.094,.118)],B,31,.033)
        m.tube((x,off+.071,.122),(x,off+.099,.487),.0048,C,5)
    loft([(.573,0,-.018,.227,.168),(.592,0,-.018,.229,.169),(.751,0,-.004,.214,.152),(.891,.0,0,.198,.142),(1.002,0,0,.192,.126),(1.116,0,-.004,.173,.118),(1.19,0,-.01,.176,.124),(1.29,.0,-.006,.208,.142),(1.387,0,-.002,.23,.14),(1.449,0,-.006,.219,.111),(1.496,0,-.014,.14,.093),(1.509,0,0,.088,.079)],B,52,.023,.90)
    # The shallow lapel relief follows the folds in the metal casting.
    for side in (-1,1):
        def raised(row):
            return [(x*side,y,z) for x,y,z in row]
        path=raised([(.072,.087,1.503),(.113,.104,1.428),(.084,.142,1.399),(.134,.126,1.373),(.029,.148,1.191)])
        inner=raised([(.029,.103,1.487),(.041,.131,1.428),(.045,.143,1.397),(.041,.15,1.364),(.029,.15,1.191)])
        for a,b,c,d in zip(path,path[1:],inner,inner[1:]):
            m.face([a,b,d,c],C,flip=side<0)
            m.tube(a,b,.0041,B,7)
        m.tube((side*.114,.109,.975),(side*.18,.072,.961),.008,D,6)
        m.tube((side*.112,.108,.988),(side*.183,.076,.969),.009,C,6)
        for j in range(5):
            u=.064+j*.023
            def dart(z,r,d):return (side*u*(1.04-z*.115),d*sqrt(1.-(u/r)**2)+.003,z)
            P=[dart(z,r,d) for z,r,d in ((.585,.227,.153),(.703,.219,.154),(.877,.201,.143),(.957,.19,.131))]
            for A,Q in zip(P,P[1:]):m.tube(A,Q,.0033,B,5,.003)
    seam=[(.018,.156,.579),(.017,.159,.76),(.016,.147,.893),(.015,.13,1.003),(.014,.12,1.113),(.014,.13,1.198)]
    for a,q in zip(seam,seam[1:]):m.tube(a,q,.0048,C,6)
    for y,z in ((.132,1.20),(.12,1.119),(.126,1.038),(.141,.958),(.147,.881)):
        m.ball(.022,y,z,.0093,.0077,.009,C,10,6)
    m.cyl(0,0,1.466,.068,.14,B,26,.061)
    m.cyl(0,-.001,1.474,.083,.047,C,30,.077)
    m.ball(0,.092,1.465,.023,.018,.037,C)
    # The coat sleeve silhouette and open arm are fixed parts of the bronze.
    def sleeve(pts):
        for (a,ra),(b,rb) in zip(pts,pts[1:]):
            m.tube(a,b,ra,B,15,rb)
            m.ball(*a,ra*1.03,ra*1.03,ra*1.07,B,15,9)
    sleeve([((-.214,0,1.379),.071),((-.264,-.015,1.30),.067),((-.319,-.008,1.21),.064),((-.318,.027,1.168),.06),((-.287,.071,1.104),.053),((-.222,.081,1.033),.046)])
    m.tube((-.234,.08,1.055),(-.209,.077,1.016),.049,C,15,.042,True,True)
    m.ball(-.199,.079,1.002,.042,.042,.064,B,16,10)
    for i in range(4):m.ball(-.2+.009*i,.105,.99-.011*i,.015,.011,.023,C,8,6)
    sleeve([((.211,0,1.38),.074),((.27,.042,1.325),.069),((.322,.081,1.239),.061),((.351,.119,1.195),.057),((.381,.204,1.156),.052),((.408,.288,1.119),.046)])
    m.tube((.405,.279,1.126),(.418,.307,1.108),.049,C,15,.046,True,True)
    m.tube((.416,.301,1.109),(.424,.335,1.106),.036,B,12,.035)
    m.ball(.427,.358,1.105,.043,.055,.021,B,15,8)
    for i in range(4):
        q=(.404+.015*i,.381,1.105)
        m.tube(q,(q[0]+.006,.439-.004*abs(i-1.5),1.087),.011,B,7,.007)
    m.tube((.401,.346,1.111),(.376,.388,1.097),.013,C,8,.008)
    # Facial planes and hair mass; profile intentionally restrained at campus scale.
    loft([(1.535,.002,.049,.036,.04),(1.548,.002,.033,.056,.072),(1.568,0,.023,.073,.082),(1.621,0,.022,.085,.087),(1.664,0,.019,.086,.093),(1.699,0,.015,.086,.097),(1.742,0,.009,.08,.091),(1.771,0,.008,.067,.077),(1.792,0,.009,.032,.054),(1.797,0,.009,.017,.032)],B,35,.006)
    m.ball(0,-.016,1.694,.09,.083,.114,D,27,15)
    for side in (-1,1):
        m.ball(.084*side,.008,1.629,.016,.022,.033,B,10,7)
        m.ball(.087*side,.015,1.631,.012,.019,.024,C,10,7)
        m.ball(.036*side,.103,1.654,.028,.009,.007,D,12,6)
        m.tube((.012*side,.114,1.671),(.056*side,.092,1.665),.008,C,9,.007)
        m.tube((.003*side,.113,1.608),(.046*side,.103,1.596),.0085,D,9,.006)
        m.tube((.085*side,.004,1.67),(.072*side,.029,1.742),.012,D,8,.021)
        for i in range(7):
            m.tube((.067*side,.03,1.739-i*.004),(.079*side,-.037,1.709-i*.005),.0043,B,6)
    m.tube((0,.107,1.672),(0,.13,1.626),.0098,B,11,.0136)
    m.ball(0,.121,1.62,.021,.015,.011,C,11,6)
    m.ball(0,.105,1.582,.032,.008,.005,D,14,5)
    m.v=(np.asarray(m.v,dtype='f4')*1.441).tolist()
    m.save()
def star(m,f,u,v,radius,angle,func):
    seq=[f.pt(*func(u,v))]
    for i in range(10):
        a=angle+tau*i/10;s=radius*(.382 if i%2 else 1)
        seq.append(f.pt(*func(u+cos(a)*s,v+sin(a)*s)))
    m.emit(seq,[(0,1+j,1+(j+1)%10) for j in range(10)],'#ffe051')
def poles():
    m=Mesh(ZONE,'03 三旗杆与升旗台',GROUP,origin=(.1,216.68,0))
    for j in range(3):m.block(0,1.22,.12,7.23-.24*j,3.49-.39*j,.13*(j+1),[Q,P,R][j])
    for j in (-1,0,1):
        x=j*2.76;H=19.4 if j==0 else 18.3
        m.cyl(x,.86,.47,.207,.4,'grey',20,.137)
        m.cyl(x,.86,.87,.102,H-.87,'alu',20,.046)
        m.ball(x,.86,H+.021,.093,.096,.103,'brass',14,8)
        m.tube((x+.088,.816,.81),(x+.064,.818,H-.14),.009,'white',5)
        f=m.localframe(x,.86,2.49+.068*j,H-.29)
        sz=2.45 if j==0 else 1.91
        def cloth(u,v,offset=0):
            t=u/sz
            return (.067+u*.92,.124*t*sin(10*t+2*v+.45*j)+.064*sin(6*t+v)*t+offset,v-.45*t**1.31+.115*t*cos(9*t+v-.27*j))
        for k in range(24):
            for l in range(9):
                pts=[cloth(sz*(k+a)/24,-(l+b)*sz/13.5) for a,b in [(0,0),(0,1),(1,1),(1,0)]]
                f.face(pts,'flag' if j==0 else ('white' if j==1 else '#407263'))
        if j==0:
            for s in (-1,1):
                for xx,yy,rad,angle in [(5,5,3,pi*.5),(10,2,1,atan2(-3,-5)),(12,4,1,atan2(-1,-7)),(12,7,1,atan2(2,-7)),(10,9,1,atan2(4,-5))]:
                    star(m,f,xx*sz/30,-yy*sz/30,rad*sz/30,angle,lambda u,v:cloth(u,v,.012*s))
        else:
            for s in (-1,1):
                for rad,mat in [(.28,'#336650' if j==1 else 'white'),(.244,'white' if j==1 else '#336650'),(.195,'#336650' if j==1 else 'white')]:
                    f.face([cloth(sz*.5+rad*cos(t),-sz/3+rad*sin(t),s*(.023-.045*rad)) for t in np.arange(0,2*pi,.19)],mat)
    m.save()
if __name__=='__main__':
    reset(ZONE);cast(terrace());poles()
