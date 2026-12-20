"""Quick, non-destructive Cycles camera trials on an existing shot timeline."""
import bpy,os,sys,math,ast,time
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import sequence,assemble
args=sys.argv[sys.argv.index('--')+1:]
os.environ['CAMPUS_RT']='ON'
s=bpy.context.scene;assemble.metal(s)
s.render.resolution_x=int(args[2]) if len(args)>2 else 768
s.render.resolution_y=round(s.render.resolution_x*9/16)
s.render.resolution_percentage=100
s.render.use_motion_blur=False
s.render.use_simplify=True;s.cycles.texture_limit_render='2048'
s.cycles.samples=int(args[3]) if len(args)>3 else 6
s.cycles.use_adaptive_sampling=False;s.cycles.use_denoising=True
s.cycles.seed=711;s.cycles.use_animated_seed=False
s.render.image_settings.compression=8
folder=ROOT/args[1];folder.mkdir(exist_ok=True,parents=True)
cam=bpy.data.cameras.new('trial');obj=bpy.data.objects.new('trial',cam);s.collection.objects.link(obj)
cam.clip_start=.135;cam.clip_end=39800;cam.sensor_width=36
obj.rotation_mode='QUATERNION'
s.timeline_markers.clear();s.camera=obj
for idx,row in enumerate([a for a in (ROOT/args[0]).read_text().splitlines() if a and not a.startswith('#')]):
    n,pos,target,lens=ast.literal_eval(row)
    s.frame_set(n)
    obj.location=pos;obj.rotation_quaternion=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y')
    cam.lens=lens
    s.render.filepath=str(folder/f'{idx+1:02}.png')
    print(n,pos,target,lens)
    bpy.ops.render.render(write_still=True)
