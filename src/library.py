"""A-7 · Sun Yat-sen University Guangzhou East Campus library, campus axes, metres.

The asymmetry of occupied floors and the outer portal is intentional. The site
plan describes the six-storey building, not the taller freestanding sunshade.
See references/library/README.md for the survey and source photographs.
Call build() once per model. No operators, selection or scene-setting changes.
"""
from array import array
from math import cos, sin, pi, sqrt, atan2, asin
from pathlib import Path
from random import Random

import bpy
from mathutils import Vector

W, D = 45.45, 42.1
TOP, ROOF, PORCH = 36.25, 28.4, 4.95
STEPS_END = 54.50
PREFIX = "图书馆 · "
TAU = 2 * pi


def _lin(s):
    def srgb(c):
        c = c / 255.0
        return c / 12.92 if c < 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(srgb(int(s[k:k+2], 16)) for k in (0, 2, 4)) + (1.,)


def _palette():
    """Materials use actual metre-scale joints and a coarser weathering layer."""
    mats = {}
    def make(key, label, hexval, rough=.65, metal=0., emission=0., *,
             spec=.43, tile=None, patina=0., transparency=0., tint="bad1cb",
             bump=0., crest=False):
        mat = bpy.data.materials.new(PREFIX + label)
        mat.diffuse_color = base = _lin(hexval)
        mat.roughness = rough
        mat.metallic = metal
        if not mat.use_nodes:
            mat.use_nodes = True
        nodes = mat.node_tree.nodes
        link = mat.node_tree.links.new
        bs = nodes.get("Principled BSDF")
        out = nodes.get("Material Output")
        bs.location = (260, 140)
        out.location = (880, 140)
        bs.inputs["Base Color"].default_value = base
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Metallic"].default_value = metal
        bs.inputs["Specular IOR Level"].default_value = spec
        if emission:
            bs.inputs["Emission Color"].default_value = base
            bs.inputs["Emission Strength"].default_value = emission

        def node(t, x, y):
            n = nodes.new("ShaderNode" + t)
            n.location = (x, y)
            return n

        def tone(factor):
            return tuple(min(1, v * factor) for v in base[:3]) + (1.,)

        color_socket = None
        normal_socket = None
        if tile or patina or crest or bump:
            coords = node('TexCoord', -1120, 130)
        if tile:
            # World-scale UVs make the panels continuous through a wall,
            # including over the segmented, curved aluminium ribbons.
            w, h, joint, darker = tile
            t = node("TexBrick", -820, 390)
            t.offset = 0
            t.squash = 1.0
            t.inputs["Color1"].default_value = tone(.947)
            t.inputs["Color2"].default_value = tone(1.038)
            t.inputs["Mortar"].default_value = tone(darker)
            t.inputs["Scale"].default_value = 1.
            t.inputs["Mortar Size"].default_value = joint / 2
            t.inputs["Mortar Smooth"].default_value = .34
            t.inputs["Brick Width"].default_value = w
            t.inputs["Row Height"].default_value = h
            link(coords.outputs['UV'], t.inputs['Vector'])
            color_socket = t.outputs['Color']
            if key not in ('cell', 'tile', 'piazza'):
                joint_bump = node("Bump", -280, -60)
                joint_bump.inputs["Strength"].default_value = .2
                joint_bump.inputs["Distance"].default_value = .006
                joint_bump.invert = True
                link(t.outputs['Fac'], joint_bump.inputs['Height'])
                normal_socket = joint_bump.outputs['Normal']
        if patina:
            pat = node("TexNoise", -810, -180)
            pat.inputs['Scale'].default_value = .72
            pat.inputs['Roughness'].default_value = .67
            pat.inputs['Detail'].default_value = 4.
            link(coords.outputs['Object'], pat.inputs['Vector'])
            ramp = node("ValToRGB", -560, -180)
            ramp.color_ramp.elements[0].position = .26
            ramp.color_ramp.elements[1].position = .74
            ramp.color_ramp.elements[0].color = (1.-patina,) * 3 + (1.,)
            ramp.color_ramp.elements[1].color = (1., 1., 1., 1.)
            link(pat.outputs['Fac'], ramp.inputs['Fac'])
            mul = node("MixRGB", -190, 340)
            mul.blend_type = 'MULTIPLY'
            mul.inputs[0].default_value = 1.0
            if color_socket:
                link(color_socket, mul.inputs[1])
            else:
                mul.inputs[1].default_value = base
            link(ramp.outputs[0], mul.inputs[2])
            color_socket = mul.outputs[0]
        if crest:
            # The official white masthead's alpha channel is the enamel mask,
            # UV mapped directly to the circular medal, without image edits.
            path = Path(__file__).resolve().parent / 'data' / 'sysu_crest.png'
            img = bpy.data.images.load(str(path), check_existing=True)
            if not img.packed_file:
                img.pack()
            tex = node("TexImage", -710, 230)
            tex.image = img
            tex.interpolation = 'Linear'
            tex.extension = 'CLIP'
            link(coords.outputs['UV'], tex.inputs['Vector'])
            enamel = node('MixRGB', -170, 380)
            enamel.inputs[1].default_value = _lin("f1eee4")
            enamel.inputs[2].default_value = _lin("174e41")
            link(tex.outputs['Alpha'], enamel.inputs[0])
            color_socket = enamel.outputs[0]
        if bump:
            n = node('TexNoise', -610, -480)
            n.inputs['Scale'].default_value = 2.35 if key == 'water' else 46.0
            n.inputs['Detail'].default_value = 4.0
            link(coords.outputs['Object'], n.inputs['Vector'])
            b = node("Bump", -30, -470)
            b.inputs["Strength"].default_value = .34
            b.inputs["Distance"].default_value = bump
            link(n.outputs['Fac'], b.inputs["Height"])
            if normal_socket:
                link(normal_socket, b.inputs["Normal"])
            normal_socket = b.outputs["Normal"]
        if normal_socket:
            link(normal_socket, bs.inputs['Normal'])
        if color_socket:
            link(color_socket, bs.inputs["Base Color"])
            if emission:
                link(color_socket, bs.inputs["Emission Color"])
        if transparency:
            tr = node('BsdfTransparent', 300, -480)
            tr.inputs['Color'].default_value = _lin(tint)
            mix = node('MixShader', 640, 150)
            mix.inputs[0].default_value = transparency
            link(bs.outputs[0], mix.inputs[1])
            link(tr.outputs[0], mix.inputs[2])
            link(mix.outputs[0], out.inputs[0])
            mat.surface_render_method = 'DITHERED'
        mats[key] = mat
        return mat

    make('stone', '赭红花岗岩', 'b77f6e', .74, tile=(1.08, .705, .018, .54),
         patina=.20, bump=.0026)
    make('cap', '石材收边', 'b78571', .62, tile=(1.08, .63, .018, .46), patina=.13)
    make('shadow', '阴缝', '6d4c41', .8)
    make('edge', '深红石材', '935f52', .66, tile=(1.26, .72, .018, .58), patina=.17)
    make('panel', '暖白铝板', 'e5e9e9', .50, .085,
         tile=(1.49, .97, .026, .28), patina=.093)
    make('cream', '象牙白饰面', 'e8e6de', .53, .06, patina=.08)
    make('grout', '幕墙分缝', '7b7a74', .67, .15)
    make('column', '包铝圆柱', 'e9e5de', .41, .18, patina=.06)
    make('steel', '缎面不锈钢', 'adb5b5', .25, .72)
    make('darksteel', '氧化铝', '404c4c', .44, .44)
    make('mullion', '浅灰铝竖梃', 'a3adaa', .34, .54)
    make('wire', '深灰金属', '303739', .35, .46)
    make('interior', '室内暗部', '1b2324', .82)
    make('back', '阅览室', '48605d', .72, emission=.048)
    make('lobby', '门厅木饰面', '9a7858', .67, patina=.18)
    make('lamp', '乳白玻璃', 'fff4dd', .5, emission=.45)
    make('warm', '阅览灯', 'fff1d1', .38, emission=1.23)
    make('glass', '青绿中空玻璃', '355356', .17, .34, .115, spec=.78)
    make('glass2', '阅读区深色玻璃', '284047', .17, .42, .087, spec=.84)
    make('glass3', '阅读区浅色玻璃', '416065', .21, .37, .145, spec=.76)
    make('stripe', '夹胶绿玻璃', '496e72', .24, .30, .17, spec=.68)
    make('reading', '阅览区 · 乳色玻璃', '849595', .43, .07, .34)
    make('ribbon', '阅览区 · 玻璃腰线', '487b81', .25, .25, .53)
    make('fin', '挡板', '444f52', .37, .36, .18)
    make('litwall', '南面中厅透光墙', 'b5cbcb', .42, .03, .27)
    make('clear', '入口点式幕墙', '456269', .125, .29, .19, spec=.89, transparency=.63, tint='c7d9dd')
    make('skylight', '圆天窗玻璃', '7ca4a6', .14, .25, spec=.89, transparency=.57, tint='c6dedf')
    make('crest', '校徽珐琅', 'e3e0da', .35, .05, .125, crest=True)
    make('tile', '门厅地坪', 'b09980', .66, tile=(.78, .78, .022, .52), patina=.17)
    make('stair', '防滑石阶', 'b6957e', .71, tile=(1.1, .80, .018, .52), patina=.22, bump=.003)
    make('stair2', '防滑石阶 · 深', 'a88370', .72, tile=(1.1, .80, .018, .52), patina=.22, bump=.003)
    make('noser', '石阶挑沿', 'c9ae97', .64, patina=.17)
    make('water', '门前浅池', '20322c', .097, .31, spec=.68, bump=.013)
    make('soil', '种植槽', '352c23', .98)
    make('leaf1', '苏铁深叶', '204325', .70, patina=.20)
    make('leaf2', '苏铁新叶', '49602b', .69, patina=.23)
    make('leaf3', '苏铁背光', '2a512c', .68, patina=.20)
    make('roof', '屋面铺装', 'c5bca8', .81, tile=(2.2, 2.2, .06, .43), patina=.27)
    make('service', '钢架', 'd9d5c2', .66, .17, patina=.21)
    make('rail', '光伏龙骨', '828f99', .44, .58)
    make('cell', '单晶光伏板', '2c416c', .225, .32, .074, spec=.71,
         tile=(.187, .18, .009, 4.8))
    return mats


# Geometry is assembled by architectural part, not by individual window.
_CUBE = ((3,2,1,0), (4,5,6,7), (0,1,5,4), (1,2,6,5), (2,3,7,6), (3,0,4,7))
_TILED = {'stone', 'edge', 'panel', 'tile', 'stair', 'stair2', 'roof', 'cell', 'cap'}


class _Part:
    def __init__(self, campus, label):
        self.campus = campus
        self.name = PREFIX + label
        self.verts = []
        self.faces = []
        self.smooth = []
        self.keys = {}
        self.mi = array('i')
        self.uv = {}

    def addface(self, indices, key, smooth=False, uv=None):
        if uv is not None:
            self.uv[len(self.faces)] = uv
        self.faces.append(indices)
        self.smooth.append(smooth)
        self.mi.append(self.keys.setdefault(key, len(self.keys)))

    def poly(self, key, coords, uv=None):
        n = len(self.verts)
        self.verts.extend(coords)
        self.addface(tuple(range(n,n+len(coords))),key,uv=uv)

    def solid(self, key, pts):
        j = len(self.verts)
        self.verts.extend(pts)
        for f in _CUBE:
            self.addface(tuple(k+j for k in f),key)

    def box(self,key,x0,x1,y0,y1,z0,z1):
        if x0 > x1: x0,x1 = x1,x0
        if y0 > y1: y0,y1 = y1,y0
        if z0 > z1: z0,z1 = z1,z0
        self.solid(key, (
            (x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),
            (x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)))

    def slab(self, key, loop, z0, z1):
        """Extrude the simple XY perimeter of a non-self-intersecting region."""
        n = len(loop)
        if sum(x * loop[(i+1)%n][1] - y * loop[(i+1)%n][0] for i,(x,y) in enumerate(loop)) < 0:
            loop = list(reversed(loop))
        j = len(self.verts)
        self.verts.extend((x,y,z) for z in (z0,z1) for x,y in loop)
        self.addface(tuple(range(j+n-1,j-1,-1)), key)
        self.addface(tuple(range(j+n,j+2*n)), key)
        for i in range(n):
            a,b = j+i,j+(i+1)%n
            self.addface((a,b,b+n,a+n),key)

    def profile(self, key, x0, x1, loop):
        """Extrude a YZ profile. Used for stair stringers and roof framing."""
        n = len(loop)
        if sum(y * loop[(i+1)%n][1] - z * loop[(i+1)%n][0] for i,(y,z) in enumerate(loop)) < 0:
            loop = list(reversed(loop))
        if x0 > x1: x0,x1 = x1,x0
        j = len(self.verts)
        self.verts.extend((x,y,z) for x in (x0,x1) for y,z in loop)
        self.addface(tuple(range(j+n-1,j-1,-1)), key)
        self.addface(tuple(range(j+n,j+2*n)), key)
        for i in range(n):
            a,b = j+i,j+(i+1)%n
            self.addface((a,b,b+n,a+n),key)

    def tube(self,key,a,b,r,N=12,r2=None, smooth=True, caps=True):
        a,b = Vector(a),Vector(b)
        d = (b-a).normalized()
        u = Vector((1.,0.,0.)) if abs(d.x)<.99 else Vector((0.,1.,0.))
        v = d.cross(u).normalized()
        u = v.cross(d)
        if r2 is None: r2 = r
        j = len(self.verts)
        for i in range(N):
            t = TAU*i/N
            o = cos(t)*u + sin(t)*v
            self.verts.extend((tuple(a+r*o),tuple(b+r2*o)))
        for i in range(N):
            p,q=j+i*2, j+(i+1)%N*2
            self.addface((p,q,q+1,p+1),key,smooth)
        if caps:
            self.addface(tuple(range(j+2*N-2,j-1,-2)),key)
            self.addface(tuple(range(j+1,j+2*N,2)),key)

    def post(self,key,x,y,z0,z1,r,N=16,r2=None):
        self.tube(key,(x,y,z0),(x,y,z1),r,N,r2)

    def sphere(self,key,x,y,z,r,segments=16,rings=9):
        b = len(self.verts)
        self.verts.extend(((x,y,z-r), (x,y,z+r)))
        for j in range(1,rings):
            phi = pi*(j/rings-.5)
            for i in range(segments):
                a = TAU*i/segments
                self.verts.append((x+r*cos(a)*cos(phi),y+r*sin(a)*cos(phi),z+r*sin(phi)))
        for i in range(segments):
            p,q = b+2+i,b+2+(i+1)%segments
            self.addface((b,q,p),key,True)
            for j in range(1,rings-1):
                self.addface((p,q,q+segments,p+segments),key,True)
                p,q=p+segments,q+segments
            self.addface((p,q,b+1),key,True)

    def finish(self):
        if not self.faces:
            return
        data = bpy.data.meshes.new(self.name)
        data.from_pydata(self.verts, [], self.faces)
        data.polygons.foreach_set("material_index",self.mi)
        data.polygons.foreach_set("use_smooth",self.smooth)
        for key in self.keys:
            data.materials.append(self.campus.mats[key])
        # Only cladding, finishes, PV modules and the seals need metric UVs.
        tiled = {index for key,index in self.keys.items() if key in _TILED}
        if tiled or self.uv:
            layer = data.uv_layers.new(name="建筑米制坐标",do_init=False)
            uv = array('f')
            for i,f in enumerate(self.faces):
                if i in self.uv:
                    uv.extend(s for p in self.uv[i] for s in p)
                elif self.mi[i] in tiled:
                    a,b,c = (Vector(self.verts[j]) for j in f[:3])
                    n = (b-a).cross(c-a)
                    u,v = ((0,1) if abs(n.z)>max(abs(n.x),abs(n.y)) else
                           (1,2) if abs(n.x)>abs(n.y) else (0,2))
                    for j in f:
                        p = self.verts[j]
                        uv.extend((p[u],p[v]))
                else:
                    uv.extend((0.,0.)*len(f))
            layer.data.foreach_set("uv",uv)
        data.update()
        obj = bpy.data.objects.new(self.name,data)
        self.campus.collection.objects.link(obj)
        return obj


class _Building:
    def __init__(self):
        self.mats = _palette()
        self.rng = Random(20041108)
        self.collection = bpy.data.collections.new("A-7 ｜ 东校园图书馆")
        bpy.context.scene.collection.children.link(self.collection)
        self.collection['占地轮廓 / m'] = [W*2, D*2]
        self.collection['平面图标高 / m'] = ROOF
        self.collection['门架檐顶估算 / m'] = TOP

    def part(self, name):
        return _Part(self,name)

    def glass(self):
        return self.rng.choice(('glass','glass','glass','glass2','glass3'))

    @staticmethod
    def _arc(s, depth=0, sign=1):
        # Best circular fit to the 2026 planning outline. s is developed
        # length on the face of a leaf, from the outer tip towards the spine.
        r = 36.67
        a = asin((40.7-38.0)/r) + s/r
        return (sign*(40.7-(r-depth)*sin(a)),5.45+(r-depth)*cos(a))

    def _wing_strip(self, p, m, sign, s0, s1, z0, z1, depth=0., back=.72):
        # Each leaf has genuine openings with reveals, not an image of windows.
        # Metric UV on the arc is continuous through the two rows of recesses.
        divisions = max(1, round((s1-s0)/.72))
        a, b = self._arc(s0,depth,sign),self._arc(s0,back,sign)
        for i in range(divisions):
            t0 = s0+(s1-s0)*i/divisions
            t1 = s0+(s1-s0)*(i+1)/divisions
            c,d = self._arc(t1,depth,sign),self._arc(t1,back,sign)
            # +s points to -x on the east leaf, hence front at the bottom of
            # the CCW polygon in local coordinates.
            j = len(p.verts)
            p.verts.extend((*v,z) for z in (z0,z1) for v in (a,c,d,b))
            for k,f in enumerate(_CUBE):
                if k == 3 and i != divisions-1 or k == 5 and i != 0:
                    continue
                uv = None
                if k==2:
                    # Joints terminate at the head and sill of each opening.
                    # The thin mid-rail between openings is one panel high.
                    a0=round(z0/.97)*.97
                    a1=a0+max(1,round((z1-z0)/.97))*.97
                    uv=((t0-.756,a0),(t1-.756,a0),
                        (t1-.756,a1),(t0-.756,a1))
                f = tuple(j+x for x in f)
                if sign<0:
                    f = f[::-1]
                    if uv: uv=uv[::-1]
                p.addface(f,m,uv=uv)
            a,b=c,d

    def north_wings(self):
        r = 36.67
        t0 = asin((40.7-38.0)/r)
        length = (asin((40.7-10.80)/r)-t0)*r
        start = (asin((40.7-32.03)/r)-t0)*r
        centres = [start+i*1.49 for i in range(16)]
        for sign,title in [(1,'东'),(-1,'西')]:
            p = self.part('北面'+title+'翼 · 弧形幕墙')
            windows = self.part('北面'+title+'翼 · 嵌窗')
            def strip(k,s0,s1,z0,z1,d=0.,b=.72):
                self._wing_strip(p,k,sign,s0,s1,z0,z1,d,b)
            lower = 7.98
            for floor in range(4):
                for row in range(2):
                    z=9.86+floor*4.47+row*1.49
                    strip('panel',0,length,lower,z)
                    s=0.
                    for i,c in enumerate(centres):
                        a,b=c-.467,c+.467
                        strip('panel',s,a,z,z+.962)
                        # Recessed glazing and sill. Cavity depth matters even
                        # at long range because the two wings curve away.
                        self._wing_strip(windows,self.glass(),sign,a,b,z,z+.962,.63,.79)
                        self._wing_strip(windows,'darksteel',sign,a,b,z,z+.047,.52,.64)
                        self._wing_strip(windows,'mullion',sign,a,b,z+.91,z+.964,.60,.66)
                        if i%3==0:
                            self._wing_strip(windows,'darksteel',sign,a,b,z+.63,z+.657,.59,.64)
                        s=b
                    strip('panel',s,length,z,z+.962)
                    lower=z+.962
            strip('panel',0,length,lower,28.74)
            strip('grout',0,length,28.74,28.805,-.012,.78)
            strip('cream',0,length,28.805,28.88,-.055,.79)
            strip('grout',0,length,7.88,7.98,.014,.80)
            strip('panel',0,3.73,.26,7.98)
            strip('grout',0,3.73,.20,.26,-.03,.91)
            strip('panel',3.73,length,7.72,7.94,.1,1.2)
            # Return caps, corner glass slot, and lintel.
            p.box('panel',sign*37.5,sign*38.,39.1,41.97,.24,28.76)
            p.box('panel',sign*34.37,sign*37.8,38.55,41.30,.22,7.94)
            p.box('glass2',sign*37.9,sign*41.06,38.87,39.19,2.6,27.10)
            for i in range(24):
                z=2.84+i*1.028
                p.box('darksteel',sign*37.92,sign*43.57,39.19,39.26,z,z+.075)
            for x in [38,39.35,40.72,42.09,43.49]:
                p.box('darksteel',sign*(x-.05),sign*(x+.05),39.15,39.265,2.6,27.16)
            p.box('panel',sign*37.68,sign*43.56,37.65,39.28,27.1,28.79)
            p.box('panel',sign*37.70,sign*43.57,37.65,39.28,2.30,2.83)
            p.box('stone',sign*37.20,sign*43.57,37.65,39.28,.02,2.31)
            # Curved occupied block behind the shade. The roof around the
            # atrium is modelled separately. Lower glazing is set back.
            def arc_loop(inset, end=length, beginning=0.):
                return [self._arc(beginning+(end-beginning)*i/48,inset,sign) for i in range(49)]
            pts=arc_loop(.810)
            loop=[(pts[0][0],24.0),*pts,(pts[-1][0],24.0)]
            p.slab('interior',loop,7.92,28.20)
            p.slab('roof',loop,28.2,28.39)
            p.slab('cream',loop,7.86,7.97)
            s1=length-1.55
            pts=arc_loop(3.05,s1,2.0)
            loop=[(pts[0][0],23.65),*pts,(pts[-1][0],23.65)]
            p.slab('glass2',loop,4.75,7.92)
            last=pts[0]
            for i,a in enumerate(pts[::2]):
                p.post('darksteel',*a,PORCH,7.95,.049,8)
                if i:
                    for z in (5.25,5.99,6.78,7.49):
                        p.tube('darksteel',(*last,z),(*a,z),.046,6)
                last=a
            p.finish()
            windows.finish()

    def _seal(self, side, y, z, radius):
        """Actual crest on the glass. North faces the gate, south the gym."""
        p=self.part(('北' if side == 1 else '南')+'立面 · 校徽')
        def loc(d):
            return (0.,y+d*side,z)
        p.tube('darksteel',loc(.03),loc(.19),radius*1.044,80)
        p.tube('steel',loc(.19),loc(.225),radius*1.030,80)
        p.tube('cream',loc(.225),loc(.247),radius*.999,80)
        loop=[]
        uv=[]
        # For a viewer on +Y looking south, screen right points to -X.
        for i in range(96):
            c,s = cos(TAU*i/96),sin(TAU*i/96)
            loop.append((-radius*.985*c*side,y+.249*side,z+radius*.985*s))
            uv.append(((72.5+72*c)/500., (72+71.9*s)/144.))
        p.poly('crest',loop,uv)
        p.finish()

    def _portal_columns(self, lower, upper, y, x, label):
        p=self.part(label)
        for s in (-1,1):
            px=s*x
            cap=upper-1.67
            p.post('grout',px,y,lower,lower+.15,.847,52)
            p.post('steel',px,y,lower+.15,lower+.27,.817,52)
            a=lower+.27
            for j in range(9):
                h1=a+(cap-a)*j/9
                h2=a+(cap-a)*(j+1)/9
                p.post('column',px,y,h1,h2-.034,.749,56)
                p.post('grout',px,y,h2-.035,h2+.001,.739,56)
            for u,v in [(1,0),(-1,0),(0,-1),(0,1)]:
                p.post('grout',px+u*.748,y+v*.748,a,cap,.010,6)
            p.post('steel',px,y,cap,cap+.089,.785,56)
            p.post('column',px,y,cap+.089,upper,.705,56,1.32)
            p.post('grout',px,y,upper-.04,upper+.04,1.329,56)
            # The northern soffit slopes up towards the parapet. A collar
            # embedded in the sloping surface closes the high side of the cap.
            if y > 0:
                p.post('column',px,y,upper+.038,upper+.56,1.31,56)
        p.finish()

    def north_glass(self):
        p=self.part("北立面 · 中庭与点式玻璃")
        # Four visible reading-room galleries. Warm pin lights and rails
        # remain visible through the green curtain wall at glancing angles.
        for floor in range(4):
            z=9.30+floor*4.47
            p.box('cream',-11.7,11.7,16.8,26.08,z-.44,z)
            p.box('ribbon',-11.2,11.2,26.07,26.16,z-.89,z+.29)
            p.box('reading',-11.1,11.1,26.14,26.195,z+.235,z+.295)
            p.box('fin',-11.16,11.16,26.14,26.194,z-.82,z-.73)
            p.box('glass2',-11.35,11.35,17.24,17.41,z,z+4.28)
            p.box('back',-11.4,11.4,19.1,19.25,z+.50,z+3.64)
            p.box('reading',-11.3,11.3,19.25,19.36,z+1.05,z+3.34)
            for h in [.82,1.72,2.70]:
                p.box('fin',-11.3,11.3,19.36,19.44,z+h,z+h+.074)
            for x in [-8.9,-6.01,-3.28,-.47,2.49,5.11,7.93]:
                p.box('lobby',x-.75,x+.75,20.42,20.76,z+.07,z+.72)
                p.box('cream',x-.86,x+.86,20.39,20.88,z+.72,z+.795)
                p.box('reading',x-.25,x+.25,20.69,20.76,z+.93,z+1.17)
            p.box('lobby',-11.4,11.4,19.28,19.45,z,z+.48)
            for j in range(-8,9):
                x=1.32*j
                p.box('darksteel',x-.027,x+.027,19.23,19.41,z,z+4.1)
                if j%3==0:
                    p.box('warm',x-.67,x+.67,20.64,20.95,z+3.89,z+3.98)
            for height in [.28,.64,1.04]:
                p.box('steel',-11.05,11.05,24.91,24.99,z+height,z+height+.041)
            for j in range(-7,8):
                x=1.48*j
                p.post('mullion',x,24.94,z,z+1.08,.029,8)
        p.box('interior',-11.40,11.40,18.28,26.7,27.02,28.25)
        p.box('stripe',-11.13,11.13,26.54,26.78,25.74,28.26)
        p.box('mullion',-11.32,11.32,26.55,26.82,28.24,28.43)
        p.box('panel',-11.32,11.32,26.37,26.94,7.90,9.13)
        p.box('grout',-11.21,11.21,26.81,26.99,7.80,7.91)
        p.box('grout',-11.21,11.21,26.81,26.99,9.13,9.20)
        for x in (-11.00,-6.92,6.92,11.00):
            p.box('steel',x-.48,x+.48,25.82,26.36,9.18,25.77)
            p.box('ribbon',x-.388,x+.388,26.345,26.40,9.18,25.77)
            for e in [-1,1]:
                p.box('reading',x+e*.417,x+e*.483,26.35,26.411,9.18,25.77)
        for x in (-6.4,6.4):
            p.post('darksteel',x,20.40,28.27,32.41,.42,24)
        # One thin transparent plane per bay. Point fixings and gaskets.
        for i in range(12):
            x0=-11.10+i*1.85
            x1=x0+1.85
            p.poly('clear',[(x1,26.795,9.16),(x0,26.795,9.16),
                            (x0,26.795,25.76),(x1,26.795,25.76)])
            p.box('darksteel',x0-.009,x0+.009,26.778,26.809,9.17,28.26)
            for j in range(8):
                z=9.25+2.20*j
                p.box('darksteel',x0,x1,26.784,26.808,z,z+.016)
                p.box('mullion',x0-.04,x0+.04,26.806,26.862,z-.039,z+.039)
        # Deep recess at the second-storey doors.
        p.box('interior',-11.2,11.2,15.41,15.55,4.87,8.22)
        p.box('cream',-11.2,11.2,15.51,26.91,7.85,8.36)
        for x in range(-9,10,2):
            p.box('warm',x-.29,x+.29,23.7,23.96,7.81,7.86)
        p.box('glass2',-11.2,11.2,22.44,22.60,4.87,7.85)
        p.box('back',-8.1,8.1,25.72,25.79,4.96,7.73)
        for j in range(-7,8):
            p.box('warm',j*1.22-.33,j*1.22+.33,25.80,25.81,7.12,7.185)
        for j in range(-4,5):
            x=j*1.19
            p.box('glass2',x-.34,x+.34,25.82,25.83,4.96,6.75)
            p.box('fin',x-.22,x+.22,25.831,25.85,5.76,5.84)
        for j in range(-8,9):
            x=j*1.34
            p.box('darksteel',x-.038,x+.038,26.47,26.61,4.94,7.91)
            if j<8:
                p.poly('clear',[(x+1.34,26.54,4.96),(x,26.54,4.96),
                                (x,26.54,7.90),(x+1.34,26.54,7.90)])
        p.box('darksteel',-11.24,11.24,26.51,26.63,7.28,7.38)
        p.box('steel',-11.,11.,26.53,26.576,5.9,5.97)
        for x in [-3.94,-2.74,-1.26,-.07,.07,1.26,2.74,3.94]:
            p.post('steel',x,26.659,5.76,6.58,.026,8)
        for x in [-7.8,-6.53,6.53,7.8]:
            p.box('steel',x-.25,x+.25,26.61,26.78,4.95,6.35)
            p.box('cream',x-.21,x+.21,26.77,26.79,5.44,6.25)
        # Shallow threshold, non-slip grille and the two small notice cases.
        p.box('darksteel',-5.17,5.17,26.84,27.76,4.951,4.959)
        for j in range(18):
            p.box('rail',-5.13,5.13,26.86+j*.049,26.878+j*.049,4.96,4.968)
        for sign in (-1,1):
            x=sign*7.87
            p.box('darksteel',x-.53,x+.53,27.61,27.71,5.10,6.61)
            p.box('panel',x-.47,x+.47,27.715,27.726,5.18,6.54)
            p.box('ribbon',x-.47,x+.47,27.723,27.729,6.33,6.54)
            for dx in (-.41,.41):
                p.box('wire',x+dx-.032,x+dx+.032,27.48,27.79,4.95,5.12)
            for j in range(7):
                p.box('grout',x-.34,x+.34-(.19 if j in (0,3) else 0),27.72,27.731,
                      6.19-j*.124,6.212-j*.124)
        p.finish()
        self._portal_columns(.20,32.535,36.63,11.02,'北门架 · 喇叭柱头')
        self._seal(1,26.86,25.78,1.387)

    def portal(self):
        """The terracotta perimeter is a freestanding, four-sided gate."""
        p = self.part("赭色门架 · 四角与侧墙")
        for sign in (-1,1):
            # The wall returns only at the two ends, leaving the screened
            # flank recessed by a full bay on both sides.
            for end in (-1,1):
                p.box('stone',sign*43.55,sign*W,end*25.45,end*D,.06,TOP)
                if end==1:
                    p.box('stone',sign*40.66,sign*43.61,25.49,39.73,.06,32.28)
                    for i in range(6):
                        z=5.49+i*4.44
                        p.box('shadow',sign*40.642,sign*43.609,39.72,39.757,z,z+.059)
                else:
                    p.box('stone',sign*40.80,sign*43.61,-34.37,-25.49,.06,31.85)
                for i in range(6):
                    z=5.49+i*4.44
                    for v in (0.,.118):
                        p.box('shadow',sign*43.525,sign*(W+.025),end*(D-.023),end*(D+.021),z+v,z+v+.047)
                        p.box('shadow',sign*(W-.014),sign*(W+.019),end*25.43,end*D,z+v,z+v+.047)
                        p.box('shadow',sign*43.53,sign*43.561,end*25.43,end*D,z+v,z+v+.047)
                p.box('edge',sign*43.51,sign*(W+.04),end*25.42,end*(D+.035),.05,.39)
            # On the north end only the flanking jambs alternate satin panels
            # and recessed dark slots. The south block remains warm stone.
            p.box('glass2',sign*W,sign*(W+.063),25.50,40.12,2.4,34.36)
            for y in [25.48,33.10,39.99]:
                p.box('panel',sign*W,sign*(W+.13),y,y+(.29 if y==39.99 else .53),2.35,34.38)
            for y0,y1 in [(26.0,32.56),(33.65,39.94)]:
                p.box('panel',sign*W,sign*(W+.11),y0,y1,2.37,34.31)
            for z in [5.65,10.09,14.53,18.97,23.41,27.85,32.29]:
                p.box('grout',sign*(W+.108),sign*(W+.135),25.55,40.06,z,z+.065)
            p.box('stone',sign*43.55,sign*W,-25.45,25.45,34.42,TOP)
            p.box('edge',sign*43.47,sign*(W+.025),-25.42,25.42,34.36,34.5)
        for end in (-1,1):
            p.box('stone',-43.55,43.55,end*40.98,end*D,34.46,TOP)
            p.box('cap',-43.54,43.54,end*41.04,end*(D+.02),TOP-.185,TOP+.004)
            p.box('shadow',-43.56,43.56,end*41.89,end*(D+.02),TOP-.255,TOP-.186)
            p.box('shadow',-43.56,43.56,end*41.94,end*(D+.008),34.45,34.49)
        p.finish()

        p=self.part("北门架 · 折板檐底与天窗洞口")
        cx,cy=0.,30.94
        rx,ry=10.23,8.15
        underside=32.28
        for sign in (-1,1):
            # The return is one continuous plane into the oculus reveal.
            p.profile('stone',sign*11.65,sign*43.55,
                      [(15.31,underside),(35.92,underside),(D,34.46),
                       (41.00,34.73),(15.31,34.73)])
            p.box('service',sign*11.66,sign*43.55,15.33,40.98,34.73,34.81)
            # Recessed weatherproofing under the racking, visible along the
            # shallow sightlines which run parallel to the photovoltaic rows.
            for xa,ya,yb in [(12.44,-40.77,-25.58),(27.26,-25.58,14.18),(12.44,14.18,40.78)]:
                p.box('rail',sign*xa,sign*43.64,ya,yb,35.58,35.65)
            p.box('stone',sign*27.65,sign*43.53,-25.47,15.32,34.42,35.40)
            p.box('stone',sign*27.65,sign*43.53,15.32,25.62,34.81,35.40)
            p.box('edge',sign*43.49,sign*43.57,15.27,25.61,32.27,34.46)
            p.box('grout',sign*27.61,sign*43.56,-25.45,15.32,35.4,35.50)
            p.box('stone',sign*11.65,sign*43.53,-41,-24.33,34.42,35.44)
        p.box('stone',-11.65,11.65,15.31,21.59,underside,34.73)
        def soffit(v):
            return (*v,underside + max(0,v[1]-35.92)*(34.46-underside)/(D-35.92))
        # True elliptical aperture, fitted between the column heads. Connecting
        # to each side of a rectangle separately keeps the four corners exact.
        boundary=[]
        for a,b in [((-11.65,21.59),(11.65,21.59)),((11.65,21.59),(11.65,D)),
                    ((11.65,D),(-11.65,D)),((-11.65,D),(-11.65,21.59))]:
            for j in range(28):
                u = j/28
                x,y=a[0]*(1-u)+b[0]*u,a[1]*(1-u)+b[1]*u
                t=atan2((y-cy)/ry,(x-cx)/rx)
                boundary.append(((x,y),(cx+rx*cos(t),cy+ry*sin(t))))
        for i,(out,inside) in enumerate(boundary):
            no,ni=boundary[(i+1)%len(boundary)]
            loop=(out,no,ni,inside)
            p.poly('stone',[soffit(v) for v in reversed(loop)])
            p.poly('service',[(*v,34.73) for v in loop])
            p.poly('cap',[soffit(ni),soffit(inside),(*inside,34.73),(*ni,34.73)])
            if min(out[1],no[1]) < D-.001:
                p.poly('stone',[soffit(out),soffit(no),(*no,34.73),(*out,34.73)])
        p.finish()

        g=self.part("北门架 · 椭圆采光顶与钢檩条")
        rim=[inside for _,inside in boundary]
        g.poly('skylight',[(*v,34.68) for v in rim])
        for i,a in enumerate(rim):
            b=rim[(i+1)%len(rim)]
            g.tube('service',(*a,34.71),(*b,34.71),.123,7)
            g.tube('darksteel',soffit(a),soffit(b),.045,6)
        for i in range(-6,7):
            x=i*1.46
            dy=ry*sqrt(1-(x/rx)**2)
            g.box('mullion',x-.04,x+.04,cy-dy,cy+dy,34.53,34.721)
        for i in range(-5,6):
            y=i*1.405
            dx=rx*sqrt(1-(y/ry)**2)
            g.box('mullion',-dx,dx,cy+y-.047,cy+y+.047,34.58,34.737)
        for y in (22.,31.5,41.0):
            g.box('service',-11.70,11.70,y-.24,y+.24,35.17,35.71)
        for x in (-11.2,-6.83,6.83,11.2):
            g.box('service',x-.17,x+.17,17.9,41.0,35.19,35.62)
        g.finish()

        p=self.part("南门架 · 架空檐底")
        self._portal_columns(.21,34.43,-39.1,7.13,'南门架 · 喇叭柱头')
        p.box('stone',-11.67,11.67,-41.1,-26.7,34.42,34.99)
        p.box('service',-11.65,11.65,-41.06,-26.67,35.,35.32)
        p.finish()

    def roof_power(self):
        """Open maintenance deck, set-back photovoltaic arrays and rails."""
        p=self.part("光伏屋面 · 龙骨及检修连廊")
        for sign in (-1,1):
            for x in [11.55,26.92,43.66]:
                ranges= [(-41.,-25.5),(15.42,41.)] if x == 11.55 else [(-41.,41.)]
                for lo,hi in ranges:
                    p.box('service',sign*(x-.27),sign*(x+.27),lo,hi,34.41,36.04)
            for y in (-40.8,-34.3,-26.1,15.35,21.78,31.5,40.9):
                p.box('service',sign*11.55,sign*43.58,y-.22,y+.22,34.84,35.84)
            for y in (-25.16,-16.8,-8.4,0.,8.4,15.1):
                p.box('service',sign*27.1,sign*43.55,y-.18,y+.18,35.48,35.79)
                p.post('shadow',sign*27.29,y,28.37,34.58,.22,8)
            for x in [12.90,15.88,18.97,22.06,25.15,28.24,31.33,34.42,37.51,40.60,43.69]:
                ranges=[(-41,-25.85),(15.13,41.)] if x<27 else [(-41.,41.)]
                for lo,hi in ranges:
                    p.box('rail',sign*(x-.075),sign*(x+.075),lo,hi,35.77,35.99)
            for y in [-25.15,15.25]:
                p.box("service",sign*11.34,sign*27.3,y-.26,y+.26,34.13,35.47)
                for x in [11.5,18.62,26.34]:
                    p.box('service',sign*(x-.17),sign*(x+.17),y-.21,y+.21,28.4,34.17)
            for x in [4.72, 10.69]:
                p.box('service',sign*(x-.21),sign*(x+.21),-41.0,-25.13,35.36,35.78)
                p.box('service',sign*(x-.21),sign*(x+.21),15.18,21.92,35.36,35.78)
        for y in (-37.,-31.,-25.1,15.33,18.73):
            p.box("service",-11.40,11.40,y-.19,y+.19,34.48,35.62)
        p.finish()
        for sign, name in [(1,'东阵列'),(-1,'西阵列')]:
            p=self.part('光伏屋面 · '+name)
            for row in range(31):
                y0=-40.55+row*2.61
                y1=y0+2.336
                # Alternating pitched rows tilt towards the south; these
                # planes, rather than a texture, catch the low-angle sky.
                z0,z1=36.06,36.278
                count=27 if row<6 or row>=21 else 14
                xedge=43.52
                lo=xedge-count*1.134
                p.profile("rail",sign*xedge,sign*lo,
                          [(y0,z0-.07),(y1,z1-.07),(y1,z1),(y0,z0)])
                for j in range(count):
                    x0=sign*(xedge-j*1.134-.022)
                    x1=sign*(xedge-(j+1)*1.134+.022)
                    if x1<x0:x0,x1=x1,x0
                    p.poly('cell',[(x0,y0+.017,z0+.012),(x1,y0+.017,z0+.012),
                                   (x1,y1-.017,z1+.006),(x0,y1-.017,z1+.006)],
                                   uv=((0,0),(1.122,0),(1.122,2.16),(0,2.16)))
                for x in [lo+.18,(xedge+lo)*.5,xedge-.21]:
                    p.box('rail',sign*(x-.037),sign*(x+.037),y1-.18,y1-.05,35.82,36.228)
                p.box('steel',sign*lo,sign*xedge,y0-.014,y0+.017,z0-.026,z0+.026)
                p.box('steel',sign*lo,sign*xedge,y1-.014,y1+.017,z1-.026,z1+.026)
            p.finish()

    def flanks(self):
        """Five levels of deep, angled exterior shades on the two long walls."""
        for side, name in [(1,'东'),(-1,'西')]:
            p=self.part(name+'立面 · 阅览室与斜向遮阳翼')
            p.box('interior',side*34.56,side*35.08,-25.57,25.56,.02,28.34)
            p.box('glass2',side*35.10,side*35.45,-25.52,25.57,.18,4.33)
            for i in range(35):
                y=-25.39+i*1.49
                p.box('darksteel',side*35.43,side*35.56,y-.043,y+.043,.15,4.41)
            for i in range(6):
                z=.42+i*.695
                p.box('darksteel',side*35.43,side*35.54,-25.5,25.5,z,z+.072)
            for i in range(7):
                p.post('column',side*36.23,-24.72+i*8.24,.06,4.13,.53,24)
            p.box('stone',side*35.,side*36.87,-25.50,25.50,.03,.20)
            pitch=50.88/18
            for floor in range(5):
                z=4.14+floor*4.47
                p.box('panel',side*35.,side*36.86,-25.62,25.63,z,z+1.03)
                p.box('grout',side*35.,side*36.87,-25.62,25.63,z+1.03,z+1.075)
                for i in range(18):
                    y=-25.44+i*pitch
                    p.box(self.glass(),side*35.04,side*35.38,y,y+pitch,z+.92,z+4.55)
                    p.box('darksteel',side*35.37,side*35.47,y+pitch/2-.033,y+pitch/2+.033,
                          z+1.0,z+4.5)
                    # The paired reveals splay in plan to screen low sun.
                    pts=[(side*35.36,y-.543), (side*36.84,y-.04),
                         (side*36.84,y+.68), (side*35.36,y+.19)]
                    p.slab('panel',pts,z+1.06,z+4.48)
                for v in (1.30,2.08,2.86,3.64,4.31):
                    p.box('darksteel',side*35.38,side*35.50,-25.44,25.44,z+v,z+v+.068)
            p.box('panel',side*35.3,side*36.85,24.78,25.66,4.11,26.51)
            p.box('panel',side*35.,side*36.85,-25.53,25.53,26.49,28.82)
            p.box('grout',side*35.,side*36.90,-25.53,25.53,28.82,28.88)
            p.box('cream',side*35.,side*36.92,-25.53,25.53,28.88,28.97)
            for y in [-25.55,25.55]:
                p.box('stone',side*35.,side*43.68,y-.47,y+.47,.12,34.44)
                for floor in range(6):
                    z=2.5+4.47*floor
                    for x in (37.3,41.75):
                        p.box('glass2',side*x,side*(x+.61),y-.51,y+.51,z,z+1.02)
            # Base of the four circulation cores at the deep north returns.
            p.box('glass2',side*36.1,side*40.98,25.42,38.82,.15,28.32)
            p.box('stone',side*35.,side*41.01,-34.28,-25.31,.15,28.32)
            p.box('roof',side*35.,side*43.46,25.62,39.03,28.32,28.42)
            p.box('roof',side*35.,side*43.46,-34.37,-25.61,28.32,28.42)
            p.finish()

    def south(self):
        for side, name in [(1,'东'),(-1,'西')]:
            p=self.part('南面'+name+'翼 · 格栅与交通塔')
            # Eight bays on each side. Unlike the north face the brise-soleil
            # here consist of square vertical fins plus a projected brow.
            p.box('interior',side*18.2,side*43.58,-34.52,-32.05,.10,28.21)
            p.box('glass2',side*18.70,side*43.51,-35.1,-34.48,.28,4.17)
            for j in range(5):
                z=.33+j*.751
                p.box('darksteel',side*18.70,side*43.53,-35.22,-35.07,z,z+.09)
            for j in range(17):
                x=19.35+j*1.505
                p.box('darksteel',side*x,side*(x+.071),-35.24,-35.08,.36,4.2)
            for floor in range(5):
                z=4.06+4.47*floor
                p.box('panel',side*18.8,side*43.56,-35.92,-34.36,z,z+1.02)
                p.box('grout',side*18.8,side*43.56,-35.95,-34.39,z+1.02,z+1.06)
                for i in range(8):
                    x=19.31+3.02*i
                    p.box(self.glass(),side*x,side*(x+3.02),-34.96,-34.47,z+1.0,z+4.56)
                    p.box('panel',side*(x-.285),side*(x+.285),-35.93,-34.51,z+1.02,z+4.58)
                    p.box('mullion',side*(x+1.47),side*(x+1.54),-35.025,-34.92,z+1,z+4.56)
                for dz in (1.21,2.10,2.86,3.69,4.36):
                    p.box('darksteel',side*19.3,side*43.52,-35.04,-34.90,z+dz,z+dz+.072)
                p.box('cream',side*19.37,side*43.5,-36.19,-34.94,z+3.53,z+3.71)
                p.box('grout',side*19.36,side*43.51,-36.21,-36.14,z+3.47,z+3.54)
            p.box('panel',side*19.22,side*41.10,-36.08,-34.26,26.41,28.83)
            p.box('grout',side*19.22,side*41.1,-36.10,-34.22,28.83,28.9)
            p.box('cream',side*19.22,side*41.11,-36.12,-34.24,28.9,28.98)
            p.box('panel',side*41.03,side*43.55,-35.12,-34.82,26.34,27.20)
            # Towers are U-shaped near grade, with small punched windows.
            p.box('stone',side*10.78,side*19.33,-41.75,-33.21,3.12,30.12)
            p.box('stone',side*10.78,side*12.18,-41.75,-33.21,.07,3.12)
            p.box('stone',side*17.95,side*19.33,-41.75,-33.21,.07,3.12)
            p.box('glass2',side*12.18,side*17.95,-38.06,-33.21,.03,3.13)
            p.box('roof',side*10.87,side*19.24,-41.59,-33.21,30.12,30.19)
            p.box('stone',side*10.78,side*19.33,-41.76,-41.37,30.1,30.61)
            for x0 in (10.78,18.97):
                p.box('stone',side*x0,side*(x0+.36),-41.75,-33.21,30.12,30.53)
            for x0 in (11.93,17.37):
                p.box('edge',side*(x0-.21),side*(x0+.95),-41.79,-41.74,3.13,27.84)
                for j in range(5):
                    z=6.83+j*4.47
                    p.box('shadow',side*(x0-.064),side*(x0+.80),-41.835,-41.74,z-.07,z+.81)
                    p.box('glass2',side*x0,side*(x0+.734),-41.849,-41.83,z,z+.728)
                    p.box('cap',side*x0,side*(x0+.734),-41.99,-41.78,z-.1,z+.005)
            p.box('glass2',side*6.91,side*11.2,-35.64,-33.66,.14,28.35)
            for x0 in (7.18,9.36,10.79):
                p.box('panel',side*(x0-.30),side*(x0+.31),-36.28,-35.52,4.,28.39)
            for j in range(6):
                z=4.06+j*4.47
                p.box('panel',side*6.84,side*10.93,-36.26,-35.41,z,z+1.02)
            p.box('interior',side*6.72,side*19.22,-33.67,-25.37,.20,28.26)
            p.box('roof',side*6.8,side*36.46,-34.39,-25.35,28.22,28.39)
            p.finish()
        p=self.part('南入口 · 玻璃门厅与檐廊')
        p.box('glass2',-7.,7.,-31.07,-29.61,.10,16.28)
        p.box('litwall',-6.88,6.88,-29.55,-29.41,16.16,26.45)
        for k in range(-4,5):
            p.box('fin',k*1.5-.05,k*1.5+.05,-29.67,-29.54,16.1,26.5)
        for k in range(7):
            p.box('fin',-6.88,6.88,-29.61,-29.51,16.1+1.5*k,16.19+1.5*k)
        for z in (4.46,8.91,13.39,17.85,22.34,26.81):
            p.box('cream',-7.25,7.25,-34.43,-23.71,z-.34,z+.15)
            p.box('stripe',-7.2,7.20,-34.48,-34.42,z-.32,z+.08)
            p.box('mullion',-7.18,7.18,-33.6,-33.53,z+1.13,z+1.20)
            for x in range(-6,7,2):
                p.post('mullion',x,-33.55,z+.15,z+1.14,.035,7)
        p.box('stripe',-6.71,6.71,-35.47,-34.95,6.41,11.91)
        p.poly('clear',[(-6.71,-35.51,4.49),(6.71,-35.51,4.49),
                        (6.71,-35.51,14.69),(-6.71,-35.51,14.69)])
        p.box('stone',-6.69,6.69,-35.65,-34.81,4.32,4.86)
        for x in range(-6,7,2):
            p.box('mullion',x-.041,x+.041,-35.57,-35.46,4.86,14.80)
        p.box('glass2',-6.81,6.81,-35.27,-34.81,.86,4.56)
        for x in [-6.5,-5.2,-3.9,-2.6,-1.3,0,1.3,2.6,3.9,5.2,6.5]:
            p.box('steel',x-.038,x+.038,-35.40,-35.2,1.,4.55)
        p.box('steel',-6.49,6.49,-35.39,-35.22,3.39,3.53)
        p.box('tile',-10.67,10.67,-42.17,-32.50,.025,1.12)
        for i in range(8):
            y=-44.98+i*.35
            p.box('stair',-5.17,5.17,y,y+.35,.018,(i+1)*.14)
            p.box('noser',-5.17,5.17,y-.023,y+.025,(i+1)*.14-.022,(i+1)*.14+.008)
        p.box('tile',-5.19,5.19,-49.24,-44.98,.01,.066)
        for s in (-1,1):
            p.profile('stone',s*5.17,s*5.52,[(-44.99,.02),(-42.13,.02),(-42.13,1.41),(-44.99,.31)])
            p.tube('steel',(s*5.35,-44.99,1.07),(s*5.35,-42.13,2.16),.044)
            for i in range(4):
                p.post('steel',s*5.35,-44.94+i*.93,.21+i*.36,1.04+i*.36,.038,8)
        p.finish()
        self._seal(-1,-35.63,9.28,1.42)

    def atrium(self):
        """An actual light well through the slab stack, with a low skylight."""
        p=self.part('共享中庭 · 八边形采光井')
        inner=((10.84,-12.56),(10.84,4.18),(4.75,10.19),(-4.75,10.19),
               (-10.84,4.18),(-10.84,-12.56),(-6.66,-16.83),(6.66,-16.83))
        outer=((35.05,-25.6),(35.05,25.47),(11.38,16.38),(-11.38,16.38),
               (-35.05,25.47),(-35.05,-25.6),(-6.79,-25.6),(6.79,-25.6))
        for x in [-1,1]:
            p.slab('interior',[(35.06*x,25.47),(11.3*x,16.33),(11.3*x,25.47)],8.64,28.18)
            p.slab('roof',[(35.06*x,25.47),(11.3*x,16.33),(11.3*x,25.47)],28.18,28.36)
        p.box('roof',-11.40,11.40,15.23,26.54,28.10,28.38)
        p.box('interior',-35.11,35.11,-25.5,25.4,-.09,8.67)
        p.box('tile',-11.2,11.2,-17.1,10.73,8.66,8.89)
        # Alternating floor edges and glazed inner walls, facing into the well.
        for i,(x0,y0) in enumerate(inner):
            x1,y1 = inner[(i+1)%len(inner)]
            a,b = outer[i],outer[(i+1)%len(inner)]
            base=[(x0,y0),a,b,(x1,y1)]
            p.slab('interior',base,8.6,28.16)
            p.slab('roof',base,28.16,ROOF)
            length=sqrt((x1-x0)**2+(y1-y0)**2)
            dx,dy=(x1-x0)/length,(y1-y0)/length
            def pt(d, off):
                return (x0+d*dx-off*dy,y0+d*dy+off*dx)
            def strip(key,lo,hi,a,b,l=0.,r=length):
                p.slab(key,[pt(l,lo),pt(r,lo),pt(r,hi),pt(l,hi)],a,b)
            strip('glass2',-.01,.08,8.77,28.44)
            for j in range(4):
                z=9.30+j*4.47
                strip('stripe',.08,.17,z-.32,z+.63)
                strip('cream',.08,.22,z+.63,z+.78)
                for h in (1.08,1.75,2.42,3.09,3.76):
                    strip('mullion',.08,.15,z+h,z+h+.068)
            count=round(length/1.56)
            for j in range(count):
                s = length*j/count
                strip('darksteel',.08,.20,9.,28.48,s,s+.073)
            strip('stripe',-.20,.19,26.84,29.08)
            strip('service',-.24,.22,29.08,29.17)
            strip('skylight',-.89,-.28,28.39,28.56)
            strip('mullion',-.95,-.86,28.41,28.61)
        # Circular translucent roof of the lower interior hall.
        cy=-3.4
        p.post('service',0,cy,8.86,9.35,8.44,72)
        p.post('glass',0,cy,9.35,9.67,8.20,72,7.95)
        p.post('skylight',0,cy,9.67,10.34,7.92,72,2.36)
        p.post('cream',0,cy,10.34,10.72,2.4,44,2.0)
        for i in range(16):
            c,s=cos(i*TAU/16),sin(i*TAU/16)
            p.tube('service',(2.15*c,cy+2.15*s,10.39),(7.95*c,cy+7.95*s,9.70),.085,7)
        p.finish()

        p=self.part('屋顶 · 检修平台与设备')
        for s in (-1,1):
            p.box("cream",s*10.90,s*19.34,-27.90,-20.06,ROOF,31.67)
            p.box("roof",s*10.74,s*19.53,-28.05,-19.93,31.67,31.95)
            p.box("grout",s*10.72,s*19.55,-28.09,-19.92,31.71,31.77)
            p.box("darksteel",s*11.82,s*13.14,-20.10,-20.01,29.31,30.54)
            for k in range(7):
                z=29.36+.18*k
                p.box('steel',s*11.81,s*13.15,-20.06,-19.96,z,z+.033)
            p.box('mullion',s*10.85,s*10.95,-24.87,-23.5,28.4,30.83)
            for x0 in [21.87,24.32,26.77]:
                p.box('service',s*x0,s*(x0+1.94),-24.18,-21.38,28.41,29.46)
                for j in range(2):
                    p.post('darksteel',s*(x0+.98),-23.47+1.4*j,29.46,29.57,.587,18)
                    for k in range(3):
                        p.box('rail',s*(x0+.43),s*(x0+1.53),-23.69+1.4*j+.22*k,
                              -23.66+1.4*j+.22*k,29.55,29.61)
            for y in [12.67,13.06]:
                p.tube('rail',(s*11.82,y,28.69),(s*25.37,y,28.69),.096)
                p.tube('rail',(s*25.37,y,28.69),(s*25.37,y,30.68),.10)
                p.tube('rail',(s*25.37,y,30.68),(s*27.3,y,30.68),.10)
            p.box('service',s*10.42,s*25.55,14.8,15.11,ROOF,28.86)
            p.box('service',s*25.73,s*26.02,-18.6,15.13,ROOF,28.81)
            for y in [16.36,19.33,22.30]:
                p.box('darksteel',s*16.4,s*22.2,y,y+1.56,28.4,28.57)
                for j in range(8):
                    p.box('steel',s*(16.57+.691*j),s*(16.64+.691*j),y,y+1.56,28.57,28.62)
            for col in [-1,1]:
                # Main columns that support the floating perimeter.
                p.post('column',s*34.82,col*23.70,28.36,34.61,.46,20)
        p.finish()

    def terrace(self):
        p=self.part("北门厅 · 入馆平台与栏杆")
        # Two-storey porch: the deck projects in front of the curtain wall;
        # the reflected stone plinth is visible below it across the pools.
        p.box('stone',-37.82,37.82,24.03,32.40,.21,3.91)
        p.box('edge',-37.16,37.16,30.02,37.72,.17,.74)
        for i in range(3):
            p.box('stone',-35.8,35.8,32.32,36.80-i*.94,.74+i*.21,.95+i*.21)
        p.box('tile',-34.8,34.8,24.66,37.15,PORCH-.18,PORCH)
        p.box('stone',-34.8,34.8,25.05,37.15,3.58,PORCH-.18)
        for x in (-34.8,34.8):
            p.box('stone',x-1.10,x+1.10,27.04,39.38,3.76,PORCH)
            p.box('glass2',x-1.10,x+1.10,34.19,39.38,PORCH,7.96)
        p.box('edge',-34.58,34.58,35.24,37.23,3.56,3.69)
        p.box('cap',-34.64,34.64,36.84,37.22,PORCH-.17,PORCH+.01)
        for sign in (-1,1):
            for x in [18.3,26.55,34.36]:
                p.post('column',sign*x,35.19,.67,3.65,.63,24)
            for height,r in [(5.12,.032),(5.92,.055)]:
                p.tube('steel',(sign*11.65,37.02,height),(sign*34.43,37.02,height),r)
            for k in range(14):
                x=11.70+k*(34.35-11.70)/13
                p.post('mullion',sign*x,37.02,PORCH,5.93,.041,8)
            p.poly('clear',[(sign*34.41,37.013,5.13),(sign*11.64,37.013,5.13),
                            (sign*11.64,37.013,5.89),(sign*34.41,37.013,5.89)])
            # Drain and trim across the paving directly before the entrance.
            p.box('darksteel',sign*11.69,sign*33.62,36.75,36.83,PORCH,PORCH+.01)
        p.finish()
        p=self.part('北立面 · 浅水池与压顶')
        for sign in (-1,1):
            p.box('edge',sign*9.06,sign*46.04,35.56,54.22,.015,.09)
            p.box('water',sign*9.21,sign*45.82,36.31,53.99,.092,.156)
            p.box('cap',sign*10.91,sign*46.02,53.99,54.28,.015,.242)
            p.box('cap',sign*45.82,sign*46.12,36.30,54.27,.015,.239)
            p.box('cap',sign*10.91,sign*45.82,36.35,36.80,.015,.239)
        p.finish()

    def steps(self):
        p=self.part('北台阶 · 双跑、花池与扶手')
        tread=.38
        landing=(STEPS_END-37.15-36*tread)/2
        rise=(PORCH-.035)/36
        # Three flights, two intermediate landings, an open central planter.
        y=STEPS_END
        z=.035
        profile=[(y,z)]
        for flight in range(3):
            if flight:
                profile.append((y-landing,z))
                for s in (-1,1):
                    p.box('stair',s*2.68,s*10.93,y-landing,y,.012,z)
                    p.box('noser',s*2.68,s*10.93,y-landing+.06,y-landing+.13,z,z+.012)
                y-=landing
            for i in range(12):
                z+=rise
                for s in (-1,1):
                    key=self.rng.choice(('stair','stair','stair','stair2'))
                    p.box(key,s*2.68,s*10.93,y-tread,y,.013,z)
                    p.box('noser',s*2.70,s*10.90,y-.043,y+.025,z-.034,z+.004)
                    p.box('shadow',s*2.70,s*10.90,y-.005,y+.007,z-.063,z-.045)
                y-=tread
            profile.append((y,z))
        for s in (-1,1):
            for x in (2.64,11.00):
                for (ya,za),(yb,zb) in zip(profile,profile[1:]):
                    p.profile('stone',s*(x-.25),s*(x+.25),
                              [(ya,.012),(yb,.012),(yb,zb+.79),(ya,za+.79)])
                    p.profile('cap',s*(x-.29),s*(x+.29),
                              [(ya,za+.79),(yb,zb+.79),(yb,zb+.885),(ya,za+.885)])
                    ya_rail=min(ya,STEPS_END-1.89)
                    za_rail=za+(zb-za)*(ya-ya_rail)/(ya-yb)
                    p.tube('steel',(s*x,ya_rail,za_rail+1.04),(s*x,yb,zb+1.04),.042,9)
                    n=4 if ya-yb>3 else 2
                    for k in range(n):
                        t=k/n
                        level=za+t*(zb-za)
                        if ya+t*(yb-ya) < STEPS_END-1.88:
                            p.post('steel',s*x,ya+t*(yb-ya),level+.88,level+1.04,.025,7)
                # The square end piers carry small spherical white lights.
                p.box('stone',s*(x-.65),s*(x+.65),STEPS_END-1.96,STEPS_END+.018,.016,1.61)
                p.box('cap',s*(x-.68),s*(x+.68),STEPS_END-2.,STEPS_END+.02,1.61,1.71)
                p.box('shadow',s*(x-.64),s*(x+.64),STEPS_END-1.90,STEPS_END-.03,1.71,1.75)
                p.box('cap',s*(x-.62),s*(x+.62),STEPS_END-1.87,STEPS_END-.06,1.75,1.84)
                ly=STEPS_END-.93
                p.post('wire',s*x,ly,1.84,1.98,.25,16)
                p.post('wire',s*x,ly,1.98,2.87,.077,12)
                p.post('wire',s*x,ly,2.74,2.91,.095,14,.17)
                p.sphere('lamp',s*x,ly,3.10,.243,20,11)
                for j in range(2):
                    p.post('wire',s*x,ly,2.08+j*.51,2.14+j*.51,.102,12)
        p.box('stone',-2.82,2.82,36.93,37.43,.04,PORCH+.84)
        p.box('cap',-2.91,2.91,36.88,37.47,PORCH+.84,PORCH+.962)
        p.box('soil',-2.42,2.42,37.1,STEPS_END-.2,.02,.18)
        p.box('edge',-2.33,2.33,STEPS_END-.2,STEPS_END,.02,.235)
        p.finish()
        self.planting()

    def planting(self):
        """Cycads occupying only the inset planter between the two stairs."""
        p=self.part("台阶中槽 · 苏铁")
        for i in range(6):
            x=self.rng.uniform(-.31,.31)
            y=39.+2.54*i
            z=1.68+(5-i)*.374
            p.post('shadow',x,y,.15,z,.29,12,.205)
            for j in range(24):
                theta=j*2.4+self.rng.uniform(-.13,.13)
                dx,dy=cos(theta),sin(theta)
                u=Vector((dx,dy,0.))
                v=Vector((-dy,dx,0.))
                w=Vector((0.,0.,1.))
                length=self.rng.uniform(1.50,2.38)
                tilt=j/24
                origin=Vector((x,y,z-.54*tilt))
                def frond(t):
                    high=(2.48-tilt*.56)*t-(1.14+1.34*tilt)*t*t
                    return origin+u*(length*(.54+.54*tilt)*t)+w*high
                key=self.rng.choice(('leaf1','leaf2','leaf3'))
                for k in range(12):
                    a,b=frond(k/12),frond((k+1)/12)
                    p.poly(key,[a-.027*v,b-.024*v,b+.024*v,a+.027*v])
                    if k>0:
                        reach=.26*(sin(.2+k*.21)**.72)
                        for sign in (-1,1):
                            dist=(b-a)*1.23+sign*reach*v+w*.062
                            p.poly(key,[a,a+dist,a+dist+.29*(b-a),a+.77*(b-a)])
        p.finish()

    def assemble(self):
        self.portal()
        self.north_wings()
        self.north_glass()
        self.flanks()
        self.south()
        self.atrium()
        self.roof_power()
        self.terrace()
        self.steps()
        return self.collection


def build():
    """Return a new, standalone collection at the campus datum (+Y north)."""
    return _Building().assemble()
