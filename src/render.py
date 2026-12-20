"""Serial frame writer. Run through guard.py. Each complete PNG is renamed atomically."""
import bpy,os,sys,math,time,json,argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import assemble,sequence
def ranges(spec):
    if spec=='all':return [f for f in range(1,sequence.TOTAL+1)]
    if spec in ('boards','middle','edge'):
        frames=[]
        for shot in sequence.SHOTS:
            a=shot['start'];b=shot['end']
            if spec!='middle':frames.append(a)
            if spec!='edge':frames.append((a+b)//2)
            if spec!='middle':frames.append(b)
        return frames
    result=[]
    for q in spec.split(','):
        if '-' in q:
            a,b=q.split('-');result.extend(range(int(a),int(b)+1))
        else:result.append(int(q))
    return result
def valid(path):
    if path.suffix=='.exr':
        if not path.is_file() or path.stat().st_size<5000:return False
        with path.open('rb') as f:return f.read(4)==bytes.fromhex('762f3101')
    if not path.is_file() or path.stat().st_size<1024:return False
    with path.open('rb') as f:
        f.seek(-8,2)
        return f.read(4)==b'IEND'
def run():
    p=argparse.ArgumentParser()
    p.add_argument('--frames',default='middle');p.add_argument('--size',type=int,default=1920);p.add_argument('--samples',type=int,default=16)
    p.add_argument('--dir',default='build/frames');p.add_argument('--no-dn',action='store_true')
    p.add_argument('--cpu',action='store_true');p.add_argument('--force',action='store_true')
    p.add_argument('--bits',default='8');p.add_argument('--shutter',type=float,default=0)
    p.add_argument('--tile',type=int,default=2048);p.add_argument('--rt',choices=('AUTO','ON','OFF'),default='AUTO')
    p.add_argument('--gpu-denoise',action='store_true')
    p.add_argument('--perf',default='BALANCED')
    p.add_argument('--plates',action='store_true')
    p.add_argument('--show-stats',action='store_true')
    p.add_argument('--airless',action='store_true')
    p.add_argument('--no-reuse',action='store_true')
    p.add_argument('--simple',action='store_true')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    out=ROOT/args.dir;out.mkdir(parents=True,exist_ok=True)
    frames=ranges(args.frames)
    assert all(1<=k<=sequence.TOTAL for k in frames)
    scene=bpy.context.scene
    if scene.frame_end!=sequence.TOTAL:raise ValueError('Unexpected timeline')
    scene.render.engine='CYCLES';scene.render.resolution_percentage=100
    scene.render.resolution_x=args.size;scene.render.resolution_y=round(args.size*9/16)
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
    scene.render.image_settings.color_depth=args.bits;scene.render.image_settings.compression=9
    scene.render.use_texture_cache=False
    scene.render.use_auto_generate_texture_cache=False
    scene.render.use_simplify=True
    scene.cycles.texture_limit_render=os.getenv('CAMPUS_TEXTURES','2048')
    scene.render.use_compositor_frames_cache=False;scene.render.compositor_device='CPU'
    scene.render.use_persistent_data=not args.no_reuse
    scene.render.threads_mode='FIXED';scene.render.threads=5
    scene.cycles.samples=args.samples;scene.cycles.preview_samples=4
    scene.cycles.denoising_use_gpu=args.gpu_denoise;scene.cycles.denoising_prefilter='FAST'
    scene.cycles.denoising_quality=args.perf
    scene.cycles.use_denoising=not args.no_dn
    scene.cycles.use_adaptive_sampling=False
    scene.cycles.use_auto_tile=True;scene.cycles.tile_size=args.tile
    scene.cycles.use_animated_seed=False;scene.cycles.seed=711
    scene.cycles.transparent_max_bounces=4
    scene.cycles.debug_use_metal_adaptive_compile=False
    scene.cycles.debug_use_compact_bvh=True
    if args.plates:
        scene.render.use_compositing=False
        scene.render.image_settings.media_type='MULTI_LAYER_IMAGE'
        scene.render.image_settings.color_depth='16'
        scene.render.image_settings.exr_codec='ZIP'
        scene.render.image_settings.color_mode='RGBA'
        scene.cycles.use_denoising=False
        scene.view_layers[0].cycles.denoising_store_passes=True
        scene.view_layers[0].use_pass_z=True
    if args.airless:scene.render.use_compositing=False
    if args.simple:
        scene.cycles.max_bounces=2;scene.cycles.diffuse_bounces=1;scene.cycles.glossy_bounces=1
    if not args.cpu:
        os.environ['CAMPUS_RT']=args.rt
        assemble.metal(scene)
    else:scene.cycles.device='CPU'
    scene.render.use_motion_blur=args.shutter>0
    if args.shutter>0:scene.render.motion_blur_shutter=args.shutter
    scene.render.film_transparent=False
    print('Run',args,size_and_device(scene),flush=True)
    rows=0;start=time.monotonic()
    for fr in frames:
        dest=out/f'{fr:04d}.png';temp=out/f'_{fr:04d}.png'
        if args.plates:dest=dest.with_suffix('.exr');temp=temp.with_suffix('.exr')
        if valid(dest) and not args.force:continue
        t=time.monotonic()
        s,v=sequence.of(fr)
        scene.frame_set(fr)
        if scene.camera is None or not scene.camera.name.startswith(f"{s['number']:02} "):raise ValueError(('Camera switch mismatch',fr,scene.camera))
        scene.render.filepath=str(temp)
        bpy.ops.render.render(write_still=True)
        if not valid(temp):raise RuntimeError('Missing output: '+str(temp))
        os.replace(temp,dest);rows+=1;dt=time.monotonic()-t
        if args.show_stats:bpy.ops.wm.memory_statistics()
        print(f"FRAME {fr:04}    {s['name']}    {dt:.3f}s",flush=True)
        with open(out/'timing.jsonl','a') as f:f.write(json.dumps({'frame':fr,'shot':s['number'],'secs':round(dt,4),'size':args.size,'samples':args.samples,'camera':scene.camera.name},ensure_ascii=False)+'\n')
    print(f'FINISHED {rows} new frames in {time.monotonic()-start:.2f}s',flush=True)
def size_and_device(s):return f'{s.render.resolution_x}x{s.render.resolution_y} {s.cycles.device} {s.cycles.samples} spp'
if __name__=='__main__':run()
