"""Residential precinct: the four gardens, dining halls, footbridge and autumn 2026 works."""
from buildingkit import *
from ground import site,FENCE
ZONE='dorm'
ADDED='22  生活区 · 公共服务'
def balcony(m,x,y,L,ang,H,N,style,wall,vacated=False):
    f=m.localframe(x,y,ang)
    n=round(L/(3.85 if style!='shen' else 3.45))
    W=L/n;step=(H-.34)/N
    f.block(L/2,0,.12,L,.25,H-.27,'glass3')
    for j in range(n+1):
        u=j*W
        f.block(u,-.78,.04,.252,1.94,H+.07,'ivory' if j%3 else 'pale')
        if j%2==0:f.block(u+.19,-1.57,.23,.103,.16,H-.45,'metal')
        if j==n:continue
        for k in range(N):
            z=k*step+.29;x0=u+W*.5
            f.block(x0,-.164,z+.07,W-.37,.2,step-.35,r.choice(['glass','glass3','deepglass','deepglass','glass2','glass4']))
            f.box(x0+.34,-.33,z+.5*step,.096,.15,step-.22,'alu')
            f.box(x0,-.33,z+.75*step,W-.23,.14,.091,'alu')
            f.box(x0,-1.59,z+.569,W,.21,.941,wall if style=='zhi' else 'cream' if style=='shen' else 'glass4')
            if style!='zhi':f.box(x0,-1.74,z+.589,W-.49,.051,.506,'metal' if style=='shen' else 'alu')
            f.box(x0,-1.65,z+1.123,W,.118,.108,'rail')
            # Small household details set back behind the rail, varied occupancy.
            if r.random()<.49:
                for a in range(r.randint(1,3)):
                    xx=x0-W*.29+.69*a+r.uniform(-.19,.21)
                    items=(xx,-1.18,z+1.785+r.uniform(-.14,.069),.44,.058,r.uniform(.48,.89),r.choice(['cream','brick','grey','ivory','metal','ink','blue','pale','flag']))
                    if not vacated:f.box(*items)
            if j%2==0 and k>0:
                f.box(x0+.98,-.73,z+step-.59,.92,.54,.67,'pale')
                f.box(x0+1.07,-1.011,z+step-.59,.54,.061,.49,'metal')
    for k in range(N+1):
        z=.205+k*step
        f.box(L*.5,-.88,z,L+.35,1.96,.228,'ivory')
    f.box(L*.5,-.961,H+.133,L+.69,2.27,.383,wall)
def student_dorm(D,i,group,no,style,H):
    p=D['real'][i]
    x,y,L,T,ang=oriented(p)
    m=Mesh(ZONE,group.split(' · ')[-1]+str(no)+'号 · 宿舍',group,origin=(x,y,0),angle=ang)
    wall='ocre' if style=='ming' else 'sand' if style=='zhi' else 'apartment'
    p=local(p,x,y,ang)
    # Each flower-shaped housing block is composed of two long, separately roofed bars.
    for side in (-1,1):
        camb=1.48 if side>0 else 1.82
        length=L-camb
        if style=='shen':length-=5.44
        if style=='zhi' and side<0:length-=2.71
        cx=side*(camb/2-.42) if style!='shen' else side*2.72
        dy=T*.5;W=(dy-3.17)-1.71;yy=(dy-1.71-W/2)*side
        pl=lbox(cx,yy,length,W)
        deck(m,pl,H-.51,wall,'roof',par=.47)
        balcony(m,cx+side*(length*.5-.44),(dy-1.71)*side,length-.88,pi if side>0 else 0.,H-.51,7,style,wall,vacated=(i==54))
        for s in (-1,1):
            f=m.localframe(cx+s*length/2,yy,s*pi/2)
            for k in range(6):
                f.box(0,-.103,3.64+k*3.37,W+.21,.26,.117,'cream')
            f.box(0,-.122,1.61,W+.24,.28,2.79,wall)
            f.block(-s*side*(W/2-.42),-.136,.09,.85,.37,H-.16,'ivory')
        # Common-corridor side.
        f=m.localframe(cx,yy-side*W/2,0 if side==1 else pi)
        for k in range(7):
            f.box(0,-.09,.35+(k+.47)*(H-.62)/7,length-1.65,.198,1.53,'glass3')
            f.box(0,-.207,.35+(k+.28)*(H-.62)/7,length-.79,.48,.155,'pale')
        for u in interval(-length/2+.44,length/2-.44,3.59):f.block(u,-.28,.15,.24,.56,H-.63,wall)
        # Reflective top floor service deck, rails and solar hot-water rack.
        for off in (-1,1):
            for u in interval(-length/2+.82,length/2-.82,6.64):
                m.cyl(u+cx,yy+off*(W/2-.36),H-.15,.047,.79,'rail',5)
            m.box(cx,yy+off*(W/2-.36),H+.56,length-.94,.09,.097,'metal')
        # Shallow racks as visible in the dormitory aerial.
        if style=='ming':
            for u in interval(-length/2+2.14,length/2-2.14,1.63):m.block(u+cx,yy,H-.34,.19,W*.81,.34,'alu')
            for t in range(4):m.block(cx,yy+(t-1.5)*1.57,H+.024,length-3.08,.29,.28,'metal')
            m.block(cx,yy+side*2.45,H+.485,length-2.76,1.61,.221,'ivory')
        else:
            for t in (-1.,1.):m.block(cx,yy+t*W*.31,H-.459,length-2.02,.158,.139,'pale')
            if r.random()<.54:acbank(m,cx,yy,H-.35,4,.73)
    # Two communal vertical circulation cores and a new external lift shaft.
    for j,s in enumerate((-1.,1.)):
        xx=(L/2-7.19)*s
        m.block(xx,0,0,6.41,7.63,H+.36,wall)
        boxhouse(m,xx,0,H+.36,5.51,5.81,2.34,mat='ivory',vent=True)
        f=m.localframe(xx+s*3.2,0,s*pi/2)
        for k in range(7):f.box(0,-.127,2.18+k*3.3,5.17,.34,1.48,'glass3')
        if j==0 or style!='shen':
            m.block(xx+s*4.44,0,.09,2.63,3.46,H+1.88,'ivory')
            m.block(xx+s*5.74,0,.2,.24,1.77,H+.01,'glass4')
            for k in range(7):m.box(xx+s*5.92,0,3.41+k*3.38,.28,1.99,.24,'alu')
        m.block(s*(L*.5-.27),0,3.14,5.47,6.93,.32,'pale')
        m.block(s*(L*.5-.26),0,.08,3.49,7.24,.213,'grey')
    if style=='ming':
        m.block(.2,.22,H-.46,11.33,6.56,.55,'pale')
    if style=='shen':
        for s in (-1,1):m.cyl(s*(L/2-7.11),0,0,3.54,H+.07,'apartment',24)
    m.save()
def living(D):
    for i,no in [(23,1),(24,2),(25,3),(27,5),(28,8),(30,7),(31,10),(32,9),(33,12)]:
        student_dorm(D,i,'18  学生公寓 · 明德园',no,'ming',24.95)
    for i,no in [(39,1),(40,2),(43,3),(45,4),(46,5),(47,6),(49,7),(50,8),(53,9),(54,10)]:
        student_dorm(D,i,'19  学生公寓 · 至善园',no,'zhi',24.63)
    for i,no in [(48,5),(52,6),(51,7),(55,8),(56,9),(57,10)]:
        student_dorm(D,i,'20  学生公寓 · 慎思园',no,'shen',23.75 if no<7 else 23.9)
    for i,no,h,n in [(34,2,34.7,11),(35,1,34.7,11),(37,3,25,7)]:
        m=Mesh(ZONE,'格致园'+str(no)+'号 · '+('教职工公寓' if no<3 else '研究生宿舍'),'21  师生公寓 · 格致园')
        p=D['real'][i].simplify(.96)
        if no==3:
            x,y,L,W,a=oriented(p)
            strips=[lbox(*tr((0,t),a,x,y),L-4.5,12.39,a) for t in (-33.41,-15.52,15.52,33.41)]
            p=sh.union_all([*strips,lbox(*tr((-32,0),a,x,y),12.01,73.44,a),lbox(*tr((.5,0),a,x,y),11.96,71.61,a)])
        generic(m,p,h-.58,n,'cream' if i!=37 else 'sand','flat',t=3.95,terrace=.62,det=0)
        for A,B,L,a in edge_pairs(p):
            if L<10:continue
            f=m.localframe(*A,a)
            if i==37 and L<17:continue
            for k in range(n):
                z=k*(h-.63)/n
                f.box(.5*L,-.56,z+.29,L,1.34,.226,'ivory')
                f.box(.5*L,-1.08,z+.697,L,.18,.76,'sand' if i==37 else 'pale')
            for u in interval(.29,L-.29,3.96):f.block(u,-.83,.14,.184,.91,h-.44,'ivory')
            if L>23:acbank(m,*f.xy(12.,3.),h-.38,4,.76,a)
        x,y=p.representative_point().coords[0]
        boxhouse(m,x,y,h-.53,6.43,6.77,2.82,mat='cream')
        m.save()
def public(D):
    for i,name,H,N in [(26,'明德园4号 · 门诊部',12.55,3),(29,'明德园6号 · 活动服务中心',16.45,3),(36,'第一、第五食堂',19.5,4),(44,'第三、第四食堂与学生活动中心',19.5,4)]:
        p=D['real'][i].simplify(1.01)
        m=Mesh(ZONE,name,ADDED)
        wall='sand' if i==36 else 'brick' if i==44 else 'cream' if i==26 else 'redlight'
        generic(m,p,H-.61,N,wall,'clinic' if i in (26,29) else 'flat',t=5.21,terrace=.58,det=0)
        for A,B,L,t in edge_pairs(p):
            if L<9:continue
            f=m.localframe(*A,t)
            glazing(f,L/2,2.47,L-.31,4.24,1.46,4.2,'green','alu',.076,.156,trans=True)
            f.box(L/2,-1.25,4.76,L+.18,2.8,.46,'ivory')
            for x in interval(.28,L-.28,5.97):f.cyl(x,-2.32,.11,.169,4.61,'pale',10)
            for k in range(1,N):
                z=(H-.61)*(k+.55)/N
                f.box(L*.5,-.24,z-1.45,L+.16,.69,.32,'pale')
            if L>26:acbank(m,*f.xy(L/2,3.21),H-.5,6,.81,t)
            if L>32:
                f.box(L*.5,-.21,H-1.21,L,.62,.51,wall)
                for off in (0.2,.72):f.box(L*off,-.28,H*.55,2.18,1.12,H*.81,wall)
        if i==36:
            cx=-125.31;cy=-682.21
            m.cyl(cx,cy,.06,14.72,H-.42,'brick',45)
            bendwall(m,arcline(cx,cy,14.77,0,tau,42),.58,18.72,4,'glass','alu',True,.092,.61,1.62)
            m.cyl(cx,cy,H-.12,15.29,.33,'pale',46)
            m.cyl(cx,cy,H+.19,12.8,.21,'roof',44)
            m.ball(cx,cy,H+.17,9.86,9.86,3.33,'cool',36,10)
            for a in np.linspace(0,tau,22,endpoint=False):
                pts=[(cx+9.91*cos(a)*sin(v),cy+9.91*sin(a)*sin(v),H+.235+3.32*cos(v)) for v in np.linspace(0,pi/2,10)]
                for A,B in zip(pts,pts[1:]):m.tube(A,B,.059,'metal',6)
            for x,y,a in [(-91.55,-661,.093),(-151.8,-683.9,.77)]:
                solar(m,x,y,H-.44,36.23,8.82,a)
            boxhouse(m,-152.13,-674.32,H-.54,9.71,7.4,2.21,.68,'sand')
        if i==44:
            for qx,qy in [(-67.2,-824.6),(-66.12,-740.96)]:
                m.cyl(qx,qy,.06,7.31,H+.11,'red',28)
                for z in np.arange(4.,18.,4.28):m.cyl(qx,qy,z,7.34,.46,'pale',28)
                m.cyl(qx,qy,H+.11,7.34,.28,'roof',28)
            solar(m,-82.17,-771.58,H-.54,49.51,12.44,-1.456)
            acbank(m,-110,-762,H-.52,9,.96,.3)
        if i==29:
            x,y,L,W,a=oriented(p);solar(m,x,y,H-.39,L*.67,W*.41,a)
            for s in (-1,1):
                a1=a+pi if s==1 else a
                ax,ay=tr((0,s*(W*.5)),a,x,y)
                f=m.localframe(ax,ay,a1)
                for u,b in fitspan(-L/2,L/2,6.36):
                    f.box(u,-.31,4.13,b-.23,.43,.81,r.choice(['green','blue','cream','redshade','orange']))
        m.save()
def skywalk():
    m=Mesh(ZONE,'人行过街天桥与教学区南门',ADDED)
    # Bridge descends into the living district near Mingde. Underground passage is represented at its mouths.
    A=(-118.93,-293.0);B=(-89.92,-358.0)
    f,L=facet(m,A,B);w=3.43
    f.block(L/2,0,5.46,L,w,.62,'grey');f.block(L/2,0,6.09,L,w,.113,'square')
    for s in (-1,1):
        f.box(L/2,w*.488*s,6.31,L,.16,.42,'pale')
        for z in (6.63,6.86,7.09,7.31):f.box(L/2,w*.488*s,z,L,.068,.067,'rail')
        for x in interval(.17,L-.17,1.7):f.block(x,w*.49*s,6.19,.073,.079,1.22,'rail')
    for u in [1.54,9.6,L*.484,L-6.,L-1.07]:f.cyl(u,0,.02,.47,5.52,'pale',14,.54)
    for xx,s in [(0,1),(L,-1)]:
        ff=f.part(xx,0,s*pi/2);ff.block(0,0,5.46,3.71,3.62,.72,'pale')
        for i in range(54):
            z=6.19*(1-i/54)
            ff.block(1.92+i*.444,0,z-.37,.46,3.15,.4,'grey')
            if i%3==0:
                for q in (-1,1):ff.block(1.92+i*.444,q*1.51,z,.065,.066,1.2,'rail')
        for q in (-1,1):
            ff.tube((1.82,1.51*q,7.38),(25.67,1.51*q,1.24),.047,'rail',7)
            ff.tube((1.85,1.56*q,6.05),(25.69,1.56*q,-.088),.21,'pale',5)
    for x,y,a in [(-52.46,-271.4,.28),(-133.5,-381.29,.038),(-49.21,-718.1,1.32),(-751.22,-289.71,1.04)]:
        pavilion(m,x,y,0,10.57,4.14,4.13,1,a,'red','glass')
        m.block(x,y,4.15,12.12,5.18,.57,'pale',a)
    m.save()
def works():
    m=Mesh(ZONE,'研究生公寓 · 2026 秋季施工围蔽','23  建设中的校园')
    # The grades and temporary equipment are a representation of the announced phase,
    # not a claim that an identifiable machine is currently at this point.
    m.prism(FENCE,-.31,.035,'soil','sand_a48765')
    for A,B,L,t in edge_pairs(FENCE):
        f=m.localframe(*A,t)
        for u,w in fitspan(0,L,4.17):
            f.block(u,0,.04,w,.17,2.41,'#48736d')
            f.block(u-w/2,-.078,.03,.093,.26,2.56,'white')
            f.block(u,-.128,.39,w-.11,.048,.26,'#b2c3ad')
        f.block(L/2,0,2.48,L,.29,.127,'white')
        f.block(L/2,0,.13,L,.32,.21,'grey')
    for x,y,L,W,a in [(-284,-782,66.,32.,.724),(-239,-748,34.,23.,.66),(-232,-847,79.,38.,.62),(-166,-796,57.,34.,.62)]:
        f=m.localframe(x,y,a)
        f.block(0,0,.045,L,W,.085,'sand_8d7357')
        for xx in interval(-L*.47,L*.47,4.55):
            for yy in interval(-W*.412,W*.412,5.96):f.cyl(xx,yy,.151,.624,.188,'grey',9)
        for s in (-1,1):
            f.block(0,s*W/2,.07,L,.29,.31,'ashlar')
            f.block(0,s*W/2,.42,L,.15,.21,'yellow')
        for k in range(4):
            f.ball(r.uniform(-.41,.4)*L,r.uniform(-.43,.44)*W,.184,r.uniform(3,6),r.uniform(2,4),r.uniform(.876,2.8),'sand_a8865f',10,5)
    for x,y,a in [(-311,-786,.73),(-213,-886,.656),(-198,-743,-.83),(-139,-838,.617)]:
        f=m.localframe(x,y,a)
        for j in range(3):
            f.block(j*6.,0,.18,5.94,5.32,3.08,'ivory')
            f.block(j*6.,0,3.28,6.12,5.62,.18,'blue')
            f.block(j*6.,-2.69,.96,3.69,.09,1.35,'glass')
    for j in range(16):
        x=r.uniform(-317,-123);y=r.uniform(-888,-725)
        if not FENCE.buffer(-11).contains(Point(x,y)):continue
        f=m.localframe(x,y,.64)
        for off in np.arange(-1,1,.24):f.box(0,off,.46,9.51,.21,.54,r.choice(['grey','metal','redshade','slate']))
    # Low rotary piling equipment and dust screens, arranged inside the enclosure.
    for x,y,a in [(-202,-845,.5),(-274,-763,.63)]:
        f=m.localframe(x,y,a)
        for s in (-1,1):f.block(0,s*1.63,.17,7.29,1.01,1.11,'dark')
        f.block(0,0,1.34,6.56,3.89,1.83,'orange')
        f.block(1.62,1.14,2.81,2.75,1.62,1.85,'glass3')
        f.block(1.62,1.14,4.6,2.91,1.71,.21,'white')
        f.block(4.22,0,.46,.81,1.32,17.78,'yellow')
        f.tube((0,0,2.69),(4.11,0,10.),.26,'metal',10)
        f.cyl(4.93,0,.13,.218,18.13,'dark',10)
    m.save()
def november_work(D):
    # 4 Nov 2026 — 2 Jun 2027, SYSU General Affairs notice 960.
    # Perimeter only; there is no evidence for a full-height scaffold wrap.
    x,y,L,W,a=oriented(D['real'][54])
    m=Mesh(ZONE,'至善园十号 · 11月起整栋修缮围蔽','23  建设中的校园',origin=(x,y,0),angle=a)
    perimeter=lbox(0.,0.,L+4.32,W+4.32)
    assert not world(perimeter,x,y,a).intersects(D['road'])
    for P,Q,w,t in edge_pairs(perimeter):
        f=m.localframe(*P,t)
        for u,dx in fitspan(0.,w,2.79):
            f.block(u,0,.01,dx,.154,2.33,'#2a675b')
            f.block(u-dx*.5,-.017,.02,.094,.211,2.41,'pale')
            for z in (.19,2.115):f.box(u,-.085,z,dx,.039,.11,'#ded9c3')
        f.block(.5*w,0,2.34,w,.226,.076,'alu')
        for u in interval(.9,w-.9,8.07):f.cyl(u,0,2.41,.052,.102,'signal',6)
        if w>45:
            for s in (-1,1):
                f.block(w/2+s*1.601,-.152,.013,3.19,.112,2.55,'#596a6f')
                for k in range(12):f.block(w/2+s*(.15+.26*k),-.249,.156,.071,.083,2.24,'#939b95')
            f.block(w/2,-.105,2.57,7.41,.405,.639,'#1b493e')
            inscription(f,w*.5,2.91,'至善园十号修缮工程',.361,1.32,-.353,'white')
            for u in (w/2-5.2,w/2+5.2):
                f.block(u,-.141,1.,2.18,.081,.77,'white')
                f.block(u,-.196,1.576,2.18,.058,.192,'signal')
                inscription(f,u,1.318,'施工区域',.272,1.31,-.245,'glyph')
    # A small portion of the roof laid out for waterproofing. No inferred new floor.
    for cx,cy,ww,dd in [(-8.18,-8.14,15.28,4.63),(9.5,7.46,6.61,4.91)]:
        for j in range(6):
            m.box(cx,cy+dd*(j-2.5)/6,24.396,ww,dd/6-.028,.07,'#515654' if j%2 else '#616462')
        for j in range(4):m.tube((cx+ww*.41+j*.32,cy-1.,24.512),(cx+ww*.41+j*.32,cy+.2,24.512),.121,'tar',9,cap=True)
    for j in range(3):
        m.block(-17+j*1.72,8.32,24.24,1.56,2.41,.625,'#608489')
        for k in (-.44,.44):m.box(-17+j*1.72+k,8.32,24.88,.045,2.4,.038,'#d9d7c6')
    m.save()
if __name__=='__main__':
    reset(ZONE);d=site();living(d);public(d);skywalk();works();november_work(d)
