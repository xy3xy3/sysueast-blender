"""Run a fresh Blender compositor after releasing the scene's GPU allocations.
Reads the linear colour, albedo, normal and Z channels of each completed EXR.
"""
import sys,os,argparse,time,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import bpy,sequence,assemble,shading,render
def run():
    p=argparse.ArgumentParser()
    p.add_argument('--frames',required=True);p.add_argument('--source',required=True);p.add_argument('--dir',default='build/frames')
    p.add_argument('--size',type=int,default=1920);p.add_argument('--bits',default='8')
    p.add_argument('--samples',type=int,default=0)
    p.add_argument('--force',action='store_true');p.add_argument('--prefilter',default='Accurate')
    p.add_argument('--gpu',action='store_true');p.add_argument('--discard',action='store_true')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    os.environ['CAMPUS_CPU']='1'
    sc=assemble.init('CYCLES',1,args.size)
    sc.render.use_persistent_data=False;sc.render.use_compositing=True
    sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.color_depth=args.bits
    sc.render.image_settings.compression=12
    sc.render.compositor_device='GPU' if args.gpu else 'CPU'
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    nt=shading.atmos(sc)
    old=next(n for n in nt.nodes if n.type=='R_LAYERS')
    colour=[l.to_socket for l in old.outputs['Image'].links]
    depth=[l.to_socket for l in old.outputs['Depth'].links]
    nt.nodes.remove(old)
    node,setv=shading.graph(nt)
    den=node('CompositorNodeDenoise',-1300,510);plate=node('CompositorNodeImage',-1750,500)
    setv(den,'HDR',True);setv(den,'Prefilter',args.prefilter);setv(den,'Quality','High')
    folder=(ROOT/args.dir);folder.mkdir(exist_ok=True,parents=True)
    start=time.monotonic();n=0
    for f in render.ranges(args.frames):
        t=time.monotonic()
        src=ROOT/args.source/f'{f:04}.exr';dst=folder/f'{f:04}.png';tmp=folder/f'_{f:04}.png'
        if render.valid(dst) and not args.force:continue
        if not render.valid(src):raise ValueError(src)
        shot=sequence.of(f)[0];style=shot['style']
        sc.frame_set(f)
        sc.view_settings.exposure=shading.SKY[style][-1]
        air=nt.nodes['Air colour']
        air.inputs[7].default_value=(.88,.615,.421,1.) if style=='gold' else (.55,.74,.92,1.)
        img=bpy.data.images.load(str(src));plate.image=img
        for k,v in (('Image','Combined'),('Albedo','Denoising Albedo'),('Normal','Denoising Normal')):setv(den,k,plate.outputs[v])
        for dest in colour:nt.links.new(den.outputs['Image'],dest)
        for dest in depth:nt.links.new(plate.outputs['Depth'],dest)
        sc.render.filepath=str(tmp)
        bpy.ops.render.render(write_still=True)
        if not render.valid(tmp):raise RuntimeError('No output '+str(tmp))
        os.replace(tmp,dst)
        plate.image=None;bpy.data.images.remove(img)
        if args.discard:src.unlink()
        dt=time.monotonic()-t;n+=1
        print(f'FINISH {f:04}  {shot["name"]}  {dt:.3f}s',flush=True)
        with open(folder/'timing.jsonl','a') as file:
            file.write(json.dumps(dict(frame=f,shot=shot['number'],secs=round(dt,4),size=args.size,samples=args.samples,camera=shot['name'],stage='finish'),ensure_ascii=False)+'\n')
    print(f'Completed {n} frames in {time.monotonic()-start:.2f}s',flush=True)
if __name__=='__main__':run()
