"""Lingnan broadleaf, rain tree, palms and clipped hedges.
Every leaf and bough is mesh geometry. Instances are packed by species in Blender.
"""
from meshkit import *
import landscape
from ground import site,height,CAMP,FENCE,NORTH
from shapely.prepared import prep
import random
from scipy.spatial import cKDTree
from collections import defaultdict
ZONE='grove'
TREE='04  绿荫 · 行道树'
EXT='05  绿荫 · 岛岸林地'
GARDEN='06  绿荫 · 花园'
def palette(colors):return ['leaf_'+c for c in colors.split()]
FIG=palette('243d1c 294620 315023 385d25 436727 47712a 4e7932 567f31 618936 709343 8b9d43')
RAIN=palette('243e27 2c4d2d 315631 3b5c32 436630 507339 577f3a 62873f 6e8e43 7d9850 839e58')
CAMPHOR=palette('1d3a22 244528 2a4e2c 32532b 3b612c 436e32 4e7b38 62883b 678e43 759842 8aab52')
LIGHT=palette('304021 3e5220 4b6127 516e29 5f7629 6e852d 799438 859e39 90a849 97b34c aabb52')
CYPRESS=palette('1e3220 233c24 2a4424 2b4927 355331 395931 426637 57783d 618943 6a9346 78a04d')
PALM=palette('213821 2d4425 374e25 40612e 4d7236 5b7f38 638c3a 769543 859b47 94a84b a6af57')
YELLOW=palette('56601f 667124 73822b 89952b 93a02c a2ac34 a9b83e bac145 c2c948 cfd556 c9d758')
SCARLET=palette('8c2428 9c3037 b13a42 c84754 d55a63 e3686e ee8684 f1a5a4')
PINK=palette('924259 b25168 c5627b d87490 df8fa5 eaa3b3 f7bdcd f5d2ce')
PALS=[FIG,CAMPHOR,RAIN,FIG,LIGHT,CYPRESS]
def ico(m,center,radii,rng,pal,base=4,ring=4,n=9,crinkle=.36,jag=0):
    x,y,z=center;rx,ry,rz=radii;vs=[];fs=[]
    phase=rng.random()*tau
    for j in range(1,ring):
        phi=pi*(j/ring-.5)
        for k in range(n):
            u=phase+(k+.43*(j%2))*tau/n;v=phi+rng.uniform(-.27,.27);R=1+rng.uniform(-crinkle,crinkle)
            vs.append((x+cos(u)*cos(v)*rx*R,y+sin(u)*cos(v)*ry*R,z+sin(v)*rz*(1+rng.uniform(-.23,.23))))
    nb=len(vs);vs+=[(x,y,z-rz),(x+.08*rx,y,z+rz)]
    for k in range(n):
        a=k;b=(k+1)%n
        fs.extend([(nb,b,a),(nb+1,nb-n+a,nb-n+b)])
        for j in range(ring-2):
            v=j*n;fs.extend([(v+a,v+b,v+b+n),(v+a,v+b+n,v+a+n)])
    o=len(m.v);m.v.extend(vs);m.smooth.extend([True]*len(fs))
    for f in fs:
        m.loops.extend((o+f[0],o+f[1],o+f[2]));m.n.append(3)
        t=base+rng.randrange(-2,3)+int(2.0*(vs[f[-1]][2]-z)/max(.01,rz))
        m.mi.append(m.idx(pal[min(len(pal)-1,max(t,0))]))
def blades(m,x,y,z,a,tilt,length,wid,pal,k,rng,fold):
    c=cos(a);s=sin(a);u=length*cos(tilt);v=length*sin(tilt)
    b=(x+u*c,y+u*s,z+v);left=(x+u*c*.54-wid*s,y+u*s*.54+wid*c,z+v*.54+wid*.36)
    right=(x+u*c*.54+wid*s,y+u*s*.54-wid*c,z+v*.54-wid*.24)
    col=pal[min(len(pal)-1,max(0,k))]
    if fold:
        hub=(x+u*c*.55,y+u*s*.55,z+v*.55+wid*.49)
        m.face([(x,y,z),right,b,hub],col);m.face([hub,b,left,(x,y,z)],pal[min(len(pal)-1,max(0,k+rng.choice((-1,1))))])
    else:m.face([(x,y,z),right,b,left],col)
def branch(m,A,B,r0,r1,rand,level=0,n=7,mat='bark'):
    mid=tuple(mix(a,b,.46)+rand.uniform(-1,1)*t for a,b,t in zip(A,B,(.13,.13,.10)))
    mid=(*mid[:2],mid[2]+.05)
    m.tube(A,mid,r0,mat,n,r0*.57+r1*.5)
    m.tube(mid,B,r0*.57+r1*.5,mat,n,r1)
    if r0>.102:m.ball(*mid,.61*(r0+r1),.61*(r0+r1),.61*(r0+r1),mat,8,4)
    if r0>.12:m.ball(*A,r0*1.03,r0*1.03,r0*1.03,mat,7,4)
def crown(m,C,rad,pal,rand,lod=0,k=4,flower=None):
    x,y,z=C;rx,ry,rz=rad
    ncard=(13,84,150,177)[lod]
    if lod<=1:ico(m,C,(rx*(.83-.117*lod),ry*(.83-.117*lod),rz*(.87-.093*lod)),rand,pal,base=k-1,ring=(3,3,4)[lod],n=(5,6,8)[lod],crinkle=.29)
    for j in range(ncard):
        t=rand.uniform(0,tau);h=rand.uniform(-.94,1.);r=sqrt(1-h*h)*rand.uniform(.48 if lod>1 else .69,1.055)
        xx=x+rx*r*cos(t);yy=y+ry*r*sin(t);zz=z+rz*h
        index=k+int(2.1*h)+rand.randint(-2,2)
        if flower and h>-.12 and rand.random()<.56:pp=flower;index=rand.randint(0,len(flower)-1)
        else:pp=pal
        if lod<2:
            s=(.47 if lod==0 else .309)*rand.uniform(.72,1.31)*max(.65,sqrt(rx*ry))
            blades(m,xx,yy,zz,t+rand.uniform(-1,1),rand.uniform(-.55,.62),s,s*rand.uniform(.22,.43),pp,index,rand,False)
        else:
            az=t+rand.uniform(-1.2,1.2);el=rand.uniform(-.74,.49)
            s=rand.uniform(.14,.255) if lod==2 else rand.uniform(.097,.201)
            nleaf=3 if lod==2 else 5
            for l in range(nleaf):
                scale=rand.uniform(.76,1.24)
                off=l*s*.18
                blades(m,xx+off*cos(az),yy+off*sin(az),zz+off*sin(el),az+(-1)**l*rand.uniform(.28,1.15),el+rand.uniform(-.36,.64),s*scale,s*scale*rand.uniform(.21,.45),pp,index+rand.choice([-1,0,1]),rand,False)
def broad(name,seed,species,lod):
    rand=random.Random(seed);R=rand.uniform
    m=Mesh(ZONE,name,TREE if lod>0 else EXT,prototype=True);pal=PALS[species]
    # Mean crown diameter and live branch height for a 12 m specimen.
    radius,start,ht,nb,target=[(5.75,2.7,11.5,8,50),(4.65,3.45,12.1,7,45),(6.4,3.75,11.8,7,51),(5.3,2.85,11.2,7,48),(4.35,3.4,11.85,6,44),(3.38,3.8,13.6,7,42)][species]
    bark='bark' if idx_mod(seed,3) else 'barklight'
    radius*=R(.91,1.12);ht*=R(.93,1.08);start*=R(.92,1.15)
    leanx=R(-.42,.42);leany=R(-.35,.35)
    r0=R(.265,.43) if species in (0,2,3) else R(.19,.32)
    forks=(leanx,leany,start)
    if lod>=1:
        n=12 if lod>=2 else 7
        m.cyl(0,0,-.23,r0*1.56,.52,bark,n,r0*1.1)
        if lod>=2:
            landscape.trunk(m,seed,forks,r0,bark)
            for _ in range(3):R(-1.,1.)
        else:branch(m,(0,0,.23),forks,r0*1.14,r0*.94,rand,n=n,mat=bark)
        if lod>=2:
            for j in range(6):
                a=R(-.18,.18)+j*tau/6;r=r0*R(2,4)
                pass
            for k in range(8):
                a=R(0,tau);c=cos(a)*r0*.88;s=sin(a)*r0*.88
                pass
    else:m.tube((0,0,-.3),forks,r0*1.1,bark,5,r0*.9)
    hubs=[];phase=R(0,tau)
    for j in range(nb):
        a=tau*j/nb+phase+R(-.25,.25);c,s=cos(a),sin(a)
        startp=forks
        level=R(.15,.55)
        L=radius*R(.36,.62)
        A=(leanx+c*L*.46,leany+s*L*.46,start+(ht-start)*level*.42)
        B=(leanx+c*L,leany+s*L,start+(ht-start)*level*.84)
        r=r0*R(.46,.69)
        if lod>=1:
            branch(m,startp,A,r,r*.72,rand,n=7,mat=bark);branch(m,A,B,r*.72,r*.48,rand,n=6,mat=bark)
        else:m.tube(startp,B,r,bark,4,r*.46)
        # Several asymmetrical branching fans instead of a spherical outer shell.
        for i in range(3 if lod>=1 else 2):
            ispeak=i==2
            u=a+R(-.45,.45)+(-.37 if i==0 else (.33 if i==1 else 0))
            rr=radius*(R(.13,.62) if ispeak else R(.61,.91))
            dx,dy=cos(u)*rr,sin(u)*rr
            fall=(.36 if species==5 else .25)
            dz=ht*(.885-(rr/radius)**2*fall+R(-.091,.093))
            if lod==0 and j%3==0 and i==1:dx*=.3;dy*=.3;dz=ht*.91
            mid=(leanx+dx,leany+dy,max(dz,start+1.89))
            if lod:branch(m,B,mid,r*.51,.032,rand,n=5,mat=bark)
            else:m.tube(B,mid,r*.45,bark,4,.05)
            hubs.append((mid,u))
    if lod==0:hubs.append(((leanx,leany,ht*.91),.5))
    if lod>=2:landscape.branches(m,seed,forks,r0,ht,bark,hubs)
    for j,(A,u) in enumerate(hubs):
        nsmall=(1,2,3,4)[lod]
        small=R(.88,1.10)*(1.75,1.31,1.16,1.08)[lod]*radius/5.0
        k=rand.randint(3,6)+int(A[2]>ht*.78)
        for l in range(nsmall):
            a=u+R(-2.1,2.1);r=R(.28,.92)*small
            B=(A[0]+r*cos(a),A[1]+r*sin(a),A[2]+R(-.36,.88)*small)
            if lod>=2:
                m.tube(A,B,.043,bark,4,.013)
                for n in range(3):
                    angle=a+n*tau/3
                    P=(B[0]+.7*small*cos(angle),B[1]+.7*small*sin(angle),B[2]+R(.07,.7))
                    m.tube(B,P,.023,bark,4,.004)
            rad=(small*R(.82,1.14),small*R(.83,1.18),small*R(.69,1.1)*(1.45 if species==5 else 1.))
            crown(m,B,rad,pal,rand,lod,k+rand.choice([-1,0,0,1]))
    m.save()
def idx_mod(i,n):return i%n
def shrub(name,seed,pal=FIG,flower=None):
    rand=random.Random(seed);m=Mesh(ZONE,name,GARDEN,prototype=True)
    for i in range(9):
        t=i*2.4;r=.56*(i/9)**.5;h=.95-r*.66+rand.uniform(-.14,.08)
        cen=(cos(t)*r,sin(t)*r,h)
        m.tube((0,0,.015),cen,.04,'bark',5,.016)
        crown(m,cen,(.54,.5,.55),pal,rand,1,rand.randint(3,7),flower)
    m.save()
def hedge(name,seed,pal):
    rand=random.Random(seed);R=rand.uniform
    m=Mesh(ZONE,name,GARDEN,prototype=True)
    m.block(0,0,.06,.945,.938,.85,pal[2])
    for k in range(580):
        j=rand.randrange(5);u=R(-.53,.53);v=R(.10,.92);d=R(.44,.512);h=R(.056,.136)
        x,y,z=[(u,d,v),(u,-d,v),(-d,u,v),(d,u,v),(u,R(-.5,.5),R(.89,.98))][j]
        blades(m,x,y,z,R(-pi,pi),R(-.3,1.13),h,h*.52,pal,rand.randint(1,8)+(1 if j==4 else 0),rand,False)
    m.save()
def palm(name,seed):
    m=Mesh(ZONE,name,GARDEN,prototype=True)
    rand=random.Random(seed);R=rand.uniform;H=R(9.6,11.75)
    # Roystonea regia trunk with self-pruning frond rings and swollen green crownshaft.
    m.cyl(0,0,-.21,.4,.86,'sand_8d856d',15,.292)
    m.cyl(0,0,.635,.283,H*.42,'sand_99927c',15,.372)
    m.cyl(0,0,.626+H*.42,.372,H*.58-.61,'sand_a49c88',15,.229)
    for z in np.arange(.7,H,.154):
        rad=.284+(.372-.284)*(z-.64)/(H*.42) if z<.64+H*.42 else .372+(.229-.372)*(z-.64-H*.42)/(H*.58-.64)
        m.cyl(0,0,z,rad+.004,.019,'sand_837b6a',15,rad+.012)
    m.cyl(0,0,H-.18,.251,1.83,'leaf_648238',15,.21)
    for j in range(24):
        a=j*2.39995+R(-.24,.24)
        v=j/23;h=H+1.07+.73*v
        L=R(3.7,4.9)*(1-v*.23)
        elevation=-.24+v*1.78;droop=R(.78,1.34)
        c,s=cos(a),sin(a);prev=(0,0,h)
        n=32
        for i in range(1,n+1):
            t=i/n;alpha=elevation-droop*t
            pt=(prev[0]+cos(alpha)*c*L/n,prev[1]+cos(alpha)*s*L/n,prev[2]+sin(alpha)*L/n)
            m.tube(prev,pt,.064*(1-t)+.009,'leaf_758044',5,.06*(1-t)+.008)
            if i>=4:
                for side in (-1,1):
                    ll=R(.86,1.17)*(.26+.63*(sin(pi*t)**.75))*(.51*(1-t)+.66)
                    wd=R(.037,.063)*(1.23-.44*t)
                    v0=unit((cos(alpha)*c,cos(alpha)*s,sin(alpha)))
                    across=np.array([-s,c,0])*side
                    start=np.array(pt)
                    B=start+ll*(v0*.34+across*.54+np.array([0,0,R(-.06,.22)]))
                    C=start+ll*(v0*.64+across*.82+np.array([0,0,R(-.61,-.21)]))
                    q=v0*wd
                    k=rand.randrange(1,7)+int(v*2)
                    m.face([start-q,start+q,B+q,B-q],PALM[k])
                    m.face([B-q,B+q,C],PALM[min(k+1,len(PALM)-1)])
            prev=pt
    for j in range(7):
        a=tau*j/7;u,v=.38*cos(a),.38*sin(a)
        m.tube((0,0,H+.32),(u,v,H+.37),.06,'leaf_6d8237',6)
        for k in range(5):
            m.ball(u+R(-.13,.13),v+R(-.13,.13),H+R(-.12,.28),.067,.07,.098,'leaf_8a7629',6,4)
    m.save()
def prototype():
    for level,n in enumerate([11,13,11,4]):
        for i in range(n):broad(f'华南乔木 {level}.{i:02}',251+i*91+level*23,i%6,level)
    for i in range(4):palm(f'大王椰 {i}',184+i)
    for i,p in enumerate([FIG,RAIN,CAMPHOR,LIGHT,YELLOW,FIG,RAIN]):
        shrub(f'灌木 {i}',317+i,p,SCARLET if i==5 else PINK if i==6 else None)
    for i,p in enumerate([FIG,LIGHT,YELLOW,CAMPHOR]):hedge(f'绿篱 {i}',240+i,p)
def plant():
    D=site();R=random.Random(27812);U=R.uniform;C=R.choice
    inst=Instances(ZONE);taken=defaultdict(list);shrubpts=[]
    def check(x,y,r,place=True):
        ix=int(x//13);iy=int(y//13)
        for k in range(ix-1,ix+2):
            for l in range(iy-1,iy+2):
                for xx,yy,rr in taken.get((k,l),[]):
                    if (x-xx)**2+(y-yy)**2<(r+rr)**2:return False
        if place:taken[ix,iy].append((x,y,r))
        return True
    def reserve(x,y,r):taken[int(x//13),int(y//13)].append((x,y,r))
    def tree(x,y,scale,lod=1,species=None,stretch=1.,priority=False,z=None):
        n=[11,13,11,4][lod]
        if not priority and not check(x,y,scale*3.18):return False
        if priority:reserve(x,y,scale*3.5)
        opts=range(n) if species is None else [i for i in range(n) if i%6==species] or [species%n]
        v=C(opts);H=height(x,y)
        if z is None:z=max(.05,H) if CAMP.contains(Point(x,y)) else max(-.23,H-.2)
        inst.add(f'华南乔木 {lod}.{v:02}',x,y,z,U(-pi,pi),(scale*U(.91,1.1),scale*U(.91,1.1),scale*stretch*U(.91,1.11)),(U(-.048,.048),U(-.048,.048)))
        return True
    def bush(x,y,r,h=None,i=None,z=None):
        if i is None:i=R.choice([0,0,1,2,2,3])
        if z is None:z=max(.082,height(x,y))
        inst.add(f'灌木 {i}',x,y,z,U(-pi,pi),(r,r*U(.83,1.18),r*U(.78,1.14) if h is None else h))
    def hedge(P,Q,w,h,i=0,z=.095):
        L=hypot(P[0]-Q[0],P[1]-Q[1]);n=math.ceil(L/1.35)
        for j in range(n):
            x=mix(P[0],Q[0],(j+.5)/n);y=mix(P[1],Q[1],(j+.5)/n)
            inst.add(f'绿篱 {i}',x,y,z,atan2(Q[1]-P[1],Q[0]-P[0]),(L/n*1.07,w,h*U(.961,1.04)))
    for s in (-1,1):
        # Main avenue. Real photograph has continuous crowns over the side walks and open central lawn.
        for k,y in enumerate(list(interval(94,199.5,8.8))+list(interval(222.6,272.4,8.4))+list(interval(295,337,8.5))):
            tree((29.2+U(-.48,.48))*s,y+U(-.61,.63),U(.93,1.12),3 if k%4==0 or (s<0 and 90<y<214) else 2,C([0,1,3]),1.04,True)
            tree((47.+U(-.82,.87))*s,y+U(-.8,.8),U(.91,1.12),2,C([1,2,3]),1.04,True)
            if y<206 or y>288 or not 234<y<256:
                tree((38.7+U(-1.85,1.75))*s,y+U(-1.4,1.4),U(.83,1.09),2,C([0,1,2,5]),1.14,True)
        for y in interval(92,278,7.3):
            if 200<y<223:continue
            tree(58.5*s+U(-.6,.6),y,U(.72,.87),2,C([0,1,3,4]),1.05,True)
        for y in interval(448,531,9):
            if 473<y<499 or y>512 and s<0:continue
            tree((34+U(-1.8,1.4))*s,y,U(.91,1.09),3,C([0,1,3]),1.,True)
        for x in interval(41,104,8.4):
            if s<0:continue
            yy=361-(x/90)**2*7
            tree(x*s,yy,U(.76,.98),2,C([0,3,4]),1.,True)
        for x in interval(19,68,8):
            tree(x*s,336-(x/71)**2*3.,U(.78,1.),2,C([0,3]),1.,True)
        for y in interval(449,458,2.6):bush(18.4*s,y,1.,.9,4)
        for x in interval(1.2,17,2.25):bush(s*x,445,1.31,.99,4)
        for x in interval(1.2,17,2.25):bush(s*x,459.5,1.04,.89,4)
        for y in interval(360,428,4.4):bush(9.8*s,y,.69,.71,C([1,2,3]))
        for y in np.arange(357,427,8.1):
            hedge((s*25.25,y),(s*25.25,y+7.6),1.22,.88,C([2,2,1,0]),.48)
        hedge((s*15.96,471.65),(s*15.96,477.35),1.58,1.14,2)
        for y in (480,485.4,490.8,496.1):bush(18.6*s,y,1.04,.81,4,z=.28)
        # On 2026-07 photograph the royal palms flank the stairs and stand in pairs behind the wings.
        for k,x in enumerate(interval(21.7,49.7,3.24)):
            inst.add(f'大王椰 {R.randrange(4)}',s*x,57.8+U(-.46,.46),.09,U(-pi,pi),(U(.83,.96),U(.83,.96),U(.82,.98)))
            reserve(s*x,57.8,2.4)
        for x in (52.6,56.2):
            for y in (51.7,43.7,33.6,20.6,6,-9.8,-24,-42):
                if x>53 and y<45:continue
                inst.add(f'大王椰 {R.randrange(4)}',s*x,y,.08,U(-pi,pi),U(.84,1.))
                reserve(s*x,y,2.85)
        for x in (24.,30.,36.,42.,48.):
            bush(s*x,55.5,.72,.55,2)
        for y in interval(-59,64,8.4):
            tree(s*72+U(-.9,.9),y,U(.89,1.14),2,C([3,0,1]),.97,True)
    # A second line of slender trunks at the north-facing library court.
    for s in (-1,1):
        for x in (25.2,32.2,39.4,46.7):
            inst.add(f'大王椰 {R.randrange(4)}',s*x,61.54,.07,U(-pi,pi),(.71,.71,U(.76,.87)))
        for yy in (449,459,465.8,473,507.,516.):
            if yy>507 and s==-1:continue
            tree((42.1+U(-1,1))*s,yy,U(.83,1.17),2,C((0,1,3)))
    # Lake edge and flowering accents
    lake=D['lake']
    greens=D['green'];built=D['built'];hard=D['hard'];road=D['road'];water=D['water']
    coast=greens.difference(rect(-68,51,68,555)).intersection(lake.buffer(7)).difference(lake.buffer(.75))
    for p in polys(coast,8):
        xmin,ymin,xmax,ymax=p.bounds
        for _ in range(max(1,round((xmax-xmin)*(ymax-ymin)/4.0))):
            x=U(xmin,xmax);y=U(ymin,ymax)
            if p.contains(Point(x,y)):
                bush(x,y,U(.47,1.38),U(.49,1.37),C([0,0,1,2,2,3,5,6]))
    for l,width in D['bridges'][8:11]:
        for t in (-1,1):
            side=l.offset_curve(t*(width*.5-.41))
            for x,y in resample(side,1.36,.25):
                bush(x,y,.61,.44,C([2,3,4]),z=.63)
    # Preserve the high open prospect and the uninterrupted lawn in front of the library.
    openaxis=rect(-57,53,57,352).union(rect(-33,351,33,568)).union(rect(-60,-52,60,56))
    protected=sh.union_all([openaxis,rect(-95,-151,95,-53),rect(-225,-209,-45,-90),rect(90,-223,236,-38),
        rect(-337,-274,-245,-206),FENCE.buffer(3),rect(-85,66,-53,88),rect(-80,187,-57,230),rect(-131,480,90,496)])
    g1=greens.difference(protected).difference(built.buffer(2.4)).difference(water.buffer(1.15)).difference(road.buffer(1.13))
    sh.prepare(g1)
    xs=np.random.default_rng(66).uniform([-783,-1050],[480,596],(36400,2))
    for x,y in xs[sh.contains_xy(g1,xs[:,0],xs[:,1])]:
        lod=2 if (-237<x<186 and -70<y<537) or (-645<x<-548 and -342<y<-237) else 1
        scale=U(.63,1.19)
        if abs(x+270)<210 and -190<y<217:lod=2 if R.random()<.34 else 1
        if y<-415 and R.random()<.6:lod=1
        tree(x,y,scale,lod)
    # Sports/living area boundary planting.
    for sx,sy,ex,ey in [(-136,-187,-136,-126),(-244,-350,-245,-208),(-367,-410,-370,-249),(-415,-441,-414,-313),
                        (128,-41,239,-41),(252,-225,251,-65),(-45,-86,-45,-200),(45,-83,45,-200),
                        (-282,-466,-164,-378),(-35,-714,-10,-965),(-62,-374,-36,-655),(-504,-618,-307,-441)]:
        for x,y in resample(Line([(sx,sy),(ex,ey)]),7.05):
            if built.distance(Point(x,y))<1.6 or road.distance(Point(x,y))<.7 or water.distance(Point(x,y))<.43:continue
            tree(x,y,U(.61,.89),1,C((0,1,3)))
    # Undergrowth and secondary planting beds
    pruned=greens.difference(protected).difference(built.buffer(.9)).difference(water)
    sh.prepare(pruned)
    xy=np.random.default_rng(115).uniform([-783,-1050],[462,590],(14800,2))
    for x,y in xy[sh.contains_xy(pruned,xy[:,0],xy[:,1])]:
        r=U(.58,1.8)
        if R.random()<.33:
            for i in range(3):bush(x+U(-1,1),y+U(-1,1),r*U(.69,1.01))
        else:bush(x,y,r)
    # Shading at the sports and building approaches, pools, and parking courts.
    for x0,y0,x1,y1 in [(-128,-94,-49,-94),(-131,-123,-90,-123),(-46,-98,-46,-227),(-225,-129,-225,-189),(45,-91,108,-91),(44,-156,44,-227),(107,-66,214,-66),
                      (-58,-242,77,-242),(-21,-46,17,-46),(73,97,73,271),(86,67,148,67), (206,290,260,315),(-226,-452,-90,-355),(-304,-479,-150,-364),
                      (225,16,182,225),(-376,-34,-177,128),(-560,-248,-146,87),(-596,-210,-408,-58),(-490,-185,-555,-247),
                      (-609,-299,-586,-326),(-587,-254,-606,-226),(-645,-302,-690,-305),(-222,201,-265,240),
                      (74,-694,113,-964),(-175,-668,-92,-696),(-164,-661,-238,-588),(-160,-370,-209,-398),(-151,-461,-218,-452),
                      (-220,-181,-140,-183),(100,66,164,66)]:
        for x,y in resample(Line([(x0,y0),(x1,y1)]),7.12):
            if built.distance(Point(x,y))<2.1 or road.distance(Point(x,y))<.61 or water.distance(Point(x,y))<1.0:continue
            tree(x,y,U(.71,1.),2 if y>30 else 1,C((0,1,2,3)))
    # The landscaped roundabout in the living area.
    for k in range(15):
        a=tau*k/15
        tree(-45.+14.5*cos(a),-872.+14.5*sin(a),U(.64,.77),2,C([1,3]),1.32,True)
    for k in range(64):
        a=tau*k/64
        bush(-45.+20.2*cos(a),-872.+20.2*sin(a),1.51,.81,C([0,1,5,6]))
    # Small groves on the river islands, roadsides and between the universities.
    district=rect(-1740,-1570,1770,1970)
    extblocks=[]
    import geo
    for i,t,p in geo.ways():
        if p.intersects(district) and ('building' in t or 'leisure' in t or t.get('landuse') in ['commercial','residential']):extblocks.append(p)
    limiting=sh.union_all([CAMP.buffer(-.1),water.buffer(2),road.buffer(1.2),D['path'].buffer(1),FENCE,rect(-31,516,31,571),Poly([(0,-300),(300,-260),(429,-682),(29,-665)]),rect(410,90,560,306)])
    possible=(district.difference(limiting)).difference(sh.union_all(extblocks).buffer(2.0))
    linezones=sh.union_all([water.boundary.buffer(92),CAMP.buffer(147),road.buffer(12)])
    g2=possible.intersection(linezones)
    sh.prepare(possible);sh.prepare(g2)
    xy=np.random.default_rng(44).uniform([-1740,-1570],[1770,1970],(113000,2))
    for i,(x,y) in enumerate(xy[sh.contains_xy(possible,xy[:,0],xy[:,1])]):
        if not sh.contains_xy(g2,x,y) and i%4:continue
        k=U(.74,1.32)
        if x*x+(y-385)**2<425**2:lod=1
        elif -905<x<475 and -1010<y<571:lod=1
        else:lod=0
        tree(x,y,k,lod,z=max(-.23,height(x,y)-.14))
    landscape.improve(D,inst,tree,bush)
    # Last spatial check for complete asset extents, not just the scatter domain.
    # Include off-campus landmarks not encoded as OSM buildings.
    guards=[rect(s*28 if s>0 else -44.5,479,s*44.5 if s>0 else -28,497) for s in (-1,1)]
    omit=sh.union_all([rect(-191,-1430,107,-1092),rect(-681,655,-443,850),FENCE,*guards,
          Poly([(-379,-428),(-405,-426),(-382,-517),(-308,-585),(-286,-609),(-275,-598),(-351,-497)]),
          rect(311,138,335,242),rect(-37,358,37,427),rect(-19,343,19,360),
          rect(-1192,331,-874,639),rect(-684,663,-458,830)])
    no_trees=sh.union_all([water.buffer(.19),built.buffer(.59),road.buffer(.14),omit])
    no_shrubs=sh.union_all([water.difference(D['path'].buffer(1.3)).difference(road.buffer(3)),FENCE,road.buffer(-.28),built.buffer(-.15),*guards])
    sh.prepare(no_trees);sh.prepare(no_shrubs)
    for name,V in list(inst.data.items()):
        a=np.asarray(V)
        if not len(a):continue
        if name.startswith('华南乔木'):
            bad=sh.contains_xy(no_trees,a[:,0],a[:,1])
            # Offsite terrain farther from the featured camera uses economical silhouettes.
        elif name.startswith('灌木'):
            bad=sh.contains_xy(no_shrubs,a[:,0],a[:,1]) & (a[:,2]<.3)
        else:continue
        inst.data[name]=[v for i,v in enumerate(V) if not bad[i]]
    # Change to twig-and-leaf prototypes around the two water-level cameras.
    for key,poses in list(inst.data.items()):
        if not key.startswith('华南乔木 1.'):continue
        keep=[]
        for pt in poses:
            x,y=pt[:2]
            if (-645<x<-398 and abs(y-(.747*x+185))<76) or (-212<x<-63 and 52<y<114):
                species=int(key[-2:])%6
                idx=species if species!=5 else 1
                inst.data.setdefault(f'华南乔木 2.{idx:02}',[]).append(pt)
            else:keep.append(pt)
        inst.data[key]=keep
    print('Tree and garden placements:',sum(map(len,inst.data.values())),{i:sum(len(v) for k,v in inst.data.items() if k.startswith(f'华南乔木 {i}.')) for i in range(4)},flush=True)
    inst.save()
if __name__=='__main__':
    import sys
    if 'scatter' not in sys.argv:
        reset(ZONE);prototype()
    plant()
