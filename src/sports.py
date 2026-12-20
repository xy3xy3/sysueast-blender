"""SYSU Guangzhou East Campus / sports district in local metres, +Y north.

Geometry drawn for the campus project in Blender 5.3.1. Numerical anchors
from the July 2026 municipal sheet, visual details from reference imagery.
The script is self-contained. build() adds one collection to the current
scene. It does not reset the file, change rendering, or create a camera.
"""
from math import sin, cos, asin, pi, sqrt, ceil, floor, hypot
from random import Random

import bpy
from mathutils import Vector

TAU = 2 * pi
BASE = .108
TRACK = .124
PITCH = .138
WHITE = .155

# Surface palette. Hex strings name display-referred sRGB pigments. Their
# conversion is explicit since Blender material sockets use scene-linear RGB.
def lin(s):
    rgb = [int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in rgb) + (1.,)


def mat(name, color, rough=.74, metal=0., wash=None, bump=None, alpha=1., coat=0.):
    m = bpy.data.materials.new('体 · ' + name)
    if not m.use_nodes:
        m.use_nodes = True
    m.diffuse_color = lin(color)[:3] + (alpha,)
    n = m.node_tree.nodes
    link = m.node_tree.links.new
    bs = n.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = lin(color)
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metal
    bs.inputs['Alpha'].default_value = alpha
    bs.inputs['Coat Weight'].default_value = coat
    if coat:
        bs.inputs['Coat Roughness'].default_value = max(.035, rough*.45)
    if wash or bump:
        pos = n.new('ShaderNodeNewGeometry')
        pos.location = (-1130, 120)

        def grain(scale, y, detail=4):
            t = n.new('ShaderNodeTexNoise')
            t.location = (-885, y)
            t.inputs['Scale'].default_value = scale
            t.inputs['Detail'].default_value = detail
            t.inputs['Roughness'].default_value = .61
            link(pos.outputs['Position'], t.inputs['Vector'])
            return t

        if wash:
            tex = grain(wash[1], 370)
            c = n.new('ShaderNodeValToRGB')
            c.location = (-550, 370)
            left, right = c.color_ramp.elements
            left.position, left.color = .26, lin(color)
            right.position, right.color = .76, lin(wash[0])
            link(tex.outputs['Fac'], c.inputs[0])
            link(c.outputs[0], bs.inputs['Base Color'])
        if bump:
            tex = grain(bump[0], -80, 3)
            c = n.new('ShaderNodeBump')
            c.location = (-340, -40)
            c.inputs['Strength'].default_value = bump[1]
            c.inputs['Distance'].default_value = bump[2]
            link(tex.outputs['Fac'], c.inputs['Height'])
            link(c.outputs[0], bs.inputs['Normal'])
    return m


def lane_pigment():
    """Subpixel running lanes need stable coverage from a moving camera.

    Use a little extra stroke width, then reduce contrast with distance.
    This controls the high frequencies before they reach the film denoiser.
    """
    material = mat('跑道 · 耐磨标线', 'F1EAD6', .81)
    n = material.node_tree.nodes
    ln = material.node_tree.links.new
    bs = n.get('Principled BSDF')
    data = n.new('ShaderNodeCameraData')
    data.location = (-890,50)
    value = n.new('ShaderNodeMapRange')
    value.location = (-666,50)
    value.clamp = True
    value.inputs['From Min'].default_value = 45
    value.inputs['From Max'].default_value = 440
    value.inputs['To Min'].default_value = 0
    value.inputs['To Max'].default_value = 1
    ln(data.outputs['View Distance'],value.inputs['Value'])
    tint = n.new('ShaderNodeValToRGB')
    tint.location = (-400,50)
    tint.color_ramp.elements[0].color = lin('F0DFCC')
    tint.color_ramp.elements[1].color = lin('B97F72')
    ln(value.outputs['Result'],tint.inputs[0])
    ln(tint.outputs['Color'],bs.inputs['Base Color'])
    return material


def surface_library():
    return {
        # athletics
        'lanes': lane_pigment(),
        'paint': mat('聚氨酯白线', 'F1F1DB', .71),
        'paint2': mat('次级场地黄线', 'DCBA58', .72),
        'red': mat('东场 · 砖红聚氨酯', '802B32', .8, wash=('A4413F', .125), bump=(22, .18, .015)),
        'red2': mat('西场 · 朱砂聚氨酯', 'BF4238', .79, wash=('DB574A', .14), bump=(20, .17, .02)),
        'teal': mat('东场 · 青绿环带', '297D78', .86, wash=('58A295', .16)),
        'pitch': mat('东场 · 天然草', '407535', .94, wash=('79A23C', .091), bump=(5.4, .42, .06)),
        'cut1': mat('西场 · 人造草深带', '225733', .93, wash=('3F7B39', .36), bump=(9.8, .35, .018)),
        'cut2': mat('西场 · 人造草浅带', '588D38', .94, wash=('85AC40', .42), bump=(9.8, .35, .018)),
        'sand': mat('跳远沙池', 'D0BE9A', .96, wash=('F6E7C8', .5)),
        'fence': mat('球网 · 绿漆钢管', '23514B', .54, .34),
        'net': mat('围合 · 包胶铁丝', '1B3C39', .73, .10, alpha=.13),
        'net2': mat('比赛网', '262E33', .76, alpha=.29),
        'rope': mat('球门网', 'D5D8D1', .75, alpha=.13),
        'stitch': mat('场地边沟', '676F6C', .85),
        # courts
        'racket': mat('东网球 · 土红硬地', '80413C', .8, wash=('AE6054', .15)),
        'racket_i': mat('东网球 · 森林绿', '325842', .81, wash=('537059', .17)),
        'volley': mat('西场 · 绿色丙烯酸', '476E62', .78, wash=('699085', .13)),
        'volley_i': mat('西场 · 蓝色丙烯酸', '2C4772', .76, wash=('506C99', .17)),
        'backboard': mat('有机玻璃篮板', 'DCEAE5', .28, .06, alpha=.65),
        'hoop': mat('钢制篮圈', 'C74724', .48, .22),
        'basket': mat('篮球 · 灰蓝环带', '59798B', .78, wash=('8397A1', .26)),
        'basket_i': mat('篮球 · 薄荷绿', '528472', .79, wash=('81AA8A', .14)),
        'key': mat('限制区 · 玫瑰红', '9D4C4E', .76, wash=('BF7771', .31)),
        'awn': mat('休息棚', '72B9C2', .52, .18, wash=('B4D1D3', .55)),
        'bench': mat('场边排椅', '2D7E64', .52, .11),
        # architecture
        'cream': mat('暖白涂料', 'E5E0D1', .79, wash=('CFCCBE', .85)),
        'edge': mat('铝板高光', 'CECFCC', .36, .43),
        'dark': mat('基层 · 遮光', '21282B', .80),
        'rail': mat('栏杆 · 拉丝不锈钢', 'A4AEAD', .35, .65),
        'mull': mat('铝合金窗框', '46505A', .36, .52),
        'pillar': mat('钢结构 · 氟碳白', 'D3D6D5', .48, .28),
        'glass': mat('蓝绿色幕墙', '24414C', .22, .34, wash=('43656A', .27), coat=.32),
        'glass2': mat('蓝绿色幕墙 · 反照', '32505A', .20, .38, wash=('5C7881', .24), coat=.42),
        'shade': mat('架空层', '202C33', .52, .07),
        'brick': mat('赤陶板', 'AA5540', .75, wash=('C46A52', .42), bump=(9.2, .12, .008)),
        'brick2': mat('赤陶板 · 深色', '8A4634', .73, wash=('A15B49', .40)),
        'brick3': mat('赤陶板 · 浅色', 'C1745C', .75, wash=('D6896F', .37)),
        'stone': mat('花岗岩 · 暖灰', 'A59989', .70, wash=('C2B7A7', .77), bump=(3.1, .18, .019)),
        'stone2': mat('花岗岩 · 深灰', '6A6865', .67, wash=('84807B', .82)),
        'panel': mat('侧墙 · 铝灰', 'BDC2BE', .43, .16, wash=('D2D6CE', .32)),
        'roof': mat('屋面 · 银灰直立锁边', 'C4C9CA', .58, .17, wash=('E3E3DE', .27), bump=(1.9, .16, .012)),
        'roof2': mat('屋面 · 接缝', '80898D', .52, .31),
        'roof3': mat('屋面 · 暖色条带', '7E3D38', .57, .25, wash=('96483B', .39)),
        'tile': mat('广场 · 浅灰地砖', 'CECCC0', .73, wash=('B7B3AB', .65)),
        'tile2': mat('广场 · 黑白格边带', '585A59', .67, wash=('787573', .44)),
        'plant': mat('草阶', '537832', .95, wash=('86AA49', .75), bump=(6.3, .25, .048)),
        'soil': mat('花池', '483426', .9, wash=('614934', .59)),
        'yellow': mat('看台 · 黄', 'E3BB33', .58, .10),
        'blue': mat('看台 · 蓝', '3284B9', .57, .10),
        'rose': mat('看台 · 红', 'D45150', .58, .10),
        'solar': mat('看台 · 单晶硅光伏', '213653', .25, .36, wash=('384E76', .6), coat=.22),
        'solar2': mat('看台 · 单晶硅光伏 B', '2D4260', .26, .32, wash=('426590', .51), coat=.23),
        'solar3': mat('光伏 · 汇流条', '7D94A2', .44, .31),
        'water': mat('训练池 · 涟漪', '1E92AB', .18, .07, wash=('68C7CD', .9), bump=(3.17, .34, .067), coat=.24),
        'water2': mat('比赛池 · 涟漪', '3C7F9C', .19, .08, wash=('75B5CE', .79), bump=(2.8, .34, .055), coat=.23),
        'pool_i': mat('池底赛道', '27607D', .23, .06, wash=('357C98', .72), bump=(2.8, .34, .055), coat=.24),
        'pool_side': mat('泳池 · 瓷砖', '678DAB', .33, .12, wash=('AFC3D0', .65)),
        'pool_boards': mat('起跳台', '2C70A0', .38, .11),
    }


class Part:
    """Geometry accumulator, in metres relative to one facility's anchor."""
    def __init__(self, lib, label, origin=(0., 0.)):
        self.lib, self.label, self.origin = lib, label, origin
        self.vertices, self.faces, self.indices = [], [], []
        self.materials = {}
        self.smooth = []

    def _add(self, pts, faces, matid, smooth=False):
        start = len(self.vertices)
        self.vertices.extend(pts)
        mi = self.materials.setdefault(matid, len(self.materials))
        for face in faces:
            if smooth:
                self.smooth.append(len(self.faces))
            self.faces.append(tuple(start + idx for idx in face))
            self.indices.append(mi)

    def quad(self, a, b, c, d, k):
        self._add((a,b,c,d), ((0,1,2,3),), k)

    def slab(self, points, z, k, z0=None):
        pts = [(float(x),float(y)) for x,y in points]
        if pts[-1]==pts[0]:
            pts.pop()
        if sum(p[0]*q[1]-p[1]*q[0] for p,q in zip(pts,pts[1:]+pts[:1]))<0:
            pts.reverse()
        count = len(pts)
        top = [(x,y,z) for x,y in pts]
        if z0 is None:
            self._add(top, (range(count),), k)
        else:
            a = [(x,y,z0) for x,y in pts] + top
            side = [(j,(j+1)%count,count+(j+1)%count,count+j) for j in range(count)]
            self._add(a, [range(count-1,-1,-1),range(count,count*2)] + side, k)

    def panel(self, points, a, b, k, axis='x'):
        """Extrude a polygon in yz along x, or in xz along y."""
        pts = list(points)
        area = sum(x*w-y*v for (x,y),(v,w) in zip(pts,pts[1:]+pts[:1]))
        if (area<0) != (axis=='y'):
            pts.reverse()
        count = len(pts)
        front = [(j,u,v) if axis=='x' else (u,j,v) for j in (a,b) for u,v in pts]
        side = [(j,(j+1)%count,count+(j+1)%count,count+j) for j in range(count)]
        self._add(front,[range(count-1,-1,-1),range(count,count*2)] + side, k)

    def rect(self, x, y, w, h, z, k):
        a,b,c,d = x-w*.5,x+w*.5,y-h*.5,y+h*.5
        self.quad((a,c,z),(b,c,z),(b,d,z),(a,d,z),k)

    def box(self, x, y, w, h, a, b, k):
        x1,x2,y1,y2 = x-w*.5,x+w*.5,y-h*.5,y+h*.5
        self._add([(u,v,z) for z in (a,b) for u,v in ((x1,y1),(x2,y1),(x2,y2),(x1,y2))],
                  ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)), k)

    def tube(self, p, q, r, k, sides=7, top=None, cap=True):
        a,b = Vector(p),Vector(q)
        d = (b-a).normalized()
        u = d.orthogonal().normalized()
        v = d.cross(u)
        ring = [u*cos(TAU*j/sides)+v*sin(TAU*j/sides) for j in range(sides)]
        corners = [tuple(c+ray*rad) for c,rad in ((a,r),(b,top if top is not None else r)) for ray in ring]
        start = len(self.faces)
        side = [(j,(j+1)%sides,sides+(j+1)%sides,sides+j) for j in range(sides)]
        if cap:
            side.extend((range(sides-1,-1,-1),range(sides,2*sides)))
        self._add(corners,side,k)
        if sides>5:
            self.smooth.extend(range(start,start+sides))

    def cap(self, x, y, a, b, r, k, sides=8, top=None):
        self.tube((x,y,a),(x,y,b),r,k,sides,top)

    def beam(self, p, q, w, h, k):
        a,b = Vector(p),Vector(q)
        d = (b-a).normalized()
        u = d.cross(Vector((0,0,1)))
        if u.length_squared<1e-6:
            u = Vector((1,0,0))
        u.normalize()
        v = d.cross(u)
        pts = [tuple(c+u*s*w*.5+v*t*h*.5) for c in (a,b) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
        self._add(pts,((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)),k)

    def line(self, a, b, z, width=.095, k='paint'):
        x,y = a
        u,v = b
        t = .5*width/hypot(u-x,v-y)
        dx,dy = (y-v)*t,(u-x)*t
        self.quad((x-dx,y-dy,z),(u-dx,v-dy,z),(u+dx,v+dy,z),(x+dx,y+dy,z),k)

    def arc(self, x,y,r,z,width=.095,k='paint',a=0.,b=TAU,n=40):
        pts = [(x+(r+j)*cos(a+(b-a)*i/n), y+(r+j)*sin(a+(b-a)*i/n), z)
               for i in range(n+1) for j in (-width*.5,width*.5)]
        self._add(pts,((2*i,2*i+1,2*i+3,2*i+2) for i in range(n)),k)

    def frame(self, x, y, w,h, z, width=.095, k='paint'):
        for s in (-1,1):
            self.rect(x,y+s*h*.5,w+width,width,z,k)
            self.rect(x+s*w*.5,y,width,h-width,z,k)

    def disk(self, x, y, r,z,k, n=16):
        self.slab([(x+r*cos(TAU*i/n),y+r*sin(TAU*i/n)) for i in range(n)],z,k)

    def emit(self, collection):
        if not self.faces:
            return
        mesh = bpy.data.meshes.new(self.label)
        mesh.from_pydata(self.vertices,[],self.faces)
        for k in self.materials:
            mesh.materials.append(self.lib[k])
        mesh.polygons.foreach_set("material_index",self.indices)
        for idx in self.smooth:
            mesh.polygons[idx].use_smooth = True
        mesh.update()
        ob = bpy.data.objects.new(self.label,mesh)
        ob.location = (*self.origin,0)
        collection.objects.link(ob)
        return ob


def sub(parent, label):
    coll = bpy.data.collections.new(label)
    parent.children.link(coll)
    return coll

def grid(n, spacing, center=0):
    return [center+(i-(n-1)*.5)*spacing for i in range(n)]

def railing(m, p, q, height=.98, spacing=1.85, material='rail', bars=2):
    a,b = Vector(p),Vector(q)
    count = int(ceil((b-a).length/spacing))
    for j in range(count+1):
        v = a.lerp(b,j/count)
        m.box(v.x,v.y,.052,.052,v.z,v.z+height,material)
    for j in range(1,bars+1):
        t = Vector((0,0,height*j/bars))
        m.beam(a+t,b+t,.064,.061 if j==bars else .032,material)

def fence(m, p, q, h=3.3, step=3.2, a=.12, color='fence', diagonal=False):
    """Thin net on a welded frame. Avoid expensive per-frame chain-link geometry."""
    start,end = Vector(p),Vector(q)
    count = max(1,ceil((end-start).length/step))
    for j in range(count+1):
        xy = start.lerp(end,j/count)
        m.box(*xy,.085,.085,a,a+h+.06,color)
        if diagonal and j<count and (j==0 or j==count-1):
            m.beam((*xy,a+.1),(*start.lerp(end,(j+1)/count),a+h),.05,.05,color)
    for z in (a+.12, a+h):
        m.beam((*p,z),(*q,z),.067,.067,color)
    if h>3.8:
        m.beam((*p,a+h*.48),(*q,a+h*.48),.038,.038,color)
    m.quad((*p,a+.12),(*q,a+.12),(*q,a+h),(*p,a+h),'net')

def court_fence(m,x,y,w,h,height=3.5,gates=True):
    for s in (-1,1):
        x1,y1 = x+s*w*.5,y+s*h*.5
        fence(m,(x1,y-h*.5),(x1,y+h*.5),height)
        if gates:
            for t in (-1,1):
                fence(m,(x+t*1.15,y1),(x+t*w*.5,y1),height)
        else:
            fence(m,(x-w*.5,y1),(x+w*.5,y1),height)

def courtlamp(m,x,y,h=6.9,axis=1):
    m.cap(x,y,.08,h,.081,'rail',8,.055)
    for lateral in (-1,1):
        dx,dy = ((.57*lateral,0) if axis==1 else (0,.57*lateral))
        m.beam((x,y,h-.44),(x+dx,y+dy,h+.05),.047,.047,'rail')
        m.box(x+dx,y+dy,.47,.34,h,h+.12,'mull')
        m.box(x+dx,y+dy,.42,.32,h-.038,h,'cream')

# --------------------------------------------------------------------------
# East and west athletics grounds. The east is natural turf. Newer west
# artificial turf has transverse bands, overlaid training pitches and red
# run-outs. The two stadia have opposite sprint straights in the aerial.
# --------------------------------------------------------------------------
def goal(m, x, y, direction, w=7.32, h=2.44):
    # direction points into the pitch
    dx,dy = direction
    def p(u,depth,z=0):
        return (x+u*dy-depth*dx, y-u*dx-depth*dy, PITCH+z)
    half = w*.5
    r = .056 if w>4 else .041
    netdepth = 1.92 if w>4 else 1.32
    upper = .9*netdepth if w>4 else .40
    for s in (-1,1):
        a = half*s
        m.tube(p(a,0),p(a,0,h),r,'paint',8)
        m.tube(p(a,0,.028),p(a,netdepth,.028),.03,'pillar',6)
        m.tube(p(a,0,h),p(a,upper,h),.029,'pillar',6)
        m.tube(p(a,netdepth),p(a,upper,h),.026,'pillar',6)
        m.quad(p(a,0),p(a,netdepth),p(a,upper,h),p(a,0,h),'rope')
    for dep,z,rad in ((0,h,r),(upper,h,.026),(netdepth,.026,.032)):
        m.tube(p(-half,dep,z),p(half,dep,z),rad,'paint',8)
    m.quad(p(-half,netdepth),p(half,netdepth),p(half,upper,h),p(-half,upper,h),'rope')
    m.quad(p(-half,0,h),p(half,0,h),p(half,upper,h),p(-half,upper,h),'rope')


def football(m, west):
    if west:
        # 19 turf strips including the two margins
        for i in range(19):
            m.rect(0,(i-9)*5.67,69.18,5.67,PITCH,'cut1' if i%2 else 'cut2')
        m.slab([(-25,-53.865),(-5,-53.865),(-14,-64.3)],PITCH,'cut2')
        m.frame(0,0,67.15,104.8,WHITE,.14)
        m.rect(0,0,67.1,.14,WHITE,'paint')
        m.arc(0,0,9.15,WHITE,.14,n=72)
        m.disk(0,0,.18,WHITE,'paint')
        for s in (-1,1):
            for w,d in ((40.32,16.5),(18.32,5.5)):
                m.rect(0,s*(52.4-d),w,.14,WHITE,'paint')
                for side in (-1,1):
                    m.rect(side*w/2,s*(52.4-.5*d),.14,d,WHITE,'paint')
            m.disk(0,s*41.4,.18,WHITE,'paint')
            angle = asin(5.5/9.15)
            direction = -s*pi*.5
            m.arc(0,s*41.4,9.15,WHITE,.14,a=direction-pi*.5+angle,b=direction+pi*.5-angle,n=30)
            for t in (-1,1):
                corner = (0 if t<0 else 1)*pi+(0 if t*s>0 else -.5*pi)
                m.arc(t*33.575,s*52.4,1.,WHITE,.12,a=corner,b=corner+pi*.5,n=12)
            # Yellow markings across each half for two small-sided games
            y = s*26.2
            m.frame(0,y,64.4,44.,WHITE+.003,.058,'paint2')
            m.arc(0,y,5.5,WHITE+.003,.058,'paint2',n=36)
            m.rect(0,y,.056,44,WHITE+.003,'paint2')
            for t in (-1,1):
                m.rect(t*23.4,y,.058,25.,WHITE+.003,'paint2')
                for v in (-1,1):
                    m.rect(t*27.8,y+v*12.5,8.8,.058,WHITE+.003,'paint2')
                goal(m,t*33.53,y,(-t,0),4.9,2)
            goal(m,0,s*52.4,(0,-s))
    else:
        # Natural grass sports a lighter, irregular surface during the summer.
        m.slab([(-32,-55.3),(32,-55.3),(34.7,-53),(35.1,-48),(35.1,48),
                (34.7,53),(32,55.3),(-32,55.3),(-34.7,53),(-35.1,48),
                (-35.1,-48),(-34.7,-53)],PITCH,'pitch')
        for s in (-1,1):
            goal(m,0,s*54.9,(0,-s))
            for t in (-1,1):
                goal(m,s*34.75,t*24.4,(-s,0),4.5,2.)


def oval(m, east):
    sign = -1 if east else 1
    half = 42.195
    color = 'red' if east else 'red2'
    if east:
        m.box(.94,.68,113.0,185.2,-.035,BASE,'teal')
        m.rect(-56.57,.15,2.75,115.9,BASE+.005,'teal')
        path = [(47.55*cos(pi*i/92),half+47.55*sin(pi*i/92)) for i in range(93)]
        path.extend([(-47.55*cos(pi*i/92),-half-47.55*sin(pi*i/92)) for i in range(93)])
        m.slab(path,TRACK,color)
        m.rect(-36.24,.1,22.7,137.7,TRACK+.004,color)
        m.rect(36.70,-.2,21.65,124.,TRACK+.004,color)
        for j in (-1,1):
            m.rect(51.,j*22.5,2.2,45.,TRACK+.002,color)
            m.rect(51.,j*22.5,.08,44.97,WHITE,'paint')
            m.rect(51.,j*42.,3.1,8.25,WHITE+.001,'sand')
            m.frame(51.,j*42.,3.2,8.4,WHITE+.002,.13,'stitch')
            m.frame(0,j*61.,2.9,10.5,WHITE-.003,.052)
    else:
        west_shape = [(-53.15,-85.75),(-53.15,71.25),(1.85,101.95),
                      (58.35,101.95),(58.35,-54.75),(5.85,-102.45)]
        # The base is divided around the football pitch to avoid far-plane
        # depth conflicts when the editable scene is explored in EEVEE.
        A,B,C,D,E,F = west_shape
        a,b,c,d = (-34.59,-53.865),(-34.59,53.865),(34.59,53.865),(34.59,-53.865)
        for polygon in ((A,B,b,a),(B,C,D,c,b),(D,E,d,c),(E,F,A,a,d)):
            m.slab(polygon,TRACK,color,-.025)
        m.box(0,0,69.18,107.73,-.024,TRACK-.02,'cut1')
        for s in (-1,1):
            m.rect(51.,s*49.,3.4,8.25,WHITE,'sand')
            m.frame(51.,s*49.,3.55,8.45,WHITE+.001,.12,'stitch')
        m.frame(51.,0,1.24,88.,WHITE,.082)
        m.rect(51.,0,1.26,.075,WHITE,'paint')
    # A standard 400 m configuration, 36.5 m inner kerb, 1.22 m lanes.
    for lane in range(9):
        r = 36.5 + lane*1.22
        thick = .212 if lane in (0,8) else .177
        for s in (-1,1):
            m.rect(s*r,0,thick,2*half,WHITE,'lanes')
            start = 0 if s>0 else pi
            m.arc(0,s*half,r,WHITE,thick,'lanes',start,start+pi,108)
        m.rect(sign*r,-sign*(half+11.65),thick,23.3,WHITE,'lanes')
        m.rect(sign*r,sign*(half+7.8),thick,15.6,WHITE,'lanes')
        if lane<8:
            # Stagger marks around the first bend and the far curve.
            for s in (-1,1):
                angle = ((0 if sign*s==1 else pi)+
                         ((2 if s==1 else 1)*pi*max(0., lane*1.22-.1)/(r+.22)))
                u,v = cos(angle),sin(angle)
                m.line((u*r,sign*s*half+v*r),(u*(r+1.22),sign*s*half+v*(r+1.22)),WHITE+.001,.105)
            # Painted start chevrons
            x = sign*(r+.61)
            y = -sign*(100-half-1.5)
            m.line((x-.23,y),(x,y+.44*sign),WHITE+.001,.09)
            m.line((x+.23,y),(x,y+.44*sign),WHITE+.001,.09)
            for j in range(7):
                m.rect(sign*(r+.08),-sign*(half-8-j*9.14),.2,.067,WHITE+.002,'paint2')
    for y in (half,half-100,half-110,half+12):
        m.rect(sign*41.38,sign*y,9.84,.117,WHITE+.001,'paint')
    for s in (-1,1):
        m.rect(s*36.31,0,.16,2*half,PITCH+.003,'stitch')
        m.arc(0,s*half,36.31,PITCH+.003,.16,'stitch',0 if s==1 else pi,pi if s==1 else TAU,108)


def floodtower(m,x,y,s,h=19.9):
    m.cap(x,y,.09,.82,.54,'stone2',8)
    m.cap(x,y,.82,h,.216,'pillar',10,.114)
    m.cap(x,y,h-1.61,h-1.36,.38,'rail',8)
    for i in (-1,0,1):
        z = h+i*.65
        m.box(x,y,.084,3.14,z-.039,z+.039,'mull')
        for j in (-2,-1,0,1,2):
            u = y+j*.63
            m.tube((x-s*.41,u,z+.13),(x+s*.04,u,z-.095),.25,'mull',8,.195)
            m.tube((x-s*.435,u,z+.14),(x-s*.405,u,z+.123),.207,'cream',8,.211)


def grounds(parent,lib, east):
    anchor = (188.75,-138.50) if east else (-308.85,-316.25)
    name = '东' if east else '西'
    out = sub(parent,name+'田径场')
    track = Part(lib,name+'场 · 400 m 跑道与道次标线',anchor)
    oval(track,east)
    track.emit(out)
    field = Part(lib,name+'场 · '+('天然草足球场' if east else '人造草足球场'),anchor)
    football(field,not east)
    field.emit(out)
    rail = Part(lib,name+'场 · 围网及附属设施',anchor)
    if east:
        for p,q in [((-55.,93.),(57.,93.)),((57.,93.),(57.,-91.4)),
                    ((57.,-91.4),(-55.,-91.4)),((-55.,-91.4),(-55.,-62.8)),((-55.,62.8),(-55.,93.))]:
            fence(rail,p,q,2.32,3.15)
        for end in (-1,1):
            for idx in (-1,1):
                courtlamp(rail,53*idx,end*69,7.7)
        for j in range(3):
            rail.cap(4*j-4,-88.9,.14,12.6 if j==1 else 12,.082,'rail',7,.052)
        rail.box(0,-89,10.,1.62,.126,.51,'brick2')
    else:
        west_shape = [(-53.15,-85.75),(-53.15,71.25),(1.85,101.95),
                      (58.35,101.95),(58.35,-54.75),(5.85,-102.45)]
        for p,q in zip(west_shape,west_shape[1:]+west_shape[:1]):
            if p[0]==q[0]:
                mid = (p[1]+q[1])*.5
                s = 1 if p[1]>q[1] else -1
                fence(rail,p,(p[0],mid+s*1.6),2.56,3.08,.12,'fence',True)
                fence(rail,(p[0],mid-s*1.6),q,2.56,3.08,.12,'fence',True)
            else:
                fence(rail,p,q,2.56,3.08,.12,'fence',True)
        for s in (-1,1):
            for y in (49,-48):
                floodtower(rail,55.4 if s==1 else -51.5,y,s)
    rail.emit(out)


# --------------------------------------------------------------------------
# Racquet sports, volleyball, basketball and shaded courtside benches
# --------------------------------------------------------------------------
def bench(m,x,y,rot=False,shade=True):
    def bx(u,v,w,d,z1,z2,matid):
        if rot:
            m.box(x+v,y+u,d,w,z1,z2,matid)
        else:
            m.box(x+u,y+v,w,d,z1,z2,matid)
    for u in (-1.33,1.33):
        bx(u,0,.16,.49,.13,.49,'rail')
        bx(u,-.27,.068,.068,.12,2.32 if shade else .93,'rail')
    for v in (-.2,0,.2):
        bx(0,v,3.65,.185,.47,.55,'bench')
    for z in (.76,.95):
        bx(0,-.29,3.65,.102,z-.085,z+.085,'bench')
    if shade:
        for j in range(5):
            u,v = j*.41-.99, (j+1)*.41-.99
            z1,z2 = 2.56-.21*(u-.045)**2, 2.56-.21*(v-.045)**2
            if rot:
                m.quad((x+u,y-1.99,z1),(x+v,y-1.99,z2),(x+v,y+1.99,z2),(x+u,y+1.99,z1),'awn')
            else:
                m.quad((x-1.99,y+u,z1),(x+1.99,y+u,z1),(x+1.99,y+v,z2),(x-1.99,y+v,z2),'awn')
        bx(0,.035,.08,2.04,2.31,2.38,'rail')
        for u in (-1.33,1.33):
            bx(u,0,.073,2.03,2.32,2.40,'rail')


def racquet(m, x,y, east=False, volley=False):
    # Main court area is inset into surrounding polymer surface.
    w,h = (9.,18.) if volley else (10.97,23.77)
    color = 'racket_i' if east else 'volley_i'
    m.rect(x,y,w,h,PITCH,color)
    m.frame(x,y,w,h,WHITE,.104)
    if not volley:
        for s in (-1,1):
            m.rect(x+4.115*s,y,.085,h,WHITE,'paint')
            m.rect(x,y+6.4*s,8.23,.10,WHITE,'paint')
            m.rect(x,y+s*(h/2-.22),.085,.45,WHITE,'paint')
        m.rect(x,y,.092,12.8,WHITE,'paint')
    else:
        for s in (-1,1):
            m.rect(x,y+s*3.,w,.094,WHITE,'paint')
        m.rect(x,y,w,.087,WHITE,'paint')
    ht = 2.43 if volley else 1.07
    for s in (-1,1):
        m.cap(x+s*(w*.5+.81),y,TRACK,TRACK+ht+.12,.062,'fence',6)
    x0,x1 = x-w*.5-.81,x+w*.5+.81
    z = ht+TRACK
    mid = z-(.04 if volley else .16)
    for a,b,c,d in ((x0,z,x,mid),(x,mid,x1,z)):
        m.beam((a,y,b),(c,y,d),.05,.062,'paint')
        m.quad((a,y,b-1),(c,y,d-1),(c,y,d),(a,y,b),'net2')
    if volley:
        for s in (-1,1):
            m.cap(x+s*w*.5,y,z-.34,z+.8,.023,'hoop',5)


def basket(m,x,y):
    w,h = 15.,27.65
    m.rect(x,y,w,h,PITCH,'basket_i')
    m.frame(x,y,w,h,WHITE,.104)
    m.rect(x,y,w,.091,WHITE,'paint')
    m.arc(x,y,1.8,WHITE,.091,n=24)
    for s in (-1,1):
        baseline = y+s*h*.5
        ft = baseline-s*5.80
        hoop = baseline-s*1.52
        m.rect(x,baseline-s*2.9,4.89,5.80,PITCH+.006,'key')
        for sign in (-1,1):
            m.rect(x+sign*2.45,baseline-s*2.9,.083,5.80,WHITE,'paint')
        m.rect(x,ft,4.9,.087,WHITE,'paint')
        m.arc(x,ft,1.8,WHITE,.083,n=24)
        a = asin(1.52/6.75)
        angle = -s*pi/2
        m.arc(x,hoop,6.75,WHITE,.097,'paint',angle-pi*.5-a,angle+pi*.5+a,35)
        m.arc(x,hoop,1.25,WHITE,.083,'paint',angle-pi*.5,angle+pi*.5,15)
        # A-frames, padded base, glass backing and actual steel rim
        back = baseline+s*.97
        board = baseline-s*1.19
        m.box(x,back,.83,.61,WHITE,.48,'fence')
        m.beam((x,back,.35),(x,back-s*.36,2.64),.23,.21,'fence')
        m.beam((x,back-s*.36,2.62),(x,board,3.47),.18,.16,'fence')
        m.beam((x,back-s*.26,2.12),(x,board+s*.48,3.16),.074,.08,'fence')
        m.box(x,board,1.80,.061,3.04,4.09,'backboard')
        for t in (-1,1):
            for w2,ht,z in ((1.8,1.05,3.565),(.59,.45,3.41)):
                m.box(x,board-s*.045,w2,.052,z+t*ht*.5-.022,z+t*ht*.5+.022,'paint')
                m.box(x+t*w2*.5,board-s*.045,.046,.052,z-ht*.5,z+ht*.5,'paint')
        m.arc(x,hoop,.237,3.188,.036,'hoop',n=14)
        m.tube((x,hoop,2.79),(x,hoop,3.18),.139,'rope',9,.226,False)


def courts(parent, lib):
    out = sub(parent,'室外球场群')
    # West of the gym: the north row is shorter in the on-site imagery
    # than the schematic used for the 2026 site drawing.
    for label,x,y,w,d,cols,rows,along in [
            ('北篮球场',-86.,-160.5,69.8,60.8,4,2,1),
            ('南篮球场',-113.65,-232.,84.7,60.2,5,2,-1)]:
        m = Part(lib,label+' · 球架、地胶与灯柱',(x,y))
        dx,dy = w/cols,d/rows
        m.box(0,0,w,d,-.01,TRACK,'basket')
        for i in grid(cols,dx):
            for j in grid(rows,dy):
                basket(m,i,j)
        ext = 2 if along==1 else 1
        extra_x = (cols-ext)*dx*.5*along
        extra_y = along*1.5*dy
        m.box(extra_x,extra_y,dx*ext,dy,-.01,TRACK,'basket')
        for i in grid(ext,dx,extra_x):
            basket(m,i,extra_y)
        # The long internal nets divide playing areas.
        for i in grid(cols+1,dx):
            if abs(i-extra_x)<=ext*dx*.5+.02:
                fence(m,(i,-along*dy),(i,along*dy*2),3.8)
            else:
                fence(m,(i,-dy),(i,dy),3.8)
            for j in (-dy*.52,dy*.52):
                courtlamp(m,i,j,7.6,1)
            if abs(i-extra_x)<=ext*dx*.5+.02:
                courtlamp(m,i,extra_y,7.6,1)
        for t in (-1,0,1):
            fence(m,(-w*.5+1,t*dy),(w*.5-1,t*dy),3.21)
        fence(m,(extra_x-ext*dx*.5,along*dy*2),(extra_x+ext*dx*.5,along*dy*2),3.66)
        m.emit(out)
    # East hard courts, 2 teaching courts and four side-by-side courts.
    # West grounds, volleyball group, then two banks of tennis courts.
    for name, east, volley, x,y,w,d,cols,rows in (
        ('东网球场 · 北区', True, False, 75.2,-179,51.8,47.9,2,1),
        ('东网球场 · 南区', True, False, 91.4,-222.23,84.2,38.33,4,1),
        ('排球场群',False,True,-203.35,-228.05,75.86,51.55,5,2),
        ('西网球场 · 北区',False,False,-203.35,-274.05,75.86,36.55,4,1),
        ('西网球场 · 南区',False,False,-222.6,-312.4,37.4,36.65,2,1)):
        m = Part(lib,name,(x,y))
        m.box(0,0,w,d,-.012,TRACK,'racket' if east else 'volley')
        dx,dy = w/cols,d/rows
        for i in grid(cols,dx):
            for j in grid(rows,dy):
                racquet(m,i,j,east,volley)
        court_fence(m,0,0,w,d,4.2 if east else 3.8)
        for i in grid(cols-1,dx):
            fence(m,(i,-d*.5),(i,d*.5),3.52)
        if rows>1:
            fence(m,(-w*.5,0),(w*.5,0),3.37)
        for i in grid(cols,dx):
            for j in grid(rows,dy):
                if not volley:
                    bench(m,i+dx*.5-1.39,j,True,True)
                    bench(m,i+dx*.5-1.39,j-5.1,True,False)
                elif i<0 or i>8:
                    bench(m,i+dx*.5-1.11,j,True,False)
        for i in grid(cols+1,dx):
            for j in grid(rows,dy):
                for side in (-1,1):
                    courtlamp(m,i,j+side*dy*.32,7.3,1)
        m.emit(out)

# --------------------------------------------------------------------------
# East grandstand. The 2-storey building faces east, track side at x=131 m.
# Its roof carries three dark photovoltaic fields, visible from the library.
# --------------------------------------------------------------------------
def grandstand(parent,lib):
    out = sub(parent,'T-3 · 体育场看台')
    origin = (118.3,-138.2)
    b = Part(lib,'T-3 · 训练用房、通道与后楼梯',origin)
    b.box(2.15,0,20.55,115.7,-.18,3.09,'cream')
    b.box(2.33,0,20.91,116.4,3.02,3.26,'edge')
    b.box(-4.20,0,7.9,115.5,3.14,4.78,'cream')
    b.box(-3.97,0,8.55,115.75,4.74,4.91,'stone2')
    b.box(-4.01,0,8.03,115.23,4.90,4.97,'stone')
    b.box(-8.13,0,.18,115.78,4.86,5.22,'cream')
    for y in grid(22,5.2):
        b.box(12.47,y,.16,3.72,1.54,2.68,'glass2')
        b.box(12.55,y,.19,3.88,1.41,1.54,'edge')
        for t in (-1.,0,1.):
            b.box(12.57,y+t*.97,.08,.064,1.53,2.67,'mull')
        b.box(12.58,y,.095,3.8,2.28,2.34,'mull')
        b.box(12.53,y-2.55,.25,.30,.1,3.12,'pillar')
        if abs(y)<24:
            b.box(-8.13,y,.18,4.63,.17,4.14,'brick2')
            b.box(-8.23,y,.17,3.25,.16,2.69,'glass')
            b.box(-8.29,y,.15,.092,.15,2.82,'mull')
            b.box(-8.23,y-2.54,.52,.50,.02,4.82,'cream')
        else:
            b.box(-8.13,y,.19,3.7,1.22,3.92,'glass')
            for t in (-1.,0,1.):
                b.box(-8.23,y+t,.14,.092,1.22,3.97,'mull')
            b.box(-8.23,y,.13,3.9,2.17,2.30,'mull')
    for y in (-44.2,-28.6,-13.,2.6,13.,28.6,44.2):
        b.box(12.67,y,.12,2.4,.14,2.75,'shade')
        b.box(12.74,y,.17,.07,.1,2.72,'mull')
        b.box(12.84,y,.57,2.85,2.62,2.78,'cream')
    # South and north rear galleries with split flights and white balustrades.
    for s in (-1,1):
        b.box(-10.01,35*s,4.1,4.23,4.51,4.89,'tile')
        for y in (33.38,36.62):
            b.box(-11.46,s*y,.45,.44,0,4.51,'cream')
        for t in (-1,1):
            for i in range(29):
                y = s*35 + t*(2.12+(28.5-i)*.323)
                b.box(-10.05,y,3.92,.324,.17+i*.164-.45,.17+(i+1)*.163,'stone')
                b.box(-10.05,y+t*.128,3.95,.071,.163+(i+1)*.163,.18+(i+1)*.163,'cream')
            for x in (-11.96,-8.28):
                b.beam((x,s*35+t*11.55,.13),(x,s*35+t*2.1,4.9),.15,.34,'cream')
                railing(b,(x,s*35+t*11.55,.13),(x,s*35+t*2.1,4.9),.94,1.5)
        railing(b,(-11.96,s*35-2.18,4.9),(-11.96,s*35+2.18,4.9))
        # Ribbon at the two ends of the stand.
        b.box(-4.,s*57.79,8.31,.23,4.84,5.23,'cream')
        b.box(3.98,s*59.96,7.79,4.36,.05,2.95,'cream')
        for j in range(16):
            b.box(.30+j*.46,s*59.94,.464,4.43,2.91,8.12-j*.321,'stone')
        railing(b,(.11,s*62.1,8.12),(7.56,s*62.1,3.2))
    b.emit(out)

    steps = Part(lib,'T-3 · 彩色阶梯、看台与座席',origin)
    # Stepped slab and narrow passage at front.
    steps.box(11.93,0,2.21,116.9,3.24,3.43,'cream')
    for s in (-1,1):
        steps.panel([(-.45,3.24),(12.64,3.24),(12.64,3.55),(-.45,8.43)],
                    min(57.95*s,58.21*s),max(57.95*s,58.21*s),'cream','y')
        railing(steps,(11.59,s*58.,3.59),(-.09,s*58.,8.43),.87)
    # Aisle centres align with the roof supports. Seating is modelled in
    # elongated cast-in-place coloured risers as in the campus photographs.
    boundaries = (-57.85,-46.,-33.,-20.,-10.,0,10.,20.,33.,46.,57.85)
    colors = ('rose','blue','yellow','rose','rose','rose','rose','yellow','blue','rose')
    for j in range(15):
        x = 11.236-.778*j
        z = 3.62+j*.3375
        steps.box(x,0,.779,115.75,3.23,z,'cream')
        for i,k in enumerate(colors):
            y0,y1 = boundaries[i]+.51,boundaries[i+1]-.51
            y = .5*(y0+y1)
            if z<5.32 and abs(y)<20:
                k = 'brick3' if j>1 else 'stone'
            steps.box(x+.041,y,.707,y1-y0,z-.021,z+.024,k)
            steps.box(x+.399,y,.036,y1-y0,z-.316,z+.016,k)
            steps.box(x-.192,y,.226,y1-y0,z+.018,z+.091,k)
            # Fine seat divisions and riser relief.
            for seat in grid(round((y1-y0)/.55),.55,y):
                steps.box(x-.204,seat,.229,.017,z+.089,z+.096,'stone2')
        for a in boundaries[1:-1]:
            steps.box(x+.593,a,.39,1.02,z-.355,z-.166,'stone')
    steps.box(-.18,0,1.75,115.55,7.71,8.38,'cream')
    for y in grid(9,12.45):
        steps.box(-.93,y,.18,2.12,4.96,8.19,'pillar')
    # Solid block below upper terrace, spare volume used for storerooms.
    steps.panel([(-.8,4.7),(10.52,3.17),(10.52,3.32),(-.8,8.3)],
                -57.7,57.7,'cream','y')
    steps.box(-.16,0,1.0,115.64,3.22,8.21,'cream')
    steps.box(-.83,0,.45,116.3,8.15,8.55,'cream')
    railing(steps,(-.94,-57.95,8.55),(-.94,57.95,8.55),.84)
    railing(steps,(12.91,-58.08,3.37),(12.91,58.08,3.37),.98)
    for s in (-1,1):
        railing(steps,(-8.14,s*21.4,5.23),(-8.14,s*.02,5.23),.81)
        for i in range(15):
            steps.box(-7.96+i*.456,s*26.8,.46,3.26,4.78,4.92+(i+1)*.231,'stone')
        for y in (25.21,28.39):
            railing(steps,(-8,s*y,4.94),(-1.01,s*y,8.41))
    steps.emit(out)

    roof = Part(lib,'T-3 · 悬挑钢桁架及三组光伏板',origin)
    # Inverted L frames. Main flange tapers to the field.
    for y in grid(10,5.6):
        roof.beam((-.29,y,6.2),(-.64,y,12.69),.52,.66,'pillar')
        roof.beam((-.51,y,9.17),(3.68,y,12.48),.25,.31,'pillar')
        roof.panel([(-1.2,11.24),(-1.2,12.89),(16.69,13.28),(16.69,13.11)],
                   y-.15,y+.15,'pillar','y')
        roof.beam((-1.13,y,11.28),(16.71,y,13.14),.43,.11,'edge')
        roof.beam((-1.13,y,12.84),(16.71,y,13.31),.43,.12,'edge')
    for x in grid(11,1.72,7.76):
        roof.box(x,0,.132,53.56,12.93+.023*x,13.16+.023*x,'roof2')
    roof.panel([(-2,12.94),(17.3,13.39),(17.3,13.86),(-2,13.41)],-27.06,27.06,'cream','y')
    for x in (-2.,17.34):
        roof.box(x,0,.19,54.19,13.01+x*.023,13.51+x*.023,'edge')
        roof.box(x,0,.183,54.22,13.485+x*.023,13.64718+x*.023,'cream')
    for y in (-17.5,0,17.5):
        for split in grid(13,1.155,y):
            roof.beam((-1.08,split,13.505),(16.28,split,13.939),.052,.059,'edge')
    # The panel field is split by two broad white maintenance strips.
    rng = Random(217)
    for cy in (-17.5,0.,17.5):
        for x in grid(8,2.16,7.68):
            for y in grid(14,1.155,cy):
                h = 13.532+x*.0233
                roof.box(x,y,2.117,1.107,h-.14,h,'solar' if rng.random()>.23 else 'solar2')
                for t in (-.689,0,.689):
                    roof.rect(x+t,y,.018,1.101,h+.009,'solar3')
            roof.box(x+1.071,cy,.034,16.33,13.42+x*.023,13.53+x*.023,'rail')
    for y in (-8.73,8.73):
        roof.panel([(-1,13.45),(16.39,13.85),(16.39,13.96),(-1,13.54)],y-.31,y+.31,'edge','y')
    ob = roof.emit(out)
    ob['public_sheet_roof_height_m'] = 14.046


# --------------------------------------------------------------------------
# Two 50-m pools on top of the training building. One lane basin is
# modelled lower and darker, the other filled to the white overflow gutter.
# --------------------------------------------------------------------------
def pools(parent,lib):
    out = sub(parent,'T-2 · 综合训练馆与双泳池')
    origin = (-177.44,-160.235)
    pl = Part(lib,'T-2 · 综合训练馆及西侧入口',origin)
    pl.box(0,0,71.52,60.79,-.15,4.45,'brick')
    pl.box(0,0,71.74,60.96,.09,.46,'stone2')
    pl.box(0,0,71.96,61.06,4.09,4.47,'cream')
    pl.box(0,0,72.,61.11,4.43,4.72,'tile')
    for s in (-1,1):
        y = 30.41*s
        for i,x in enumerate(grid(13,5.35)):
            pl.box(x,y,4.63,.19,.81,3.55,'shade')
            for j in (-1,0,1):
                pl.box(x+j*1.48,y+s*.102,1.4,.085,.96,3.45,'glass' if (i+j)%4 else 'glass2')
            pl.box(x,y+s*.163,4.57,.10,2.71,2.80,'mull')
            pl.box(x,y+s*.171,4.78,.33,.72,.87,'brick2')
            pl.box(x-2.68,y+s*.09,.51,.54,.12,4.17,'brick')
            if i in (5,6,7):
                pl.box(x,y+s*.155,3.19,.20,.12,3.48,'glass')
                pl.box(x,y+s*.27,.082,.075,.12,3.48,'mull')
        x = 35.74*s
        for j,y in enumerate(grid(10,5.93)):
            pl.box(x,y,.26,4.91,.68,3.68,'glass')
            pl.box(x+s*.16,y,.12,4.96,2.74,2.82,'mull')
            for k in grid(3,1.2):
                pl.box(x+s*.16,y+k,.09,.094,.78,3.67,'mull')
            pl.box(x+s*.14,y-2.965,.35,.83,.18,4.17,'brick')
    pl.box(-39.37,0,7.24,42.31,.04,3.94,'brick2')
    pl.box(-39.72,0,7.56,42.45,3.86,4.18,'cream')
    pl.box(-39.72,0,7.37,42.23,4.18,4.28,'tile')
    for y in grid(7,5.95):
        pl.box(-42.98,y,.23,5.34,.11,3.61,'glass2')
        pl.box(-43.16,y,.12,5.39,2.77,2.88,'mull')
        for k in (-1,0,1):
            pl.box(-43.12,y+1.35*k,.1,.088,.14,3.61,'mull')
        pl.box(-43.17,y-2.975,.54,.52,0,3.89,'brick')
    pl.box(-43.17,20.88,.54,.52,0,3.89,'brick')
    for s in (-1,1):
        for i in range(25):
            pl.box(-40,s*(29.58-i*.347),4.05,.355,.05,.28+i*.166,'stone')
        for x in (-42,-38):
            railing(pl,(x,s*29.70,.24),(x,s*21.15,4.26))
    railing(pl,(-43.36,-20.91,4.28),(-43.36,20.91,4.28))
    pl.emit(out)

    laps = Part(lib,'T-2 · 露天赛池、起跳台与分道线',origin)
    for j,x in enumerate((-15.02,15.06)):
        # Raised wet deck around both basins. The second waterline is
        # below the coping in several aerial frames.
        level = 5.10 if j==0 else 4.78
        lapse = 'water2' if j else 'water'
        laps.rect(x,0,24.95,49.9,level,lapse)
        for s in (-1,1):
            laps.box(x+s*12.56,0,.21,50.24,4.7,5.21,'pool_side')
            laps.box(x,s*25.03,25.22,.2,4.71,5.21,'pool_side')
            laps.box(x+s*12.60,0,.45,50.38,5.14,5.25,'cream')
            laps.box(x,s*25.13,25.49,.37,5.14,5.26,'cream')
            laps.box(x,s*27.70,25.41,4.98,4.70,5.19,'tile')
            for y in grid(11,4.65):
                laps.rect(x+s*13.03,y,.20,4.52,5.209,'edge')
            for u in grid(10,2.49):
                laps.rect(x+u,s*27.69,.023,4.8,5.208,'edge')
        for u in grid(10,2.496):
            laps.rect(x+u,0,.169,45.92,level+.014,'pool_i')
            for s in (-1,1):
                laps.rect(x+u,s*22.92,1.03,.20,level+.015,'pool_i')
                laps.box(x+u,s*25.46,.36,.42,5.2,5.64,'cream')
                laps.box(x+u,s*25.36,.56,.66,5.63,5.72,'pool_boards')
                laps.box(x+u,s*25.61,.55,.08,5.72,5.81,'edge')
                for t in (-1,1):
                    laps.box(x+u+t*.18,s*25.04,.03,.036,5.28,5.62,'rail')
                laps.box(x+u,s*25.04,.38,.036,5.25,5.3,'rail')
        if j==0:
            for u in grid(9,2.496):
                for y in grid(10,5.):
                    laps.tube((x+u,y-2.49,level+.031),(x+u,y+2.49,level+.031),.044,
                              'rose' if abs(y)>21 else 'pool_boards',5,cap=False)
        for s in (-1,1):
            for t in (-1,1):
                lx = x+s*12.65
                for v in (-.285,.285):
                    ly = t*21.62+v
                    laps.cap(lx-s*.46,ly,level,5.98,.043,'rail',7)
                    laps.cap(lx+s*.32,ly,5.15,5.98,.043,'rail',7)
                    laps.tube((lx-.47,ly,5.98),(lx+.33,ly,5.98),.043,'rail',7)
    for x,w in ((-31.73,8.39),(0,5.07),(31.75,8.34)):
        laps.box(x,0,w,60.51,4.7,5.2,'tile')
        for y in grid(24,2.51):
            laps.rect(x,y,w,.021,5.215,'edge')
    for s in (-1,1):
        laps.box(s*35.85,0,.23,60.83,4.7,5.59,'cream')
        laps.box(0,30.33*s,71.85,.24,4.68,5.59,'cream')
        railing(laps,(s*35.8,-30.2,5.58),(s*35.8,30.2,5.58),.9,2.3,'rail',3)
        railing(laps,(-35.8,s*30.33,5.58),(35.8,s*30.33,5.58),.9,2.3,'rail',3)
    for y in grid(4,14.4):
        courtlamp(laps,0,y,8.62,1)
    laps.emit(out)

    shade = Part(lib,'T-2 · 西侧看台与波形遮阳棚',origin)
    for j in range(5):
        x = -30.41-j*.97
        shade.box(x,0,.974,40.96,5.19,5.54+j*.245,'pool_side')
        shade.box(x+.32,0,.29,41.03,5.515+j*.245,5.573+j*.245,'cream')
    for y in grid(7,6.91):
        for x in (-35.33,-29.07):
            shade.cap(x,y,5.16,8.42,.079,'pillar',8)
        shade.beam((-35.96,y,8.4),(-28.35,y,8.36),.136,.148,'rail')
    for yc in grid(6,6.91):
        for j in range(8):
            v,w = pi*j/8,pi*(j+1)/8
            y1,y2 = yc+6.91*(j/8-.5),yc+6.91*((j+1)/8-.5)
            z1,z2 = 8.452+.348*sin(v),8.452+.348*sin(w)
            shade.quad((-36.4,y1,z1),(-28.32,y1,z1),(-28.32,y2,z2),(-36.4,y2,z2),'cream')
            for x in (-36.4,-28.32):
                shade.beam((x,y1,z1-.062),(x,y2,z2-.062),.07,.118,'edge')
    ob=shade.emit(out)
    ob['public_sheet_roof_height_m']=8.8

# --------------------------------------------------------------------------
# T-1 / sports hall. North has the open-air brick stage facing the library,
# south has the principal broad steps and inclined clerestory, east and
# west have tall fins and stone-clad leaning stair enclosures.
# --------------------------------------------------------------------------
def condenser(m,x,y,z=5.32):
    m.box(x,y,.98,.49,z,z+.71,'cream')
    m.tube((x-.11,y+.23,z+.36),(x-.11,y+.265,z+.36),.286,'dark',12)
    for j in range(6):
        th = j*pi/6
        m.beam((x-.11+.276*cos(th),y+.28,z+.36+.276*sin(th)),
               (x-.11-.276*cos(th),y+.28,z+.36-.276*sin(th)),.014,.017,'rail')
    for u in (-.29,.29):
        m.box(x+u,y,.086,.69,z-.058,z+.052,'rail')


def doors(m,x,y,z,w,h,n=4,side=1):
    """Glazing with central doors and a glazed transom."""
    m.box(x,y,w,.18,z,z+h,'glass')
    m.box(x,y+.11*side,w,.097,z+h-.09,z+h,'mull')
    m.box(x,y+.11*side,w,.097,z+h*.784,z+h*.784+.079,'mull')
    for u in grid(n+1,w/n,x):
        m.box(u,y+.12*side,.073,.098,z,z+h,'rail')
    for t in (-1,1):
        m.box(x+.145*t,y+.233*side,.038,.046,z+.89,z+1.69,'edge')


def arena_base(out,lib,origin):
    podium = Part(lib,'T-1 · 首层红陶基座、回廊与首层窗带',origin)
    podium.box(0,.02,66.32,69.68,-.21,4.55,'brick')
    podium.box(0,.02,66.64,70.06,.06,.44,'brick2')
    podium.box(0,.23,69.4,72.06,4.31,4.64,'brick2')
    podium.box(0,.13,71.62,73.74,4.51,5.18,'brick')
    podium.box(0,.13,71.74,73.86,5.14,5.32,'tile')
    # The long side bays have a smaller scale than the roof structure.
    for s in (-1,1):
        for j,y in enumerate(grid(19,3.51,.55)):
            x = 33.19*s
            podium.box(x,y,.18,2.09,.91,3.66,'brick2')
            podium.box(x+.088*s,y,.129,1.96,1.03,3.56,'glass2' if j%5==3 else 'glass')
            podium.box(x+.191*s,y,.079,2.03,2.75,2.82,'mull')
            podium.box(x+.16*s,y,.089,.061,1.01,3.56,'mull')
            podium.box(x+.17*s,y,.32,2.24,.93,1.058,'stone')
            podium.box(x+.17*s,y,.19,2.34,3.57,3.69,'brick3')
            podium.box(34.86*s,y-1.75,.52,.68,.06,4.55,'brick')
            podium.box(35.01*s,y-1.75,.57,.75,.07,.34,'brick2')
        for y in (31.5,-29.8):
            podium.box(33.34*s,y,.28,3.14,.12,3.56,'shade')
            for r in (-1,0,1):
                podium.box(33.50*s,y+r*1.03,.14,.089,.12,3.55,'mull')
            podium.box(34.13*s,y,2.34,3.3,.05,.21,'stone')
        for x in (9.18,21.,26.75,31.21):
            doors(podium,x*s,34.98,.17,4.17,3.42,4)
        for x in (21.61,26.4,30.9):
            podium.box(x*s,-35.03,4.12,.34,.12,3.64,'shade')
            podium.box(x*s,-35.28,3.86,.22,.15,3.42,'glass')
            podium.box(x*s,-35.43,.092,.08,.12,3.47,'mull')
            podium.box(x*s,-35.49,4.08,.089,2.81,2.91,'rail')
        for i in grid(7,4.74):
            podium.box(s*35.82,i+12,.13,4.695,4.57,5.19,'brick' if i>0 else 'brick3')
    for y in (34.76,-34.97):
        for u in grid(17,4.12):
            podium.box(u,y,.64,.96,.11,4.62,'brick')
    podium.emit(out)

    side = Part(lib,'T-1 · 肋式侧立面与折线楼梯壳体',origin)
    side.box(0,-.59,63.96,61.54,4.72,20.96,'dark')
    # Projecting aluminium shading blades are paired, framing flat grey
    # upper infill and a transparent strip at the lower edge.
    for s in (-1,1):
        for j,y in enumerate(grid(18,3.14,4.8)):
            side.box(32.02*s,y,.21,3.116,5.33,20.92,'glass2' if j%4 else 'glass')
            side.box(32.21*s,y,.22,2.61,8.72,20.92,'panel')
            for t in (-1,1):
                yy = y+t*1.31
                side.box(32.48*s,yy,.68,.093,5.46,20.93,'mull')
                side.box(32.85*s,yy,.079,.092,5.41,20.98,'edge')
            side.box(32.5*s,y,.46,.108,5.42,20.94,'pillar')
            for zz in (5.79,8.56,11.1,14.45,17.82,20.66):
                side.box(32.345*s,y,.064,3.135,zz,zz+.045,'edge')
            for yy in (y-.78,y+.78):
                side.box(32.199*s,yy,.16,.055,5.33,8.74,'mull')
        for zz in (5.92,6.41,8.59):
            side.box(32.75*s,4.65,.19,56.8,zz,zz+.12,'rail')
        # Outer shell follows the sloping line of the internal egress stair.
        # A stepped recess below the upper terrace leaves the main base open.
        stair_shape = [(-37.26,9.39),(-37.26,22.53),(-34.13,22.53),
                       (-15.82,20.9),(-25.31,17.05),(-25.31,14.0),
                       (-12.62,8.76),(-10.8,8.46),(-10.8,-.03),(-16.56,-.03)]
        x0,x1 = sorted((s*29.68,s*36.19))
        side.panel(stair_shape,x0,x1,'stone')
        x0,x1 = sorted((s*32.84,s*36.58))
        side.panel([(-36.81,21.02),(-15.11,20.47),(37.19,20.47),
                    (37.19,21.95),(-13.61,22.57),(-36.81,23.48)],x0,x1,'stone')
        for i in range(17):
            y=-34.96+i*4.22
            side.box(36.606*s,y,.053,.039,20.51,21.98,'stone2')
        for p,q in (((-37.26,9.39),(-16.56,.22)),((-25.31,14.0),(-12.62,8.76)),
                    ((-25.31,17.05),(-15.82,20.9))):
            side.beam((s*36.19,p[0],p[1]),(s*36.19,q[0],q[1]),.097,.077,'stone2')
        for y in (-35.24,-33.2,-31.16,-29.12,-27.08):
            lo=9.39-(y+37.26)*.444
            side.box(36.205*s,y,.042,.046,lo+.15,21.29,'stone2')
        for z in (9.8,11.6,13.4,15.2,17.,18.8):
            side.box(36.219*s,-31.29,.033,11.88,z,z+.03,'stone2')
        # Narrow window return at the southern end.
        side.box(27.22*s,-34.04,5.16,4.11,8.28,22.46,'glass')
        for z in grid(8,1.72,15.38):
            side.box(s*27.07,-36.17,4.99,.15,z,z+.092,'rail')
        side.box(s*27.09,-36.18,.095,.18,8.45,22.26,'mull')
    side.emit(out)


def arena_north(out,lib,origin):
    b = Part(lib,'T-1 · 北立面、幕墙、舞台与平台楼梯',origin)
    # Double piers below the big north eave.
    for x in grid(34,1.835):
        b.box(x,30.31,1.807,.245,5.31,21.39,'glass' if (x*13)%7<4 else 'glass2')
        b.box(x-.899,30.52,.065,.22,5.3,21.35,'mull')
    for z in grid(10,1.548,13.45):
        b.box(0,30.58,62.25,.227,z,z+.089,'mull')
    for z in (6.33,10.55,14.77,18.99):
        b.box(0,30.77,62.1,.71,z,z+.223,'edge')
    for s in (-1,1):
        for t in (-1,1):
            x = (28.58+t*2.18)*s
            b.box(x,32.4,3.84,5.19,5.3,21.98,'pillar')
            b.box(x,35.08,2.94,.3,5.26,21.96,'panel')
            b.box(x,35.27,1.28,.26,5.26,21.92,'edge')
            for dx in (-1.41,1.41):
                b.box(x+dx,35.26,.109,.163,5.3,21.92,'roof2')
            for z in (7.92,8.37,12.69,16.87,20.59):
                b.box(x,35.41,3.83,.12,z,z+.067,'roof2')
        b.box(28.59*s,32.5,8.47,6.29,5.27,5.56,'stone')
    # Red ceramic screen. Its central lighter rectangle is deliberately
    # plain, as seen from the aerial looking along the library axis.
    b.box(0,32.11,39.66,8.38,5.2,16.58,'brick')
    b.box(0,32.13,39.86,8.68,16.42,16.78,'brick2')
    b.box(0,32.15,40.12,8.85,16.73,16.88,'stone2')
    b.box(0,36.36,16.13,.171,5.31,12.72,'brick3')
    b.box(0,36.331,16.36,.167,5.28,12.87,'brick2')
    for z in (5.77,8.11,10.43,12.75,15.07):
        for s in (-1,1):
            b.box(13.99*s,36.32,11.61,.052,z,z+.034,'brick2')
    for s in (-1,1):
        for u in range(5):
            b.box((8.09+2.32*u)*s,36.32,.03,.061,5.32,16.34,'brick2')
        doors(b,11.09*s,36.43,5.34,1.65,2.47,2)
        for u in range(3):
            condenser(b,s*(14.+1.14*u),37.01,5.39)
    b.box(0,35.38,39.58,4.98,4.89,5.34,'brick2')
    b.box(0,35.38,39.81,5.03,5.28,5.375,'stone')
    # Lower stage doors and symmetrical straight staircases.
    b.box(0,34.47,38.83,5.22,.12,4.94,'brick')
    doors(b,0,37.16,1.059,2.96,2.78,2)
    for s in (-1,1):
        for x in (4.82,7.34):
            b.box(x*s,37.16,1.32,.21,1.91,2.88,'glass')
            b.box(x*s,37.32,.055,.05,1.91,2.88,'mull')
        doors(b,s*14.21,37.15,.14,3.43,2.77,3)
        for i in range(26):
            x = s*(9.61+.38*(i+.5))
            z = 1.06+4.316*(i+1)/26
            b.box(x,38.15,.381,2.48,z-.54,z,'stone')
            b.box(x-.161*s,38.15,.057,2.49,z,z+.014,'edge')
        for y in (37.0,39.34):
            a,q = (s*9.56,y,1.06),(s*19.51,y,5.375)
            railing(b,a,q,.98,1.34,'rail',3)
            b.beam((s*9.56,y,.79),(s*19.51,y,5.08),.20,.63,'brick')
        b.box(s*19.79,37.1,.87,4.68,.057,5.391,'brick')
        b.box(s*19.84,37.08,1.06,4.73,5.34,5.43,'stone')
        railing(b,(s*18.91,37.79,5.38),(s*.03,37.79,5.38),.87,1.86,'rail',2)
        railing(b,(s*35.27,36.74,5.32),(s*20.15,36.74,5.32),.97,1.9,'rail',3)
    # Six-sided projecting platform, 2026 outline x ±11.6 m, y=−127.0 m.
    for i in range(5):
        u = .297*i
        a,b1,c = 11.81-u,6.81-u*.42,46.13-u
        b.slab([(-a,36.82),(-a,41.12-u*.52),(-b1,c),(b1,c),
                (a,41.12-u*.52),(a,36.82)],.315+.185*i,'stone2' if i%2==0 else 'stone',.121)
    for u in grid(12,1.35):
        b.rect(u,39.54,.024,4.46,1.064,'mull')
    for y in (38.4,39.9,41.4):
        b.rect(0,y,17.65,.027,1.068,'mull')
    b.emit(out)


def arena_plaza(out,lib,origin):
    pl = Part(lib,'T-1 · 北侧露天剧场与九级草阶',origin)
    # Dark paver grid on the 69 m amphitheatre floor
    pl.box(0,41.74,71.12,13.17,-.05,.117,'tile2')
    pl.slab([(-24.55,48.31),(24.55,48.31),(24.46,49.15),(23.69,50.13),
             (19.71,54.13),(17.96,54.91),(-17.96,54.91),(-19.71,54.13),
             (-23.69,50.13),(-24.46,49.15)],.118,'tile2',-.02)
    for j in range(7):
        y = 37.12+j*2.63
        for i in range(-12,13):
            x = i*2.77
            if y>46.59 and abs(x)>22.2:
                continue
            if y>50.55 and abs(x)>19.45:
                continue
            pl.rect(x,y,2.39,2.23,.125,'tile')
            if (i-j)%5==0:
                pl.rect(x,y,.28,.28,.129,'tile2')
    # Each grass strip is lofted between two offsets of the octagonal plan.
    def course(k):
        v = k/9
        radius = 34.4-9.96*v
        ch = 21.72-3.82*v
        z = 64.68-10.19*v
        yl = 52.01-3.71*v
        return [(-radius,44.61),(-radius,yl),(-radius+1.03,yl+2.35-v*.65),(-ch-2.35,z-.91),
                (-ch,z),(-8.15,z),(8.15,z),(ch,z),(ch+2.35,z-.91),
                (radius-1.03,yl+2.35-v*.65),(radius,yl),(radius,44.61)]
    # A sloping grass apron returns the upper row to grade on three sides.
    rim = course(0)
    foot = [(-35.4,44.61),(-35.4,52.38),(-34.51,55.14),(-24.73,65.09),(-21.72,66.18),
            (-8.15,66.18),(8.15,66.18),(21.72,66.18),(24.73,65.09),
            (34.51,55.14),(35.4,52.38),(35.4,44.61)]
    for j in range(11):
        pl.quad((*rim[j],1.55),(*rim[j+1],1.55),(*foot[j+1],.05),(*foot[j],.05),'plant')
    for i in range(9):
        here,there = course(i),course(i+1)
        h = 1.55-i*.153
        for j in range(len(here)-1):
            a,bb,c,d = here[j],here[j+1],there[j+1],there[j]
            pl.slab([a,bb,c,d],h,'plant',.119)
            pl.beam((*c,h+.031),(*d,h+.031),.20,.103,'cream')
            if i==0:
                pl.beam((*a,h+.041),(*bb,h+.041),.25,.135,'cream')
            if j in (2,4,6,8):
                xy0 = Vector(a).lerp(Vector(bb),.75 if j in (2,6) else .25)
                xy1 = Vector(d).lerp(Vector(c),.75 if j in (2,6) else .25)
                pl.beam((*xy0,h+.028),(*xy1,h+.028),1.24,.062,'stone')
                pl.beam((*xy0,h+.065),(*xy1,h+.065),.08,.062,'cream')
    # Raised central strip with low return steps and a narrow planter
    pl.box(0,71.85,13.86,14.33,.056,.132,'tile2')
    for i in range(10):
        y = 78.31-i*1.438
        z = .292+i*.14
        pl.box(0,y,13.86,1.444,.122,z,'stone2')
        pl.box(0,y+.69,13.86,.112,z-.026,z+.025,'cream')
    for s in (-1,1):
        pl.box(6.81*s,71.81,.25,14.59,.13,1.61,'cream')
        pl.box(1.91*s,71.81,.23,12.33,.16,1.67,'stone')
    pl.box(0,71.81,3.62,12.25,.117,1.68,'soil')
    pl.box(0,71.81,3.18,11.76,1.61,1.98,'plant')
    pl.emit(out)


def arena_south(out,lib,origin):
    d = Part(lib,'T-1 · 南主入口、斜幕墙和纪念性阶梯',origin)
    # Inclined glazing strip over the tiled balcony, behind the long fascia.
    for i,x in enumerate(grid(32,1.605)):
        k = 'glass' if i%5 else 'glass2'
        d.quad((x-.797,-37.13,5.32),(x+.797,-37.13,5.32),
               (x+.797,-34.69,10.03),(x-.797,-34.69,10.03),k)
        d.beam((x-.807,-37.18,5.3),(x-.807,-34.77,10.12),.103,.155,'rail')
    for z in (5.46,6.98,8.61,9.93):
        d.box(0,-37.19+(z-5.32)*.518,51.78,.149,z,z+.11,'mull')
    for x in (-11.02,0,11.02):
        doors(d,x,-37.18,5.32,5.71,3.34,5,-1)
        d.box(x,-36.58,5.98,1.99,8.61,8.86,'mull')
        d.box(x,-37.67,6.08,.20,8.79,8.95,'edge')
        for u in (-2.93,2.93):
            d.box(x+u,-36.41,.23,1.74,5.3,8.83,'stone')
    # Centre mass: recess at the foot, inlaid panel seams, arc of upright
    # fins underneath the upper parapet, and returns to the stair tower.
    d.box(0,-34.17,49.93,6.67,9.48,24.87,'stone')
    d.box(0,-37.57,50.11,.29,22.95,23.22,'stone2')
    d.box(0,-37.71,50.05,.14,23.18,23.32,'stone')
    d.box(0,-37.49,49.99,.29,24.8,25.07,'stone')
    d.box(0,-34.33,50.08,6.63,24.963,25.1,'edge')
    for x in grid(25,2.):
        d.box(x,-37.517,.028,.061,9.54,24.83,'stone2')
    for z in grid(10,1.41,16.48):
        d.box(0,-37.525,49.88,.054,z,z+.026,'stone2')
    for i,x in enumerate(grid(15,2.76)):
        high = 13.63+5.73*(1-(x/19.36)**2)
        d.box(x,-37.815,.55,.69,9.33,high,'stone2')
        d.box(x,-38.11,.46,.201,9.32,high-.04,'stone')
        d.box(x,-36.58,.54,3.06,9.14,9.48,'stone2')
        d.box(x,-38.23,.48,.103,high-.63,high-.53,'mull')
        d.box(x,-38.23,.48,.103,high-.26,high-.15,'mull')
        d.box(x,-38.25,.48,.072,high-.46,high-.39,'mull')
    for s in (-1,1):
        d.box(s*32.71,-33.63,6.98,7.33,9.45,22.5,'stone')
        for h in (11.57,13.81,16.05,18.29,20.53):
            d.box(s*32.75,-37.318,6.94,.07,h,h+.026,'stone2')
        for u in (30.82,32.73,34.64):
            d.box(s*u,-37.316,.024,.08,9.52,22.45,'stone2')
    d.box(0,-39.15,34.47,5.15,4.79,5.29,'brick')
    d.box(0,-39.26,34.62,5.14,5.25,5.349,'tile')
    for x in grid(6,5.69):
        d.box(x,-39.72,.58,1.91,.13,4.98,'brick')
    # Two flights with a deep intermediate landing and four railing lines.
    # Bottom of stair at local y -56.5 m.
    for j in range(16):
        z = .12+(j+1)*.163
        d.box(0,-56.327+j*.337,34.56,.339,z-.59,z,'stone')
        d.box(0,-56.473+j*.337,34.59,.048,z-.045,z+.012,'tile')
        z += 16*.163
        d.box(0,-47.085+j*.337,34.56,.339,z-.59,z,'stone')
        d.box(0,-47.231+j*.337,34.59,.048,z-.045,z+.012,'tile')
    d.box(0,-49.18,34.56,3.92,2.17,2.729,'tile')
    for x in grid(8,4.69):
        d.box(x,-49.77,.44,.48,.08,2.31,'brick')
        d.box(x,-46.32,.44,.48,.08,2.57,'brick')
    for s in (-1,1):
        for xx in (17.19,10.41,4.52):
            x = s*xx
            wd = .34 if xx>16 else .155
            for a,b1 in (((x,-56.45,.245),(x,-51.08,2.75)),((x,-51.1,2.75),(x,-47.23,2.76)),
                         ((x,-47.25,2.81),(x,-41.71,5.36)),((x,-41.71,5.36),(x,-37.31,5.36))):
                railing(d,a,b1,.95,1.56,'rail',3)
                if wd>.2:
                    d.beam(a,b1,wd,.51,'brick')
                else:
                    d.beam(a,b1,wd,.14,'stone2')
        d.box(s*21.25,-37.3,8.04,1.76,4.71,5.28,'brick')
        # The soffit of the raised principal stair is wrapped in terracotta.
        side_wall = [(-56.45,.09),(-56.45,.27),(-51.08,2.79),(-47.25,2.79),
                     (-41.75,5.35),(-37.49,5.35),(-37.49,4.54),(-41.63,4.54),
                     (-47.16,1.93),(-50.83,1.93),(-54.74,.09)]
        d.panel(side_wall,min(s*17.17,s*17.72),max(s*17.17,s*17.72),'brick')
        d.box(s*18.96,-38.21,3.48,1.58,.06,5.28,'brick')
        d.box(s*18.96,-38.21,3.54,1.61,5.27,5.36,'stone')
        d.box(s*27.48,-34.87,4.07,2.65,5.03,9.11,'glass')
        for j in range(3):
            d.box(s*27.43,-36.24,4.05,.123,5.38+j*1.33,5.45+j*1.33,'rail')
        railing(d,(s*17.23,-38.08,5.28),(s*25.15,-38.08,5.28),.96,2.06)
    d.emit(out)


def arena_roof(out,lib,origin):
    r = Part(lib,'T-1 · 金属曲面屋盖、排水缝与板带',origin)
    # A shallow crowned long-span roof in three bays. Warm strips follow
    # the rear areas visible in the 2025 drone pass. Dark corrosion omitted
    # to represent the documented roof and facade repair programme.
    def z(x,y):
        return 23.87-.98*(x/36.89)**2-.28*(y/36.9)
    def tile(x0,x1,y0,y1,h,k):
        r.quad((x0,y0,z(x0,y0)+h),(x1,y0,z(x1,y0)+h),
               (x1,y1,z(x1,y1)+h),(x0,y1,z(x0,y1)+h),k)
    for j in range(60):
        x0,x1 = -36.9+1.23*j,-36.9+1.23*(j+1)
        y0,y1 = -34.71,38.22
        tile(x0,x1,y0,y1,0,'roof')
        tile(x0,x1,y0,y1,-1.47,'panel')
        for y in (y0,y1):
            a,b = z(x0,y),z(x1,y)
            r.quad((x0,y,a-1.47),(x1,y,b-1.47),(x1,y,b),(x0,y,a),'panel')
            r.beam((x0,y,a-.085),(x1,y,b-.085),.25,.16,'edge')
            r.beam((x0,y,a-1.44),(x1,y,b-1.44),.21,.105,'roof2')
        if j%3==0:
            r.box(x0,y1+.012,.022,.038,z(x0,y1)-1.45,z(x0,y1)-.12,'roof2')
    for s in (-1,1):
        x = 36.89*s
        r.quad((x,-34.7,z(x,-34.7)-1.47),(x,38.22,z(x,38.22)-1.47),
               (x,38.22,z(x,38.22)),(x,-34.7,z(x,-34.7)),'panel')
        for u in (36.66,12.29):
            x = s*u
            r.beam((x,-34.71,z(x,-34.71)+.06),(x,38.2,z(x,38.2)+.06),.238,.179,'edge')
        for y in (11.48,-28.14):
            for i in range(15):
                a,b = 2.46*i*s,2.46*(i+1)*s
                r.beam((a,y,z(a,y)+.044),(b,y,z(b,y)+.044),.132,.11,'roof2')
    for x in grid(143,.512):
        r.beam((x,-34.48,z(x,-34.48)+.027),(x,38.11,z(x,38.11)+.027),.039,.074,'edge')
    patterns = [(-35.7,-16.21,-27.11,-19.85),(-35.7,-12.94,-19.21,-11.49),
                (-35.7,-16.13,-10.84,-3.41),(-15.1,-12.87,-10.84,-3.41),
                (-11.39,11.29,-19.21,-11.49),(-5.16,9.94,-10.84,-3.41),
                (13.16,35.63,-19.21,-11.49),(13.51,16.33,-10.84,-3.41),
                (23.8,28.88,-10.84,-3.41),(33.72,35.78,-10.84,-3.41)]
    for a,b,y0,y1 in patterns:
        n = max(2,round((b-a)/.96))
        dx = (b-a)/n
        for i in range(n):
            x = a+(i+.5)*dx
            tile(x-dx*.461,x+dx*.461,y0,y1,.082,'roof3')
            r.beam((x+dx*.49,y0,z(x+dx*.49,y0)+.081),
                   (x+dx*.49,y1,z(x+dx*.49,y1)+.081),.036,.036,'edge')
        for y in ((y0+y1)/2,):
            r.beam((a,y,z(a,y)+.105),(b,y,z(b,y)+.105),.049,.054,'edge')
    for x in (-16.8,16.8):
        y = 28.42
        base = z(x,y)
        r.box(x,y,1.58,1.23,base-.12,base+.38,'roof2')
        r.box(x,y,1.84,1.41,base+.29,base+.44,'edge')
    # Rear raised ridge, height fixed by 2026 elevation.
    r.box(0,-30.74,49.48,6.89,22.75,24.83,'panel')
    for x in grid(6,8.32):
        r.box(x,-27.23,.14,.14,23.88,24.97,'roof2')
    r.box(0,-30.76,49.9,7.38,24.83,25.083,'roof')
    r.box(0,-27.16,49.92,.20,24.9,25.10,'edge')
    ob = r.emit(out)
    ob['public_sheet_roof_height_m']=25.1


def arena(parent,lib):
    out = sub(parent,'T-1 · 东校园体育馆')
    origin = (0.,-173.)
    arena_base(out,lib,origin)
    arena_north(out,lib,origin)
    arena_plaza(out,lib,origin)
    arena_south(out,lib,origin)
    arena_roof(out,lib,origin)


def build():
    """Add the complete athletics district at campus coordinates."""
    facilities = sub(bpy.context.scene.collection,'体育区 · 双田径场、体育馆与综合训练馆')
    lib = surface_library()
    grounds(facilities,lib,True)
    grounds(facilities,lib,False)
    courts(facilities,lib)
    grandstand(facilities,lib)
    pools(facilities,lib)
    arena(facilities,lib)
    facilities['source_sheet']='中山大学广州校区东校园总平面设计 · 2026-07-27'
    facilities['coordinate_frame']='metres / library centre / +Y north'
    return facilities
