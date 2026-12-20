"""Shared facade, mechanical plant, glazing, roof garden, and dimensional lettering tools."""
from meshkit import *
from functools import lru_cache
r=random.Random(5608)
WIN=['glass','glass','glass','glass3','glass2','glass4','deepglass']
def fitspan(a,b,step,trim=0):
    a+=trim;b-=trim
    if b<=a:return []
    n=max(1,round((b-a)/step));w=(b-a)/n
    return [(a+(i+.5)*w,w) for i in range(n)]
def facet(m,A,B):
    return m.localframe(*A,atan2(B[1]-A[1],B[0]-A[0])),hypot(A[0]-B[0],A[1]-B[1])
def fen(f,x,z,w,h,th=.105,depth=.19,frame='alu',pane=None,split=2,trans=.74,y=0,blind=True,sill=True,bal=False):
    """x, z are centred on the opening. Outside is -Y."""
    if w<.3 or h<.4:return
    if pane is None:pane=r.choice(WIN)
    f.box(x,y-.048,z,w,.136,h,'frame')
    f.box(x,y-.13,z,w-.13,.051,h-.13,pane)
    if blind and r.random()<.27:
        h1=r.uniform(.16,.85)*(h-.18)
        f.box(x,y-.164,z+(h-.16-h1)/2,w-.165,.028,h1,r.choice(['glass4','glass3','curtain','glass2']))
    if th>0:
        for sx in (-1,1):f.box(x+sx*(w-th)*.5,y-.115,z,th,depth,h,frame)
        for sz in (-1,1):f.box(x,y-.118,z+sz*(h-th)*.5,w,depth,th,frame)
    if sill:f.box(x,y-.194,z-h/2-.041,w+.15,.42,.112,'pale')
    for i in range(1,split):f.box(x-w*.5+i*w/split,y-.187,z,.069,.076,h-.06,frame)
    if trans:f.box(x,y-.19,z-h/2+trans*h,w,.075,.072,frame)
    if bal:
        f.box(x,y-.54,z-h/2+.4,w+.35,.079,.85,'glass4')
        f.box(x,y-.54,z-h/2+.87,w+.4,.089,.073,'white')
def glazing(f,x,z,w,h,dx=1.6,dy=3.5,pane='glass',frame='frame',th=.082,depth=.15,y=0,trans=False,low=False,rand=False):
    if min(w,h)<.3:return
    f.box(x,y-.036,z,w,.094,h,pane)
    xx=fitspan(x-w/2,x+w/2,dx)
    zz=fitspan(z-h/2,z+h/2,dy)
    for i,(u,span) in enumerate(xx):
        if rand:
            for v,t in zz:
                if r.random()<.48:f.box(u,y-.097,v,span-.05,.037,t-.04,r.choice([pane,'glass2','glass3','glass','deepglass']))
        if i==0:f.box(x-w/2,y-.15,z,th,depth,h,frame)
        f.box(u+span/2,y-.15,z,th,depth,h,frame)
    for j,(v,t) in enumerate(zz):
        if not j:f.box(x,y-.153,z-h/2,w+.09,depth,th,frame)
        f.box(x,y-.153,v+t*.5,w+.09,depth,th,frame)
        if trans:f.box(x,y-.134,v+.20*t,w,depth*.94,th*.71,frame)
        if low:f.box(x,y-.135,v-t*.37,w,depth*.96,th*.79,frame)
def caproof(m,p,z,wall='ivory',surf='roof',h=.82,w=.24,sill='pale',over=.19):
    q=p.buffer(over,join_style=2) if over else p
    m.prism(q,z-.26,z,sill,surf)
    m.rim(q,z,w,h,wall)
    m.rim(q.buffer(.043,join_style=2),z+h,w+.082,.093,sill)
def deck(m,p,h,wall,roof='roof',base=0,par=.67):
    m.prism(p,base,h-.12,wall,roof,cap=base>.25)
    caproof(m,p,h,wall,roof,par,.21)
def solar(m,x,y,z,w,d,a=0,mode=1):
    """Low-tilt PV assemblies with perimeter lips and joint strips."""
    if w<.65 or d<.5:return
    f=m.localframe(x,y,a,z);n=max(1,round(d/2.03));row=d/n;nx=max(1,round(w/1.064))
    f.box(0,0,.136,w-.18,d-.13,.27,'slate')
    for j in range(n):
        yc=-d/2+(j+.5)*row
        low=.26;up=.26+(.17 if mode else .04)
        f.face([(-w/2,yc-row/2+.048,low),(w/2,yc-row/2+.048,low),(w/2,yc+row/2-.048,up),(-w/2,yc+row/2-.048,up)],'pv' if j%3 else 'pv2')
        f.box(0,yc+row/2-.04,up-.031,w+.035,.072,.092,'alu')
        if mode:
            f.box(0,yc+row/2-.03,(low+up)/2-.02,w,.08,up-low,'frame')
    for x1 in interval(-w/2,w/2,1.12):
        f.box(x1,0,.361 if mode else .306,.041,d,.15 if mode else .039,'alu')
    for s in (-1,1):f.box(s*w*.5,0,.298,.099,d,.24,'metal')
def ac(m,x,y,z,a=0,sz=1,fan=True):
    f=m.localframe(x,y,a,z);w=1.4*sz;d=1.19*sz;h=1.38*sz
    f.block(0,0,.035,w,d,h,'pale')
    f.block(0,-d/2,.17,w*.86,.03,h*.74,'dark')
    for yy in (-1,1):
        f.block(w*.5*yy,0,.13,.05,d*.86,h*.8,'metal')
    if fan:
        f.cyl(0,0,h+.046,d*.395,.074,'dark',14)
        f.cyl(0,0,h+.12,d*.14,.06,'metal',8)
        for i in range(5):f.box((i-2)*.145*sz,0,h+.147,.034,d*(.76-.047*(i-2)**2),.026,'alu')
    else:f.block(0,0,h+.04,w*.86,d*.85,.036,'frame')
def acbank(m,x,y,z,n,sz=1,a=0,gap=1.67):
    f=m.localframe(x,y,a,z)
    f.box(0,0,.063,gap*n*sz,1.68*sz,.118,'grey')
    for i in range(n):ac(m,*f.xy((i-(n-1)/2)*gap*sz,0),z+.10,a,sz)
    f.box(0,.87*sz,.48,gap*n*sz,.17,.22,'metal')
def boxhouse(m,x,y,z,w,d,h,a=0,mat='brick',vent=True):
    f=m.localframe(x,y,a,z)
    f.block(0,0,0,w,d,h,mat);f.block(0,0,h,w+.23,d+.21,.18,'pale')
    f.block(0,0,h+.18,w-.36,d-.38,.04,'roofgray')
    if vent:
        f.block(-w*.22,-d/2,.18,min(w*.28,1.58),.12,min(h-.27,2.25),'frame')
        f.box(w*.25,-d/2,h*.57,w*.32,.18,h*.43,'dark')
        for dz in range(5):f.box(w*.25,-d/2-.11,h*(.385+dz*.09),w*.34,.18,.048,'metal')
def garden(m,x,y,z,w,d,rows=2,cols=4,a=0):
    f=m.localframe(x,y,a,z);dx=w/cols;dy=d/rows
    for j in range(rows):
        for i in range(cols):
            xx=dx*(i-(cols-1)*.5);yy=dy*(j-(rows-1)*.5)
            f.block(xx,yy,.012,dx-.56,dy-.54,.176,'pale')
            f.block(xx,yy,.189,dx-.82,dy-.86,.071,r.choice(['grass','turf','meadow']))
def ladder(m,x,y,z,h,a=0):
    f=m.localframe(x,y,a,z)
    for s in (-1,1):f.block(s*.33,-.20,.03,.052,.063,h+.1,'metal')
    for z0 in np.arange(.17,h,.38):f.box(0,-.2,z0,.666,.047,.049,'metal')
def pavilion(m,x,y,z,w,d,h,n=1,a=0,wall='red',base='glass',sides=(0,1,2,3)):
    p=lbox(x,y,w,d,a)
    m.prism(p,z,z+h-.124,wall,'roof',cap=z>.2)
    caproof(m,p,z+h,wall,h=.52,over=.09)
    for i,(A,B,L,ang) in enumerate(edge_pairs(p)):
        if i not in sides or L<3:continue
        f=m.localframe(*A,ang)
        for k in range(n):
            mid=z+(k+.53)*h/n
            glazing(f,L/2,mid,L-1.8,h/n*.62,1.72,h/n,base,'frame',.093,trans=True,rand=False)
def panel_wall(f,L,H,N,mode='brick',z0=0,trim=.75,t=4.2,wall=None,bays=None,detail=1):
    """Facade bays: split upper glass, independent sills, solar shades and vertical piers."""
    if L<1.2:return
    pitch=(H-z0)/N
    if L>4.8 and mode in ('lab','school','flat','wing','grid','small','brick','dorm','class','labred','clinic','white'):
        f.box(L/2,-.069,H-.37,L+.02,.28,.17,'pale')
    spans=fitspan(0,L,t,trim if L>3 else .28)
    if bays:spans=[((j+.5)*(L-2*trim)/bays+trim,(L-2*trim)/bays) for j in range(bays)]
    if L<2.52 or not spans:return
    if mode in ('slit','mechanic'):
        for k in range(N):
            fen(f,L*.5,z0+pitch*(k+.55),L*.58,min(.96,pitch*.28),split=max(1,int(L/1.75)),th=.058,frame='frame',trans=0,blind=False,sill=False)
        return
    if mode=='glazed':
        glazing(f,L/2,(z0+H)*.5,L-1,H-z0-.74,t*.45,pitch,'green','frame',.091,.22,trans=True,rand=detail>0);return
    for j,(x,w) in enumerate(spans):
        if w<.78:continue
        if mode in ('school','labred','grid','class'):
            wid=(.32 if mode=='class' else .38)
            f.box(x-w*.5,-.245,(H+z0)*.5,wid,.61,H-z0,wall or ('ivory' if mode!='labred' else 'brick'))
            if j==len(spans)-1:f.box(x+w*.5,-.245,(H+z0)*.5,wid,.61,H-z0,wall or ('ivory' if mode!='labred' else 'brick'))
        if mode in ('labred','class','grid'):
            f.box(x,-.088,(H+z0)/2,w-.34,.185,H-z0-.75,'dark' if mode!='grid' else 'glass3')
        if mode=='lab':
            f.box(x-w*.5,-.126,(H+z0)/2,.23,.35,H-z0-.1,wall or 'red')
        for k in range(N):
            z=z0+pitch*(k+.53);frame='frame' if mode in ('brick','lab','school','labred','class') else 'alu'
            pane=r.choice(WIN)
            if r.random()<.05:pane='honey'
            wid=w*{'wing':.73,'brick':.67,'lab':.81,'labred':.85,'small':.61,'school':.915,'clinic':.79,'flat':.75,'class':.88,'grid':.88}.get(mode,.71)
            h=pitch*{'school':.73,'labred':.694,'small':.53,'class':.727,'clinic':.64}.get(mode,.62)
            if detail:
                fen(f,x,z,wid,h,.072,.157,frame,pane,split=max(2,round(wid/1.2)),trans=.75,y=-.12 if mode in ('labred','grid','class') else -.003,blind=True,sill=mode not in ('labred','class'))
            else:
                f.box(x,-.12,z,wid,.215,h,pane)
                f.box(x,-.238,z,wid*.024,.065,h,'frame');f.box(x,-.232,z+.22*h,wid,.06,.057,'alu')
            if mode in ('class','school','grid'):
                f.box(x,-.265,z-.486*pitch,w-.16,.55,.24,'ivory')
                if mode=='class' and k>=1:
                    for dz in range(3):f.box(x,-.41,z+(.13+dz*.065)*pitch,w-.29,.28,.073,'alu')
            if mode=='labred':
                f.box(x,-.217,z-.46*pitch,w-.2,.238,.43,wall or 'brick')
def generic(m,p,H,N,wall='brick',style='brick',base=0,det=1,roof='roof',terrace=.74,minl=2.5,t=4.2):
    deck(m,p,H,wall,roof,base,terrace)
    for A,B,L,ang in edge_pairs(p):
        if L<minl:continue
        f=m.localframe(*A,ang)
        mode=style if L>5.8 else 'slit'
        panel_wall(f,L,H-.28,N,mode,z0=base,trim=.6,t=t,detail=det)
        if L>6.8 and base<.3:f.box(L*.5,-.095,.39,L,.25,.6,'grey')
def ledge(m,p,z,mat='pale',depth=.12,h=.09):
    m.prism(p.buffer(depth,join_style=2).difference(p.buffer(-.02,join_style=2)),z,z+h,mat)
def pillars(f,L,height,n,mat='white',rad=.41,off=-.82,z=.01):
    for x in interval((L/n)*.5,L-(L/n)*.5,L/n):
        f.cyl(x,off,z,rad,height,mat,12)
        f.cyl(x,off,z+height-.43,rad,.43,mat,12,rad*1.29)
        f.cyl(x,off,z,rad*1.22,.26,'grey',12)
def arcline(x,y,r,a0,a1,n=24):
    return [(x+r*cos(t),y+r*sin(t)) for t in np.linspace(a0,a1,n+1)]
def bendwall(m,coords,low,high,n,base='green',frame='metal',ribs=True,th=.095,r=.092,start=0):
    for A,B in zip(coords,coords[1:]):
        f,L=facet(m,A,B)
        f.face([(0,0,low),(L,0,low),(L,0,high),(0,0,high)],base)
        if ribs:f.box(0,-.094,(low+high)/2,th,.196,high-low,frame)
        for z in np.linspace(low,high,n+1):
            f.box(L*.5,-.108,z,L+.098,.234,r,frame)
        if start:
            for z in np.linspace(low,high,n+1)[:-1]:f.box(L*.5,-.104,z+start,L+.072,.23,.07,frame)
@lru_cache(None)
def get_text(text):
    from fontTools.ttLib import TTFont
    from fontTools.pens.basePen import BasePen
    f=TTFont('/System/Library/Fonts/Hiragino Sans GB.ttc',fontNumber=1)
    gs=f.getGlyphSet();cm=f.getBestCmap();em=f['head'].unitsPerEm
    class Contours(BasePen):
        def __init__(self,gs):super().__init__(gs);self.shapes=[];self.vs=[]
        def _moveTo(self,p):self.vs=[p]
        def _lineTo(self,p):self.vs.append(p)
        def _curveToOne(self,A,B,C):
            V=np.array([self.vs[-1],A,B,C])
            self.vs.extend([np.dot([(1-t)**3,3*(1-t)**2*t,3*(1-t)*t*t,t**3],V) for t in (.25,.5,.75,1)])
        def _qCurveToOne(self,A,B):
            V=np.array([self.vs[-1],A,B]);self.vs.extend([np.dot([(1-t)**2,2*(1-t)*t,t*t],V) for t in (.33,.667,1)])
        def _closePath(self):
            if len(self.vs)>=3:self.shapes.append(Poly(self.vs).buffer(0))
        def _endPath(self):self._closePath()
    out=[]
    for letter in text:
        pen=Contours(gs);gs[cm.get(ord(letter),'.notdef')].draw(pen)
        q=g.GeometryCollection()
        for poly in pen.shapes:q=q.symmetric_difference(poly)
        out.append(affinity.scale(q,1/em,1/em,origin=(0,0)).simplify(.0035))
    return out
def inscription(f,x,z,text,sz,spacing=1.18,y=-.04,mat='glyph',vertical=False):
    for i,q in enumerate(get_text(text)):
        u=(i-(len(text)-1)*.5)*sz*spacing
        x0=x-(sz*.5)+(0 if vertical else u);z0=z-sz*.388-(u if vertical else 0)
        for poly in polys(q):
            coords,tri,ends=plane_fan(poly)
            f.m.emit([f.pt(x0+a*sz,y,z0+b*sz) for a,b in coords],tri.tolist(),mat)
            for A,B,L,ang in edge_pairs(poly):
                f.face([(x0+A[0]*sz,y,z0+A[1]*sz),(x0+B[0]*sz,y,z0+B[1]*sz),(x0+B[0]*sz,y+.052,z0+B[1]*sz),(x0+A[0]*sz,y+.052,z0+A[1]*sz)],mat)
