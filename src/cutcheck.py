"""Render a locally viewable native 1080p check of one or more completed cuts."""
import argparse,os,subprocess,json
from editor import *
from chunks import complete
from guard import memory
parser=argparse.ArgumentParser();parser.add_argument('indices');parser.add_argument('--target',default='checks/试看片段.mp4')
parser.add_argument('--label',action='store_true')
parser.add_argument('--sample',type=int,default=0)
args=parser.parse_args()
num=[int(n) for n in args.indices.split(',')];selected=[SHOTS[i-1] for i in num];ids=[]
for s in selected:ids+=list(range(s['start'],s['end']+1))
if args.sample:ids=ids[:args.sample]
assert all(complete(FRAMES,i) for i in ids)
path=ROOT/args.target;stage=path.with_suffix('.work.mp4');dur=len(ids)/FPS
source=0. if len(num)>1 else (selected[0]['start']-1)/FPS
cmd=['ffmpeg','-hide_banner','-v','error','-nostdin','-filter_threads','1','-threads','2','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-ss',str(source),'-t',str(dur),'-i',str(ROOT/'build/score.wav'),'-map','0:v:0','-map','1:a:0','-c:v','libx264','-crf','15','-profile:v','high','-threads','2','-preset','fast','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-c:a','aac','-b:a','224k','-ar','48000','-af',f'volume=-1.2dB,afade=in:st=0:d=.14,afade=out:st={max(0.,dur-.48)}:d=0.48'.replace('d=.14','d=0.14'),'-metadata','title=东校园 · 镜头试片','-movflags','+faststart','-y',str(stage)]
child=subprocess.Popen(cmd,stdin=subprocess.PIPE)
stats=[]
try:
    last=None
    for j,i in enumerate(ids):
        if j%4==0:
            av,_,_,vm,_=memory()
            if av<7.75 or vm!=1:raise RuntimeError('Insufficient RAM for the review export')
        x=cv2.imread(str(FRAMES/f'{i:04}.png'),cv2.IMREAD_UNCHANGED)
        assert x.shape==(1080,1920,3) and x.dtype==np.uint16
        f=grade(x,i,args.label)
        b=cv2.cvtColor(cv2.resize(f,(480,270),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
        delta=float(np.mean(cv2.absdiff(last,b))) if last is not None else 0
        stats.append([i,round(b.mean(),4),round(b.std(),4),round(delta,4)]);last=b
        child.stdin.write(f.tobytes())
    child.stdin.close();code=child.wait()
    if code:raise RuntimeError(code)
    os.replace(stage,path)
except BaseException:
    child.terminate();child.wait();raise
path.with_suffix('.json').write_text(json.dumps(stats))
print(path,len(ids),'frames',dur,'s')
