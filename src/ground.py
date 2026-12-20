"""Ground, roads and river basins. Coordinates in metres from the library."""
from meshkit import *
from survey import buildings,load,readlayer,Map
import geo,pickle
from shapely import prepared
from shapely.ops import substring
rng=random.Random(3204)
# Survey clip and grouping boundary. Campus placement stays in the library's frame.
NORTH=Poly([(-772,-330),(-727,-225),(-605,-1),(-533,115),(-431,199),(-333,281),(-186,393),(4,519),(101,574),(178,592),(282,596),(390,573),(498,514),(332,241),(299,133),(276,19),(269,-89),(277,-171),(287,-256),(177,-245),(99,-248),(19,-257),(-66,-279),(-171,-316),(-272,-380),(-412,-497),(-517,-611)])
MING=Poly([(-326,-470),(-282,-422),(-136,-338),(-73,-324),(-48,-681),(-188,-730),(-280,-615),(-344,-531)])
GEZHI=Poly([(-467,-687),(-348,-555),(-203,-720),(-310,-793),(-355,-798)])
ZHISHAN=Poly([(-50,-704),(110,-676),(149,-977),(-6,-995),(-44,-894),(-53,-846)])
SHENSI=Poly([(-301,-821),(-169,-738),(-39,-873),(-10,-993),(-117,-1050)])
FENCE=Poly([(-349,-796),(-246,-704),(-183,-712),(-83,-832),(-220,-923),(-295,-848)])
FENCE=Poly([(-347,-792),(-251,-702),(-225,-699),(-184,-732),(-96,-833),(-220,-916),(-305,-839)])
CAMP=sh.union_all([NORTH,MING,GEZHI,ZHISHAN,SHENSI,FENCE]).buffer(6,join_style=2)
# Gentle crown on the two wooded hills by the lab and residential areas.
HILLS=[(-527,-381,105,97,21.5,.4),(-546,-387,80,74,4,-.5),(-441,26,53,77,12,-.37),(-413,45,49,47,5,0),(-223,-574,55,64,12.2,.43),(-268,296,35,36,9,0),(101,3,36,53,4.5,-.3),(616,287,169,136,13,.1)]
def height(x,y):
    val=0.
    for cx,cy,a,b,k,rot in HILLS:
        if abs(x-cx)>max(a,b)*1.1 or abs(y-cy)>max(a,b)*1.1:continue
        u,v=tr((x-cx,y-cy),-rot)
        t=1-(u/a)**2-(v/b)**2
        if t>0:val+=t**1.6*k
    return val
def groundmesh():
    zone='land';reset(zone)
    D,labels=load()
    b=buildings(D)
    greens=sh.union_all([g.Polygon(l.coords).buffer(0) for l in readlayer(D,'GZ_BJT_绿地','fs') if len(l.coords)>2])
    greens=greens.buffer(.30,join_style=2).buffer(-.30,join_style=2).simplify(.29)
    osm=list(geo.ways())
    geo_build={i:p for i,t,p in osm if 'building' in t}
    real={i:max(polys(p),key=lambda a:a.area) for i,p in enumerate(b) if p.area>200}
    real[7]=sh.union_all([geo_build[1388507281+j] for j in range(5)])
    real[37]=geo_build[1387922834]
    sports_data=json.load(open(BASE/'references/sports/footprints.json'))
    sp=sh.union_all([Poly(p).buffer(0) for p in sports_data.values()])
    # OSM separates the courtyard wings omitted in the hatched municipal figure.
    west=sh.union_all([geo_build[x] for x in [1388478339,1388478340,1388478342,1388478341,1388478337,1388478338,1388478314,1388478315,1388507275,1388507276,1388507278,1388507280,1388507274,1388507277,1388507279,1388478306,1388478307,1388478308,1388478304,1388478305,1388478301,1388478302,1388478303,1388478300]])
    built=sh.union_all([p for i,p in real.items() if i not in (13,14,19,21)]+[west,sp])
    reserved=built.buffer(.12,join_style=2)
    waters=dict((i,p) for i,t,p in geo.water_relations())
    # Widen the photographed extent by the waterfront business school and the viaduct.
    lake=sh.union_all([waters[19157639],waters[19159565],waters[19159889],waters[19159564],
        Poly([(-84,340),(-69,351),(-56,368),(-40,400),(-33,416),(-24,423),(40,423),(40,374),(21,368),(-28,353),(-68,341)]),
        Poly([(-181,181),(-149,196),(-121,202),(-121,214),(-184,190)]),
        Poly([(-127,62),(-113,85),(-88,85),(-87,66),(-98,55)]),
        Line([(-89,312),(-81,328),(-72,344)]).buffer(8)])
    lake=lake.buffer(2.5).buffer(-2.5).difference(built.buffer(1.0)).simplify(.58)
    ocean=sh.union_all([p for i,p in waters.items() if i not in (19157639,19159565,19159889,19159564)])
    ocean=ocean.intersection(rect(-5700,-3500,7200,5800)).simplify(1.3)
    water=lake.union(ocean)
    landscape=Mesh(zone,'01 · 小谷围与珠江','01  水岸 · 地貌')
    coast=rect(-15000,-15000,15000,15000).difference(ocean).difference(lake)
    roadbox=chain([(-383,-430),(-383.83,-464.1),(-382.2,-480.3),(-373.7,-496.23),(-322.7,-549.8),(-308.5,-569.59),(-301.42,-585.31),(-290.25,-609.8),(-284.9,-616.1)],17.2)
    landscape.slab(coast.difference(roadbox),-.26,'wild')
    landscape.slab(ocean,-3.15,'river');landscape.side(ocean,-3.32,-.26,'rock',True)
    landscape.slab(lake,-1.78,'pond');landscape.side(lake,-1.90,.035,'bank',True)
    landscape.slab(lake.buffer(.52).difference(lake),.07,'stonebank')
    landscape.save()
    # Urban and campus roads stored as a planar arrangement. One mesh per surface avoids overdraw.
    roads=[];paths=[];roadctx=[];mark=[];bridge=[];footbridges=[]
    def roadway(l,w,kind='local',tag=None):
        if l.length<.1:return
        if kind=='path':
            paths.append(l.buffer(w/2,quad_segs=4));return
        roads.append(l.buffer(w/2,quad_segs=5))
        roadctx.append((l,w,kind,tag))
    clip=rect(-2400,-2000,2400,2300)
    for i,t,p in osm:
        if not 'highway' in t or p.geom_type!='LineString' or not p.intersects(clip):continue
        hw=t['highway'];name=t.get('name','');x,y=p.centroid.coords[0]
        if t.get('tunnel')=='yes' or int(t.get('layer',0))<0:continue
        if hw in ('footway','pedestrian','path','steps','cycleway'):
            if not p.intersects(CAMP.buffer(140)):continue
            if abs(x)<70 and y>40 and y<460:continue
            if -155<x<-80 and 55<y<90:continue
            if -195<x<-71 and 122<y<227:continue
            if -120<x<30 and -375<y<-268:continue
            if -265<x<-184 and -812<y<-700:continue
            if 'bridge' in t and hw=='steps':continue
            roadway(p,2.4 if hw!='cycleway' else 3.6,'path')
            continue
        if t.get('bridge')=='yes' and hw in ('motorway','trunk','primary') and (p.centroid.y>740 or p.centroid.x>710):continue
        if name=='逸仙大道':continue
        if hw in ('motorway','trunk','primary','secondary','tertiary','primary_link','trunk_link','motorway_link','secondary_link','tertiary_link'):
            try:nlanes=int(t.get('lanes',2 if hw in ('tertiary','secondary','primary') else 1))
            except:nlanes=2
            w=max(4,nlanes*3.35+.8)
            roadway(p,w,'trunk',name)
        elif hw in ('living_street','service','unclassified','residential','road'):
            if abs(x)<64 and 48<y<289 and p.bounds[0]>-100:continue
            if abs(x)<12 and -50<y<55 and p.length>260:continue
            if -85<x<110 and 393<y<468 and p.bounds[0]<0:continue
            if -150<x<-45 and 52<y<83:continue
            if -290<x<-140 and -847<y<-715:continue
            if p.intersection(FENCE.buffer(-.3)).length>p.length*.42:continue
            if hw=='service':w=7.
            else:w=8.
            if p.length<37:w=5.4
            if name in ('谷风路','贝岗村大街'):w=12.6
            if p.length>395 and hw=='service':w=8.2
            if 285<y<355 and p.length>175:w=8.0
            if y<-390 and CAMP.contains(p.centroid) and not name:w=5.6
            roadway(p,w,'local',name)
    for s in (-1,1):
        roadway(Line([(16*s,351),(16*s,421),(16.4*s,428),(18*s,433),(22.5*s,439),(24.4*s,446),(24.4*s,545+16*s)]),9.8,'gate')
    roadway(Line([(-88,437),(-37,437),(-25,439),(14,439),(34,438),(81,437),(94,428)]),8.8,'local')
    roadway(Line([(-110,323),(-81,335),(-42,345),(-20,349),(14,351.5),(45,351.7)]),8.45,'local')
    # Smaller routes in the 2026 plan, including pedestrian approaches.
    for ps,w in [([(-133,76),(-161,51)],8),([(-104,84),(-187,84)],3.2),([(-147,211),(-115,211)],4),([(-88,331),(-72,302),(65,283)],2.7),([(-62,63),(-62,-52),(62,-52),(62,63)],7),([(-113,66),(-84,75),(-63,76)],7),([(-278,-159),(-369,-74),(-396,-28)],4),([(-291,-135),(-338,-73)],3.6), ([(53,-85),(53,-57)],5.2),([(-30,-84),(-30,-54)],4.5),([(30,-84),(30,-54)],4.5),([(62,-35),(159,-35)],4.4),([(-56,445),(-36,448),(-25,461)],4),([(-243,-293),(-153,-294),(-131,-294),(-72,-267)],4),([(-445,-457),(-483,-499)],4.5)]:
        if ps[0] in [(-104,84),(-147,211),(-88,331),(-278,-159),(-291,-135),(-445,-457)]:continue
        roadway(Line(ps),w,'path')
    road=sh.union_all(roads).buffer(2.1,quad_segs=4).buffer(-2.1,quad_segs=4).simplify(.11)
    # The lawn and the library forecourt are pedestrian only.
    plazas=sh.union_all([rect(-69,65,65,88),rect(-56,87,56,342),rect(-20.35,458,20.35,501.5),rect(-47,43.3,47,57.4),rect(-13.9,40,13.9,66),rect(-49,208.6,70,214.8)])
    road=road.difference(sh.union_all([rect(-50,65,50,336),rect(-20,445,20,504),FENCE,sp.buffer(.12)]))
    outer=road.buffer(1.95,quad_segs=3).simplify(.2)
    paths.extend([rect(-27.7,85,-22.3,347),rect(22.3,85,27.7,347),rect(-55.5,87,-49,282),rect(49.5,85,57,286),rect(-67,206.35,69,216.4),rect(-77,277.6,67,288.8),rect(-53.6,245.5,51.5,248.4)])
    # Footbridges over 谷河. Most crossings align on the transverse court axes.
    for x1,y1,x2,y2,width in [(-555,-260,-535,-238,5.4),(-508,-176,-494,-198,3.4),(-456,-141,-443,-159,3.5),(-412,-99,-393,-121,3.7),(-352,-30,-321,-64,3.8),(-286,-8,-272,-25,3.7),(-242,33,-227,12,3.65),(-197,69,-180,49,3.8),(-150,75,-78,75,14.5),(-194,165,-132,211,6.8),(-136,211,-103,211,6.8),(-442,-420,-414,-449,6.2),(-466,-474,-449,-507,5.3)]:
        l=Line([(x1,y1),(x2,y2)])
        footbridges.append((l,width))
        paths.append(l.buffer(width/2,cap_style=3))
    for i in range(6):
        x1,y1,x2,y2,_=[(-508,-176,-494,-198,3.4),(-456,-141,-443,-159,3.5),(-412,-99,-393,-121,3.7),(-352,-30,-321,-64,3.8),(-286,-8,-272,-25,3.7),(-242,33,-227,12,3.65)][i]
        u,v=x2-x1,y2-y1;d=hypot(u,v);u/=d;v/=d
        paths.append(Line([(x1-u*29,y1-v*29),(x2+u*13,y2+v*13)]).buffer(1.7))
    paths.extend([rect(-27.2,350,-21.1,431),rect(21.1,350,27.2,431),rect(-12,411,12,418),rect(-12,376,12,384)])
    path=sh.union_all(paths).simplify(.13)
    cut=sh.union_all([chain([(-383,-430),(-383.4,-455),(-383.83,-464.1),(-382.2,-480.3),(-373.7,-496.23)],14.23),chain([(-322.7,-549.8),(-308.5,-569.59),(-301.42,-585.31),(-290.25,-609.8),(-284.9,-616.1)],14.23)])
    road=road.difference(cut);outer=outer.difference(cut);path=path.difference(cut)
    # Green areas, including carefully adjusted corridors around the portal and stairs.
    middle=roundrect(0,394.25,21.45,79,4.3)
    nhedge=roundrect(0,451.15,38.8,14.4,5.4)
    glade=sh.union_all([middle,nhedge,rect(-10.15,499.0,10.15,507.1)])
    greens=greens.difference(sh.union_all([rect(-26.7,346,26.7,546),rect(-48,41.9,48,54.7),rect(-21.22,54.65,21.22,65.12),FENCE,rect(-11,494,11,516)]))
    greens=greens.union(rect(-22.3,216.4,22.6,277.6))
    greens=greens.union(circle(-45.0,-872.,21.64))
    greens=greens.union(sh.union_all([rect(-136.2,-115.,-91.4,-91.12),rect(-53.75,-223.6,-46.05,-98.3),rect(43.6,-237.,47.61,-163.9),rect(49.,-94.,90.,-91.35)]))
    greens=greens.difference(path.difference(rect(-48,238,48,255))).difference(road.buffer(.24)).difference(reserved).difference(water)
    greens=greens.union(glade).difference(rect(-11.85,41,11.85,54.65)).difference(rect(-10.58,241.55,10.58,256.63).union(rect(-8.55,239.84,8.55,258.34)))
    greens=compact(greens.difference(cut).difference(sh.union_all([rect(28,479,43,498),rect(-43,479,-28,498)])),.14,.55)
    # Soft terrain uses a fixed shade; hard surfaces are modelled as separate shells.
    hard=sh.union_all([CAMP,outer,path,plazas]).difference(water).difference(road)
    deck=sh.union_all([rect(-26.9,348,26.9,444),rect(-152,67,-60,85),path,outer])
    hard=hard.union(deck.intersection(water.buffer(1)).difference(road)).difference(FENCE)
    hard=compact(hard.difference(cut),.05,.24)
    stone=Mesh(zone,'02 · 校院铺地与道路边缘','02  校园 · 道路')
    stone.prism(hard,-.42,.00,'pave')
    stone.prism(road,-.395,.012,'asphalt')
    curb=road.buffer(.235,quad_segs=2).difference(road).intersection(CAMP.buffer(80)).difference(sp).difference(cut.buffer(.3))
    stone.prism(compact(curb,.06,.08),-.01,.145,'curb')
    stone.save()
    lawn=Mesh(zone,'03 · 草坪与花园','01  水岸 · 地貌')
    greenmain=greens.intersection(rect(-22.3,87.6,22.55,343.9))
    lawns=[('turf',greenmain),('grass',greens.difference(greenmain))]
    for mat,a in lawns:
        lawn.prism(a,0.0,.105,'soil',mat)
        lawn.rim(a,.095,.128,.037,'edge')
    lawn.save()
    lmesh=Mesh(zone,'04 · 月影坡与林地','01  水岸 · 地貌')
    for k,(cx,cy,a,b,high,rot) in enumerate(HILLS):
        if k==1 or k==3:continue
        vs=[];fs=[];step=3 if a<88 else 4
        n=math.ceil((max(a,b)+18)/step)
        for j in range(-n,n+1):
            for i in range(-n,n+1):
                x=cx+i*step;y=cy+j*step;h=height(x,y)
                vs.append((x,y,h+.04 if h>.111 else -.55))
        for j in range(2*n):
            for i in range(2*n):
                o=j*(2*n+1)+i
                if max(vs[v][2] for v in (o,o+1,o+2*n+1,o+2*n+2))<0:continue
                fs.extend([(o,o+1,o+2*n+2),(o,o+2*n+2,o+2*n+1)])
        lmesh.emit(vs,fs,'meadow',True)
    lmesh.save()
    bridge=Mesh(zone,'05 · 水榭与栈桥','02  校园 · 道路')
    for i,(l,w) in enumerate(footbridges):
        (x1,y1),(x2,y2)=l.coords
        f=bridge.localframe(x1,y1,atan2(y2-y1,x2-x1));L=l.length
        f.block(L*.5,0,-.46,L+.3,w,.55,'pale')
        f.block(L*.5,0,.09,L+.35,w-.25,.014,'concrete')
        if i in [10]:continue
        for s in (-1,1):
            f.block(L*.5,(w*.5-.1)*s,.09,L,.24,.18,'stonebank')
            if i in (8,9):
                f.block(L*.5,(w*.5-.4)*s,.24,L-.2,.75,.7,'hedge')
                f.block(L*.5,(w*.5-.4)*s,.09,L-.15,.89,.26,'stonebank')
            else:
                for z in (.39,.54,.69,.84,1.11):
                    f.tube((0,(w*.5-.13)*s,z),(L,(w*.5-.13)*s,z),.038 if z>1 else .019,'rail',6)
                for t in interval(.05,L-.05,1.8):f.block(t,(w*.5-.13)*s,.14,.07,.07,1.,'rail')
            for t in interval(.3,L-.3,10):f.cyl(t,w*.28*s,-2.24,.32,1.9,'stonebank',9)
    for p in polys(lake.intersection(outer),4):
        bridge.prism(p,-.87,-.32,'stonebank')
    bridge.save()
    # Road markings: lane dividers and solid shoulders, clipped at intersections.
    traffic=Mesh(zone,'06 · 交通标线','02  校园 · 道路')
    def stripe(l,dist,m,w,period=None,f=.56,margin=0):
        offsets=lines(l.offset_curve(dist,quad_segs=4,join_style=2)) if abs(dist)>.001 else [l]
        for a in offsets:
            if a.length<=2*margin+.14:continue
            if margin:a=substring(a,margin,a.length-margin)
            if period:
                t=0
                while t<a.length-.28:
                    seg=substring(a,t,min(a.length,t+period*f));t+=period
                    if seg.geom_type=='LineString':traffic.slab(chain(seg,w),.037,m)
            else:traffic.slab(chain(a,w),.032,m)
    # Retain unbroken lines on the boulevard and place the crossings by hand.
    for l,w,kind,tag in roadctx:
        if (l.length<250 and l.intersection(cut).length>12) or not l.intersects(rect(-1340,-1280,1340,1400)) or l.length<15 or kind=='gate':continue
        if kind=='trunk':
            n=max(1,round((w-.8)/3.35))
            for k in range(1,n):stripe(l,w*(k/n-.5),'paint',.15,9,.52,2.)
            for s in (-1,1):stripe(l,(w/2-.22)*s,'paint',.139,margin=1.9)
        elif w>6.7 and (l.length>125 or tag) and not l.intersects(sp.buffer(-1.)):
            stripe(l,0,'yellow',.145,7,.49,margin=4.1)
            for s in (-1,1):stripe(l,(w/2-.31)*s,'paint',.126,margin=3.2)
    for s in (-1,1):
        for cx,lo,hi in [(16,355.9,430.15),(24.4,446.6,513)]:
            for shift in (-4.24,4.24):
                traffic.block((cx+shift)*s,(lo+hi)/2,.024,.142,hi-lo,.006,'paint')
            for t in np.arange(lo+1,hi-2.,5.7):
                traffic.block(cx*s,t,.024,.155,2.45,.005,'paint')
        for xx,yy in [(16,361),(16,423),(24.4,455),(24.4,507)]:
            for x in (xx-2.1,xx+2.1):
                sig=s
                f=traffic.localframe(x*s,yy,0 if sig==1 else pi)
                f.block(0,-.95,.038,.22,3.2,.005,'paint')
                f.face([(-.68,.25,.043),(.68,.25,.043),(0,2.1,.043)],'paint')
        for yy,cx in [(352.3,16),(463,24.4),(500,24.4)]:
            for t in range(-5,6):
                traffic.block(cx*s+t*.824,yy,.04,.4,3.3,.005,'paint')
        for k in (0,1):
            y=482+12*k;traffic.block(s*24.4,y,.045,9.1,.24,.006,'yellow')
        for k in range(-3,4):traffic.block(s*24.4+k*1.34,488,.043,.19,12,.005,'yellow')
    traffic.save()
    guide=Map((-830,-1090,520,705),1.03)
    guide.show(hard,'#d9d5cb');guide.show(road,'#797d7c');guide.show(water,'#6aa7bb');guide.show(path,'#e0ccc2')
    guide.show(greens,'#92ac71');guide.show(built,'#bb6851');guide.show(sp,'#c38d75');guide.show(FENCE,'#a58b77')
    guide.end('build/maps/model.png')
    data=dict(real=real,green=greens,water=water,lake=lake,ocean=ocean,road=road,hard=hard,path=path,built=built,osm=geo_build,sports=sp,centers=roadctx,bridges=footbridges)
    with open(BASE/'build/maps/ground.pkl','wb') as fh:pickle.dump(data,fh)
    print('Land cover',round(greens.area),len(roadctx),len(real))
def site():
    with open(BASE/'build/maps/ground.pkl','rb') as fh:return pickle.load(fh)
if __name__=='__main__':groundmesh()
