"""Probe the delivered MP4 and decode every frame. Measure continuity within each shot."""
import argparse,csv,datetime,json,os,subprocess,sys
from pathlib import Path
from sequence import SHOTS,FPS,TOTAL,ROOT
import cv2,numpy as np
cv2.setNumThreads(1)
def probe(src):
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-of','json','-show_format','-show_streams','-show_chapters',str(src)]))
    return info
def verify(src,indices,expected_chapters,folder):
    folder.mkdir(exist_ok=True,parents=True)
    info=probe(src)
    (folder/'ffprobe.json').write_text(json.dumps(info,indent=2,ensure_ascii=False)+'\n')
    video=[q for q in info['streams'] if q['codec_type']=='video']
    audio=[q for q in info['streams'] if q['codec_type']=='audio']
    assert len(video)==1 and len(audio)==1,(len(video),len(audio))
    v=video[0];a=audio[0];chap=info['chapters']
    shots=[SHOTS[i-1] for i in indices]
    exp=sum(s['end']-s['start']+1 for s in shots)
    assert (v['width'],v['height'],v['codec_name'],v['pix_fmt'],v['avg_frame_rate'],v['color_space'])==(1920,1080,'h264','yuv420p','24/1','bt709'),v
    assert (int(a['sample_rate']),a['channels'],a['codec_name'])==(48000,2,'aac')
    assert int(v['nb_frames'])==exp and abs(float(v['duration'])-exp/FPS)<.0001
    assert abs(float(a['duration'])-exp/FPS)<.044 and abs(float(v['start_time']))<.001
    if expected_chapters:
        assert len(chap)==len(shots)
        for s,c in zip(shots,chap):
            assert abs(float(c['start_time'])-(s['start']-1)/FPS)<.005 and abs(float(c['end_time'])-s['end']/FPS)<.005
    # Check timing, order, duplicates and a flash of a wrong shot without retaining decoded frames.
    cmd=['ffmpeg','-nostdin','-hide_banner','-v','error','-xerror','-filter_threads','2','-threads','2','-i',str(src),'-map','0:v:0','-vf','scale=480:270:flags=area,format=gray','-fps_mode','passthrough','-threads','1','-f','rawvideo','pipe:1']
    f=subprocess.Popen(cmd,stdout=subprocess.PIPE)
    out=[];n=0;samples=[];summary=[];suspect=[]
    try:
        for s in shots:
            vals=[];prev=None;tm=[]
            for frame in range(s['start'],s['end']+1):
                data=f.stdout.read(480*270);n+=1
                if len(data)!=480*270:raise ValueError(('short video',n))
                im=np.frombuffer(data,'u1').reshape(270,480)
                delta=0 if prev is None else float(cv2.absdiff(im,prev).mean())
                mn=float(im.mean());std=float(im.std());frac=float(np.mean(im>250))
                vals.append((n,frame,mn,std,delta,frac));out.append(vals[-1]);prev=im
                if (len(vals)>1 and delta<.015) or (mn<4. and n>12 and n<exp-12):suspect.append((n,frame,'flat/dark'))
                if frame==(s['start']+s['end'])//2:samples.append((n-1,s['number']))
            q=np.asarray(vals)
            d=q[1:,4]
            if s['number'] not in (1,23):
                for k in np.where(d>max(10.,np.median(d)*4.))[0]:
                    suspect.append((vals[k+1][0],vals[k+1][1],'large change'))
            summary.append(dict(shot=s['number'],name=s['name'],frames=len(q),median_change=round(np.median(d),3),peak_change=round(max(d),3),minimum_change=round(min(d),3),luma=round(q[:,2].mean(),3),highlights=round(q[:,5].mean(),6)))
        assert not f.stdout.read(1),'unexpected extra frame'
        assert f.wait()==0
    except BaseException:
        f.terminate();f.wait();raise
    with (folder/'levels.csv').open('w',encoding='utf-8') as file:
        writer=csv.writer(file);writer.writerow(['frame','source_frame','mean','sd','difference','white_fraction']);writer.writerows(out)
    audio_test=subprocess.run(['ffmpeg','-nostdin','-v','info','-hide_banner','-nostats','-threads','2','-xerror','-i',str(src),'-map','0:a:0','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,text=True,check=True)
    ebur=audio_test.stderr.split('Summary:')[-1]
    (folder/'audio.txt').write_text(ebur)
    report=dict(filename=src.name,bytes=src.stat().st_size,frames=n,dimensions=[1920,1080],fps=FPS,duration=n/FPS,chapters=len(chap),audio=a['codec_name'],shots=summary,review=suspect)
    print('Decoded',n,'frames,',n/FPS,'seconds,',len(chap),'chapters. Review candidates:',suspect[:25])
    print(ebur[:400])
    (folder/'summary.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    # A contact sheet made from the compressed movie, not from the render cache.
    if len(shots)>3:samples.append((exp-35,0))
    cols=4 if len(samples)>3 else len(samples)
    width=448 if cols>2 else 642;h=int(width*9/16)
    pic=np.zeros((((len(samples)+cols-1)//cols)*(h+2),cols*(width+2),3),np.uint8)
    cap=cv2.VideoCapture(str(src),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
    assert cap.isOpened()
    for i,(loc,nr) in enumerate(samples):
        cap.set(cv2.CAP_PROP_POS_FRAMES,loc)
        ok,img=cap.read();assert ok and img.shape==(1080,1920,3)
        x=i%cols*(width+2);y=i//cols*(h+2)
        pic[y:y+h,x:x+width]=cv2.resize(img,(width,h),interpolation=cv2.INTER_AREA)
        cv2.imwrite(str(folder/f'cut_{nr:02}.jpg'),img,[cv2.IMWRITE_JPEG_QUALITY,94])
    cap.release();cv2.imwrite(str(folder/'sheet.jpg'),pic,[cv2.IMWRITE_JPEG_QUALITY,94])
    return report
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('file',nargs='?',default='output/中山大学东校园 · 2026.mp4');p.add_argument('--cuts');p.add_argument('--dir',default='checks/validation')
    args=p.parse_args()
    nums=[int(k) for k in args.cuts.split(',')] if args.cuts else range(1,len(SHOTS)+1)
    verify(ROOT/args.file,nums,args.cuts is None,ROOT/args.dir)
