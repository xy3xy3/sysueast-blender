"""Campus material library. World-metre sizing, sRGB reference swatches."""
import bpy,os,math,functools
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parent.parent
def rgb(s):
    if isinstance(s,tuple):return s
    s=s.lstrip('#')
    def tc(v):
        v=v/255
        return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
    return tuple(tc(int(s[i:i+2],16)) for i in (0,2,4))+(1.,)
def tint(c,k):
    if type(k) in (float,int):k=[k]*3
    return tuple(v*a for v,a in zip(c,k))+(1.,)
def graph(tree):
    def node(kind,x=0,y=0,name=None):
        n=tree.nodes.new(kind);n.location=(x,y)
        if name:n.name=name;n.label=name
        return n
    def link(n,slot,v):
        if isinstance(v,bpy.types.NodeSocket):tree.links.new(v,n.inputs[slot])
        elif v is not None:n.inputs[slot].default_value=v
        return n
    return node,link
# color, roughness, metallic, style
PALETTE={
'seal':('eeeae1',.32,.14,'seal'),
'bronze':('59483b',.43,.73,'stone'),'patina':('66553f',.48,.66,'stone'),'oxide':('3c382f',.53,.69,'stone'),
'limestone':('d5c3aa',.76,0,'stone'),'ashlar':('c3b39e',.74,0,'stone'),'granite':('b6a48d',.74,0,'stone'),
'wild':('556b41',.85,0,'wild'),'meadow':('728b43',.82,0,'grass'),'turf':('527830',.82,0,'turf'),'grass':('55743a',.83,0,'grass'),
'soil':('665338',.95,0,'stone'),'rock':('7b7866',.89,0,'stone'),'stonebank':('aca593',.8,0,'stone'),'bank':('685f4c',.8,0,'stone'),
'river':('567573',.19,.25,'river'),'pond':('516a3d',.19,.17,'pond'),
'pave':('b2aa9d',.69,0,'tiles'),'concrete':('b9b6ac',.77,0,'stone'),'pale':('c6c2b7',.68,0,'stone'),
'asphalt':('48484a',.82,0,'road'),'curb':('b1aca5',.71,0,'stone'),'edge':('9c9688',.8,0,'stone'),
'paint':('deddd4',.68,0,None),'yellow':('dbab54',.64,0,None),'rail':('7a7772',.33,.66,None),'hedge':('66842f',.82,0,'plant'),
'brick':('9c5849',.75,0,'brick'),'red':('9c5548',.74,0,'brick'),'redlight':('aa6653',.77,0,'brick'),'redshade':('8e5141',.74,0,'brick'),'blush':('c4967c',.71,0,'brick'),
'wine':('7f463a',.74,0,'brick'),'cream':('d5cbbd',.71,0,'stone'),'ivory':('d3d1c6',.63,0,'stone'),'white':('dfdfd9',.56,0,None),
'sand':('caa475',.78,0,'stone'),'umber':('af805d',.76,0,'stone'),'ocre':('d3a576',.76,0,'stone'),'apartment':('bc816c',.72,0,'brick'),
'grey':('9b9a96',.7,0,'stone'),'dark':('3b403e',.62,.06,None),'void':('252729',.89,0,None),'metal':('909597',.38,.51,None),
'frame':('45494b',.31,.48,None),'alu':('bec1bb',.36,.48,None),'blackmetal':('303335',.29,.63,None),'brass':('b19155',.29,.73,None),
'glass':('34535b',.17,.39,'glass'),'deepglass':('1e323b',.16,.43,'glass'),'glass2':('5a7176',.19,.34,'glass'),
'glass3':('374347',.21,.43,'glass'),'glass4':('526063',.26,.38,'glass'),'green':('3a5e59',.14,.48,'glass'),
'curtain':('989986',.48,0,None),'glow':('ffd59e',.37,.1,'warm'),'honey':('d5a779',.38,.15,'dim'),
'roof':('9b998e',.81,0,'roof'),'roofgray':('878785',.8,0,'roof'),'slate':('55585b',.72,.09,'roof'),
'pv':('243446',.22,.41,'pv'),'pv2':('2e435e',.24,.4,'pv'),'cool':('779299',.35,.24,None),
'park':('989793',.86,0,'road'),'walk':('ad7258',.75,0,'tiles'),'plaza':('d19470',.64,0,'plaza'),
'taupe':('887c72',.66,0,'tiles'),'square':('bfb8aa',.68,0,'square'),'line':('ded9ca',.65,0,'stone'),
'walnut':('6a4935',.72,0,'wood'),'bark':('514337',.95,0,'bark'),'barklight':('685949',.88,0,'bark'),
'tealroof':('325749',.29,.15,'stone'),'gold':('e1ba6d',.34,.52,None),'glyph':('462827',.72,0,None),
'sunlit':('ffeac6',.3,0,'lit'),'rubber':('242729',.8,.03,None),'flag':('be1e22',.58,0,None),
'blue':('2a748f',.4,.18,None),'ink':('192c3e',.38,.23,None),'orange':('e98d32',.55,.02,None),
'signal':('c63726',.34,.12,None),'tar':('41474b',.8,0,None),'seam':('68645f',.77,0,None)
}
cache={}
def get(name):
    if name in cache:return cache[name]
    if name in PALETTE:col,rough,metal,kind=PALETTE[name]
    elif name.startswith('#'):col,rough,metal,kind=name,.7,0,None
    elif name.startswith('leaf_'):col,rough,metal,kind=name[5:],.66,0,'leaf'
    elif name.startswith('car_'):col,rough,metal,kind=name[4:],.27,.28,None
    elif name.startswith('city_'):col,rough,metal,kind=name[5:],.74,0,None
    elif name.startswith('sand_'):col,rough,metal,kind=name[5:],.78,0,'stone'
    elif name.startswith('em_'):col,rough,metal,kind=name[3:],.44,0,'warm'
    else:raise KeyError(name)
    m=bpy.data.materials.new('东园 · '+name)
    if not m.use_nodes:m.use_nodes=True
    cache[name]=m
    c=rgb(col);m.diffuse_color=c;m.roughness=rough;m.metallic=metal
    nt=m.node_tree
    b=nt.nodes.get('Principled BSDF');out=nt.nodes.get('Material Output')
    b.location=(600,120);out.location=(960,120)
    node,setv=graph(nt)
    def mix(A,B,fac,typ='MIX',x=0,y=0):
        n=node('ShaderNodeMixRGB',x,y);n.blend_type=typ
        for i,k in enumerate((fac,A,B)):setv(n,i,k)
        return n.outputs[0]
    def noise(co,freq,detail,x,y):
        n=node('ShaderNodeTexNoise',x,y)
        setv(n,'Scale',freq);setv(n,'Vector',co);setv(n,'Detail',detail);setv(n,'Roughness',.66)
        return n.outputs[0]
    def bm(sig,scale,weight,x=340,y=-160):
        n=node('ShaderNodeBump',x,y)
        setv(n,'Strength',weight);setv(n,'Distance',scale);setv(n,'Height',sig)
        setv(b,'Normal',n.outputs[0])
    def mapped(co,v,x=-850,y=400):
        n=node('ShaderNodeVectorMath',x,y);n.operation='MULTIPLY';setv(n,0,co);setv(n,1,v)
        return n.outputs[0]
    def pbr(s,co,scale,tag='diff',x=-360,y=310):
        v=mapped(co,(1/scale,)*3,x-220,y)
        n=node('ShaderNodeTexImage',x,y)
        n.image=bpy.data.images.load(str(ROOT/'assets'/'pbr'/(s+'_'+tag+'_2k.jpg')),check_existing=True)
        if tag!='diff':n.image.colorspace_settings.name='Non-Color'
        setv(n,0,v)
        return n.outputs[0]
    def scale_by_tex(c,tex,A=.25):
        n=node('ShaderNodeRGBToBW',-180,320);setv(n,0,tex)
        return mix((0,0,0,1),tint(c,1/A),n.outputs[0],x=70,y=310)
    base=c
    setv(b,'Specular IOR Level',.32 if rough>.54 else .47)
    if kind in ('warm','lit','dim'):
        setv(b,'Emission Color',c);setv(b,'Emission Strength',{'warm':.39,'lit':3.0,'dim':.18}[kind])
    if kind=='seal':
        tx=node('ShaderNodeTexCoord',-1160,15)
        sep=node('ShaderNodeSeparateXYZ',-963,25);setv(sep,0,tx.outputs['Generated'])
        uv=node('ShaderNodeCombineXYZ',-779,40);setv(uv,0,sep.outputs['X']);setv(uv,1,sep.outputs['Z'])
        q=node('ShaderNodeVectorMath',-583,61);q.operation='MULTIPLY';setv(q,0,uv.outputs[0]);setv(q,1,(.29,1,1))
        tex=node('ShaderNodeTexImage',-304,122)
        tex.image=bpy.data.images.load(str(ROOT/'src'/'data'/'sysu_crest.png'),check_existing=True)
        setv(tex,0,q.outputs[0])
        base=mix(c,rgb('153e36'),tex.outputs['Alpha'],x=10,y=70)
    if kind=='leaf':
        # Modulate each instanced crown once, keeping the leaf shader cheap.
        n=node('ShaderNodeObjectInfo',-350,350)
        base=mix(tint(c,(.48,.63,.68)),tint(c,(1.18,1.08,1.07)),n.outputs['Random'],x=30,y=350)
        setv(b,'Specular IOR Level',.23)
        setv(b,'Emission Color',base);setv(b,'Emission Strength',.054)
    if kind=='glass':
        # Soft differences in tint, thickness and reflection across neighbouring panes.
        setv(b,'Coat Weight',.36);setv(b,'Coat Roughness',.121)
        setv(b,'IOR',1.54)
        coord=node('ShaderNodeTexCoord',-1400,320).outputs['Object']
        v=mapped(coord,(.59,.59,.296),-1160,323)
        tile=node('ShaderNodeVectorMath',-924,443);tile.operation='FLOOR';setv(tile,0,v)
        shade=node('ShaderNodeTexWhiteNoise',-709,452);setv(shade,0,tile.outputs[0])
        base=mix(tint(c,(.64,.66,.67)),tint(c,(1.42,1.38,1.37)),shade.outputs['Value'],x=-390,y=432)
        grey=noise(coord,.104,2,-630,49)
        base=mix(base,mix((.29,.39,.5,1),(1.45,1.49,1.53,1),grey,x=-296,y=146),.67,'MULTIPLY',x=195,y=360)
        bm(noise(v,.62,2,-304,-154),.029,.44)
        rough=mix((rough*.69,)*3+(1.,),(rough*1.18,)*3+(1.,),shade.outputs[0],x=135,y=72)

    if kind in ('road','tiles','plaza','square','grass','turf','wild','brick','wood','bark','pond','river','roof','stone','pv','plant'):
        co=node('ShaderNodeTexCoord',-1400,300).outputs['Object']
        if kind in ('pond','river'):
            drift=node('ShaderNodeVectorMath',-1300,605,'水面微风');drift.operation='ADD';setv(drift,0,co)
            # A smooth current and superposed capillary waves, using world metres.
            for f in (-1,2594):
                drift.inputs[1].default_value=(f*.004,f*.0021,f*.00064)
                drift.inputs[1].keyframe_insert('default_value',frame=f)
            flow=drift.outputs[0]
            co1=mapped(flow,(.66,1.62,.5),-1100,379)
            tex=noise(co1,.48 if kind=='river' else 1.45,4,-730,340)
            broad=noise(co,.075,3,-660,-90)
            base=mix(tint(c,.65),tint(c,1.32),broad,x=45,y=340)
            ripples=noise(mapped(flow,(.41,1.37,.61),-1199,-197),3.69 if kind=='pond' else 1.92,3,-866,-334)
            bm(mix(tex,ripples,.314,x=-342,y=-195),.052 if kind=='pond' else .092,.55 if kind=='pond' else .54)
            setv(b,'IOR',1.337);setv(b,'Coat Weight',.48);setv(b,'Coat Roughness',.086)
        if kind in ('road','tiles','square','plaza','wood','grass','turf','wild'):
            tn,scale,avg={'road':('clean_asphalt',6.1,.063),'tiles':('concrete_pavement_02',4.2,.199),
                'square':('concrete_pavement_02',3.6,.19),'plaza':('granite_tile_04',6.,.14),
                'wood':('weathered_brown_planks',2.1,.09),'grass':('grass_ground',6.,.126),
                'turf':('grass_ground',5.5,.126),'wild':('leafy_grass',15,.256)}[kind]
            tex=pbr(tn,co,scale,x=-545,y=435)
            surface=scale_by_tex(c,tex,avg)
            if kind in ('grass','turf','wild'):
                # Different length scales for grass blades, mowing and irrigation.
                patch=noise(co,.067 if kind!='wild' else .018,5,-1030,-65)
                low=mix((.39,.51,.41,1),(1.81,1.42,1.51,1),patch,x=-240,y=31)
                base=mix(surface,low,.89,'MULTIPLY',x=178,y=350)
                if kind=='turf':
                    mottled=noise(co,.37,3,-1000,-361)
                    patchtone=mix((.3,.57,.39,1),(1.97,1.51,1.57,1),mottled,x=-90,y=-410)
                    base=mix(base,patchtone,.61,'MULTIPLY',x=403,y=499)
                setv(b,'Specular IOR Level',.21);bm(tex,.034,.27)
            else:
                dust=noise(co,.145,4,-1032,-35)
                colour=mix((.28,.29,.26,1),(1.54,1.53,1.58,1),dust,x=-351,y=-102)
                base=mix(surface,colour,.74,'MULTIPLY',x=308,y=371)
                bm(tex,.014 if kind!='road' else .022,.37)
        if kind in ('brick','roof','stone','plant','bark'):
            scale={'brick':.28,'roof':.17,'stone':.67,'plant':3.1,'bark':2}[kind]
            pat=noise(co,scale,4,-670,450)
            base=mix(tint(c,.68),tint(c,1.34),pat,x=-290,y=438)
            if kind in ('brick','stone','roof'):
                # Local shadows around sills, expansion joints and parapets in addition to GI.
                ao=node('ShaderNodeAmbientOcclusion',-1061,833)
                ao.samples=2;setv(ao,'Distance',1.66 if kind!='roof' else 2.51)
                wash=noise(mapped(co,(1.6,1.6,.18),-1211,1043),.65,4,-900,1067)
                patina=mix((.30,.285,.245,1),(1.59,1.64,1.68,1),wash,x=-613,y=1010)
                bs=mix(base,patina,.43,'MULTIPLY',x=-102,y=819)
                base=mix(bs,ao.outputs['AO'],.47 if kind!='roof' else .62,'MULTIPLY',x=253,y=778)
            if kind=='brick':
                # Brick courses laid around the building in object space.
                v=node('ShaderNodeSeparateXYZ',-1080,-41);setv(v,0,co)
                a=node('ShaderNodeMath',-862,-87);a.operation='ADD';setv(a,0,v.outputs[0]);setv(a,1,v.outputs[1])
                uv=node('ShaderNodeCombineXYZ',-683,-85);setv(uv,0,a.outputs[0]);setv(uv,1,v.outputs[2])
                n=node('ShaderNodeTexBrick',-421,-15)
                setv(n,0,uv.outputs[0]);setv(n,'Scale',1.);setv(n,'Brick Width',.296);setv(n,'Row Height',.094)
                setv(n,'Mortar Size',.0042);setv(n,'Mortar Smooth',.0025)
                setv(n,'Color1',(.90,.87,.82,1));setv(n,'Color2',(1.09,1.1,1.1,1));setv(n,'Mortar',(1.18,1.4,1.62,1))
                base=mix(base,n.outputs[0],.8,'MULTIPLY',x=203,y=326)
                bm(n.outputs[0],.005,.22)
            elif kind=='bark':
                stretched=mapped(co,(1.2,1.2,.29),-1096,-123)
                crevice=noise(stretched,12.7,4,-851,-123)
                amount=node('ShaderNodeMapRange',-551,-114)
                for i,v in enumerate((crevice,.21,.72,.19,1.47)):setv(amount,i,v)
                base=mix(base,amount.outputs[0],.89,'MULTIPLY',x=150,y=400)
                bm(crevice,.035,.66)
            else:
                pat2=noise(co,8. if kind=='roof' else 13.,3,-280,2)
                bm(pat2,.024 if kind in ('bark','plant') else .0045,.33)
        if kind=='pv':
            n=node('ShaderNodeTexChecker',-420,220);setv(n,0,co);setv(n,'Scale',3.25);setv(n,1,tint(c,1.11));setv(n,2,tint(c,.92));base=n.outputs[0]
    setv(b,'Base Color',base);setv(b,'Metallic',metal);setv(b,'Roughness',rough)
    return m
SKY={'day':('kloofendal_48d_partly_cloudy_puresky',.96,1.89,5.36,(1,.926,.811),-34,40,.19),
     'spring':('kloofendal_38d_partly_cloudy_puresky',1.03,2.19,5.82,(1,.873,.721),27,34,.17),
     'gold':('kloppenheim_06_puresky',.66,1.65,5.7,(1,.632,.345),167,16,.18),
     'blue':('qwantani_dusk_2_puresky',.26,.66,.65,(1,.65,.42),159,8,-.28),
     'east':('autumn_field_puresky',1.42,2.6,5.2,(1,.813,.58),57,26,.23)}
def sky(scene,style='day',azimuth=None,elevation=None):
    hdri,ambient,bright,power,sunrgb,ang,elev,expo=SKY[style]
    if azimuth is not None:ang=azimuth
    if elevation is not None:elev=elevation
    # Blender world vector points out of the scene. Decouple the sun disk for clean shadows.
    az=math.radians(ang);el=math.radians(elev)
    w=scene.world
    if w is None:w=bpy.data.worlds.new('岭南天光');scene.world=w
    if not w.use_nodes:w.use_nodes=True
    nt=w.node_tree;nt.nodes.clear();node,setv=graph(nt)
    tc=node('ShaderNodeTexCoord',-1020,0)
    ma=node('ShaderNodeMapping',-815,0)
    ma.inputs['Rotation'].default_value[2]=-.62832-az
    setv(ma,0,tc.outputs['Generated'])
    n=node('ShaderNodeTexEnvironment',-552,0)
    n.image=bpy.data.images.load(str(ROOT/'assets'/'pbr'/(hdri+'_4k.hdr')),check_existing=True)
    setv(n,0,ma.outputs[0])
    limit=node('ShaderNodeVectorMath',-220,0);limit.operation='MINIMUM';setv(limit,0,n.outputs[0]);setv(limit,1,(3.2,3.18,3.16))
    lp=node('ShaderNodeLightPath',-560,445)
    mix=node('ShaderNodeMixRGB',-240,398);setv(mix,0,lp.outputs['Is Camera Ray']);setv(mix,1,(ambient,ambient,ambient,1));setv(mix,2,(bright,bright,bright,1))
    bg=node('ShaderNodeBackground',60,80);setv(bg,0,limit.outputs[0]);setv(bg,1,mix.outputs[0])
    out=node('ShaderNodeOutputWorld',300,80);setv(out,0,bg.outputs[0])
    # Atmospheric colour at the vanishing line matches the computed distance tint.
    sep=node('ShaderNodeSeparateXYZ',-904,-522);setv(sep,0,tc.outputs['Generated'])
    fade=node('ShaderNodeMapRange',-651,-617);fade.clamp=True
    setv(fade,0,sep.outputs['Z']);setv(fade,1,-.004);setv(fade,2,.085);setv(fade,3,1.0);setv(fade,4,0.0)
    mask=node('ShaderNodeMath',-338,-543);mask.operation='MULTIPLY';setv(mask,0,fade.outputs[0]);setv(mask,1,lp.outputs['Is Camera Ray'])
    skyblue=node('ShaderNodeMixRGB',-68,-219,'天光');skyblue.blend_type='MULTIPLY'
    setv(skyblue,0,lp.outputs['Is Camera Ray']);setv(skyblue,1,limit.outputs[0]);setv(skyblue,2,(.735,.931,1.176,1.) if style!='gold' else (1.06,.98,.95,1.))
    horizon=node('ShaderNodeMixRGB',128,-563,'Horizon');setv(horizon,0,mask.outputs[0]);setv(horizon,1,skyblue.outputs[0])
    tint0=(.88,.615,.421) if style=='gold' else (.55,.74,.92)
    setv(horizon,2,tuple(x/bright for x in tint0)+(1.,));setv(bg,0,horizon.outputs[0])
    if hasattr(w,'cycles'):w.cycles.sampling_method='MANUAL';w.cycles.sample_map_resolution=512
    sun=bpy.data.objects.get('岭南 · 日光')
    if sun is None:
        data=bpy.data.lights.new('太阳 | Sun','SUN');sun=bpy.data.objects.new('岭南 · 日光',data)
        scene.collection.objects.link(sun);sun.location=(0,0,500)
    sun.data.energy=power;sun.data.color=sunrgb;sun.data.angle=math.radians(1.7 if style!='gold' else 1.25)
    sun.rotation_euler=Vector((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el))).to_track_quat('Z','Y').to_euler()
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=expo
    scene['Light']=style
def atmos(scene,density=.000147,colour=(.515,.714,.945,1.)):
    """Scene-linear aerial perspective from actual camera depth, sky left intact."""
    scene.view_layers[0].use_pass_z=True
    nt=bpy.data.node_groups.new('岭南 · 湿润空气','CompositorNodeTree')
    scene.compositing_node_group=nt
    nt.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    node,setv=graph(nt)
    src=node('CompositorNodeRLayers',-1060,320)
    def mathop(k,a,b,x,y):
        n=node('ShaderNodeMath',x,y);n.operation=k;setv(n,0,a);setv(n,1,b);return n.outputs[0]
    z=src.outputs['Depth']
    # Keep the immediate architectural detail clear. Haze rises gradually towards the horizon.
    step=mathop('MULTIPLY',z,.00083,-1020,-600)
    h=mathop('ADD',step,.155,-795,-600)
    h1=mathop('MINIMUM',h,1.94,-588,-600)
    linear=mathop('MULTIPLY',z,-density,-960,-226)
    fac=mathop('MULTIPLY',linear,h1,-742,-136)
    tr=mathop('POWER',math.e,fac,-625,-140)
    mist=mathop('SUBTRACT',1.,tr,-410,-140)
    use=mathop('LESS_THAN',z,39000.,-428,-347)
    m=mathop('MULTIPLY',mist,use,-178,-90)
    mix=node('ShaderNodeMix',50,290,'Air colour');mix.data_type='RGBA'
    smooth=node('CompositorNodeAntiAliasing',-82,-390,'远山轮廓')
    setv(smooth,'Image',m)
    setv(mix,0,smooth.outputs['Image']);setv(mix,6,src.outputs['Image']);setv(mix,7,colour)
    out=node('NodeGroupOutput',350,300);setv(out,0,mix.outputs[2])
    return nt
