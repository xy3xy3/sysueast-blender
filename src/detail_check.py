"""Small CPU-only architectural detail preview, from the actual model parts.
No GPU context, frame sequence, editor, or studio renderer is launched in this mode.
"""
import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import assemble as A
from assemble import bpy,shading
def detail():
    arg=sys.argv[sys.argv.index('--')+1:]
    parts=arg[0] if len(arg)>0 else 'plinth,study,land'
    heroes=arg[1] if len(arg)>1 else 'library'
    views=arg[2].split(',') if len(arg)>2 else ['memorial','avenue']
    if os.environ.get('CAMPUS_DETAIL')!='1':raise RuntimeError('Run under guard --inspect')
    sc=A.init(samples=7,size=896)
    sc.cycles.max_bounces=2;sc.cycles.diffuse_bounces=1;sc.cycles.glossy_bounces=1;sc.cycles.sample_clamp_direct=14
    sc.cycles.use_auto_tile=True;sc.cycles.tile_size=448
    sc.cycles.denoising_quality='BALANCED';sc.cycles.denoising_use_gpu=False
    sc.cycles.use_denoising=False;sc.cycles.device='CPU';sc.render.threads_mode='FIXED';sc.render.threads=1
    A.build_parts(parts);A.make_heroes(heroes)
    # Grey granite underlay for this isolated local preview only.
    bpy.ops.mesh.primitive_plane_add(size=5500,location=(0,0,-.003))
    bpy.context.object.data.materials.append(shading.get('limestone'))
    # Analytic sun at the same position as the spring HDRI. Diffuse sky colour replaces its 4k texture.
    from mathutils import Vector
    import math
    w=bpy.data.worlds.new('局部校验用漫射天光');sc.world=w
    if not w.use_nodes:w.use_nodes=True
    bg=w.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.38,.51,.76,1);bg.inputs[1].default_value=.88
    key=bpy.data.lights.new('日光','SUN');sun=bpy.data.objects.new('日光',key);sc.collection.objects.link(sun)
    key.energy=4.52;key.color=(1.,.85,.72);key.angle=math.radians(1.6)
    sun.rotation_euler=Vector((.61,.524,.68)).to_track_quat('Z','Y').to_euler()
    sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.28
    for v in views[:3]:
        if v in A.VIEWS:A.aim(sc,*A.VIEWS[v])
        else:
            a=[float(x) for x in v.split(':')];A.aim(sc,a[:3],a[3:6],a[6]);v='local'
        A.render(sc,'checks/detail',v)
detail()
