"""Blender 5.3.1 assembly, scene settings and preview renders."""
import sys,time,math,os,json,argparse,traceback
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector, Matrix
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'src'))
import shading
def load_args():
    p=argparse.ArgumentParser()
    p.add_argument('--parts',default='all')
    p.add_argument('--hero',default='all')
    p.add_argument('--save',default='')
    p.add_argument('--view',default='')
    p.add_argument('--style',default='day')
    p.add_argument('--size',type=int,default=1120)
    p.add_argument('--samples',type=int,default=6)
    p.add_argument('--dir',default='checks/first')
    p.add_argument('--engine',default='CYCLES')
    p.add_argument('--no-atmos',action='store_true')
    p.add_argument('--no-pack',action='store_true')
    p.add_argument('--movie',action='store_true')
    return p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
def init(engine='CYCLES',samples=10,size=1440):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.name='中山大学  |  广州校区东校园 · 2026'
    scene.unit_settings.system='METRIC';scene.unit_settings.length_unit='METERS'
    scene.render.engine=engine
    scene.render.resolution_x=size;scene.render.resolution_y=round(size*9/16)
    scene.render.resolution_percentage=100;scene.render.fps=24
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.compression=12
    scene.render.image_settings.color_mode='RGB';scene.render.image_settings.color_depth='8'
    scene.render.use_persistent_data=True
    scene.render.dither_intensity=1.
    scene.render.threads_mode='FIXED';scene.render.threads=5
    scene.render.use_file_extension=True
    scene.cycles.samples=samples;scene.cycles.use_adaptive_sampling=False
    scene.cycles.use_denoising=True;scene.cycles.denoiser='OPENIMAGEDENOISE'
    scene.cycles.denoising_use_gpu=False
    scene.render.compositor_device='CPU'
    scene.render.use_compositor_frames_cache=False
    scene.render.use_texture_cache=False
    scene.render.use_auto_generate_texture_cache=False
    scene.cycles.debug_use_compact_bvh=True
    scene.cycles.debug_use_metal_adaptive_compile=False
    scene.cycles.use_auto_tile=True
    scene.cycles.tile_size=1024
    scene.cycles.denoising_prefilter='FAST';scene.cycles.denoising_quality='HIGH'
    scene.cycles.max_bounces=4;scene.cycles.diffuse_bounces=1
    scene.cycles.glossy_bounces=2;scene.cycles.transmission_bounces=3
    scene.cycles.transparent_max_bounces=5;scene.cycles.sample_clamp_indirect=3.
    scene.cycles.sample_clamp_direct=16;scene.cycles.blur_glossy=1.
    scene.cycles.caustics_reflective=False;scene.cycles.caustics_refractive=False
    scene.cycles.use_light_tree=False
    if engine=='CYCLES':
        if os.environ.get('CAMPUS_CPU'):scene.cycles.device='CPU'
        else:metal(scene)
    elif engine=='BLENDER_EEVEE' and hasattr(scene,'eevee'):
        scene.eevee.taa_render_samples=samples
        if hasattr(scene.eevee,'use_gtao'):scene.eevee.use_gtao=True
    cam=bpy.data.cameras.new('航线 | 镜头');obj=bpy.data.objects.new('东园 · 主摄影机',cam)
    scene.collection.objects.link(obj)
    cam.clip_end=36000;cam.clip_start=.23;cam.lens=36;cam.sensor_width=36
    scene.camera=obj
    return scene
def metal(scene):
    pref=bpy.context.preferences.addons['cycles'].preferences
    try:
        pref.compute_device_type='METAL';pref.metalrt=os.environ.get('CAMPUS_RT','AUTO');pref.refresh_devices()
        for dev in pref.devices:dev.use=dev.type=='METAL'
        scene.cycles.device='GPU' if any(d.use for d in pref.devices) else 'CPU'
    except Exception as exc:print('Metal fallback',exc)
    print('CYCLES',scene.cycles.device,flush=True)
def collection(group,parent=None):
    parent=parent or bpy.context.scene.collection
    if '/' in group:
        a,b=group.split('/',1);return collection(b,collection(a,parent))
    if group in parent.children:return parent.children[group]
    col=bpy.data.collections.new(group);parent.children.link(col)
    return col
def build_parts(selection='all'):
    root=ROOT/'build/parts';protos={};placements=[]
    for zone in sorted(root.glob('*')):
        if not zone.is_dir() or not (selection=='all' or zone.name in selection.split(',')):continue
        t=time.time();n=0
        for path in sorted(zone.glob('*.npz')):
            if os.environ.get('CAMPUS_DETAIL') and zone.name=='land' and not path.name.startswith(('03','04')):continue
            with np.load(path,allow_pickle=False) as data:
                cfg=json.loads(str(data['meta']))
                me=bpy.data.meshes.new(cfg['name'])
                vs=data['v'];lo=data['loops'];sz=data['n'];mi=data['mi'];sm=data['sm']
                me.vertices.add(len(vs));me.vertices.foreach_set('co',vs.ravel())
                me.loops.add(len(lo));me.loops.foreach_set('vertex_index',lo)
                me.polygons.add(len(sz));me.polygons.foreach_set('loop_start',np.cumsum(sz,dtype='i4')-sz)
                for name in cfg['materials']:me.materials.append(shading.get(name))
                me.polygons.foreach_set('material_index',mi);me.polygons.foreach_set('use_smooth',sm)
                me.update(calc_edges=True);n+=len(sz)
                o=bpy.data.objects.new(cfg['name'],me);o.location=cfg['origin'];o.rotation_euler[2]=cfg['angle']
                if cfg['prototype']:
                    protos[cfg['name']]=(o,cfg['group']);o.use_fake_user=True
                else:collection(cfg['group']).objects.link(o)
        print('Built',zone.name,n,'faces',round(time.time()-t,2),'s',flush=True)
        placements.extend(zone.glob('*.inst'))
    for path in placements:
        with np.load(path,allow_pickle=False) as data:
            for name,a in data.items():
                if name not in protos:
                    if selection=='all':raise KeyError(name)
                    continue
                proto,group=protos[name];spawn(proto,group,a)
def spawn(proto,group,a):
    """One instanced mesh prototype per species, bench, vehicle, or crown variant."""
    col=collection(group)
    name=proto.name+' · '+str(len(a))
    me=bpy.data.meshes.new(name);me.vertices.add(len(a));me.vertices.foreach_set('co',a[:,:3].copy().ravel())
    for key,vals in [('姿态',a[:,3:6]),('比例',a[:,6:9])]:
        attr=me.attributes.new(key,'FLOAT_VECTOR','POINT');attr.data.foreach_set('vector',vals.copy().ravel())
    me.update()
    ob=bpy.data.objects.new(name,me);col.objects.link(ob)
    tree=bpy.data.node_groups.new('编组 · '+name,'GeometryNodeTree')
    tree.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    tree.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    node,setv=shading.graph(tree);i=node('NodeGroupInput',-720,370);o=node('NodeGroupOutput',450,310)
    objinfo=node('GeometryNodeObjectInfo',-490,150);setv(objinfo,'Object',proto);setv(objinfo,'As Instance',True)
    inst=node('GeometryNodeInstanceOnPoints',120,325);setv(inst,'Instance',objinfo.outputs['Geometry']);setv(inst,'Points',i.outputs[0])
    for j,(key,slot) in enumerate([('姿态','Rotation'),('比例','Scale')]):
        n=node('GeometryNodeInputNamedAttribute',-380,-120-j*190);n.data_type='FLOAT_VECTOR';setv(n,'Name',key);setv(inst,slot,n.outputs['Attribute'])
    setv(o,0,inst.outputs[0])
    import viewport
    proxy=viewport.attach(proto,tree,inst,objinfo)
    for key,asset in (('A · 完整原型',proto),('B · 视口代理',proxy)):
        if asset:
            library=bpy.data.collections.get(key) or bpy.data.collections.new(key)
            library.use_fake_user=True
            if asset.name not in library.objects:library.objects.link(asset)
    mod=ob.modifiers.new('实例 · '+proto.name,'NODES');mod.node_group=tree
    ob['个体数量']=len(a)
def make_heroes(which):
    targets=['archway','library','sports'] if which=='all' else which.split(',')
    for name in targets:
        if name in ('','none'):continue
        mod=__import__(name)
        if not hasattr(mod,'build'):
            print('Module still in progress',name);continue
        t=time.time();col=mod.build()
        if name=='archway':
            for obj in col.all_objects:
                if obj.parent is None:obj.location.y+=468.85;obj.location.z+=.07
        print('Hero',name,len(col.all_objects),round(time.time()-t,3),flush=True)
VIEWS={
 'memorial':((10,281,6.95),(0,248,3.85),52),
 'memorial_2':((-12,271,8.45),(0,249.1,2.79),55),
 'avenue':((1.3,304.5,8.42),(0,134,10.28),49),
 'front':((.2,164,15),(0,0,15),43),
 'gate':((-5,516,7.7),(0,466,5.8),39),
 'gateA':((-19,511,10),(0,467,5.5),39),
 'axis':((0,607,120),(0,70,0),36),
 'palm':((-28,125,8),(-4,12,15),39),
 'lake':((-185,155,13),(-38,40,11.5),42),
 'overview':((515,1110,943),(-165,-170,0),32),
 'library':((91,138,62),(0,0,17),38),
 'reverse':((-4,-121,96),(-12,320,8),31),
 'science':((87,197,50),(-142,383,19),39),
 'main':((100,370,60),(-50,118,11),32),
 'gym':((-258,-300,148),(-14,-145,5),38),
 'dorm':((192,-1051,170),(-97,-652,19),39),
 'west':((-101,9,115),(-498,-197,12),42),
 'river':((82,248,40),(-210,119,16),45),
 'south':((-430,-951,578),(-148,70,0),33),
}
def aim(scene,eye,target,lens,vertical=0):
    c=scene.camera;c.location=eye
    c.rotation_mode='XYZ';c.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    c.data.lens=lens;c.data.shift_y=vertical
def render(scene,base,file):
    path=ROOT/base/(file+'.png');path.parent.mkdir(exist_ok=True,parents=True)
    scene.render.filepath=str(path)
    t=time.time();bpy.ops.render.render(write_still=True)
    print('Rendered',file,round(time.time()-t,3),'s',flush=True)
def configure_view(scene):
    for scr in bpy.data.screens:
        for area in scr.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active;sp.clip_start=.15;sp.clip_end=50000
                sp.shading.type='SOLID';sp.shading.light='STUDIO';sp.shading.color_type='MATERIAL'
                sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
                sp.region_3d.view_distance=505;sp.region_3d.view_location=(0.,195.,5.)
                sp.region_3d.view_rotation=scene.camera.matrix_world.to_quaternion()
                sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=8
                sp.overlay.show_overlays=False
def run():
    args=load_args();scene=init(args.engine,args.samples,args.size)
    build_parts(args.parts);make_heroes(args.hero);shading.sky(scene,args.style)
    if not args.no_atmos:shading.atmos(scene)
    aim(scene,*VIEWS['axis'])
    if args.movie:
        import sequence
        sequence.animate(scene)
    if args.save:
        if args.movie and not args.no_pack:
            import package_scene
            package_scene.setup(scene,ROOT/args.save)
        configure_view(scene)
        save=ROOT/args.save;save.parent.mkdir(exist_ok=True,parents=True)
        if not args.no_pack:bpy.ops.file.pack_all()
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(save),compress=True)
    for v in args.view.split(','):
        if not v:continue
        if v not in VIEWS:
            elems=[float(x) for x in v.split(':')]
            aim(scene,elems[:3],elems[3:6],elems[6]);v='custom'
        else:aim(scene,*VIEWS[v])
        render(scene,args.dir,v)
if __name__=='__main__':run()
