"""Compact repeated stride cycles for the students visible at street level.
The changing poses are built from hip, foot, elbow and shoulder positions.
Walk positions and pace share the same step length to keep the stationary foot planted.
"""
from meshkit import *
from sequence import SHOTS,FPS
ZONE='walkers';GROUP='32  动态 · 步行与校园生活'
FILE=BASE/'build/maps/gaits.npz'
def person(idx,time):
    m=Mesh(ZONE,'步行者 '+str(idx),GROUP,prototype=True)
    shirt,jeans,bag,shoes=[('ede8df','25313b','4b5548','e4e4d4'),('243e4f','a19880','23252b','d0d1ba'),
        ('a76950','293241','344543','f4ede0'),('c6cfd0','405269','794e35','dfd5c4'),
        ('8daca6','515d63','20242b','ede1c9'),('eadbbb','3d3b3d','753e46','e9e8d9'),
        ('3d5349','a4a89d','1f3442','46483d'),('7892a8','33475b','403933','d1c3ae')][idx]
    shirt,jeans,bag,shoes=('#'+s for s in (shirt,jeans,bag,shoes))
    skin=['#c98a66','#e1b391','#cf9475','#d7a987'][idx%4];hair='#252320'
    T=time+idx*.1034;stride=1.31
    hip=.931-.022*cos(2*tau*T)
    dy=.022*sin(tau*T);yrot=.046*cos(tau*T)
    def ring(pts,mat,n=14):
        vs=[];fs=[]
        for j,(x,y,z,Rx,Ry) in enumerate(pts):
            for k in range(n):
                a=tau*k/n;vs.append((x+Rx*cos(a),y+Ry*sin(a),z))
                if j:
                    p=(j-1)*n+k;u=(j-1)*n+(k+1)%n;fs.append((p,u,u+n,p+n))
        m.emit(vs,fs,mat,True);m.face(vs[:n],mat,flip=True);m.face(vs[-n:],mat)
    for s in (-1,1):
        # One full stride. Stance occupies about 57%, then heel lift and toe clearance.
        t=(T+(.5 if s<0 else 0))%1.;j=(t-.57)/.43
        toe=max(0.,sin(pi*j)) if t>.57 else 0.
        xn=stride*(.285-t if t<.57 else -.285+.57*(j*j*(3-2*j)))
        ankle=(xn,s*.095,.083+.127*toe)
        h=(.025*s*cos(tau*T),s*.084+dy,hip)
        vx=ankle[0]-h[0];vz=ankle[2]-h[2];dist=hypot(vx,vz)
        d=sqrt(max(.0008,.457**2-(dist*.5)**2))
        knee=((h[0]+ankle[0])*.5-vz*d/dist,(h[1]+ankle[1])*.5,(h[2]+ankle[2])*.5+vx*d/dist)
        # Limb lofts keep the same topology in every phase, without roll flips.
        def between(P,Q,t,rx,ry):return (*(mix(p,q,t) for p,q in zip(P,Q)),rx,ry)
        ring([between(ankle,knee,-.023,.065,.057),between(ankle,knee,.15,.059,.064),
              between(ankle,knee,.54,.076,.072),between(ankle,knee,.86,.072,.073),(*knee,.077,.076),
              between(knee,h,.12,.078,.079),between(knee,h,.52,.093,.092),(*h,.104,.094)],jeans,10)
        m.ball(xn+.049,s*.095,ankle[2]-.026,.136,.061,.057,shoes,10,5)
        m.box(xn+.049,s*.095,ankle[2]-.069,.237,.105,.021,'#d7d6cd')
        m.ball(xn-.016,s*.095,ankle[2]+.021,.068,.059,.066,shoes,9,5)
        shoulder=(-s*yrot+.019,dy+s*.184,hip+.466)
        swing=-s*.141*cos(tau*T);el=(swing+.017,dy+s*.215,hip+.227+.035*abs(cos(tau*T)))
        hand=(.109+1.73*swing,dy+s*.196,hip+.013+.066*abs(cos(tau*T)))
        if idx in (1,5) and s==1:el=(.151,dy+.193,hip+.261);hand=(.227,dy+.047,hip+.38)
        m.tube(shoulder,el,.073,shirt,10,.051)
        m.ball(*shoulder,.078,.072,.075,shirt,9,6)
        m.ball(*el,.049,.05,.056,skin,9,5);m.tube(el,hand,.054,skin if idx%3 else shirt,10,.033)
        m.ball(*hand,.043,.031,.065,skin,9,6)
        if idx in (1,5) and s==1:m.box(hand[0]+.004,hand[1]-.035,hand[2]+.027,.018,.078,.149,'blackmetal')
    m.ball(.001,dy,hip,.136,.171,.119,jeans,10,6)
    ring([(x,dy,hip+z,rx,ry) for x,z,rx,ry in [(0,-.059,.15,.188),(.01,.083,.133,.162),(.02,.223,.111,.163),(.028,.398,.134,.188),(.028,.459,.109,.196),(.03,.526,.083,.097)]],shirt)
    m.cyl(.038,dy,hip+.489,.055,.135,skin,10,.067)
    m.ball(.045,dy,hip+.678,.101,.088,.136,skin,15,8)
    m.ball(.021,dy,hip+.738,.119,.099,.099,hair,13,8)
    m.ball(-.019,dy,hip+.671,.069,.092,.091,hair,10,7)
    m.tube((.14,dy,hip+.699),(.154,dy,hip+.657),.007,skin,7,.012)
    for side in (-1.,1.):
        m.ball(.021,dy+side*.088,hip+.662,.022,.014,.03,skin)
        m.ball(.137,dy+side*.035,hip+.688,.005,.013,.006,'#463331',7,4)
        m.tube((.117,dy+side*.022,hip+.711),(.117,dy+side*.054,hip+.709),.005,hair,6)
    if idx in (1,3,5):
        m.ball(-.081,dy,hip+.727,.061,.072,.087,hair)
        m.ball(-.096,dy,hip+.587,.043,.055,.141,hair,9,6)
    if idx in (0,6):m.ball(.068,dy,hip+.771,.158,.113,.064,bag,13,5)
    if idx not in (2,6):
        m.ball(-.139,dy,hip+.291,.117,.152,.219,bag,12,8)
        m.box(-.149,dy,hip+.245,.18,.246,.263,bag)
        m.ball(-.214,dy,hip+.215,.061,.123,.103,bag,9,5)
        m.box(-.273,dy,hip+.219,.011,.062,.025,'#bfb1a0')
        for s in (-1,1):
            m.tube((-.124,dy+s*.099,hip+.427),(.048,dy+s*.144,hip+.501),.024,bag,7)
            m.tube((.048,dy+s*.144,hip+.501),(.061,dy+s*.161,hip+.286),.021,bag,7)
    return m
def generate(D):
    reset(ZONE)
    gaits={}
    for idx in range(8):
        poses=[person(idx,t/16) for t in range(16)]
        for m in poses[1:]:assert len(m.v)==len(poses[0].v)
        gaits[poses[0].name]=np.array([m.v for m in poses],dtype='f4')
        poses[0].save()
    np.savez(FILE,**gaits)
    paths=[]
    def add(idx,shot,x,y,a,v=1.26,s=1.,z=.066,from_shot=None,to_shot=None):
        # Inputs are coordinates at the middle of the named shot.
        sh=SHOTS[shot-1]
        mid=(sh['start']+sh['end'])*.5
        start=SHOTS[(from_shot or shot)-1]['start']-2;end=SHOTS[(to_shot or shot)-1]['end']+2
        period=round(1.31*s/v*FPS)
        # Shared stride duration per asset: travelled metres equal the girth of its stride.
        period=[25,27,24,26,25,24,28,25][idx];v=1.31*s*FPS/period
        def xy(t):return (x+(t-mid)/FPS*v*cos(a),y+(t-mid)/FPS*v*sin(a),z)
        paths.append([idx,period,start,end,xy(start),xy(end),a,s])
    # Pedestrians, mostly moving across frame, never on the cyclist's lane.
    add(3,2,-10.87,485.61,.126,s=.935,z=.061,from_shot=1,to_shot=3)
    add(2,2,-11.32,486.72,.126,s=.983,z=.061,from_shot=1,to_shot=3)
    add(5,2,13.89,482.38,2.97,s=.97,z=.061,from_shot=1,to_shot=3)
    add(1,5,9.54,249.13,0,s=.93,z=.173)
    add(7,5,10.2,250.06,0,s=1.01,z=.172)
    add(2,6,-23.28,140.56,-pi/2,s=1.,z=.01,from_shot=4,to_shot=7)
    add(5,6,-24.23,123.65,-pi/2,s=.94,z=.01,from_shot=4,to_shot=7)
    add(6,6,-25.48,112.25,pi/2,s=1.,z=.01,from_shot=4,to_shot=7)
    add(4,6,-24.45,112.47,pi/2,s=.97,z=.01,from_shot=4,to_shot=7)
    for idx,x,y,s in [(1,-14,83.3,.95),(3,-15,84.12,.938),(7,9,83.,1.04),(6,14,68.53,.94),(0,17,69.38,1.04),(4,39,78.36,.94),(6,-32,67.8,.94)]:
        add(idx,7,x,y,0.018 if x<0 else 3.16,s=s,z=.061,from_shot=5,to_shot=9)
    for i,(x,y) in enumerate([(-5.86,67.1),(-5.4,78.3),(5.69,78.63),(6.76,78.74)]):
        add([2,4,0,3][i],7,x,y,-pi/2+.052,s=.92+i*.032,z=.062,from_shot=6,to_shot=8)
    for idx,x,y in [(6,-120.8,77.86),(0,-121.79,78.66),(3,-106.86,70.78)]:
        add(idx,8,x,y,0 if x<-113 else pi,s=.95,z=.114)
    # Two footbridges across the valley, leading to Yingyuan.
    for i in (1,2,3):
        l,w=D['bridges'][i]
        a,b=l.coords;phi=atan2(b[1]-a[1],b[0]-a[0])
        for j in range(2):
            x,y=l.interpolate(.367+.316*j,normalized=True).coords[0]
            add((i*2+j)%8,15,x-sin(phi)*.76*(2*j-1),y+cos(phi)*.76*(2*j-1),phi+pi*j,s=1.-.079*j,z=.106,from_shot=14,to_shot=16)
    (BASE/'src/data/commute.json').write_text(json.dumps(paths,ensure_ascii=False,separators=(',',':')))
    print('Student routes',len(paths))
if __name__=='__main__':
    from ground import site
    generate(site())
