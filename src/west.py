"""Valley facing college buildings, studios, laboratories and the crest tower."""
from buildingkit import *
from ground import site
ZONE='west'
ZH='15  谷河 · 学院楼'
LAB='16  樱园与筱园 · 实验楼'
RING='17  樱园4号 · 校徽塔与环廊'
def outline(D,num):
    return D['osm'][num].simplify(.55)
def rooftop(m,p,h,solars=False):
    # Exposed ducts, fan arrays and exhaust pipes follow each irregular wing.
    q=p.buffer(-1.86,join_style=2)
    for A,B,L,a in edge_pairs(q):
        if L<19:continue
        f=m.localframe(*A,a,h)
        if solars and L>25 and r.random()<.65:
            solar(m,*f.xy(L*.49,1.97),h+.029,L*.77,3.92,a)
        else:
            f.block(L/2,.46,.014,L*.83,.33,.252,'alu')
            f.block(L/2,.95,.018,L*.84,.1,.153,'metal')
        if r.random()<.7:
            n=r.randint(2,5);acbank(m,*f.xy(L*.28,1.25),h+.01,n,.89,a)
        if r.random()<.56:
            for j in range(3):
                x=L*.71+j*1.42;t=r.uniform(1.47,2.91)
                f.cyl(x,.6,.01,.209,t,'metal',8)
                f.cyl(x,.6,t-.11,.249,.12,'alu',9)
                f.cyl(x,.6,t+.014,.156,.023,'dark',8)
def bridges(m,p,h,n,style='red'):
    # Suspended galleries, with the ground floor left open.
    for j in range(1,n+1):
        z=j*h/n
        m.prism(p,z-.31,z,style,'roof' if j==n else 'pale',True)
        if j==n:continue
        for A,B,L,a in edge_pairs(p):
            if L<4.:continue
            f=m.localframe(*A,a,z)
            f.box(L/2,-.075,.46,L,.236,.93,'pale')
            f.box(L/2,-.124,1.04,L,.089,.078,'rail')
            for u in interval(.13,L-.13,5.142):f.block(u,.19,.0,.48,.58,h/n,style)
    for A,B,L,a in edge_pairs(p):
        if L<10:continue
        for u in interval(.69,L-.69,6.17):m.localframe(*A,a).cyl(u,.36,.05,.33,h/n,'grey',10)
def colleges(D):
    for idx,number in enumerate([1388507281,1388507282,1388507283,1388507284]):
        m=Mesh(ZONE,'北学院楼 '+('ABCD'[idx])+' 座',ZH)
        p=outline(D,number)
        H=17.66;generic(m,p,H,4,'red','lab',t=3.88,terrace=.49)
        for A,B,L,a in edge_pairs(p):
            if L<7.5:continue
            f=m.localframe(*A,a)
            for t in interval(.36,L-.36,4.21):
                f.block(t,-.45,1.11,.41,.95,15.74,'brick')
            f.box(L/2,-.31,16.68,L,.85,.29,'pale')
            f.box(L/2,-.23,1.14,L,.63,.37,'pale')
        coords=[(-225.3,195.,.19),(-249.5,154.,-.89),(-311.,129.,.12),(-335.2,88.,-.89)][idx]
        bx,by,ang=coords
        boxhouse(m,bx,by,H+.025,10.18,9.4,3.21,ang,'brick')
        rooftop(m,p,H,False)
        if idx in (1,3):
            x,y=[(-267.46,163.3),(-352.7,98.2)][idx//2]
            m.cyl(x,y,14.5,7.42,7.06,'green',33)
            bendwall(m,arcline(x,y,7.48,0,2*pi,26),14.61,21.37,2,'glass','ivory',True,.245,.28,1.17)
            for z in (14.,17.98,21.53):m.cyl(x,y,z,7.92,.44,'ivory',38)
            m.cyl(x,y,22.02,7.35,.14,'roofgray',32)
        m.save()
    m=Mesh(ZONE,'北学院楼 · 临水连廊',ZH)
    bridges(m,outline(D,1388507285),17.73,4)
    m.save()
    for i,k in enumerate([1388478342,1388478340,1388478339]):
        H=[21.33,17.47,17.47][i]
        p=outline(D,k)
        m=Mesh(ZONE,'南学院楼 '+('ABC'[i])+' 座',ZH)
        generic(m,p,H,5,'brick','wing',t=3.82,terrace=.52)
        # White upper storeys above red brick walls and articulated end stair towers.
        for A,B,L,a in edge_pairs(p):
            if L<4.38:continue
            f=m.localframe(*A,a)
            f.box(L/2,-.34,H-2.02,L+.18,.78,3.61,'ivory')
            glazing(f,L/2,H-2.17,L-.94,2.46,1.38,2.46,'glass3','alu',.069,.102,-.761,True,rand=True)
            f.box(L*.5,-.37,H-.41,L+.51,1.18,.39,'white')
            f.box(L*.5,-.39,H-3.85,L+.3,1.08,.31,'pale')
            if L>15:
                for x in interval(.4,L-.4,6.3):f.box(x,-.4,H*.41,.29,.78,H*.804,'brick')
        for x0,y0,ang in [[(-188.4,13.6,.665),(-142.,-.24,0)],[(-233.,-21.,.665),(-165.,-40.3,0)],[(-277.9,-56.3,.665),(-210.3,-76.1,0)]][i]:
            f=m.localframe(x0,y0,ang)
            f.block(0,0,.07,11.47,13.02,H+2.79,'brick')
            for s in (-1,1):
                for k0 in range(5):
                    fen(f.part(0,s*6.52,pi if s>0 else 0),0,2.53+k0*(H/5),6.05,2.36,pane='glass',split=4,frame='alu')
                f.block(4.17*s,0,.17,.68,13.61,H+.53,'ivory')
            f.block(0.,0,H+.25,11.62,13.14,2.5,'ivory')
            for xx in interval(-5.9,5.93,1.69):f.block(xx,0,H+2.88,.55,14.67,.37,'alu')
            f.block(0,0,H+2.8,11.5,13.04,.03,'slate')
        rooftop(m,p,H+.1)
        m.save()
    m=Mesh(ZONE,'南学院楼 · 联通架空层',ZH)
    for k in [1388478314,1388478315,1388478337,1388478338]:bridges(m,outline(D,k),17.59,5,'ivory')
    p=outline(D,1388478341)
    generic(m,p,11.7,2,'brick','glazed',t=4.4,terrace=.51)
    solar(m,-107,12.2,11.86,24.5,11.44)
    m.save()
def science(D):
    for j,(k,H,N,name) in enumerate([
        (1388507280,29.05,6,'环境科学与工程大楼'),
        (1388507278,24.15,5,'北实验楼 A 座'),
        (1388507275,24.15,5,'北实验楼 B 座'),
        (1388507276,24.15,5,'北实验楼 C 座'),
        (1388478306,24.15,5,'南实验楼 A 座'),
        (1388478307,24.15,5,'南实验楼 B 座'),
        (1388478308,24.15,5,'南实验楼 C 座'),
        (1388478313,19.55,4,'传播与设计学院教学楼')]):
        p=outline(D,k)
        m=Mesh(ZONE,name,LAB)
        h=H-.69
        generic(m,p,h,N,'red' if j!=7 else 'brick','lab' if j!=7 else 'wing',t=4.02,terrace=.61,det=0)
        for A,B,L,a in edge_pairs(p):
            f=m.localframe(*A,a)
            if L>12:
                f.box(L*.5,-.19,h-1.33,L,.21,.57,'redlight')
                f.box(L*.5,-.43,h-.62,L+.13,.99,.3,'pale')
                for j0,(xx,w0) in enumerate(fitspan(0,L,6.75)):
                    f.box(xx-w0/2,-.38,h*.48,.38,.91,h*.96,'red')
                    if j0%3==0:
                        f.box(xx,-.21,h*.52,w0*.59,.62,h*.93,'pale')
                        for k0 in range(N):
                            z=(k0+.54)*h/N
                            fen(f,xx,z,w0*.48,h/N*.64,frame='alu',split=3,blind=False,y=-.57)
                if j>=4:
                    f.box(L*.5,-.23,h*.83,L*.57,.59,3.07,'dark')
                    glazing(f,L*.5,h*.83,L*.55,2.31,1.67,3.,'glass','frame',.086,.14,-.57,True)
                elif j:
                    for x in interval(1.36,L-1.38,12.55):
                        f.cyl(x,-.25,.11,.133,h+.14,'metal',7)
                        for z in range(2,int(h),4):f.box(x,-.24,z,.35,.45,.073,'grey')
            elif L>6.68:
                for s in (-1,1):f.block(L/2+L*.282*s,-.76,.31,.43,1.72,h-.3,'ivory')
        if j!=7:
            rooftop(m,p,h,j>3)
            for q in polys(p.buffer(-4.8,join_style=2),38):
                c=q.representative_point();boxhouse(m,c.x,c.y,h+.1,7.6,5.4,2.67,mat='redshade')
            if j>3:
                x,y,a=[(-392.,-166.6,.668),(-445.7,-208.,.668),(-499.1,-249.,.668)][j-4]
                # Laboratory penthouses align with the valley, topped by collectors.
                aa=a+pi*.5
                pl=lbox(x,y,31.2,11.47,aa)
                m.prism(pl,h-1.9,h+2.94,'brick','roof',True)
                solar(m,x,y,h+2.94,28.14,9.44,aa)
        else:
            m.cyl(-326.4,-97.4,.03,10.77,h+.63,'green',32)
            bendwall(m,arcline(-326.4,-97.4,10.81,0.,tau,34),1.24,h+.2,4,'glass','alu',True,.21,.29,1.29)
            m.cyl(-326.4,-97.4,h+.62,11,.57,'pale',34)
            solar(m,-302,-123.8,h+.1,23.09,10.1,-.896)
            acbank(m,-308.1,-121.,h+.1,4,1.01,.67)
        m.save()
    m=Mesh(ZONE,'实验楼 · 风雨连廊',LAB)
    for k in [1388507274,1388507277,1388507279,1388478304,1388478305]:
        bridges(m,outline(D,k),23.04,5)
    m.save()
def badge(name,x,y,z,a,diameter):
    # The white header mark is mapped to a circular medal in the Blender shader.
    b=Mesh(ZONE,name,RING,(x,y,z),a)
    b.face([(diameter*.5*cos(t),0.,diameter*.5*sin(t)) for t in np.linspace(0,tau,72,endpoint=False)],'seal')
    b.save()
def tower(D):
    # The photographic 'clock face' is actually a circular university seal.
    x=-605.63;y=-239.87;a=math.radians(-51.75)
    for j,(k,name) in enumerate([(1388478303,'A'),(1388478302,'B'),(1388478301,'C')]):
        m=Mesh(ZONE,'樱园4号 · '+name+' 座',RING)
        p=outline(D,k)
        generic(m,p,23.59,5,'brick','wing',t=4.05,det=0)
        for A,B,L,t in edge_pairs(p):
            if L<6.:continue
            f=m.localframe(*A,t)
            f.box(L*.5,-.33,20.41,L,.79,5.6,'ivory')
            glazing(f,L*.5,20.78,L-1.38,3.5,2.2,3.64,'glass3','alu',.097,.15,-.78,True)
            f.box(L*.5,-.4,23.4,L+.32,1.91,.35,'cream')
            if L>12.86:
                for u in interval(.7,L-.7,6.01):
                    f.box(u,-.71,12.11,.36,1.44,22.4,'brick' if u>L*.27 else 'white')
                    f.box(u,-.8,24.31,.33,1.87,1.5,'brick')
        rooftop(m,p,23.62,True)
        if j==0:boxhouse(m,-679,-226.27,23.66,14.43,9.41,3.2)
        if j==2:boxhouse(m,-677.3,-324.1,23.66,14.14,9.8,3.01)
        m.save()
    m=Mesh(ZONE,'扇形院落与环廊',RING)
    cx=-566.61;cy=-279.68
    lo=pi-.819;hi=pi+.823
    arc=arcline(cx,cy,51.9,lo,hi,45);back=arcline(cx,cy,57.11,lo,hi,45)
    p=Poly(arc+back[::-1])
    m.prism(p,3.71,22.02,'glass3','roof',True)
    for j in range(5):
        m.prism(p.buffer(.24),3.62+j*4.52,4.14+j*4.52,'ivory','pale',True)
    bendwall(m,arc[::-1],3.9,21.7,4,'glass3','alu',True,.19,.196,1.61)
    for t in np.linspace(lo,hi,17):
        xx=cx+51.28*cos(t);yy=cy+51.28*sin(t)
        m.cyl(xx,yy,.06,.4,22.83,'ivory',12,.432)
        m.cyl(xx,yy,.25,.59,.64,'redshade',12)
    for offs in (51.51,56.96):
        coords=arcline(cx,cy,offs,lo,hi,38)
        for A,A1 in zip(coords[:-1],coords[1:]):
            for z in (22.72,23.39):m.rail(A,A1,z,.071,.091,'rail')
            m.cyl(*A,22.19,.04,1.27,'rail',6)
    fore=Poly([*arcline(cx,cy,50.75,lo,hi,44),*arcline(cx,cy,9.78,hi,lo,44)])
    m.prism(fore,.01,.17,'pale','square')
    m.prism(circle(cx,cy,10.16),0,.17,'walk','square')
    for rr in [9.67,11.71,19.83,35.71,49.08]:
        curve=arcline(cx,cy,rr,lo,hi,42)
        m.slab(chain(curve,.32),.18,'taupe')
    for s in (-1,1):
        for t in (.273,.623):
            bed=Poly(arcline(cx,cy,48.61,pi+t*s-.078,pi+t*s+.078,12)+arcline(cx,cy,15.05,pi+t*s+.078,pi+t*s-.078,12))
            m.prism(bed,.165,.48,'edge','hedge');m.rim(bed,.46,.163,.11,'pale')
            for rr in interval(21.8,44.52,6.36):m.ball(cx+rr*cos(pi+t*s),cy+rr*sin(pi+t*s),.97,1.21,1.12,1.04,'leaf_557428',10,6)
    m.save()
    m=Mesh(ZONE,'校徽塔 · 红砖塔身、校名与格栅冠顶',RING,(x,y,0),a)
    m.block(0,0,.05,10.14,10.14,34.56,'red')
    for z in [1.,4.6,9.1,13.65,18.3,22.91,27.43]:
        m.block(0,0,z,10.31,10.31,.227,'cream')
    for j in range(4):
        f=m.localframe(0,0,j*pi*.5)
        f.box(0,-5.137,14.05,2.53,.335,26.56,'ivory')
        f.box(0,-5.349,14.,1.93,.19,26.48,'redshade')
        for k in range(6):
            fen(f,0,2.48+4.52*k,1.74,3.12,y=-5.43,frame='alu',pane='glass3',split=2,blind=False,sill=False)
        f.box(0,-5.14,35.2,8.62,.53,5.13,'green')
        glazing(f,0,35.1,8.41,5.04,1.12,2.,'glass3','metal',.123,.17,-5.46)
        for s in (-1,1):
            f.block(4.64*s,-4.77,30.2,1.25,1.36,10.99,'brick')
        if j in (0,2):
            f.box(0,-5.684,35.19,5.21,.29,5.2,'cream')
            f.tube((0,-5.91,35.19),(0,-5.65,35.19),2.54,'frame',60,cap=True)
            f.tube((0,-5.95,35.19),(0,-5.9,35.19),2.49,'white',60,cap=True)
            ax,ay=tr((0,-5.98),a+j*pi*.5,x,y)
            badge('樱园 · 校徽 '+str(j),ax,ay,35.19,a+j*pi*.5,4.83)
            inscription(f,0,31.39,'中山大学',1.324,1.37,-5.291,'ink')
            inscription(f,0,30.09,'SUN YAT-SEN UNIVERSITY',.412,.861,-5.285,'ink')
    m.block(0,0,37.71,9.64,9.64,.46,'pale')
    m.block(0,0,41.09,10.75,10.75,.78,'red')
    m.block(0,0,41.81,10.91,10.91,.153,'grey')
    for z,rr,h in [(38.09,3.84,3.02),(41.87,3.91,3.3),(45.16,2.84,2.59)]:
        m.cyl(0,0,z,rr,h,'deepglass',40)
        for t in np.linspace(0,tau,32,endpoint=False):m.cyl(rr*cos(t),rr*sin(t),z,.059,h,'metal',6)
        for j in range(3):m.cyl(0,0,z+(h/3)*(j+1)-.053,rr+.081,.073,'alu',40)
    m.cyl(0,0,47.74,2.921,.094,'pale',40)
    m.save()
if __name__=='__main__':
    reset(ZONE);d=site();colleges(d);science(d);tower(d)
