"""North Gate of SYSU Guangzhou East Campus · 广州校区东校园北门石牌坊

Blender 5.x Python. build() adds a standalone collection at local (0,0,0).
+Y is the face towards the Pearl River. All coordinates in metres.
The original inscribed tablets were traced and incised into solid mesh, no fonts,
images or other file paths are needed after saving the .blend.
See references/axis/README.md for the documented sizes, approximations and sources.
"""
import bpy
import bmesh
from mathutils import Vector
from math import sin, cos, pi, sqrt, exp
from pathlib import Path
import random
import gzip
import json

TAU=2*pi
# Shaft centres and dimensions from three sight lines. Column heights are
# measured above the plinth. The central 5.70 m tablet width fixes the scale.
AXES=(3.50,8.60,12.70)
WIDTHS=(1.30,1.15,1.00)
HEIGHTS=(12.50,11.70,10.95)
ROW=2.50
DECK=.65
TAB_Z=8.275
# Material indices
ASHLAR,SCULPTURE,BELT,TABLET,RED,RED_EDGE,SEAL,SLAB,JOINT,METAL,GLASS=range(11)

def _linear(hexcode):
    def conv(x):
        k=int(x,16)/255
        return k/12.92 if k<.04045 else ((k+.055)/1.055)**2.4
    return tuple(conv(hexcode[i:i+2]) for i in (0,2,4))+(1.,)

def _finish(label,color,roughness=.72,metal=.0,stone=None):
    """Two scales of mineral grain over uneven vertical weathering.
    Local mesh attributes darken individual slabs and exposed joints.
    """
    mat=bpy.data.materials.new('北门 | '+label)
    if not mat.use_nodes:mat.use_nodes=True
    mat.diffuse_color=_linear(color)
    node=mat.node_tree.nodes
    link=mat.node_tree.links.new
    bs=node.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=_linear(color)
    bs.inputs['Roughness'].default_value=roughness
    bs.inputs['Metallic'].default_value=metal
    if stone is None: return mat
    def new(t,x,y,desc=''):
        n=node.new(t);n.location=(x,y)
        if desc:n.label=desc
        return n
    def vector(src,kind,value,x,y):
        n=new('ShaderNodeVectorMath',x,y);n.operation=kind
        link(src,n.inputs[0]);n.inputs[1].default_value=value
        return n.outputs[0]
    def multiply(a,b,x,y):
        n=new('ShaderNodeMath',x,y);n.operation='MULTIPLY'
        link(a,n.inputs[0]); link(b,n.inputs[1])
        return n.outputs[0]
    def noise(src,t,octaves,x,y,caption):
        n=new('ShaderNodeTexNoise',x,y,caption);n.noise_dimensions='3D'
        n.inputs['Scale'].default_value=t
        n.inputs['Detail'].default_value=octaves
        n.inputs['Roughness'].default_value=.65
        link(src,n.inputs['Vector'])
        return n.outputs[0]
    def ramp(src,a,b,x,y):
        n=new('ShaderNodeMapRange',x,y)
        n.inputs['From Min'].default_value=.245
        n.inputs['From Max'].default_value=.755
        n.inputs['To Min'].default_value=a
        n.inputs['To Max'].default_value=b
        link(src,n.inputs[0])
        return n.outputs[0]
    stain,grain,bump=stone
    geom=new('ShaderNodeNewGeometry',-1530,-50)
    attr=new('ShaderNodeAttribute',-925,565,'石块色差与积垢')
    attr.attribute_name='archwear'
    pt=geom.outputs['Position']
    anis=vector(pt,'MULTIPLY',(1,1,.17),-1250,238)
    streak=noise(anis,2.95,4.0,-1000,260,'雨痕')
    grains=noise(pt,119.,2.2,-1000,-125,'花岗岩晶粒')
    patina=ramp(streak,1.-stain,1.+.48*stain,-765,210)
    fine=ramp(grains,1.-grain,1.+grain*.86,-765,-98)
    both=multiply(patina,fine,-527,120)
    worn=multiply(both,attr.outputs['Fac'],-355,290)
    col=new('ShaderNodeVectorMath',-160,235)
    col.operation='SCALE';col.inputs[0].default_value=_linear(color)[:3]
    link(worn,col.inputs['Scale'])
    link(col.outputs['Vector'],bs.inputs['Base Color'])
    relief=new('ShaderNodeBump',-240,-126,'荔枝面')
    relief.inputs['Strength'].default_value=bump
    relief.inputs['Distance'].default_value=.0019
    link(grains,relief.inputs['Height'])
    link(relief.outputs['Normal'],bs.inputs['Normal'])
    bs.location=(100,240)
    node.get('Material Output').location=(415,240)
    return mat

def _materials():
    return [
      _finish('花岗石 · 柱身','b2a895',.76,stone=(.45,.46,.37)),
      _finish('浅浮雕 · 石刻','ad9f8b',.78,stone=(.318,.43,.37)),
      _finish('出檐 · 老石','958a79',.74,stone=(.58,.38,.37)),
      _finish('修复匾面 · 浅灰花岗石','d6d1c9',.73,stone=(.112,.395,.29)),
      _finish('阴刻 · 朱漆','971229',.53),
      _finish('阴刻 · 槽壁','641122',.73),
      _finish('阴刻 · 款识','852627',.58),
      _finish('月台 · 青灰石','a5a39e',.58,stone=(.16,.32,.23)),
      _finish('阴缝 · 基底','625e57',.88),
      _finish('地灯 · 不锈钢','7c8480',.34,.77),
      _finish('地灯 · 防水玻璃','262937',.19,.24),
    ]


class _Part:
    """A batch of solids. Shapes share material slots and one vertex-colour layer.
    All transforms of repeated ornaments are stored on linked mesh objects.
    """
    def __init__(self):
        self.verts=[];self.faces=[];self.material=[];self.shading=[];self.wear=[]
    def v(self,p,wear=1.):
        self.verts.append(tuple(p));self.wear.append(wear);return len(self.verts)-1
    def f(self,corners,mat=SCULPTURE,smooth=False):
        self.faces.append(tuple(corners));self.material.append(mat);self.shading.append(smooth)
    def bridge(self,a,b,mat=SCULPTURE,smooth=False):
        self.faces.extend((a[i-1],a[i],b[i],b[i-1]) for i in range(len(a)))
        self.material.extend([mat]*len(a));self.shading.extend([smooth]*len(a))
    def transformed(self,other,translate=(0,0,0),turn=0,scale=(1,1,1)):
        x,y,z=translate; ca,sa=cos(turn),sin(turn); sx,sy,sz=scale
        n=len(self.verts)
        self.verts.extend((x+u*sx*ca-v*sy*sa,y+u*sx*sa+v*sy*ca,z+w*sz) for u,v,w in other.verts)
        self.faces.extend(tuple(i+n for i in f) for f in other.faces)
        self.material.extend(other.material);self.shading.extend(other.shading);self.wear.extend(other.wear)
    def mesh(self,label,mats):
        mesh=bpy.data.meshes.new('北门 · '+label)
        mesh.from_pydata(self.verts,[],self.faces)
        palette=sorted(set(self.material))
        for i in palette:mesh.materials.append(mats[i])
        idx={slot:n for n,slot in enumerate(palette)}
        mesh.polygons.foreach_set('material_index',[idx[i] for i in self.material])
        mesh.polygons.foreach_set('use_smooth',self.shading)
        mesh.attributes.new('archwear','FLOAT','POINT').data.foreach_set('value',self.wear)
        bm=bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        bm.to_mesh(mesh);bm.free()
        mesh.update()
        return mesh
    def box(self,x,y,z,dx,dy,dz,mat=ASHLAR,bev=.009,wear=1.,edge=1.):
        """Stone ashlar with chamfered arrises. z at base, x/y at centre."""
        hw,hd=dx*.5,dy*.5
        b=min(bev,hw*.48,hd*.48,dz*.30)
        if b<.00001:
            ring=[(x-hw,y-hd),(x+hw,y-hd),(x+hw,y+hd),(x-hw,y+hd)]
            a=[self.v((u,v,z),wear) for u,v in ring];c=[self.v((u,v,z+dz),wear) for u,v in ring]
            self.f(a[::-1],mat);self.f(c,mat);self.bridge(a,c,mat);return
        ring=[(-hw+b,-hd),(hw-b,-hd),(hw,-hd+b),(hw,hd-b),(hw-b,hd),(-hw+b,hd),(-hw,hd-b),(-hw,-hd+b)]
        def inner(h,shade):
            p=[(x-hw+b,y-hd+b),(x+hw-b,y-hd+b),(x+hw-b,y+hd-b),(x-hw+b,y+hd-b)]
            return [self.v((u,v,h),shade*wear) for u,v in p]
        def border(core,rim):
            for i in range(4):
                self.f([core[i-1],core[i],rim[2*i-1],rim[2*i-2]],mat)
                self.f([core[i],rim[2*i-1],rim[2*i]],mat)
        a=inner(z,edge);c=inner(z+dz,edge)
        self.f(a,mat);self.f(c,mat)
        belts=[(z+b,edge),(z+dz-b,edge)]
        if edge<.997 and dz>.15:
            margin=min(dz*.35,.175)
            belts=[(z+b,edge),(z+margin,1.),(z+dz-margin,1.),(z+dz-b,edge)]
        prev=None
        for h,w in belts:
            loop=[self.v((x+u,y+v,h),w*wear) for u,v in ring]
            if prev is None: border(a,loop)
            else: self.bridge(prev,loop,mat)
            prev=loop
        border(c,prev)
    def profile(self,pts,start,end,mat=SCULPTURE,axis=1,wear=1.):
        """Extrusion of an arbitrary local outline. Coordinates are XZ by default."""
        def tr(u,v,w):
            if axis==1:return (u,w,v)
            if axis==0:return (w,u,v)
            return (u,v,w)
        a=[self.v(tr(u,v,start),wear) for u,v in pts]
        b=[self.v(tr(u,v,end),wear) for u,v in pts]
        self.f(a[::-1],mat);self.f(b,mat);self.bridge(a,b,mat)
    def lathe(self,x,y,z,rings,n=16,mat=SCULPTURE,axis=2,smooth=True,wear=1.,lobes=0,twist=0.):
        """r(z) in ring list as (height,radius[,flute depth]); optionally fluted."""
        prev=None
        for h,r,*rest in rings:
            amp=rest[0] if rest else 0.
            loop=[]
            for i in range(n):
                a=i*TAU/n
                # The petal bowl swells gently then closes against a grooved tip.
                s=(.5+.5*cos(lobes*(a+twist*h)))**.35 if lobes else 0.
                d=r+amp*1.21*(s-.55)
                u,v=d*cos(a),d*sin(a)
                if axis==2:p=(x+u,y+v,z+h)
                elif axis==0:p=(x+h,y+u,z+v)
                else:p=(x+u,y+h,z+v)
                loop.append(self.v(p,wear))
            if prev is None:self.f(loop[::-1],mat)
            else:self.bridge(prev,loop,mat,smooth)
            prev=loop
        self.f(prev,mat)
    def bead(self,x,y,z,r,ry=None,rz=None,n=8,m=5,mat=SCULPTURE,wear=1.):
        ry,rz=ry or r,rz or r
        top=self.v((x,y,z+rz),wear)
        bot=self.v((x,y,z-rz),wear)
        prev=None
        for k in range(1,m):
            v=pi*k/m
            loop=[self.v((x+r*sin(v)*cos(i*TAU/n),y+ry*sin(v)*sin(i*TAU/n),z+rz*cos(v)),wear) for i in range(n)]
            if prev is None:
                for i in range(n):self.f((top,loop[i-1],loop[i]),mat,True)
            else:self.bridge(prev,loop,mat,True)
            prev=loop
        for i in range(n):self.f((bot,prev[i],prev[i-1]),mat,True)
    def line(self,pts,radius,mat=SCULPTURE,n=5,wear=1.,plane=1,smooth=True):
        """Profiled raised line in XZ, YZ or XY. Radius may be a function of 0..1."""
        pts=[Vector(p) for p in pts]
        normal=Vector((0,1,0) if plane==1 else ((1,0,0) if plane==0 else (0,0,1)))
        prev=None
        for i,p in enumerate(pts):
            tangent=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
            v=tangent.cross(normal).normalized()
            u=v.cross(tangent).normalized()
            r=radius(i/(len(pts)-1)) if callable(radius) else radius
            loop=[self.v(p+u*(r*cos(k*TAU/n))+v*(r*sin(k*TAU/n)),wear) for k in range(n)]
            if prev is None:self.f(loop,mat)
            else:self.bridge(prev,loop,mat,smooth)
            prev=loop
        self.f(prev,mat)
    def trace(self,pts,offset,r,mat=SCULPTURE,n=5,wear=1.,plane=1):
        coords=[(u,offset,v) if plane==1 else (offset,u,v) for u,v in pts]
        self.line(coords,r,mat,n,wear,plane)
    def torus(self,x,y,z,R,r,n=20,k=6,axis=2,mat=SCULPTURE,wear=1.):
        first=prev=None
        for i in range(n):
            a=i*TAU/n
            ring=[]
            for j in range(k):
                t=j*TAU/k;u,v,w=(R+r*cos(t))*cos(a),(R+r*cos(t))*sin(a),r*sin(t)
                if axis==2:p=(x+u,y+v,z+w)
                if axis==1:p=(x+u,y+w,z+v)
                if axis==0:p=(x+w,y+u,z+v)
                ring.append(self.v(p,wear))
            if prev is None:first=ring
            else:self.bridge(prev,ring,mat,True)
            prev=ring
        self.bridge(prev,first,mat,True)

def _arc(x,z,w,h,a,b,n):
    return [(x+w*cos(a+(b-a)*i/n),z+h*sin(a+(b-a)*i/n)) for i in range(n+1)]

def _spiral(x,z,rad,start,span,n=13):
    return [(x+rad*(1-.83*i/n)*cos(start+span*i/n),z+rad*(1-.83*i/n)*sin(start+span*i/n)) for i in range(n+1)]

def _bezier(p0,p1,p2,p3,n=8):
    return [tuple(a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3 for a,b,c,d in zip(p0,p1,p2,p3)) for t in (i/n for i in range(n+1))]

def _taper(r):
    return lambda t:r*(.18+.82*sin(t*pi)**.55)

def _tablet(parts,label,side,surfaces):
    for i,(vertices,faces,slots) in enumerate(parts):
        b=_Part()
        for x,z,d in vertices:b.v((-x*1e-6*side,side*(.402-d*1e-6),TAB_Z+z*1e-6))
        for face,slot in zip(faces,slots):b.f(face,(TABLET,RED,RED_EDGE,SEAL)[slot])
        surfaces(label+' · '+('左','中','右')[i],b,loc=(0,side*ROW,DECK))

def _capital():
    """1.30-m square central capital. Scale the two smaller orders in plan/elevation."""
    b=_Part()
    # Recessed base and the square lotus neck. The scalloped edge overhangs the shaft.
    b.box(0,0,-.010,1.303,1.303,.634,SCULPTURE,.007,.975,.78)
    b.box(0,0,.605,1.329,1.329,.039,SCULPTURE,.008,1.)
    b.box(0,0,.641,1.341,1.341,.050,SCULPTURE,.011,.90)
    b.box(0,0,.679,1.309,1.309,.098,SCULPTURE,.011,1.04)
    # Chamfered pediment narrows from the square to the circular neck of the bud.
    prev=None
    for h,width,tint in [(.745,1.31,1),(.813,1.194,.98),(.868,1.09,1.02),(.886,1.086,.99)]:
        w=width/2
        loop=[b.v((u,v,h),tint) for u,v in [(-w,-w),(w,-w),(w,w),(-w,w)]]
        if prev is None:b.f(loop[::-1])
        else:b.bridge(prev,loop)
        prev=loop
    b.f(prev)
    side=_Part()
    # Nine flame-like curled palmettes per face, alternating heights as on the arch.
    for i in range(9):
        x=(i-4)*.145
        tall=(i%2==0)
        height=.515 if tall else .343
        w=.073
        direction=1 if i<4 else -1
        def px(u,v):return x+w*u*direction,v*height
        contour=[(-.95,.09),(-.64,.008),(-.15,-.037),(.45,-.018),(.87,.05),(.97,.135),(.62,.28),
                 (.25,.40),(.18,.622),(.54,.80),(.48,.90),(.17,.97),(-.32,.967),(-.73,.886),
                 (-.80,.76),(-.4,.535),(-.67,.38),(-.85,.25)]
        side.profile([px(u,v) for u,v in contour],.637,.673,wear=.86)
        stem=[(-.78,.15),(-.50,.04),(.15,.005),(.68,.06),(.83,.16),(.45,.24),(.04,.35),
              (.31,.48),(.10,.60),(.34,.75),(.44,.854),(-.043,.94),(-.51,.91),(-.68,.827),(-.42,.745),(-.06,.788)]
        side.trace([px(u,v) for u,v in stem],.673,_taper(.021),n=4,wear=1.13)
        second=[(-.88,.11),(-.55,.30),(-.51,.45),(-.25,.535),(-.50,.691),(-.58,.774)]
        side.trace([px(u,v) for u,v in second],.672,_taper(.016),n=4,wear=1.06)
    # Rounded petals immediately under the narrow pyramid cap.
    for i in range(5):
        x=(i-2)*.257
        arc=_arc(x,.797,.123,.095,pi,TAU,6)
        side.profile(arc+[(x+.085,.84),(x-.085,.84)],.612,.663,wear=.98)
        side.trace(arc,.66,_taper(.024),n=4)
        side.trace(_arc(x,.798,.063,.05,pi,TAU,5),.666,_taper(.018),n=4)
    for i in range(4):b.transformed(side,turn=i*pi/2)
    b.lathe(0,0,0,[(.875,.448),(.911,.429),(.941,.382),(.985,.366),(1.014,.411),(1.067,.404)],n=36)
    b.torus(0,0,.91,.425,.02,32,5)
    b.torus(0,0,.986,.383,.022,32,5)
    for i in range(32):
        a=i*TAU/32
        b.bead(.397*cos(a),.397*sin(a),1.031,.041,n=6,m=4)
    # The twelve petals are lofted, not a sphere on top of a post.
    rings=[(1.042,.39,.004),(1.080,.407,.014),(1.152,.461,.035),
           (1.238,.519,.044),(1.311,.544,.048),(1.389,.55,.048),
           (1.465,.536,.045),(1.542,.498,.047),(1.612,.440,.039),
           (1.684,.381,.034),(1.765,.327,.033),(1.861,.289,.031),
           (1.965,.256,.027),(2.070,.228,.023),(2.162,.205,.018),
           (2.204,.192,.013),(2.237,.145,.009),(2.251,.083,.004)]
    b.lathe(0,0,0,rings,72,lobes=12,twist=0.)
    return b


def _cloud_bracket():
    """Scalloped stone spandrel measured from the centre opening."""
    b=_Part()
    # x=0 at the column face, z=0 at the beam underside.
    silhouette=[(-.011,.01),(1.32,.01),(1.243,-.174),(1.197,-.302)]
    silhouette+=_bezier((1.197,-.302),(1.040,-.131),(.835,-.196),(.721,-.399),7)[1:]
    silhouette+=_bezier((.721,-.399),(.675,-.479),(.606,-.573),(.521,-.51),5)[1:]
    silhouette+=[(.483,-.548),(.485,-.638),(.437,-.698),(.388,-.661),(.37,-.71),(.366,-.792),(-.011,-.792)]
    b.profile(silhouette,-.32,.32,wear=.968)
    for direction in (-1,1):
        u=direction*.319
        sub=[(.026,-.722),(.309,-.731),(.307,-.638),(.389,-.584),(.444,-.482),(.516,-.454),(.576,-.478),(.648,-.436),(.725,-.328),(.846,-.226),(.956,-.172),(1.072,-.152),(1.17,-.18),(1.222,-.04),(.052,-.04)]
        b.trace(sub,u,.021,n=5,wear=1.04)
        b.trace(_spiral(.380,-.253,.19,.845*pi,-2.56*pi,16),u,_taper(.037))
        b.trace(_spiral(.181,-.528,.112,pi*.45,-2.43*pi,12),u,_taper(.029))
        b.trace(_spiral(.671,-.158,.126,.19*pi,-2.08*pi,12),u,_taper(.027))
        b.trace(_bezier((.207,-.604),(.612,-.29),(.014,-.179),(.173,-.068),8),u,_taper(.024))
        b.trace(_bezier((.283,-.46),(.518,-.316),(.699,-.345),(.86,-.077),8),u,_taper(.029))
        for j in range(3):
            b.trace(_bezier((.444+.30*j,-.10),(.505+.20*j,-.055),(.577+.187*j,-.023),(.63+.20*j,-.119),4),u,_taper(.024),n=4)
        b.trace(silhouette[2:-1],u,.022,n=4,wear=.89)
    return b


def _volute(outward=False):
    """Two distinct scroll endings, one curved up, the inner one cut square."""
    b=_Part()
    if outward:
        p=[(-.05,.002),(.19,.002),(.30,.040),(.526,.297),(.670,.492),(.775,.707),(.814,.897),(.79,1.017),(.730,1.083),(.645,1.107),(.557,1.071),(.505,1.02),(.484,.948),(.58,.980),(.61,.906),(.49,.835),(.247,.764),(-.05,.761)]
        b.profile(p,-.175,.175)
        for sign in [-1,1]:
            y=sign*.172
            b.trace(p[3:17],y,.022,wear=1.05)
            b.trace(_spiral(.315,.483,.230,-.55*pi,2.4*pi,15),y,_taper(.035))
            b.trace(_bezier((.065,.251),(.163,.763),(.375,.718),(.654,.753)),y,_taper(.023))
            for k in range(3):
                b.trace(_arc(.130+.12*k,.164+.159*k,.132,.095,1.2*pi,2.08*pi,6),y,_taper(.022))
    else:
        p=[(-.042,0),(.395,0),(.509,.046),(.589,.16),(.637,.224),(.73,.404),(.73,.510),(.658,.569),(.324,.653),(.17,.616),(.11,.582),(-.042,.576)]
        b.profile(p,-.197,.197)
        # Round end grain with a bead around its perimeter, rolled underside.
        b.lathe(.476,0,.499,[(-.212,.21),(-.201,.225),(-.185,.234),(.185,.234),(.201,.225),(.212,.212)],n=23,axis=1)
        for j in range(3):
            b.lathe(.433+j*.105,0,.111+j*.121,[(-.191,.071),(-.179,.099),(.179,.099),(.191,.071)],n=12,axis=1)
        for sign in (-1,1):
            y=sign*.196
            b.torus(.476,sign*.208,.499,.199,.012,23,4,axis=1)
            b.trace(_spiral(.235,.247,.17,.08*pi,2.25*pi,15),y,_taper(.032))
            b.trace(_arc(.411,.448,.310,.327,pi*1.06,1.67*pi,8),y,.018)
            b.trace(_spiral(.102,.447,.092,-.4*pi,2.23*pi,10),y,_taper(.022))
            b.trace(_spiral(.462,.190,.094,-.72*pi,2.13*pi,10),y,_taper(.022))
    return b


def _lion():
    """Lion mask carved at the two central pillars, local +Y faces out."""
    b=_Part()
    # Frontal mane and brow. Depth deliberately shallow, as in the site photographs.
    b.bead(0,.054,.018,.192,.084,.202,n=16,m=11)
    b.bead(0,.117,.012,.128,.077,.166,n=16,m=8)
    for s in (-1,1):
        b.bead(s*.125,.121,.154,.064,.053,.058,n=10,m=6)
        b.bead(s*.126,.157,.15,.036,.015,.032,n=8,m=5,wear=.74)
        for k in range(11):
            h=.134-.028*k; xx=.177*sqrt(max(.27,1-(h/.194)**2))
            hair=[(s*u,v,w) for u,v,w in [(xx*.68,.159,h+.017),(xx*.95,.128,h+.012),(xx*1.02,.099,h+.011),(xx*1.065,.061,h),(xx*.998,.031,h-.014),(xx*.876,.006,h-.017)]]
            b.line(hair,_taper(.016),n=5,plane=2)
        brow=[(s*u,v,w) for u,v,w in [(.011,.196,.060),(.04,.2,.084),(.078,.196,.086),(.116,.177,.093),(.139,.154,.12)]]
        b.line(brow,lambda t: .034-.018*t,n=8)
        b.bead(s*.059,.19,.046,.045,.028,.025,n=10,m=5,wear=.69)
        b.bead(s*.054,.209,.045,.02,.019,.015,n=8,m=5)
        b.bead(s*.067,.176,-.012,.059,.048,.034,n=10,m=6)
        b.bead(s*.046,.214,-.061,.057,.045,.047,n=10,m=5)
        b.bead(s*.033,.266,-.015,.015,.008,.009,n=8,m=4,wear=.59)
        b.line([(s*.11,.157,-.054),(s*.12,.14,-.082),(s*.105,.126,-.113),(s*.08,.138,-.151),(s*.05,.142,-.166)],_taper(.028))
    b.bead(0,.16,.113,.065,.052,.042,n=10,m=6)
    b.bead(0,.215,.024,.034,.033,.058,n=10,m=6)
    b.bead(0,.242,-.013,.057,.031,.03,n=14,m=6)
    b.bead(0,.198,-.101,.085,.036,.026,n=11,m=5,wear=.72)
    b.bead(0,.21,-.13,.073,.041,.037,n=12,m=5)
    b.bead(0,.145,-.162,.053,.044,.050,n=10,m=5)
    b.torus(0,.187,.122,.034,.009,12,4,1)
    return b

def _drum():
    """Carved 抱鼓石, local depth +Y from the column face, drum axle X."""
    b=_Part()
    # Five plinth mouldings and lotus apron.
    for h,z,w,d,v in [(.118,0,.470,1.353,.85),(.062,.107,.456,1.336,.965),(.067,.163,.40,1.303,1),
                        (.088,.22,.472,1.343,.99),(.235,.295,.413,1.316,.964),
                        (.072,.515,.463,1.341,.98),(.064,.566,.408,1.31,.92),(.104,.613,.482,1.37,1.)]:
        b.box(0,d*.5-.022,z,w,d,h,SCULPTURE,.019,v,.83)
    # Circular central drum and joined ogee return at the top.
    b.lathe(0,.679,1.317,[(-.195,.59),(-.177,.622),(-.14,.633),(.14,.633),(.177,.622),(.195,.59)],n=32,axis=0,wear=.98)
    plate=[(-.012,.69),(.701,.69),(.829,1.376),(1.226,1.740),(1.294,1.835),(1.295,1.972),
           (1.234,2.077),(1.161,2.161),(.914,2.23),(.679,2.306),(.571,2.398),(.503,2.566),
           (.311,2.612),(.291,2.758),(.182,2.830),(.211,2.926),(.176,2.987),(-.01,2.987)]
    b.profile(plate,-.162,.162,axis=0,wear=.93)
    for j in range(3):
        cy,cz,sz=[(.205,2.835,.129),(.353,2.62,.118),(.51,2.408,.106)][j]
        b.lathe(0,cy,cz,[(-.175,sz*.86),(-.151,sz),(.151,sz),(.175,sz*.86)],n=20,axis=0)
    b.lathe(0,1.049,1.994,[(-.197,.170),(-.17,.201),(.17,.201),(.197,.170)],n=24,axis=0)
    for s in (-1,1):
        b.lathe(0,.679,1.317,[(s*.187,.562),(s*.211,.552),(s*.212,.423),(s*.225,.394),(s*.224,.022)],n=30,axis=0)
        b.torus(s*.212,.679,1.317,.543,.029,32,5,0)
        b.torus(s*.221,.679,1.317,.362,.023,30,5,0)
        # Three-lobed medallion in a simple raised circular boss.
        lobes=[(.679+(.273+.064*cos(3*a))*cos(a),1.317+(.273+.064*cos(3*a))*sin(a)) for a in (TAU*i/27 for i in range(28))]
        b.trace(lobes,s*.221,.019,n=4,plane=0)
        for i in range(3):
            a=TAU*i/3
            b.trace(_arc(.679+.296*cos(a),1.317+.296*sin(a),.119,.119,a+.58*pi,a+1.44*pi,6),s*.224,_taper(.018),n=4,plane=0)
        # Raised scrolls on the shoulder, carved cloud and small reversed ogees.
        b.trace(_spiral(.456,2.009,.258,.2*pi,-2.08*pi,15),s*.164,_taper(.038),plane=0)
        b.trace(_spiral(.150,2.384,.124,.4*pi,2.04*pi,12),s*.162,_taper(.027),plane=0)
        b.trace(_spiral(.161,2.704,.102,.56*pi,2.12*pi,11),s*.165,_taper(.022),plane=0)
        b.trace(_spiral(1.047,1.982,.149,.84*pi,2.55*pi,14),s*.199,_taper(.025),plane=0)
        b.trace(_bezier((.058,2.903),(.067,2.56),(.268,2.112),(.91,2.112)),s*.162,.027,plane=0)
        b.trace(_bezier((.16,1.640),(.106,1.949),(.02,2.225),(.286,2.221)),s*.165,_taper(.034),plane=0)
        b.trace(_bezier((.424,2.287),(.691,2.138),(.69,1.957),(.87,1.955)),s*.164,_taper(.028),plane=0)
        for i in range(4):
            y=.185+i*.313
            b.trace(_arc(y,.555,.164,.067,pi,TAU,5),s*.208,_taper(.03),n=5,plane=0)
            b.trace(_arc(y,.235,.163,.089,0,pi,5),s*.210,_taper(.025),n=5,plane=0)
        # Rivets ring the exposed curved bridge of the drum.
        for i in range(-4,5):
            t=i*pi/13
            b.bead(.136*s,.679+.632*cos(t),1.317+.632*sin(t),.029,n=6,m=4)
    b.trace(_spiral(.0,.414,.109,pi*.3,pi*2.26,11),1.291,_taper(.026))
    for i in range(3):
        b.trace(_arc((i-1)*.132,.085,.049,.028,0,pi,6),1.329,.013,n=4)
    return b


def _piers():
    p=_Part()
    rand=random.Random(407)
    for xsign in (-1,1):
        for i,(axis,w) in enumerate(zip(AXES,WIDTHS)):
            end=(10.25,9.71,9.12)[i]
            for ysign in (-1,1):
                x=xsign*axis;y=ysign*ROW
                p.box(x,y,0,w-.037,w-.037,end,JOINT,0)
                heights=[0,1.50,3.,4.5,6.,7.5,9.,end]
                for k,(l,h) in enumerate(zip(heights,heights[1:])):
                    v=rand.uniform(.94,1.052)*(.823 if k==0 else 1.)
                    p.box(x,y,l+.002,w,w,h-l-.005,ASHLAR,.0085,v,.63 if k>0 else .43)
                # Plain, projecting beam ends beyond the return facades.
                if i==2:
                    for level in [6.415,8.36]:
                        p.box(x+xsign*.640,y,level,.368,.75,.405,BELT,.014,1.,.90)
    return p


def _panel(width,idx,seed,interior=False):
    """Beam and panel, +Y faces outside. Stone-paved projection at clipped corners."""
    bottom,upper,band,thickness=[(6.975,9.150,.425,.90),(6.695,8.790,.403,.807),(6.415,8.360,.392,.746)][idx]
    p=_Part()
    r=random.Random(seed)
    h=bottom+band
    # Horizontal courses and the shadow directly under the top beam.
    for z in (bottom,upper):
        n=3
        for j in range(n):
            w=width/n
            u=-width/2+w*(j+.5)
            p.box(u,0,z,w-.003,thickness,band-.004,BELT,.008,r.uniform(.925,1.028),.79)
    if idx==0:
        p.box(0,-.042,h,width-.009,.731,upper-h,ASHLAR,.004,.92,.8)
        return p
    # The shallow frame on each side bay ends in four small, concave corners.
    d=thickness*.385
    for j in range(3):
        p.box(width*(j-1)/3,0,h,width/3-.003,2*d,upper-h,ASHLAR,.008,r.uniform(.945,1.035),.88)
    if not interior:
        w=width*.5-.115;z0=h+.152;z1=upper-.154;rad=.137
        # Rain from the joints tracks down the ashlar.  The west/east return
        # panels each have their own gradient.  Dense vertices stay local to
        # the carved fields and no image decals or alpha planes are needed.
        aged=(seed in (82,94))
        a=-width/6; b=width/6
        stains=[(a,.052,.84 if aged else r.uniform(.22,.50),1.7 if aged else .44),
                (b,.033,r.uniform(.18,.48),.29),(-w*.97,.076,.19,.53)]
        for i in range(5):
            stains.append((r.uniform(-w,w),r.uniform(.026,.165),r.uniform(.07,.29),r.uniform(.13,.41)))
        if seed==94:
            stains+=[(-.15,.18,.69,.31),(.064,.106,.42,.24)]
        xs=sorted(set([-w+i*2*w/48 for i in range(49)]+
                      [sign*(w-rad*(1-cos(j*pi/12))) for sign in (-1,1) for j in range(1,7)]+
                      [c+offset for c in (a,b) for offset in (-.074,-.027,0,.027,.074)]))
        ts=[0.,.047,.185,.40,.57,.72,.81,.87,.92,.955,.98,1.]
        grid=[]
        for u in xs:
            rise=sqrt(max(0.,rad**2-(w-abs(u))**2))
            col=[]
            for t in ts:
                z=z0+rise+(z1-z0-2*rise)*t
                h=z1-z
                decay=1.-.15*exp(-h/.052)-.09*exp(-(z-z0)/.059)
                for center,spread,strength,length in stains:
                    dist=(u-center+.008*sin(6*h+center*3))/(spread*(1.2-.59*h/(.15+h)))
                    decay*=1.-strength*exp(-dist*dist)*exp(-h/length)
                decay*=.993+.012*sin(u*29+z*12)+.005*r.random()
                col.append(p.v((u,d+.043,z),decay))
            if grid:
                prev=grid[-1]
                for j in range(1,len(ts)):
                    p.f((prev[j-1],prev[j],col[j],col[j-1]),ASHLAR)
            grid.append(col)
        boundary=[v[0] for v in grid]+grid[-1][1:]+[v[-1] for v in grid[-2::-1]]+grid[0][-2:0:-1]
        rear=[p.v((p.verts[v][0],d-.006,p.verts[v][2]),.64) for v in boundary]
        p.f(rear,ASHLAR)
        p.bridge(boundary,rear,ASHLAR)

        # Hairline joints in the shallow raised field.
        for u in (-width/6,width/6):
            p.box(u,d+.04345,z0,.007,.0018,z1-z0,BELT,0,r.uniform(.67,.89))
    return p


def _lintels():
    p=_Part()
    for ys in (-1,1):
        for j,(xa,xb) in enumerate(((-12.2,-9.175),(-8.025,-4.15),(-2.85,2.85),(4.15,8.025),(9.175,12.20))):
            idx=abs(j-2)
            mid=(xa+xb)/2
            panel=_panel(xb-xa,idx,ys*46+j*12)
            p.transformed(panel,(mid,ys*ROW,0),pi if ys==-1 else 0)
    # Transverse spandrels, visible in the oblique and elevated views.
    for xs in (-1,1):
        for j in (0,1,2):
            p.transformed(_panel(ROW*2-WIDTHS[j],max(1,j),j*14+xs*11,interior=j!=2),
                (xs*AXES[j],0,0),-xs*pi*.5)
    return p


def _platform():
    """Stone landing. Five low risers to the square with rounded, darker nosings."""
    p=_Part()
    rng=random.Random(1908)
    # A continuous underlay eliminates the tiny sky-lit gaps between granite pavers.
    p.box(0,0,-.018,32.4,12.386,DECK-.009,JOINT,.006)
    for i in range(54):
        for j in range(20):
            v=rng.uniform(.85,1.066)
            if i in (1,2,51,52) or j in (0,19):v*=.862
            p.box((i-26.5)*.6,(j-9.5)*.5905-.025,DECK-.030,.593,.584,.030,SLAB,0,v)
    for ys,count,tread in ((1,5,.36),(-1,3,.31)):
        rise=DECK/count
        for k in range(count):
            h=DECK-k*rise
            edge=6.24+k*tread
            # A shallow nose projects ahead of the tread, catching a line of sunlight.
            for j in range(27):
                x=(j-13)*1.2
                p.box(x,ys*(edge-.5*tread),h-.047,1.196,tread+.004,.047,SLAB,.007,rng.uniform(.934,1.01))
                p.box(x,ys*(edge-.5*tread-.026),h-rise-.004,1.196,tread,rise-.039,SLAB,.006,rng.uniform(.68,.83))
            if k: p.box(0,ys*(edge-tread*.53),-.018,32.36,tread-.02,max(.019,h-.04),JOINT,0)
    # Small dark in-ground fittings, two at each outward column face.
    for xs in (-1,1):
        for ys in (-1,1):
            for x in AXES:
                for dx in (-.87,.87):
                    a=xs*x+dx; b=ys*(ROW+1.181)
                    p.lathe(a,b,DECK,[(0,.115),(.009,.112),(.012,.088)],14,METAL)
                    p.lathe(a,b,DECK,[(.010,.09),(.014,.09)],14,GLASS)
    return p


def _rails():
    p=_Part()
    for s in (-1,1):
        x=15.899*s
        n=4
        y0=-5.906;dy=2.293
        p.box(x,y0+dy*n/2,.004,.248,n*dy,.093,SLAB)
        for j in range(n+1):
            y=y0+dy*j
            p.box(x,y,.025,.270,.269,.823,SLAB,.019,.9)
            p.box(x,y,.826,.291,.291,.062,SLAB,.013)
            p.box(x,y,.88,.236,.236,.045,SLAB,.016)
            if j<n:
                p.box(x,y+.5*dy,.672,.157,dy-.24,.115,SLAB,.015)
                p.box(x,y+.5*dy,.134,.148,dy-.25,.093,SLAB,.009)
                for k in range(1,6):
                    p.box(x,y+dy*k/6,.209,.105,.105,.494,SLAB,.007)
    return p


def build():
    """Add the complete, linked north gate to the current scene. No global changes."""
    top=bpy.data.collections.new('北门石牌坊 · 國立中山大學')
    bpy.context.scene.collection.children.link(top)
    def subgroup(label):
        result=bpy.data.collections.new('北门 | '+label)
        top.children.link(result)
        return result
    base=subgroup('01 月台 · 石栏')
    main=subgroup('02 双列六柱 · 石梁')
    signs=subgroup('03 邹鲁题额 · 阴刻')
    caps=subgroup('04 莲瓣柱头 · 宝瓶')
    curls=subgroup('05 雀替 · 云纹')
    animals=subgroup('06 狮面 · 抱鼓石')
    mats=_materials()

    def place(group,name,mesh,loc=(0,0,0),turn=0,scale=(1,1,1)):
        if isinstance(mesh,_Part):mesh=mesh.mesh(name,mats)
        obj=bpy.data.objects.new('北门 | '+name,mesh)
        group.objects.link(obj)
        obj.location=loc
        obj.rotation_euler=(0,0,turn)
        obj.scale=scale
        return obj
    place(base,'花岗石台 · 五级踏步',_platform())
    place(base,'东西望柱栏板',_rails(),(0,0,DECK))
    place(main,'柱身石材 · 纵缝分段',_piers(),(0,0,DECK))
    place(main,'横枋 · 侧枋 · 海棠角',_lintels(),(0,0,DECK))
    path=Path(__file__).resolve().with_name('archway_inscription.json.gz')
    ink=json.loads(gzip.decompress(path.read_bytes()))
    def inscription(name,part,loc):return place(signs,name,part,loc)
    _tablet(ink[0],'北面 · 國立中山大學',1,inscription)
    _tablet(ink[1],'南面 · 格致誠正修齊治平',-1,inscription)

    capital=_capital().mesh('柱头 · 十二瓣莲蕾',mats)
    bracket=_cloud_bracket().mesh('雀替 · 卷草云纹',mats)
    curled=_volute(True).mesh('外侧 · 翘云',mats)
    round_end=_volute(False).mesh('内侧 · 卷云',mats)
    drum=_drum().mesh('抱鼓石 · 圆鼓',mats)
    lion=_lion().mesh('石雕狮首',mats)
    lower=(6.975,6.695,6.415)
    upper=(9.575,9.193,8.752)
    for si in (-1,1):
        for yi in (-1,1):
            for i,(x,w,h) in enumerate(zip(AXES,WIDTHS,HEIGHTS)):
                a=si*x;y=yi*ROW
                pad=('东' if si==1 else '西')+('北' if yi==1 else '南')+('明间','次间','梢间')[i]
                # Square capitals step down at each side.
                k=w/WIDTHS[0]
                start=(10.25,9.71,9.12)[i]
                place(caps,pad+' · 莲蕾',capital,(a,y,DECK+start),0,(k,k,(h-start)/2.251))
                if i==0:
                    place(animals,pad+' · 狮首',lion,(a,y+yi*w*.5,9.212+DECK),0 if yi==1 else pi)
                place(animals,pad+' · 抱鼓石',drum,(a,y+yi*w*.5,DECK),0 if yi==1 else pi)
                if i==2:
                    place(animals,pad+' · 侧抱鼓石',drum,(a+si*w*.5,y,DECK),-si*pi*.5)
                for inner in (True,False):
                    direction=-si if inner else si
                    index=i if inner else min(i+1,2)
                    u=a+direction*w*.5
                    angle=0 if direction>0 else pi
                    if i<2 or inner:
                        size=(1.,.866,.71)[index]
                        place(curls,pad+(' · 内雀替' if inner else ' · 外雀替'),bracket,
                              (u,y,lower[index]+DECK),angle,(size,size,size))
                    if inner:
                        place(curls,pad+' · 卷云',round_end,(u,y,upper[index]+DECK),angle,(k,k,k))
                    else:
                        if i==2:u+=si*.168
                        length=(1.,.87,.772)[i]
                        place(curls,pad+' · 翘云',curled,(u,y,upper[index]+DECK),angle,(length,k,length))
                # Spandrels under the ties between the two rows.
                size=.725 if i==2 else .824
                place(curls,pad+' · 侧雀替',bracket,(a,y-yi*w*.5,lower[max(1,i)]+DECK),-yi*pi*.5,
                      (size,size,size))
    return top
