"""Fast local-space mesh construction for the SYSU campus project.
Run under the project venv. The output is plain per-mesh NumPy arrays that
are reconstructed as editable Blender meshes by assemble.py.
"""
from __future__ import annotations
import math, json, os, itertools, random, shutil
from math import cos,sin,pi,tau,sqrt,atan2,hypot
from pathlib import Path
import numpy as np
import mapbox_earcut as ear
import shapely as sh
from shapely import affinity,ops,geometry as g
from shapely.geometry import box as rect, Point, LineString as Line, Polygon as Poly
from shapely.geometry.polygon import orient
from survey import BASE,polys,lines
OUT=BASE/'build/parts'
def reset(zone):
    p=OUT/zone
    if p.exists():shutil.rmtree(p)
    p.mkdir(parents=True,exist_ok=True)
def mix(a,b,t):return a+(b-a)*t
def unit(v):
    v=np.array(v,dtype=float)
    return v/max(np.linalg.norm(v),1e-9)
def circle(x,y,r,N=40):return Point(x,y).buffer(r,quad_segs=max(2,N//4))
def roundrect(x,y,w,d,r=1):
    r=min(r,min(w,d)/2-.0001)
    return rect(x-w/2+r,y-d/2+r,x+w/2-r,y+d/2-r).buffer(r,quad_segs=6)
def chain(p,w,closed=False):
    if not hasattr(p,'geom_type'):p=Line(p)
    return p.buffer(w*.5,cap_style=2,join_style=2)
def compact(s,precision=.02,minarea=.01):
    if not s.is_valid:s=s.buffer(0)
    return sh.union_all(polys(s.simplify(precision),minarea))
def edge_pairs(p):
    for poly in polys(p):
        poly=orient(poly,1)
        for ring in [poly.exterior,*poly.interiors]:
            verts=ring.coords[:]
            for a,b in zip(verts,verts[1:]):
                dx=b[0]-a[0];dy=b[1]-a[1];L=hypot(dx,dy)
                if L>.001:yield a,b,L,atan2(dy,dx)
def tr(point,ang,x=0,y=0):
    a,b=point;c=cos(ang);s=sin(ang)
    return (a*c-b*s+x,a*s+b*c+y)
def rotate(p,ang,origin=(0,0)):return affinity.rotate(p,ang,origin=origin,use_radians=True)
def world(p,x=0,y=0,a=0):return affinity.translate(rotate(p,a),x,y)
def local(p,x=0,y=0,a=0):return rotate(affinity.translate(p,-x,-y),-a)
def lbox(x,y,w,d,a=0):return world(rect(-w*.5,-d*.5,w*.5,d*.5),x,y,a)
def oriented(p):
    rec=p.minimum_rotated_rectangle
    a,b,L,ang=max(edge_pairs(rec),key=lambda v:v[2])
    angle=(ang+pi*.5)%pi-pi*.5
    x,y=rec.centroid.coords[0]
    return x,y,L,p.minimum_rotated_rectangle.area/L,angle
def resample(p,spacing=2,margin=0):
    n=max(1,round((p.length-margin*2)/spacing))
    return [p.interpolate(margin+(p.length-margin*2)*i/n).coords[0] for i in range(n+1)]
def interval(a,b,step):
    N=max(1,round((b-a)/step))
    return (a+(b-a)*i/N for i in range(N+1))
def plane_fan(q):
    rings=[np.asarray(r.coords)[:-1,:2] for r in [q.exterior,*q.interiors]]
    coords=np.concatenate(rings,axis=0)
    ends=np.cumsum([len(r) for r in rings],dtype=np.uint32)
    tri=ear.triangulate_float64(coords,ends).reshape(-1,3)
    return coords,tri,ends
class Mesh:
    def __init__(self,zone,name,group,origin=(0.,0.,0.),angle=0.,prototype=False):
        self.zone=zone;self.name=name;self.group=group
        self.origin=origin;self.angle=angle;self.prototype=prototype
        self.v=[];self.loops=[];self.n=[];self.mi=[];self.mat={};self.smooth=[]
    def idx(self,m):
        if m not in self.mat:self.mat[m]=len(self.mat)
        return self.mat[m]
    def emit(self,vs,fs,m,sm=False):
        o=len(self.v);self.v.extend(vs)
        mi=self.idx(m)
        for face in fs:
            self.loops.extend(o+i for i in face);self.n.append(len(face));self.mi.append(mi);self.smooth.append(sm)
    def face(self,pts,m,sm=False,flip=False):
        n=len(pts);o=len(self.v);self.v.extend(pts);self.n.append(n);self.mi.append(self.idx(m));self.smooth.append(sm)
        self.loops.extend(range(o+n-1,o-1,-1) if flip else range(o,o+n))
    def quad(self,a,b,c,d,m,sm=False):self.face([a,b,c,d],m,sm)
    def box(self,x,y,z,w,d,h,m,a=0,*,floor=False,open_bottom=False):
        if w<=.00001 or d<=.00001 or h<0: return
        c=cos(a);s=sin(a);u=w*.5*c;v=w*.5*s;k=-d*.5*s;j=d*.5*c
        pts=((x-u-k,y-v-j),(x+u-k,y+v-j),(x+u+k,y+v+j),(x-u+k,y-v+j))
        l=z if floor else z-h*.5;r=l+h
        if h<.000001:
            self.face([(px,py,z) for px,py in pts],m)
            return
        o=len(self.v)
        self.v.extend([(px,py,l) for px,py in pts]);self.v.extend([(px,py,r) for px,py in pts])
        n=5 if open_bottom else 6
        self.loops.extend((o,o+1,o+5,o+4, o+1,o+2,o+6,o+5, o+2,o+3,o+7,o+6, o+3,o,o+4,o+7, o+4,o+5,o+6,o+7))
        if not open_bottom:self.loops.extend((o+3,o+2,o+1,o))
        self.n.extend([4]*n);self.mi.extend([self.idx(m)]*n);self.smooth.extend([False]*n)
    def block(self,x,y,z,w,d,h,m,a=0,**kwargs):self.box(x,y,z,w,d,h,m,a,floor=True,**kwargs)
    def rail(self,P,Q,z,width,height,m,over=0):
        dx=Q[0]-P[0];dy=Q[1]-P[1]
        self.box((P[0]+Q[0])*.5,(P[1]+Q[1])*.5,z,hypot(dx,dy)+over,width,height,m,atan2(dy,dx))
    def slab(self,p,z,m,reverse=False):
        for q in polys(p,.00001):
            xy,tri,_=plane_fan(q)
            self.emit([(x,y,z) for x,y in xy],tri[:,::-1].tolist() if reverse else tri.tolist(),m)
    def side(self,p,low,high,m,reverse=False):
        for a,b,L,ang in edge_pairs(p):
            self.face([(*a,low),(*b,low),(*b,high),(*a,high)],m,flip=reverse)
    def prism(self,p,low,high,m,top=None,cap=False):
        if high<low:low,high=high,low
        if high-low<.00001:self.slab(p,low,top or m);return
        for q in polys(p,.0001):
            xy,tri,ends=plane_fan(orient(q,1))
            n=len(xy);o=len(self.v)
            self.v.extend([(x,y,high) for x,y in xy]);self.v.extend([(x,y,low) for x,y in xy])
            mi=self.idx(m)
            for idx in (0,1) if cap else (0,):
                self.loops.extend((o+idx*n+(tri if idx==0 else tri[:,::-1])).ravel().tolist())
                self.mi.extend([mi if idx else self.idx(top or m)]*len(tri));self.n.extend([3]*len(tri));self.smooth.extend([False]*len(tri))
            start=0
            for end in ends.tolist():
                for i in range(start,end):
                    j=i+1 if i+1<end else start
                    self.loops.extend((o+n+i,o+n+j,o+j,o+i))
                start=end
            self.n.extend([4]*n);self.mi.extend([mi]*n);self.smooth.extend([False]*n)
    def rim(self,p,z,w,h,m,inside=True):
        if p.is_empty or w<=0:return
        if inside:p=p.difference(p.buffer(-w,join_style=2))
        else:p=p.buffer(w/2,join_style=2).difference(p.buffer(-w/2,join_style=2))
        self.prism(p,z,z+h,m)
    def cyl(self,x,y,z,r,h,m,n=12,r2=None,a=0,sm=True,cap=True):
        if r2 is None:r2=r
        pts=[(cos(a+tau*i/n),sin(a+tau*i/n)) for i in range(n)]
        o=len(self.v);mi=self.idx(m)
        self.v.extend([(x+r*u,y+r*v,z) for u,v in pts]);self.v.extend([(x+r2*u,y+r2*v,z+h) for u,v in pts])
        for i in range(n):
            j=(i+1)%n
            self.loops.extend((o+i,o+j,o+j+n,o+i+n))
        self.n.extend([4]*n);self.mi.extend([mi]*n);self.smooth.extend([sm]*n)
        if cap:
            self.loops.extend(range(o+n-1,o-1,-1));self.loops.extend(range(o+n,o+2*n))
            self.n.extend((n,n));self.mi.extend((mi,mi));self.smooth.extend((False,False))
    def tube(self,P,Q,r,m,n=7,r2=None,sm=True,cap=False):
        if r2 is None:r2=r
        x,y,z=P;u,v,w=Q;dx=u-x;dy=v-y;dz=w-z
        l=hypot(dx,dy);L=hypot(dz,l)
        if L<1e-6:return
        if l<1e-7:
            self.cyl(x,y,min(z,w),r if z<w else r2,abs(w-z),m,n,r2 if z<w else r,sm=sm,cap=cap)
            return
        i=-dy/l;j=dx/l
        kx=-j*dz/L;ky=i*dz/L;kz=l/L
        pts=[]
        for t in range(n):
            a=tau*t/n;c=cos(a);s=sin(a);pts.append((i*c+kx*s,j*c+ky*s,kz*s))
        o=len(self.v);mi=self.idx(m)
        self.v.extend([(x+r*a,y+r*b,z+r*c) for a,b,c in pts])
        self.v.extend([(u+r2*a,v+r2*b,w+r2*c) for a,b,c in pts])
        for t in range(n):
            tt=(t+1)%n;self.loops.extend((o+t,o+tt,o+n+tt,o+n+t))
        self.n.extend([4]*n);self.mi.extend([mi]*n);self.smooth.extend([sm]*n)
        if cap:
            self.loops.extend(range(o+n-1,o-1,-1));self.loops.extend(range(o+n,o+2*n))
            self.n.extend((n,n));self.mi.extend((mi,mi));self.smooth.extend((False,False))
    def ball(self,x,y,z,rx,ry,rz,m,n=9,rings=5,a=0):
        vs=[];fs=[];c=cos(a);s=sin(a)
        for k in range(1,rings):
            elev=pi*(k/rings-.5)
            for j in range(n):
                rad=tau*(j+.5*(k%2))/n;u=cos(rad)*cos(elev)*rx;v=sin(rad)*cos(elev)*ry
                vs.append((x+c*u-s*v,y+s*u+c*v,z+rz*sin(elev)))
        bot=len(vs);vs.extend(((x,y,z-rz),(x,y,z+rz)))
        for j in range(n):
            i=(j+1)%n;fs.append((bot,i,j));fs.append((bot+1,bot-n+j,bot-n+i))
            for k in range(rings-2):
                o=k*n;fs.append((o+j,o+i,o+n+i,o+n+j))
        self.emit(vs,fs,m,True)
    def localframe(self,x,y,a=0,z=0):return Frame(self,x,y,a,z)
    def save(self):
        if not self.n:return
        meta={'zone':self.zone,'name':self.name,'group':self.group,'materials':list(self.mat),'origin':self.origin,'angle':self.angle,'prototype':self.prototype}
        path=OUT/self.zone/(self.name.replace('/','_')+'.npz');path.parent.mkdir(exist_ok=True,parents=True)
        v=np.asarray(self.v,dtype='f4')
        assert len(self.loops)==sum(self.n) and min(self.loops)>=0 and max(self.loops)<len(v) and np.isfinite(v).all(),self.name
        if len(self.n)>240000:print('large mesh',self.name,len(self.n))
        np.savez(path,meta=json.dumps(meta,ensure_ascii=False),v=v,loops=np.asarray(self.loops,dtype='i4'),n=np.asarray(self.n,dtype='i4'),mi=np.asarray(self.mi,dtype='i4'),sm=np.asarray(self.smooth,dtype=bool))
        self.v.clear();self.loops.clear();self.n.clear();self.mi.clear();self.smooth.clear()
class Frame:
    def __init__(self,mesh,x,y,a,z=0):
        self.m=mesh;self.x=x;self.y=y;self.a=a;self.z=z;self.c=cos(a);self.s=sin(a)
    def xy(self,x,y):return (self.x+self.c*x-self.s*y,self.y+self.s*x+self.c*y)
    def pt(self,x,y,z):return (*self.xy(x,y),z+self.z)
    def box(self,x,y,z,w,d,h,m,a=0,**kw):self.m.box(*self.pt(x,y,z),w,d,h,m,a+self.a,**kw)
    def block(self,x,y,z,w,d,h,m,a=0,**kw):self.m.block(*self.pt(x,y,z),w,d,h,m,a+self.a,**kw)
    def face(self,v,m,**kw):self.m.face([self.pt(*p) for p in v],m,**kw)
    def tube(self,P,Q,*args,**kw):self.m.tube(self.pt(*P),self.pt(*Q),*args,**kw)
    def cyl(self,x,y,z,*args,**kw):self.m.cyl(*self.pt(x,y,z),*args,**kw)
    def ball(self,x,y,z,*args,**kw):self.m.ball(*self.pt(x,y,z),*args,**kw)
    def part(self,x,y,a=0,z=0):return Frame(self.m,*self.xy(x,y),self.a+a,self.z+z)
class Instances:
    def __init__(self,zone):self.zone=zone;self.data={}
    def add(self,name,x,y,z=0.,a=0.,s=1.,tilt=(0,0)):
        if isinstance(s,(int,float)):s=(s,s,s)
        self.data.setdefault(name,[]).append((x,y,z,*tilt,a,*s))
    def save(self,label='placements'):
        dest=OUT/self.zone/(label+'.inst')
        with open(dest,'wb') as f:np.savez(f,**{k:np.array(v,dtype='f4') for k,v in self.data.items() if len(v)})
def slabs(mesh,p,low,high,mat,n=100):
    for q in polys(p,.1):
        mesh.prism(q,low,high,mat)
