"""Serial shot batches, with an optional separate linear EXR and finishing workflow.
Only one supervised Blender process may run at a time. Never retry on pressure.
"""
import os,sys,time,json,subprocess,shutil,argparse,struct
from pathlib import Path
from sequence import SHOTS,ROOT
def complete(folder,n):
    p=folder/f'{n:04}.png'
    if not p.is_file() or p.stat().st_size<1024:return False
    with p.open('rb') as f:
        hd=f.read(24)
        if hd[:8]!=bytes.fromhex('89504e470d0a1a0a') or struct.unpack('>II',hd[16:24])!=(1920,1080):return False
        f.seek(-8,2);return f.read(4)==b'IEND'
def ready(folder,n):
    p=folder/f'{n:04}.exr'
    if not p.is_file() or p.stat().st_size<5000:return False
    with p.open('rb') as f:return f.read(4)==bytes.fromhex('762f3101')
def launch(cmd,log,mode):
    print('Pass',mode,'log',log.name,flush=True);start=time.monotonic()
    with open(log,'w') as f:
        proc=subprocess.run([sys.executable,'src/guard.py',*cmd],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT)
    if proc.returncode:
        print('Stopped',proc.returncode,log,log.read_text()[-1350:],flush=True)
        raise SystemExit(proc.returncode)
    print('Pass complete',mode,round(time.monotonic()-start,2),'s',log.read_text().strip().splitlines()[-1],flush=True)
def main():
    p=argparse.ArgumentParser();p.add_argument('scene');p.add_argument('--first',type=int,default=1);p.add_argument('--last',type=int,default=len(SHOTS))
    p.add_argument('--batch',type=int,default=24);p.add_argument('--out',default='build/frames')
    p.add_argument('--only',default='');p.add_argument('--quality',type=int,default=96);p.add_argument('--shutter',type=float,default=.42)
    p.add_argument('--bits',default='16');p.add_argument('--rt',default='ON');p.add_argument('--cpu',action='store_true');p.add_argument('--tile',type=int,default=1024)
    p.add_argument('--perf',default='HIGH');p.add_argument('--boost',default='');p.add_argument('--gpu-denoise',action='store_true');p.add_argument('--no-dn',action='store_true')
    p.add_argument('--split',action='store_true');p.add_argument('--prefilter',default='Accurate')
    p.add_argument('--keep-plates',action='store_true');p.add_argument('--proofs',choices=('middle','edges','allcuts'))
    p.add_argument('--begin',type=int,default=1);p.add_argument('--end',type=int,default=SHOTS[-1]['end'])
    args=p.parse_args()
    folder=ROOT/args.out;folder.mkdir(parents=True,exist_ok=True)
    order=[int(x) for x in args.only.split(',') if x] or list(range(args.first,args.last+1))
    bump={int(x.split(':')[0]):int(x.split(':')[1]) for x in args.boost.split(',') if x}
    logdir=ROOT/'build/logs'
    if args.split:
        plates=folder/'plates';plates.mkdir(exist_ok=True)
    for idx in order:
        assert 1<=idx<=len(SHOTS)
        s=SHOTS[idx-1];fr1=s['start'];fr2=s['end'];count=bump.get(idx,args.quality)
        frames=range(fr1,fr2+1)
        if args.proofs:
            frames={'middle':[(fr1+fr2)//2],'edges':[fr1,fr2],'allcuts':[fr1,(fr1+fr2)//2,fr2]}[args.proofs]
        jobs=[f for f in frames if args.begin<=f<=args.end and not complete(folder,f)]
        if not jobs:continue
        print('SHOT',idx,s['name'],'remaining',len(jobs),count,'samples',time.strftime('%F %T'),flush=True)
        for j in range(0,len(jobs),args.batch):
            todo=jobs[j:j+args.batch];seq=','.join(map(str,todo))
            if todo[-1]-todo[0]+1==len(todo):seq=f'{todo[0]}-{todo[-1]}'
            logbase=f"film_{idx:02}_{todo[0]:04}"
            log=logdir/(logbase+'.log')
            cmd=[args.scene,'-P','src/render.py','--','--frames',seq,'--size','1920','--samples',str(count),'--dir',str(plates) if args.split else args.out,'--bits',args.bits,'--shutter',str(args.shutter),'--rt',args.rt,'--perf',args.perf,'--tile',str(1024 if idx in (6,15) else args.tile)]
            if args.cpu:cmd+=['--cpu']
            if args.gpu_denoise:cmd+=['--gpu-denoise']
            if args.no_dn:cmd+=['--no-dn']
            if args.split:cmd+=['--plates']
            t=time.monotonic()
            if not args.split or any(not ready(plates,f) for f in todo):
                launch(cmd,log,'Cycles')
            if args.split:
                if not all(ready(plates,f) for f in todo):raise ValueError('Incomplete plate batch')
                post=['-P','src/finish.py','--','--frames',seq,'--samples',str(count),'--source',str(plates),'--dir',args.out,'--bits',args.bits,'--prefilter',args.prefilter]
                if args.gpu_denoise:post+=['--gpu']
                if not args.keep_plates:post+=['--discard']
                launch(post,logdir/(logbase+'_finish.log'),'Composite')
            absent=[f for f in todo if not complete(folder,f)]
            if absent:print('Frame check failed',absent,flush=True);return 2
            print(f'Frames {todo[0]:04}..{todo[-1]:04} in {time.monotonic()-t:.2f}s | '+time.strftime('%F %T'),flush=True)
    print('All requested segments complete.',flush=True)
    return 0
if __name__=='__main__':sys.exit(main())
