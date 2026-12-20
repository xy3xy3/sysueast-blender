"""Native 1920 × 1080 editorial pass. Text is generated once per title, mixed per frame.
Render sequence is never retimed or optically interpolated.
"""
from pathlib import Path
import math,subprocess,sys,os,json,argparse,functools
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import cv2
from sequence import ROOT,SHOTS,WIDTH as W,HEIGHT as H,FPS,TOTAL,SECONDS
cv2.setNumThreads(1)
FRAMES=ROOT/'build/frames'
OUT=ROOT/'output'
MAIN='中山大学东校园 · 2026.mp4'
TYPE='/System/Library/Fonts/'
# Shot, interval in seconds, title, small line.
TEXT=[
(2,.42,3.87,'北门牌坊','NORTH GATE'),
(4,.54,4.19,'逸仙大道','YIXIAN AVENUE'),
(5,.36,3.89,'孙中山先生铜像','SUN YAT-SEN MONUMENT'),
(7,.54,5.02,'东校园图书馆','EAST CAMPUS LIBRARY'),
(8,.31,3.83,'活水来湖','HUOSHUILAI LAKE'),
(10,.38,4.01,'公共教学楼与化材楼','TEACHING COMPLEX'),
(11,.52,3.77,'行政会议中心','ADMINISTRATION & CONFERENCE CENTER'),
(12,.45,3.76,'兰园 · 管理学院','BUSINESS SCHOOL'),
(13,.46,4.06,'国家超级计算广州中心','NATIONAL SUPERCOMPUTER CENTER IN GUANGZHOU'),
(14,.75,4.92,'谷河两岸','GUHE RIVER'),
(16,.49,3.74,'樱园四号','YINGYUAN'),
(17,.43,3.69,'西田径场','WEST ATHLETICS FIELD'),
(18,.44,3.94,'体育馆与东田径场','GYMNASIUM & EAST ATHLETICS FIELD'),
(19,.42,3.87,'中环东路 · 格致园','MIDDLE RING ROAD   /   GEZHI'),
(20,.38,3.79,'明德园','MINGDE RESIDENCES'),
(21,.42,3.87,'至善园与慎思园','ZHISHAN & SHENSI'),
(22,.57,4.46,'回望珠江','PEARL RIVER')]
@functools.lru_cache(None)
def getfont(kind,size):
    name,index={'zh':('Supplemental/Songti.ttc',1),'light':('Supplemental/Songti.ttc',6),'en':('Avenir Next.ttc',5),'ens':('Avenir Next.ttc',2),'small':('Hiragino Sans GB.ttc',0)}[kind]
    return ImageFont.truetype(TYPE+name,size,index=index)
def written(draw,x,y,s,typ,size,spacing=0,color='#fcfbf4',center=False):
    f=getfont(typ,size)
    w=sum(f.getlength(c) for c in s)+spacing*(len(s)-1)
    if center:x-=w*.5
    for c in s:
        draw.text((round(x),int(y)),c,font=f,fill=color,anchor='lm')
        x+=f.getlength(c)+spacing
    return w
def ease(x):
    x=min(1.,max(0.,x));return x*x*(3.-2.*x)
def window(t,start,end,seconds=.45):
    return ease((t-start)/seconds)*ease((end-t)/seconds)
@functools.lru_cache(2)
def label(labelnum):
    if labelnum==0:
        im=Image.new('RGBA',(1280,448));d=ImageDraw.Draw(im)
        # Hand-spaced type on a centred axis, with a restrained bronze line.
        written(d,640,87,'广州    /    2026','small',25,4.1,'#ffedd0',True)
        d.line((444,87,502,87),fill='#ebd3a7',width=2);d.line((779,87,837,87),fill='#ebd3a7',width=2)
        written(d,640,207,'中山大学东校园','zh',112,19,'#fffcf1',True)
        written(d,640,328,'SUN YAT-SEN UNIVERSITY    ·    EAST CAMPUS','en',25,5,'#fffdf5',True)
        x=320;y=308
    elif labelnum==99:
        im=Image.new('RGBA',(1248,656));d=ImageDraw.Draw(im)
        logo=Image.open(ROOT/'src/data/sysu_crest.png').convert('RGBA')
        im.alpha_composite(logo,((1248-logo.width)//2,141))
        d.line((549,342,699,342),fill='#d7b97f',width=2)
        written(d,624,404,'广州校区东校园    ·    二〇二六','light',32,5,'#faf1da',True)
        written(d,624,488,'AI 辅助建模与动画    /    BLENDER','small',19,3,'#d1d8ce',True)
        written(d,624,594,'Map data © OpenStreetMap contributors  ·  ODbL     /     Poly Haven     /     VSCO 2 CE','en',18,.75,'#c4cfc9',True)
        x=(W-im.width)//2;y=204
    else:
        _,_,_,name,latin=TEXT[labelnum-1]
        im=Image.new('RGBA',(910,180));d=ImageDraw.Draw(im)
        d.line((25,22,91,22),fill='#f1d8a1',width=3)
        written(d,22,71,name,'zh',48,4.1,'#fffdf4')
        written(d,25,127,latin,'ens',17,2.25,'#f3ede0')
        x=88;y=842
    shadow=im.getchannel('A').filter(ImageFilter.GaussianBlur(radius=6 if labelnum==0 else 3.61))
    p=np.asarray(im)
    return x,y,p[:,:,:3][:,:,::-1].astype('f')/255.,(p[:,:,3:4].astype('f')/255.),np.asarray(shadow).astype('f')[:,:,None]/255.
def composite(q,idnum,alpha,dy=0):
    x,y,rgb,a,shadow=label(idnum)
    y=int(y+round(dy));crop=q[y:y+a.shape[0],x:x+a.shape[1]]
    crop*=(1.-.59*shadow*alpha)
    crop*=1.-a*alpha
    crop+=rgb*(a*alpha)
def lut(curve):
    return np.interp(np.arange(65536)/65535,[c[0] for c in curve],[c[1] for c in curve]).astype('f')
def all_luts():
    return [
      lut([(0,.016),(.09,.082),(.24,.214),(.48,.464),(.73,.731),(1.,.995)]),
      lut([(0,.014),(.09,.082),(.24,.224),(.48,.486),(.73,.75),(1.,.997)]),
      lut([(0,.012),(.09,.081),(.24,.216),(.48,.485),(.73,.768),(1.,.999)])]
LUT=all_luts()
LUT8=[item[::257].copy() for item in LUT]
ys,xs=np.ogrid[-1:1:complex(H),-1:1:complex(W)]
r2=xs**2+ys**2
VIG=(1.-.094*(r2*.5)**1.29).astype('f')[:,:,None]
INTRO=(.625+.082*ys+.07*np.abs(xs)).astype('f')[:,:,None]
CORNER=(.51*np.exp(-((xs+.888)**2/.58+(ys-.819)**2/.144))).astype('f')[:,:,None]
def grade(raw,frame,captions=True):
    assert raw.shape[:2]==(H,W)
    t=(frame-1)/FPS
    shot=next(s for s in SHOTS if s['end']>=frame)
    localtime=(frame-shot['start'])/FPS
    if raw.dtype==np.uint16:
        q=cv2.merge([LUT[i][raw[:,:,i]] for i in range(3)])
    else:
        q=cv2.merge([cv2.LUT(raw[:,:,i],LUT8[i]) for i in range(3)])
    # Light microcontrast and saturation. Avoid an excessively crisp highlight halo.
    blurred=cv2.GaussianBlur(q,(5,5),1.06)
    cv2.addWeighted(q,1.101,blurred,-.101,0,dst=q);del blurred
    gray=cv2.cvtColor(q,cv2.COLOR_BGR2GRAY)
    sat=1.052 if shot['style']!='gold' else 1.036
    q*=sat
    for i in range(3):q[:,:,i]+=(1-sat)*gray
    q*=VIG
    if captions:
        if shot['number']==1:
            a=window(t,.53,5.71,.83)
            q*=1.-(1.-INTRO)*a
            if a>0:composite(q,0,a,8*(1-ease((t-.53)/.93)))
        for i,(idx,st,ed,_,_) in enumerate(TEXT):
            if idx!=shot['number']:continue
            a=window(localtime,st,ed,.454)
            if a>0:
                q*=1.-CORNER*a
                composite(q,i+1,a,9*(1-ease((localtime-st)/.57)))
        if shot['number']==len(SHOTS):
            a=ease((t-(SECONDS-3.97))/1.56)
            q*=1.-.933*a
            q+=np.array([.044,.055,.023],dtype='f')*a
            alpha=window(t,SECONDS-3.26,SECONDS-.08,.567)
            if alpha>0:composite(q,99,alpha)
        q*=ease(t/.89)*ease((SECONDS-t)/.835)
    # Triangular half-level dither prevents visible banding on long sky gradients.
    q*=255.
    if raw.dtype==np.uint16:
        rand=np.random.default_rng(1493+frame)
        q+=(rand.random((H,W,1),dtype=np.float32)-rand.random((H,W,1),dtype=np.float32))*.61
    return np.clip(q+.5,0,255).astype('uint8')
def example(src,frame,out):
    q=cv2.imread(str(src),cv2.IMREAD_UNCHANGED)
    if q.shape[:2]!=(H,W):q=cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC)
    b=grade(q,frame)
    cv2.imwrite(str(out),b)
def chapters():
    f=ROOT/'build/chapters.txt'
    rows=[';FFMETADATA1']
    for item in SHOTS:
        name='纪念广场 · 孙中山先生铜像' if item['number']==5 else item['name']
        rows+=['[CHAPTER]','TIMEBASE=1/24',f"START={item['start']-1}",f"END={item['end']}",f"title={name}"]
    f.write_text('\n'.join(rows)+'\n')
    return f
def edit(args):
    src=ROOT/args.source;dest=ROOT/args.target
    part=dest.with_suffix('.work.mp4')
    names=[src/f'{f:04d}.png' for f in range(1,TOTAL+1)]
    if not all(n.is_file() for n in names):raise FileNotFoundError(next(n for n in names if not n.is_file()))
    metadata=chapters()
    keyframes=','.join(str((s['start']-1)/FPS) for s in SHOTS)
    cmd=['ffmpeg','-nostdin','-hide_banner','-loglevel','warning','-filter_threads','2','-threads','2','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0',
        '-i',str(ROOT/'build/score.wav'),'-f','ffmetadata','-i',str(metadata),'-map','0:v','-map','1:a','-map_metadata','2','-map_chapters','2','-force_key_frames',keyframes,'-c:v','libx264','-preset','slow','-crf',str(args.crf),'-profile:v','high',
        '-threads','4','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709',
        '-x264-params','keyint=96:min-keyint=8:scenecut=30:rc-lookahead=25','-c:a','aac','-b:a','256k','-ar','48000','-af','volume=-1.2dB',
        '-metadata','title=中山大学东校园 · 2026','-metadata','description=广州校区东校园三维重建 · Blender 动画 · 配乐《从江岸到东园》','-metadata','comment=Original Blender reconstruction of Sun Yat-sen University, Guangzhou. Map data © OpenStreetMap contributors, ODbL. Original music with VSCO 2 CE.','-movflags','+faststart','-y',str(part)]
    if args.portable_pass:
        # Two passes directly from the same 16-bit image sequence. No transcode generation.
        start=cmd.index('-crf')
        cmd[start:start+2]=['-b:v','6720k','-maxrate','11500k','-bufsize','18800k',
                          '-pass',str(args.portable_pass),'-passlogfile',str(ROOT/'build/logs/mobile'),
                          '-level:v','4.0','-refs','4']
        cmd[cmd.index('-b:a')+1]='192k'
        cmd[cmd.index('-x264-params')+1]='keyint=96:min-keyint=8:scenecut=30:rc-lookahead=42:aq-mode=3:aq-strength=0.84'
        if args.portable_pass==1:
            # Keep identical video controls and times while discarding the analysis stream.
            cmd=cmd[:cmd.index('-c:a')]+['-an','-map_chapters','-1','-f','null','-']
    dest.parent.mkdir(exist_ok=True,parents=True)
    stills=OUT/'剧照';stills.mkdir(exist_ok=True)
    child=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for i,n in enumerate(names,1):
            raw=cv2.imread(str(n),cv2.IMREAD_UNCHANGED)
            if raw is None or raw.shape[:2]!=(H,W):raise RuntimeError(str(n)+' malformed')
            im=grade(raw,i,not args.clean)
            child.stdin.write(im.tobytes())
            if i%72==0:print('Encoded',i,flush=True)
            if not args.portable_pass and i in [(s['start']+s['end'])//2 for s in SHOTS]+[TOTAL-35]:
                cv2.imwrite(str(ROOT/'checks'/'film'/f'{i:04}.jpg'),im,[1,91])
            if not args.clean and not args.portable_pass:
                for j,s in enumerate(SHOTS):
                    if i==int(.53*s['start']+.47*s['end']):
                        cv2.imwrite(str(stills/(f'{j+1:02} · '+s['name']+'.png')),grade(raw,i,False),[16,4])
        child.stdin.close()
        if child.wait()!=0:raise RuntimeError('ffmpeg')
        if args.portable_pass==1:
            print('Bit allocation analysis complete',flush=True)
            return
        os.replace(part,dest)
        print('Final MP4',dest,dest.stat().st_size,flush=True)
    except BaseException:
        child.terminate();child.wait();raise
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--source',default='build/frames');ap.add_argument('--target',default='output/'+MAIN);ap.add_argument('--crf',type=int,default=15);ap.add_argument('--clean',action='store_true')
    ap.add_argument('--portable-pass',type=int,choices=(1,2))
    ap.add_argument('--proof',action='store_true')
    args=ap.parse_args()
    if args.portable_pass and args.target=='output/'+MAIN:args.target='output/分享版/东校园_1080p.mp4' 
    (ROOT/'checks/film').mkdir(parents=True,exist_ok=True)
    if args.proof:
        folder=ROOT/args.source
        for item in SHOTS:
            f=(item['start']+item['end'])//2
            candidates=[folder/f'{f:04}.png',ROOT/f'checks/shade/{f:04}.png',ROOT/f'checks/rough108/{f:04}.png']
            photo=next((f0 for f0 in candidates if f0.is_file()),None)
            if photo:example(photo,f,ROOT/f'checks/film/{f:04}.jpg')
        for f,i in [(72,198),(TOTAL-34,2376)]:
            image=folder/f'{f:04}.png'
            if not image.exists():image=ROOT/f'checks/shade/{i:04}.png'
            example(image,f,ROOT/f'checks/film/{f:04}.jpg')
    else:edit(args)
