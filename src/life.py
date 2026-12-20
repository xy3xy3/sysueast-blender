"""Courtyard life, persons at architectural scale, buses, parked vehicles, campus signage."""
from buildingkit import *
from ground import site,CAMP,FENCE
from shapely.prepared import prep
from shapely.strtree import STRtree
import geo
ZONE='life';BIKE='27  通勤 · 共享单车与停车棚';CARS='28  交通 · 车辆与划线';STREET='29  照明与指引';PEOPLE='30  校园 · 师生日常'
seed=random.Random(6709);R=seed.uniform;C=seed.choice;I=seed.randint
def sedan(col,name):
    m=Mesh(ZONE,name,CARS,prototype=True)
    # Lofted lower body and a recessed glazing band. +X is the direction of travel.
    def section(x,w,z0,z1,top):
        return [(x,-w*.83,z0),(x,-w,z0+.09),(x,-w,z1-.115),(x,-w*top,z1),(x,w*top,z1),(x,w,z1-.115),(x,w,z0+.09),(x,w*.83,z0)]
    frames=[(-2.32,.81,.22,.684,.82),(-2.13,.91,.16,.874,.91),(-1.49,.928,.149,.9,.941),(.06,.943,.14,.827,.96),(1.42,.93,.15,.811,.94),(2.105,.895,.189,.735,.96),(2.34,.758,.262,.547,.89)]
    pts=[section(*r) for r in frames]
    for A,B in zip(pts,pts[1:]):
        for n in range(8):m.face([A[n],B[n],B[(n+1)%8],A[(n+1)%8]],col,sm=True)
    m.face(pts[0],col);m.face(pts[-1],col,flip=True)
    m.block(-.21,0,.71,2.398,1.18,.61,'glass3')
    windows=[(-1.86,.803,.838),(-1.12,.696,1.358),(-.83,.699,1.452),(.23,.712,1.429),(.58,.705,1.288),(1.19,.745,.821)]
    for j,((x,wd,z),(u,v,h)) in enumerate(zip(windows,windows[1:])):
        m.face([(x,-wd,z),(u,-v,h),(u,v,h),(x,wd,z)],'deepglass' if j in [0,4] else col)
        for s in (-1,1):
            m.face([(x,wd*s,z),(u,v*s,h),(u,.869*s,.801),(x,.869*s,.801)],'deepglass',flip=s<0)
            m.tube((x,wd*s,z),(u,v*s,h),.035,col,6)
    for s in (-1,1):
        for j in [-1.21,-.36,.51]:
            m.tube((j,s*.854,.785),(j-.011,s*.696,1.41),.048,'frame' if j<0 else col,6)
        for x in (-1.427,1.43):
            m.tube((x,s*.766,.328),(x,s*.968,.328),.337,'rubber',16,cap=True)
            m.tube((x,s*.953,.328),(x,s*.978,.328),.219,'metal',15,cap=True)
            m.tube((x,s*.976,.328),(x,s*.987,.328),.131,'frame',12,cap=True)
        m.ball(.654,s*.934,.88,.154,.161,.083,col,7,4)
        m.ball(2.219,.544*s,.596,.126,.267,.071,'sunlit',9,4)
        m.box(-2.295,.55*s,.596,.121,.44,.132,'signal')
        m.box(0,.94*s,.44,2.44,.022,.03,'metal')
    m.box(2.331,0,.321,.061,.86,.188,'rubber')
    m.box(2.374,0,.316,.04,.46,.127,'blue')
    m.box(-2.364,0,.411,.03,.46,.13,'green')
    m.save()
def shuttle():
    m=Mesh(ZONE,'校车 · 岐关',CARS,prototype=True)
    p=roundrect(0,0,10.67,2.49,.38)
    m.prism(p,.32,3.07,'white')
    m.prism(p.buffer(.013),1.33,2.88,'glass3')
    m.prism(p.buffer(-.052),3.06,3.27,'pale')
    m.block(-1.41,0,3.265,5.1,1.87,.274,'alu')
    for s in (-1,1):
        for xx in interval(-5.,5.,1.24):m.box(xx,1.263*s,2.1,.067,.052,1.56,'dark')
        for x in (-3.39,3.52):
            m.tube((x,s*1.12,.49),(x,s*1.273,.49),.5,'rubber',16,cap=True)
            m.tube((x,s*1.268,.49),(x,s*1.29,.49),.287,'alu',12,cap=True)
        m.box(0,s*1.257,.565,9.47,.037,.328,'red')
        m.box(0,s*1.262,1.09,9.94,.028,.12,'green')
        for x in (-.38,4.54):m.box(x,s*1.271,1.585,1.04,.061,2.384,'deepglass')
        m.box(5.329,s*.876,.697,.089,.41,.167,'sunlit')
        m.box(-5.32,s*1.01,.897,.133,.181,.57,'signal')
    m.save()
def bike(id,col,motor=False,moving=False):
    m=Mesh(ZONE,id,BIKE,prototype=True)
    for x in (() if moving else (-.564,.566)):
        radius=.326 if not motor else .256
        n=15
        for i in range(n):
            a=tau*i/n;b=a+tau/n
            p=(x+radius*cos(a),0,radius+radius*sin(a));q=(x+radius*cos(b),0,radius+radius*sin(b))
            m.tube(p,q,.045 if motor else .025,'rubber',4)
            if not motor:
                m.tube((x+radius*.94*cos(a),0,radius+radius*.94*sin(a)),(x+radius*.94*cos(b),0,radius+radius*.94*sin(b)),.014,col,4)
            if i%3==0:m.tube(p,(x,0,radius),.008,'metal',3)
        m.tube((x,-.09,radius),(x,.087,radius),.185 if motor else .046,'metal',9,cap=True)
    if not motor:
        for a,b,c,t in [((-.56,.0,.33),(-.174,0,.798),col,.027),((-.56,0,.33),(-.012,0,.323),col,.025),((-.004,0,.324),(-.236,0,.91),'blackmetal',.032),((-.184,0,.76),(.394,0,.84),col,.029),((.394,0,.84),(-.002,0,.334),col,.042),((.566,0,.33),(.389,0,.88),col,.033),((.394,0,.84),(.34,0,1.09),col,.026)]:
            m.tube(a,b,t,c,5)
        m.ball(-.251,0,.913,.147,.096,.045,'blackmetal',8,4)
        m.tube((0,-.036,.33),(0,.036,.33),.122,'frame',9,cap=True)
        for sign in (() if moving else (-1,1)):
            m.box(.101*sign,sign*.122,.337,.085,.123,.032,'rubber')
            m.tube((.101*sign,sign*.093,.337),(0,.072*sign,.337),.012,'metal',4)
        m.block(.617,0,.721,.271,.316,.04,'frame')
        for z in (.812,.923):
            for s in (-1,1):
                m.box(.615,.157*s,z,.28,.021,.022,'frame');m.box(.615+.136*s,0,z,.022,.31,.021,'frame')
                m.block(.615+.136*s,.157*s,.722,.025,.021,.213,'frame')
    else:
        m.block(-.15,0,.236,.883,.38,.16,'rubber')
        m.ball(-.373,0,.501,.414,.212,.223,col,9,5)
        m.ball(-.396,0,.724,.376,.218,.095,'rubber',9,4)
        m.tube((.57,0,.25),(.425,0,1.),.054,'metal',7)
        m.tube((.482,0,.884),(.284,0,.32),.137,col,8,.12)
        m.ball(.46,0,.943,.153,.219,.137,col,8,4)
        m.ball(.596,0,.941,.052,.094,.091,'white',7,4)
        m.box(-.774,0,.55,.042,.23,.114,'signal')
        if seed.random()<.65:m.box(-.722,0,.914,.313,.39,.261,col)
    m.tube((.374,-.31,1.047),(.374,.31,1.047),.024,'blackmetal',7)
    if moving:
        for x in (-.564,.566):
            for sign in (-1,1):
                m.tube((x,.073*sign,.343),(-.167 if x<0 else .40,.034*sign,.786),.015,col,7)
                m.tube((x,.055*sign,.346),(x,.072*sign,.694),.009,'metal',5)
            for j in range(24):
                a=.46+j*.11
                def p(theta,dy):return (x+.368*cos(theta),dy,.351+.368*sin(theta))
                m.face([p(a,-.046),p(a,.046),p(a+.111,.046),p(a+.111,-.046)],'frame' if j%7 else col)
            if x<0:
                m.block(x,0,.721,.55,.149,.021,'frame')
                m.box(x-.296,0,.60,.051,.097,.062,'signal')
                m.tube((x-.258,0,.698),(x-.289,0,.59),.011,'rail',7)
        for x in np.arange(.49,.754,.036):
            for side in (-1,1):
                m.tube((x,.153*side,.73),(x,.153*side,.93),.004,'frame',4)
        for yy in (-.29,.19):m.tube((.374,yy,1.045),(.374,yy+.113,1.045),.028,'rubber',7)
        for side in (-1,1):
            m.tube((-.56,side*.068,.318),(-.011,side*.068,.328),.018,'blackmetal',6)
    else:m.tube((-.03,.0,.31),(-.237,.124,0),.014,'rail',4)
    m.save()
def lamp(id,h,sz=1,dual=False):
    m=Mesh(ZONE,id,STREET,prototype=True)
    m.cyl(0,0,.002,.193,.56,'metal',9,.123)
    m.cyl(0,0,.523,.112,h-.52,'alu',8,.046)
    for s in [1,-1] if dual else [1]:
        pts=[(0,0,h*.663),(.21*s,0,h*.831),(.77*s,0,h*.93),(1.51*s,0,h*.986),(2.39*s,0,h)]
        for a,b in zip(pts,pts[1:]):m.tube(a,b,.051,'alu',6)
        m.box(2.49*s,0,h-.01,.76,.27,.12,'metal')
        m.box(2.59*s,0,h-.086,.61,.24,.021,'sunlit')
    m.save()
def pedestrian(index):
    m=Mesh(ZONE,f'在校师生 {index:02}',PEOPLE,prototype=True)
    upper=C(['#ebe4d8','#e9e9e3','#dba995','#e3c272','#79a0ad','#465662','#a2ae96','#98b2c0','#924747','#ead3ba','#476565','#867681'])
    lower=C(['#304359','#2f343c','#665e53','#333538','#846d59','#5a797f'])
    skin=C(['#b98064','#d49873','#d59e81','#cd9174','#e2b693'])
    hair=C(['#211c18','#2d2421','#1d1b19','#2e2924']);sole=C(['#f6f1e5','#3f3735','#a89178'])
    # +X forward. Small head, structured shoulders and articulated limbs.
    stride=R(.04,.48) if index%3 else .02
    for s in (-1,1):
        k=(.045+s*stride*.47,s*.108,.535)
        foot=(s*stride*.73,s*.095,.078)
        m.tube((0,s*.084,.955),k,.091,lower,7,.074)
        m.tube(k,foot,.076,lower if index%4 else skin,7,.047)
        m.ball(foot[0]+.058,foot[1],.064,.142,.059,.064,sole,8,4)
        shoulder=(.013,s*.181,1.403)
        elbow=(-s*stride*.26,s*.214,1.157)
        hand=(-s*stride*.57+.055,s*.192,.953)
        if index%4==1:hand=(.27,s*.075,1.21)
        m.tube(shoulder,elbow,.068,upper,7,.049)
        m.tube(elbow,hand,.048,skin if index%2 else upper,6,.037)
        m.ball(*hand,.045,.046,.074,skin,7,4)
        m.ball(*shoulder,.078,.07,.073,upper,7,4)
    m.ball(.0,0,.961,.134,.17,.136,lower)
    levels=[(.901,.137,.176),(.968,.129,.17),(1.134,.103,.154),(1.34,.133,.193),(1.405,.113,.207),(1.462,.088,.132)]
    vs=[];fs=[]
    for i,(z,rx,ry) in enumerate(levels):
        for j in range(10):
            a=tau*j/10;vs.append((.024*(z-.901)+cos(a)*rx,sin(a)*ry,z))
            if i:
                u=(i-1)*10+j;v=(i-1)*10+(j+1)%10;fs.append((u,v,v+10,u+10))
    m.emit(vs,fs,upper,True)
    m.cyl(.033,0,1.443,.058,.139,skin,8)
    m.ball(.048,0,1.611,.112,.094,.138,skin,10,6)
    m.ball(.023,0,1.683,.118,.104,.096,hair,10,5)
    m.ball(-.007,0,1.637,.089,.1,.11,hair,9,6)
    m.ball(.155,0,1.609,.019,.014,.023,skin,8,5)
    for side in (-1.,1.):
        m.ball(.036,.091*side,1.614,.022,.019,.03,skin,8,5)
        m.ball(.147,.036*side,1.647,.008,.012,.006,'#493e38',6,4)
    if index%3==2:m.ball(-.036,0,1.57,.088,.097,.187,hair,9,5)
    if index%6==1:m.ball(.068,0,1.733,.164,.113,.064,C(['#b48a6c','#385160','#e8e1d4']),9,4)
    if index%3==1:m.box(.242,0,1.242,.051,.094,.178,'blackmetal')
    if index%3:
        bag=C(['#293139','#5b3227','#ccb999','#272931','#657277'])
        m.ball(-.156,0,1.21,.121,.168,.224,bag,9,5)
        for s in (-1,1):m.tube((-.121,s*.106,1.37),(.064,s*.146,1.417),.025,bag,5)
    m.save()
def furniture():
    m=Mesh(ZONE,'长凳',STREET,prototype=True)
    for s in (-1,1):
        m.block(.765*s,0,0,.152,.525,.42,'grey')
        m.block(.765*s,.235,.33,.055,.068,.488,'blackmetal')
    for yy in np.arange(-.214,.251,.104):m.box(0,yy,.466,2.09,.089,.071,'walnut')
    for z in (.641,.777):m.box(0,.232,z,2.09,.083,.125,'walnut')
    m.save()
    m=Mesh(ZONE,'分类回收桶',STREET,prototype=True)
    for s in (-1,1):
        m.block(.26*s,0,.064,.467,.443,.778,'green' if s==1 else 'metal')
        m.block(.26*s,0,.776,.431,.395,.103,'void')
        m.block(.26*s,0,.896,.504,.509,.097,'blackmetal')
        m.box(.26*s,-.223,.536,.209,.017,.122,'white')
    m.save()
    m=Mesh(ZONE,'路口指引牌',STREET,prototype=True)
    m.cyl(0,0,.018,.076,3.09,'frame',8)
    for i in range(3):
        m.block(0,0,2.07+i*.339,1.75,.102,.27,'green')
        for side in (-1,1):
            f=m.localframe(0,0,pi if side==1 else 0.)
            inscription(f,.052,2.221+i*.339,['图书馆','公共教学楼','行政会议中心'][i],.128,1.24,-.073,'white')
            dx=-.677 if i!=1 else .628;sign=-1 if i!=1 else 1
            f.box(dx,-.064,2.210+i*.339,.166,.022,.019,'white')
            for u in (-1,1):f.tube((dx+sign*.083,-.064,2.21+i*.339),(dx,-.064,2.21+i*.339+.063*u),.013,'white',5)
    m.save()
def make_models():
    for i,hexcode in enumerate(['deded7','282d34','a6abae','e1ded8','42505b','b84139','d6d9d6','64777b','777778']):
        sedan('car_'+hexcode,'私家车 '+str(i))
    shuttle()
    for i,col in enumerate(['yellow','blue','orange','green','white','ink','red','metal','blue','blackmetal']):bike('两轮 '+str(i),col,i>=4)
    for i,col in enumerate(('yellow','blue','orange','green')):
        bike('单车车架 '+str(i),col,moving=True)
        m=Mesh(ZONE,'单车车轮 '+str(i),BIKE,prototype=True)
        for j in range(48):
            a=tau*j/48;b=tau*(j+1)/48
            def wheel(angle,r=.323):return (r*cos(angle),0,r*sin(angle))
            m.tube(wheel(a),wheel(b),.0212,'rubber',8)
            m.tube(wheel(a,.302),wheel(b,.302),.0112,col,6)
            if j%2==0:m.tube(wheel(a,.299),(.035*cos(a+.5),.052*(-1)**(j//2),.035*sin(a+.5)),.0022,'rail',4)
        m.tube((0,-.086,0),(0,.086,0),.043,'rail',12,cap=True)
        m.box(.177,0,.078,.063,.011,.021,'yellow');m.save()
    for i in range(18):pedestrian(i)
    lamp('白色弯臂路灯',7.75);lamp('双臂高灯',10.85,dual=True)
    furniture()
def scatter(D):
    inst=Instances(ZONE)
    wood=np.load(OUT/'grove'/'placements.inst')
    obstacles=[]
    for k,V in wood.items():
        if not k.startswith(('华南乔木','大王椰')):continue
        for x,y,z,*_ in V:
            if abs(x)<860 and abs(y)<1140:obstacles.append(Point(x,y).buffer(.415,quad_segs=3))
    trees=STRtree(obstacles)
    outside=prep(sh.union_all([D['built'].buffer(.25),D['water'].difference(D['road'].buffer(.42)),FENCE,rect(-59,479,59,499)]))
    block=prep(sh.union_all([D['built'].buffer(.19),D['green'].buffer(-.13),D['water'].difference(D['road'].buffer(.51)),FENCE]))
    cover=Mesh(ZONE,'自行车棚与充电点',BIKE)
    parking=Mesh(ZONE,'停车位与停车标线',CARS)
    occ=[]
    def free(p):return not block.intersects(p) and not len(trees.query(p,predicate='intersects'))
    def park(x,y,L,a,awning=False,scootor=False):
        row=cover.localframe(x,y,a)
        count=round(L/.93)
        for u in range(count):
            if R(0,1)<.178:continue
            xx,yy=row.xy((u-(count-1)/2)*.936+R(-.118,.118),R(-.207,.232))
            ang=a+pi*.5+R(-.41,.46)
            ph=lbox(xx,yy,1.93,.567,ang)
            if not free(ph):continue
            occ.append(ph)
            inst.add('两轮 '+str(I(4,9) if scootor or R(0,1)<.37 else I(0,3)),xx,yy,.113 if y>50 else .052,ang,R(.934,1.089),(R(-.094,.016),0))
        if not awning:return
        for i,(u,w) in enumerate(fitspan(-L/2,L/2,5.08)):
            pt=row.xy(u,0)
            if not free(lbox(*pt,w,2.42,a)):continue
            row.block(u,-1.14,.01,.114,.114,2.518,'metal')
            row.block(u,-1.06,.56,.41,.196,.29,'green')
            row.tube((u,-1.14,2.49),(u,1.33,2.81),.087,'metal',6)
            row.tube((u,-1.14,1.78),(u,.23,2.6),.06,'metal',6)
            row.face([(u-w*.5,-1.36,2.541),(u+w*.5,-1.36,2.541),(u+w*.5,1.46,2.851),(u-w*.5,1.46,2.851)],'cool')
            for v in (-1.329,1.41):row.box(u,v,(2.55 if v<0 else 2.86),w,.11,.15,'alu')
    for pos in [(-16.74,56.51,8.29,-.14),(16.69,56.56,8.36,.18),(-17,-49.3,24.47,0.),(27.6,-49.,27,0),
        (115,84.58,59,0,True,True),(107.,79.82,49,0,True),(116.,67.52,41,.0,True,True),(158.8,38.31,42,1.246,True,True),
        (182.,92.3,57,1.263,True),(206.,171.55,43,1.24,True,True),(226.72,221.41,27,1.24,True),(50.1,-52.38,29,0),
        (77,119.9,11,pi/2),(74,177.9,13,pi/2),(72.,235,22,pi/2),(83.7,295.01,43,0),
        (-12.4,-235.27,66.75,0),(17.79,-250.21,51.,.22,True),(-186.12,-117.29,51,.11,True),
        (-118.73,-99.15,51,0,True,True),(-263.1,-154.9,25,.65),(-317.6,-74.91,24,.64),(-83.83,-376.93,39,.114,True,True),
        (-207.3,-449.13,42,.68,True),(-272.48,-490.37,57,.786,True),(-294.38,-532.08,38,.76),(-155,-664.,35,.627),
        (-96.83,-626.2,53,.094,True,True),(64.08,-739.79,55,.092,True),(82,-799,42,.091,True,True),(52,-918,41,.088,True),
        (-82.5,-857,36,.647,True),(-159.83,-923.12,43,.645,True),(-283.61,-640.14,59,.74,True),(-357.22,-694.,41,.718),
        (-136.73,-776.1,43,-.74,True),(-70.9,-715.48,58,.35,True),(45.9,487.,22.,1.57),(167.,479.,34,0)]:
        park(*pos)
    cover.save()
    def lot(x,y,n,a=0):
        f=parking.localframe(x,y,a)
        for j in range(n):
            off=(j-(n-1)*.5)*2.605
            loc=f.xy(off,0)
            q=lbox(*loc,2.55,5.04,a)
            if not free(q):continue
            occ.append(q)
            f.box(off-1.273,0,.084,.087,5.2,.018,'paint')
            f.box(off,2.52,.079,2.57,.091,.015,'paint')
            f.box(off,2.1,.139,1.05,.107,.14,'dark')
            if R(0,1)<.64:
                inst.add('私家车 '+str(I(0,8)),*f.xy(off+R(-.13,.13),R(-.17,.17)),.054,a+pi/2+C([0,pi])+R(-.044,.044),R(.93,1.04))
    for loc in [(73.4,-108.16,16),(73.4,-117.82,16),(179.2,-26.4,23),(182,-17.3,22),(48,511,12,1.571),
               (243,496.,26),(247,486.,25),(163,288.76,26),(195,271.54,11),(109.,57.3,17),
               (-134,-103.52,23),(-172,-119.12,14),(-192.,-112.,15),(-248,-160.1,9,.69),
               (-591,29.,28,.81),(-561,85.2,27,.691),(-624.,-146,20,.765),(-671.,-175,13,.79),(-745,-274,18,pi/2),(-528,-573.,21,.69),(-201,-414,16,.63),
               (310,300,13,-.43),(283,401,24,pi/2),(265.,149,23,1.24),(-100.,-629.,16,.1),(80.,-979,21,.1),(123.,-979.,12,.1)]:lot(*loc)
    parking.prism(circle(-45,-872,22.71).difference(circle(-45,-872,21.74)),.051,.381,'redshade','pale')
    parking.slab(circle(-45,-872,12.64).difference(circle(-45,-872,10.89)),.161,'square')
    parking.cyl(-45,-872,.11,.179,15.72,'alu',13,.084)
    for a in np.linspace(0,tau,14,endpoint=False):
        x,y=-45+1.16*cos(a),-872+1.16*sin(a)
        parking.tube((-45,-872,14.7),(x,y,15.88),.063,'white',6)
        parking.ball(x,y,15.91,.18,.19,.24,'sunlit',8,4)
    parking.save()
    parking_tree=STRtree(occ)
    def parkfree(pt):
        return not len(parking_tree.query(pt,predicate='intersects'))
    # Pin lamp posts to each external road verge, never on the main lawn.
    for l,w,kind,tag in D['centers']:
        if l.length<35:continue
        if kind=='local' and abs(l.centroid.x)<60 and l.centroid.y>12:continue
        for d in np.arange(14,l.length-4,31 if kind!='trunk' else 46):
            P=l.interpolate(d);Q=l.interpolate(d+1)
            a=atan2(Q.y-P.y,Q.x-P.x)
            if abs(P.x)>1370 or abs(P.y)>1400:continue
            x,y=tr((0,w*.5+.77),a,P.x,P.y)
            if -38<x<38 and 57<y<517:continue
            pt=Point(x,y)
            if outside.contains(pt) or D['road'].contains(pt) or not parkfree(pt) or len(trees.query(pt)):continue
            inst.add('白色弯臂路灯' if kind!='trunk' else '双臂高灯',x,y,.02,a-pi/2)
    for s in (-1,1):
        for q,y in enumerate(interval(96.,334.,18.76)):
            if abs(y-211)<6 or abs(y-283)<7:continue
            x=s*26.58
            inst.add('长凳',x,y,.075,-s*pi/2)
            if q%3==0:inst.add('分类回收桶',x,y+1.96,.083,-s*pi/2)
        for t in (95.,202.,224.,274.,291.,338.):
            inst.add('路口指引牌',s*27.44,t,.02,pi if t in (95,224,291) else 0)
        for j in range(7):
            xx=-151-j*45;yy=51.77-j*35.43+15.89*s
            if free(Point(xx,yy)):inst.add('长凳',xx,yy,.1,.666)
    # Buses and cars elsewhere in the context. Featured moving traffic is keyframed separately.
    feat=[]
    for j,(l,w,k,tag) in enumerate(D['centers']):
        if l.length<43 or l.distance(Point(0,0))>1750 or k=='gate':continue
        if k=='local' and l.length>1000:continue
        if tag in ('大学城广外西路','大学城外环东路','大学城中环东路') and l.distance(Point(0,0))<800 and l.length>433:continue
        if k=='local' and abs(l.centroid.x)<52 and l.centroid.y>0:continue
        for dd in np.arange(12.+R(0,53),l.length-9.,R(66.,103.) if k=='trunk' else R(85,160)):
            p=l.interpolate(dd);q=l.interpolate(dd+1)
            if abs(p.x)<105 and p.y>286:continue
            a=atan2(q.y-p.y,q.x-p.x)
            v=C([-1,1]);x,y=tr((0,v*(w*.248-.25)),a,p.x,p.y)
            if outside.intersects(Point(x,y)) or not parkfree(Point(x,y)):continue
            if not D['road'].contains(Point(x,y)):continue
            if -416<x<-275 and -615<y<-431:continue
            inst.add('私家车 '+str(I(0,8)),x,y,.025,a+(pi if v>0 and k!='trunk' else 0.),R(.96,1.053))
    for l,w,k,tag in D['centers']:
        if k=='local' and l.length>1000 and not (BASE/'src/data/traffic.json').exists():
            p=l.interpolate(l.length*.81);q=l.interpolate(l.length*.81+2)
            a=atan2(q.y-p.y,q.x-p.x)
            inst.add('校车 · 岐关',*tr((0,-2.13),a,p.x,p.y),.07,a)
            break
    def person(x,y,a,s=None,z=.066,force=False):
        pt=Point(x,y)
        if not force and (outside.contains(pt) or not parkfree(pt) or len(trees.query(pt)) or D['road'].contains(pt)):return
        if -28.9<x<-21 and 102<y<206:return
        if abs(x)<20. and 447<y<508:return
        if 6<x<18 and 238<y<259:return
        if -510<x<-381 and -208<y<-93:return
        if abs(x)<53.4 and 55<y<89:
            if 71.45<y<74.06 or 76.91<y<84.78 or 4.67<abs(x)<8.34:return
            z=.066
        if abs(x+114)<29 and 64<y<89:return
        inst.add(f'在校师生 {I(0,17):02}',x,y,z,a,s or R(.85,1.06))
    for x,y,spread,n in [(0.,73.3,8.45,23),(25.,75.,10.1,11),(-42.,73.,7.84,8),(-67.,76.,7.,5),(0,491,5.2,7),(-10.,481.,3.4,4),(34.38,478.,2.1,8),(-32.,501.,3.6,5),(11.,249.,3.1,4),(-86.6,207,6.1,9),(69.,105,8.,9),(70.,159,5.,7),(73.,179,6.,8),(73.,221,6.,5),(77.,285,4.,7),(122.,90.,9.,10),(-42.,-48.,7.6,8),(24.,-53.,9.,8),(-28.,-207,16,9),(-272.,-503.,18,15),(-134.,-441.6,8.,9),(-115.,-637.,14.,11),(-73.,-708.,8.,9),(-585.,-277.,8.,6),(-185.,-198.,12.,5)]:
        pts=[]
        for _ in range(n):
            u,v=R(-spread,spread),R(-spread,spread)
            if min([hypot(u-i,v-j) for i,j in pts]+[10])<.62:continue
            pts.append((u,v))
            person(x+u,y+v,R(-pi,pi),z=.123 if y<434 else .073)
    for s in (-1,1):
        for _ in range(13):
            y=R(96,337);person(24.4*s+R(-1.3,1.13),y,C([-1,1])*pi/2,z=.032)
    for l,width in D['bridges']:
        for j in range(I(0,4)):
            p=l.interpolate(R(.09,.91),normalized=True);person(p.x,p.y,.62,z=.109,force=True)
    for area in [(-306,-310,31,52,13),(190,-138,33,57,18),(-74,-149,14,47,28),(-114,-235,36,24,21),(-202,-161,24,8,6)]:
        x,y,w,d,n=area
        if x==-202:continue
        for _ in range(n):person(x+R(-w,w),y+R(-d,d),R(-pi,pi),z=.148,force=True)
    # Small groups around the lake steps, research entrances and campus dining rooms.
    for x,y,n,width in [(-149.,337.,21,9.),(-129.,356.,13,9.),(-176.,332.,11,7.),(243.,357.,24,9.),
                    (148.,393.,17,11.),(-107.,-632.,25,8.),(-85.,-717.,13,9.),(-548.,-256.,11,6.),
                    (-41.,-898.,14,9.),(-46.,-842.,16,9.),(-178.,-503.,10,9.),(-207.,-448.,17,9.),
                    (-306.,-495.,10,8.),(-248.,-462.,13,8.),(30.,-169.,9,7.),(120.,-162.,11,7.)]:
        for j in range(n):
            tx=x+R(-width,width);ty=y+R(-width,width)
            if sh.contains_xy(D['green'],tx,ty):continue
            person(tx,ty,R(-pi,pi),z=.039)
    inst.save()
    print('Parked cycles',sum(len(v) for k,v in inst.data.items() if k.startswith('两轮')),'students',sum(len(v) for k,v in inst.data.items() if k.startswith('在校')),'vehicles',sum(len(v) for k,v in inst.data.items() if k.startswith('私家车')))
if __name__=='__main__':
    reset(ZONE);make_models();scatter(site())
