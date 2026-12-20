"""Academic spine. Five linked classroom bars, administrative courts and chemistry block."""
from buildingkit import *
from ground import site
ZONE='study';TEACH='10  公共教学楼';AD='11  行政会议中心';CHEM='12  化学与材料'
def teaching(D):
    for j,(cy,X,dx) in enumerate([(276.5,162,11.35),(234.1,158,12.45),(191.7,154,12.7),(149.0,146,12.4),(103.8,145,12.28)]):
        n='ABCDE'[j];m=Mesh(ZONE,n+' 座 · 课室与连廊',TEACH)
        h=22.9;L=X-91;cx=(91+X)*.5
        # White concrete blades, north-facing classrooms.
        m.block(cx,cy,.14,L,dx,h-.25,'ivory')
        m.block(cx,cy,.05,L+.4,dx+.38,.48,'grey')
        caproof(m,rect(91,cy-dx/2,X,cy+dx/2),h,'white','roof',.67,.216,'white')
        f=m.localframe(X,cy+dx/2,pi)
        count=round(L/4.8)
        for q,(x,w) in enumerate(fitspan(0,L,L/count,.36)):
            f.box(x,-.074,11.47,w-.33,.22,21.51,'glass3')
            for k in range(5):
                z=2.31+k*4.49
                fen(f,x,z+.13,w-.55,3.35,th=.085,frame='frame',pane=r.choice(['glass','glass2','deepglass','glass4']),split=3,y=-.17,sill=False)
                f.box(x,-.31,z+1.987,w-.21,.36,.53,'alu')
                if q%3!=1:
                    for t in range(4):f.box(x,-.50,z+1.12-.319*t,w-.34,.37,.093,'alu')
                if q%3==1 and k!=0:f.box(x,-.33,z-1.77,w-.4,.27,.37,'deepglass')
            f.box(x-w*.5,-.44,11.59,.555,1.08,22.45,'ivory')
        f.box(L-.3,-.45,11.59,.51,1.12,22.46,'ivory')
        f.box(L*.5,-.49,22.21,L,1.14,1.42,'white')
        # Shaded galleries on the south facade.
        f=m.localframe(91,cy-dx*.5)
        for k in range(5):
            z=.48+k*4.46
            f.block(L*.5,-.77,z-.39,L,1.96,.48,'ivory')
            f.block(L*.5,-.026,z+.08,L,.14,3.79,'glass3' if k else 'glass')
            for i,(x,w) in enumerate(fitspan(0,L,6.2)):
                if k:
                    f.block(x,-1.62,z,w,.26,1.1,'pale')
                    f.block(x,-1.62,z+1.10,w,.32,.136,'alu')
                    # Aluminium safety glazing fitted to corridor bays in summer 2026.
                    if j in (1,3,4):glazing(f,x,z+2.49,w-.22,2.41,1.45,2.5,'glass3','metal',.05,.09,-1.12)
                f.block(x,-.119,z+.24,w*.66,.22,3.23,r.choice(WIN))
                for s in (-1,1):f.block(x+s*w*.21,-.29,z+.19,.067,.12,3.38,'metal')
        for x in interval(.11,L-.11,6.17):
            f.box(x,-1.59,11.53,.43,.59,22.59,'ivory')
        f.box(L*.5,-.75,22.33,L,2.01,.98,'ivory')
        # Stair towers with white caps and narrow vertical glazed edges.
        for side,(x,w,d) in enumerate([(85.9,11.32,17.39),(X+3.57,7.3,14.44)]):
            p=lbox(x,cy,w,d);deck(m,p,24.38,'ivory','roofgray',par=.65)
            boxhouse(m,x,cy+.6,24.39,w-1.15,d-3.04,3.42,mat='ivory',vent=False)
            if not side:
                solar(m,x,cy+.65,28.04,w-2.47,d-5.02,pi*.5)
                m.block(x-w*.5-.04,cy,.12,.46,d-1.53,22.86,'redlight')
                m.block(x-w*.5-.33,cy,.2,.09,.86,22.73,'ivory')
                for dy in (-1,1):
                    m.block(x-w*.5-.1,cy+dy*(d/2-.88),.09,.68,1.07,22.97,'ivory')
                    m.block(x-w*.5-.31,cy+dy*(d*.5-1.72),.16,.28,.98,22.69,'glass')
            for k in range(5):
                z=2.42+k*4.48
                fen(m.localframe(x,cy+d/2,pi),0,z,w-.98,1.08,split=4,frame='metal',blind=False,sill=False,trans=0)
                for t in (-1,1):fen(m.localframe(x,cy-d/2),w*.214*t,z,w*.37,2.17,split=2,sill=False)
            if side:
                for k in range(5):
                    for x0 in [3,0,-3]:fen(m.localframe(x+w*.5,cy,pi/2),x0,2.43+k*4.45,1.22,2.58,split=1,frame='frame',sill=False)
        # Rooftop solar/AC plant.
        solar(m,cx,cy+.12,23.03,L-7.15,7.52)
        for t in (-1,1):acbank(m,cx+t*L*.26,cy+dx*.5-1.18,22.97,6,.77)
        for xx in (cx-L*.43,cx+L*.43):m.block(xx,cy,23.54,.13,dx-.4,.076,'metal')
        if j<4:
            cy2=[234.1,191.7,149.,103.8][j]
            yy=(cy+cy2)*.5;gap=(cy-cy2)-15.2
            # Enclosed cross-links, bridge toward the lower lecture hall.
            for xx,high,width in [(84.4,22.78,5.0),(X+.5 if j==0 else X-2.,12.94,3.89)]:
                floors=5 if high>16 else 3
                p=lbox(xx,yy,width,gap)
                m.prism(p,4.28,high-.117,'frame','roof',True)
                caproof(m,p,high,'white','roofgray',.69)
                for sx in (-1,1):
                    f=m.localframe(xx+sx*width*.5,yy,sx*pi*.5)
                    for k in range(1,floors):
                        z=4.47*k
                        f.block(0,-.269,z-.21,gap,.62,1.38,'ivory')
                        glazing(f,0,z+2.67,gap,2.88,1.51,2.9,'glass3','alu',.063,.12,-.17,True,False,False)
                    for x0 in interval(-gap/2,gap/2,6.3):f.block(x0,-.12,.18,.49,.52,high-.13,'ivory')
            qy=[254.6,211.1,168.7,125.3][j]
            generic(m,lbox(75.7,qy,14.38,14.71),13.05,3,'ivory','small',t=2.85,terrace=.48)
            acbank(m,79,qy,13.15,3,.73,a=pi*.5)
            ex=[175.6,179.5,171.3,159.3][j];ey=[243.2,199.8,157.4,114.4][j];ew=[23,28,27,21.5][j]
            p=rect(ex-ew/2,ey-8.63,ex+ew/2-1.,ey+8.63).union(Point(ex+ew/2-6.1,ey).buffer(8.7,quad_segs=10))
            generic(m,p,10.32,2,'ivory','flat',t=3.22,terrace=.49)
            for k in range(2):
                coords=arcline(ex+ew/2-6.1,ey,8.78,-.913,.913,10)
                bendwall(m,coords,k*4.9+1.3,k*4.9+3.64,1,'green','alu')
            m.block(X-3.,qy,3.28,7.6,11.78,6.64,'pale')
        m.save()
def administration(D):
    # The red frame, pierced western wall and rounded glass lobby are independent floor plates.
    m=Mesh(ZONE,'行政楼 A 座 · 北院',AD)
    p=rect(-112.15,227.6,-63.55,274.8)
    patio=rect(-102.82,239.65,-76.32,263.4)
    p=p.difference(patio)
    deck(m,p,21.9,'brick','roofgray',par=.83)
    for x in (-69.26,-107.6):
        dy=19.18 if x>-90 else 13.32
        tower=lbox(x,269.44,10.2,13.86)
        deck(m,tower,24.25,'red','roofgray',par=.42)
        fn=m.localframe(x,276.37,pi)
        fn.box(0,-.16,12.05,2.09,.38,18.4,'white')
        glazing(fn,0,12.03,1.73,18.43,2.,1.48,'deepglass','frame',.046,.12,-.37)
        for z in (3.03,21.1):
            fn.box(0,-.24,z,4.03,.49,3.16,'ivory')
            fn.box(0,-.52,z,3.56,.12,2.7,'glass')
    north=m.localframe(-88.27,274.8,pi)
    panel_wall(north.part(-14.32,0),28.67,17.16,4,'brick',t=3.59,detail=1)
    for x in interval(-12.8,12.8,3.2):
        north.box(x,-.14,19.96,1.03,.35,1.04,'pale');north.box(x,-.341,19.96,.72,.068,.71,'deepglass')
    for xx,yy,L,az in [(-63.55,228,34,pi*.5),(-112.15,263.3,33.8,-pi*.5),(-104,227.6,30.5,0),(-102.82,240.1,22.6,pi*.5),(-76.32,263.3,22.7,-pi*.5),(-102.8,263.4,26.4,0),(-76.4,239.65,26.4,pi)]:
        f=m.localframe(xx,yy,az)
        panel_wall(f,L,17.25,4,'labred',t=3.61)
        for x,w in fitspan(0,L,3.66,.95):fen(f,x,20.05,1.14,1.01,split=1,frame='pale',sill=False,blind=False,trans=0)
    m.block(-119.5,235.68,.16,20.,9.26,21.72,'brick')
    f=m.localframe(-129.5,235.7,-pi/2);glazing(f,0,11.2,6.15,16.04,1.59,3.85,'glass','frame',trans=True)
    for y in (231.05,240.31):
        panel_wall(m.localframe(-119.5,y,pi if y>232 else 0).part(-8,0),16,18.53,4,'brick',t=3.61)
    caproof(m,lbox(-119.5,235.68,20.,9.26),21.9,'brick')
    for x,y,w,d,a in [(-69.6,245.5,32.,9.54,pi/2),(-103.7,233.7,47,8.44,0)]:
        solar(m,x,y,21.99,w,d,a)
    acbank(m,-86,233.,22,4,.91)
    ladder(m,-78,274.89,0,21.7,pi)
    m.save()
    m=Mesh(ZONE,'行政楼 B 座 · 弧形玻璃幕墙',AD)
    # Quarter-circle lake elevation with horizontal metal brise-soleil.
    center=(-75.25,184.05);R=39.6
    coords=arcline(*center,R,pi,1.5*pi,39)
    shell=Poly([*coords,(-63.4,144.45),(-63.4,184.05)])
    m.prism(shell,.04,13.68,'green','roofgray')
    bendwall(m,coords,.41,13.56,4,'green','frame',True,.108,.146,start=1.84)
    for z in np.arange(.84,13.56,.83):
        coords1=arcline(*center,R+.37,pi,1.5*pi,39)
        for A,B in zip(coords1,coords1[1:]):m.rail(A,B,z,.55,.12,'alu',.064)
    for a in np.linspace(pi,1.5*pi,24):
        m.cyl(center[0]+cos(a)*(R+.64),center[1]+sin(a)*(R+.64),.11,.072,13.87,'frame',6)
    for rr in np.arange(15.,40.,5.6):
        cs=arcline(*center,rr,pi,pi*1.5,26)
        for A,B in zip(cs,cs[1:]):m.rail(A,B,13.719,.153,.035,'pale',.048)
    for a in np.linspace(pi,pi*1.5,10):
        m.rail((center[0]+14*cos(a),center[1]+14*sin(a)),(center[0]+R*cos(a),center[1]+R*sin(a)),13.734,.119,.041,'pale')
    for a in (3.3,3.82,4.21,4.56):
        ac(m,center[0]+31*cos(a),center[1]+31*sin(a),13.75,a,.82,False)
    p=rect(-129.3,183.95,-65.1,197.51)
    deck(m,p,24.06,'brick',par=.73)
    p2=rect(-75.4,144.45,-63.2,187.2)
    deck(m,p2,24.06,'brick',par=.73)
    # Cylindrical inner junction.
    arc=arcline(-81.62,177.69,7.55,-pi,pi/2,32)
    m.cyl(-81.62,177.69,.09,7.54,23.9,'glass',44)
    bendwall(m,arc,.33,23.8,14,'green','alu',True,.08,.2)
    for z in (20.46,22.61,23.91):m.cyl(-81.62,177.69,z,7.83,.77,'brick',42)
    m.cyl(-81.62,177.69,24.68,7.91,.17,'pale',44)
    # Southern square windows, clerestory slots and the 'keyhole' corner stair light.
    f=m.localframe(-69.3,144.45)
    f.box(0,-.139,12.1,2.21,.39,19.24,'ivory')
    glazing(f,0,12.1,1.7,19.05,1.9,1.146,'glass','frame',.069,.12,-.31)
    for z in (2.92,21.1):
        f.box(0,-.22,z,4.41,.49,3.4,'ivory');f.box(0,-.497,z,3.96,.133,3.,'deepglass')
    west=m.localframe(-129.3,183.95)
    glazing(west,14.,10.26,13.4,15.67,1.7,3.87,'green','frame',.096,.26,trans=True)
    for x in interval(24.,43.,5.05):fen(west,x,16.2,3.72,3.5,split=3,frame='frame')
    for x in interval(5.2,43.5,4.5):fen(west,x,21.11,3.54,1.22,split=3,frame='frame',sill=False,trans=0)
    for x,y,L,a in [(-63.2,145.,38.8,pi/2),(-129.3,197.51,13.56,-pi/2),(-92.9,197.51,35.2,pi)]:
        f=m.localframe(x,y,a);panel_wall(f,L,18.51,4,'labred',t=3.57)
        for xx,w in fitspan(0,L,4.04,1.2):fen(f,xx,21.6,w*.69,.86,split=2,trans=0,sill=False)
    solar(m,-69.3,164.7,24.12,36.45,9.66,pi/2)
    solar(m,-101.15,190.73,24.12,52.43,10.54)
    # Stoa spanning both wings; freestanding colonnade, suspended top beam, atrium skylight.
    m.block(-76.69,212.03,18.31,26.36,30.94,5.21,'brick')
    m.block(-76.69,212.03,18.12,26.61,31.6,.36,'white')
    for yy in interval(201.47,222.08,6.89):
        m.cyl(-64.32,yy,.11,.59,18.12,'white',16)
        m.cyl(-64.32,yy,.04,.84,.64,'grey',16)
        m.cyl(-64.32,yy,17.62,.64,.52,'pale',16,.94)
    m.block(-90.32,212.03,.01,4.21,28.3,17.05,'red')
    glazing(m.localframe(-88.16,212.03,pi/2),0,8.53,26,16.81,1.49,4.22,'green','metal',trans=True)
    m.block(-78.,212.03,23.51,17.16,22.24,.22,'roof')
    m.block(-78.,212.03,23.75,12.16,16.24,.27,'glass2')
    for x in interval(-84,-72,1.6):m.block(x,212.03,23.99,.094,16.43,.14,'alu')
    for yy in interval(204.03,220.03,2):m.block(-78,yy,23.99,12.17,.09,.14,'alu')
    m.block(-101.86,212.63,16.61,3.18,30.91,5.49,'brick')
    for yy in (199.2,225.4):m.block(-102,yy,.08,3.45,2.15,16.6,'brick')
    m.save()
def chemistry(D):
    # West elevation faces towards the five teaching bars. Two internal courtyards.
    X,Y,W,T,a=oriented(D['real'][10])
    m=Mesh(ZONE,'化材楼 · 筱园一号',CHEM,origin=(X,Y,0),angle=a)
    H=46.45
    p=rect(-116.46,-33.2,116.46,33.12).difference(sh.union_all([lbox(-73.25,-.24,57.8,32.9),lbox(73.25,-.24,57.8,32.9)]))
    deck(m,p,H-.89,'brick','roofgray',par=.89)
    f=m.localframe(0,33.12,pi)
    # Twin long wings, a base screen of vertical fins below six white frames.
    for s in (-1,1):
        u=72.34*s;L=69.34
        ff=f.part(u,0)
        glazing(ff,0,8.24,L+7.4,15.95,1.72,3.98,'glass3','frame',.105,.21,-.08,True)
        for dx in interval(-L/2-3.,L/2+3.,2.28):
            ff.box(dx,-.98,7.93,.98,2.09,15.89,'red')
            ff.box(dx,-2.11,7.9,.078,.089,15.7,'pale')
        ff.box(0,-.86,15.66,L+6.9,2.54,.74,'ivory')
        ff.box(0,-.19,28.52,L,.49,25.1,'ivory')
        for dx,w in fitspan(-L/2,L/2,L/7):
            for k in range(6):
                z=17.91+k*4.19
                ff.box(dx,-.51,z,w-.62,.38,3.01,'dark')
                glazing(ff,dx,z+.19,w-1.27,2.37,1.53,2.3,'glass','frame',.087,.14,-.74,True,False,True)
                for j in range(2):
                    ff.box(dx,-1.07,z+1.31-j*.25,w-1.19,.6,.093,'alu')
                ff.box(dx,-1.13,z-1.42,w-.49,1.55,.27,'ivory')
            ff.box(dx-w/2,-1.,28.42,.72,1.94,25.42,'pale')
        ff.box(L/2,-1.,28.42,.72,1.94,25.42,'pale')
        for dx in interval(-L*.5+.84,L*.5-.84,1.08):
            ff.box(dx,-.137,43.01,.5,.32,2.82,'redshade')
        for x0 in (33.5*s,111.04*s):
            for step in (-1.15,1.15):
                for k in range(10):
                    f.box(x0+step,-.06,2.3+4.36*k,.81,.19,3.81,'deepglass')
                    f.box(x0+step+.49,-.164,2.27+4.36*k,.31,.58,4.31,'redlight')
        # East face.
        fe=m.localframe(72.5*s,-33.2)
        panel_wall(fe.part(-36.4,0),72.8,44.23,10,'labred',t=4.14)
        for x in interval(-32,32,8.):fe.box(x,-.44,22.17,.53,1.19,44.21,'red')
    # Projecting tall entrance loggia and deeply recessed screen.
    f.box(0,-.68,22.6,60.8,1.37,45.29,'red')
    glazing(f,0,21.7,45.,41.41,1.48,4.22,'deepglass','frame',.093,.14,-1.54,True)
    for t in interval(-18.2,18.2,3.63):
        f.box(t,-3.2,29.3,1.84,3.35,26.32,'red')
    for s in (-1,1):f.box(s*25.64,-3.24,22.89,6.01,6.28,45.48,'brick')
    f.box(0,-3.1,43.67,51.7,6.5,3.84,'brick')
    f.box(0,-6.52,45.68,57.6,.37,.32,'cream')
    f.box(0,-4.44,15.28,45.8,7.91,1.33,'pale')
    for dx in interval(-19.6,19.6,6.56):
        for side in (-.61,.61):f.box(dx+side,-4.38,7.23,.83,3.11,14.76,'red')
    for j in range(8):f.block(0,-6.-j*.66,.05,43,-j*.016+5.62,(8-j)*.159,'pale')
    # End walls with vertical red shafts and horizontal strips.
    for s in (-1,1):
        fe=m.localframe(116.46*s,0,s*pi/2)
        for x,w in fitspan(-29.1,29.1,7.13):
            for k in range(10):
                z=2.47+4.31*k
                fe.box(x,-.13,z,w-1.75,.31,2.68,'glass')
                fe.box(x,-.43,z-1.39,w-1.05,1.05,.26,'alu')
                for j in range(4):fe.box(x-w*.34+j*w*.22,-.35,z,.095,.13,2.63,'frame')
            fe.box(x-w/2,-.37,22.44,.47,1.05,44.22,'red')
        fe.box(0,-.78,6.99,36.25,1.61,13.84,'ivory')
        for x in interval(-16.52,16.52,1.83):
            for k in range(3):fe.box(x,-1.61,2.73+4.1*k,.95,.19,3.15,'deepglass')
        for k in range(3):fe.box(0,-.148,.77+k*.88,66.6,.53,.32,'pale')
        cx=s*73.25
        for yy in (-16.68,16.20):
            f2=m.localframe(cx,yy,0 if yy>0 else pi)
            panel_wall(f2.part(-28.85,0),57.7,45.,10,'flat',detail=0)
        for xx in (-28.9,28.9):panel_wall(m.localframe(cx+xx,0,-pi*.5 if xx>0 else pi*.5).part(-16.4,0),32.8,44.96,10,'lab',detail=0)
        for yy in (-25.7,25.7):
            acbank(m,cx,yy,45.57,22,1.2)
            for dx in interval(-39,39,5.62):m.block(cx+dx,yy,45.58,.83,8.16,.76,'grey')
            m.block(cx,yy-2.84,45.61,81,.42,.52,'metal')
            m.block(cx,yy+2.84,45.61,81,.42,.52,'metal')
        for dx in (-33.31,33.31):
            boxhouse(m,cx+dx,8,45.58,7.83,14.64,3.24,mat='redshade')
            acbank(m,cx+dx,-7.36,45.56,6,1.23,a=pi*.5)
    fe=m.localframe(-34,-33.2)
    panel_wall(fe,68,44.28,10,'grid',detail=0)
    solar(m,0,1.04,45.62,48.6,39.2)
    for x in (-32,32):
        for y in (-26,26):boxhouse(m,x,y,45.61,8.26,9.12,4.05)
    for x in interval(-31,31,4.3):
        m.block(x,27,45.64,.47,10.1,1.31,'red')
    m.save()
if __name__=='__main__':
    reset(ZONE);D=site();teaching(D);administration(D);chemistry(D)
