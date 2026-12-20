"""End-to-end checks for the local project, timeline, guard log and encoded movie."""
import csv,sys,json,math,struct,subprocess,collections,pathlib
from sequence import SHOTS,ROOT,FPS,TOTAL
from chunks import complete
out=ROOT/'output';ff=ROOT/'build/frames';results=ROOT/'checks/validation'
movie=out/'中山大学东校园 · 2026.mp4'
def read(p):return json.loads(p.read_text())
def records(p):return [json.loads(i) for i in p.read_text().splitlines() if i.strip()]
def pnginfo(f):
    with f.open('rb') as q:
        h=q.read(26)
        assert h[:8]==bytes.fromhex('89504e470d0a1a0a')
        return struct.unpack('>IIBB',h[16:26])
report=read(results/'summary.json')
assert report['frames']==2592==TOTAL and len(report['shots'])==len(SHOTS)
assert all(complete(ff,i) and pnginfo(ff/f'{i:04}.png')==(1920,1080,16,2) for i in range(1,TOTAL+1))
stills=sorted((out/'剧照').glob('*.png'))
assert len(stills)==len(SHOTS) and all(pnginfo(p)==(1920,1080,8,2) for p in stills)
assert len(list(csv.reader((out/'镜头表.csv').open(encoding='utf-8-sig'))))==len(SHOTS)+1
matches=list(csv.reader((out/'楼群投影核对.csv').open(encoding='utf-8-sig')))[1:]
assert len(matches)==50 and all(float(m[-1])>0 for m in matches)
coverage=round(sum(float(m[-1])*float(m[-2]) for m in matches)/sum(float(m[-2]) for m in matches),1)
scene=read(ROOT/'build/logs/audit_scene.json')
assert scene['dimensions']==[1920,1080] and scene['fps']==FPS and scene['frames']==scene['audio_frames']==TOTAL and scene['links']==0
assert scene['shots']==len(SHOTS) and len(scene['images'])==10
times=records(ff/'plates/timing.jsonl')
assert set(a['frame'] for a in times)==set(range(1,TOTAL+1))
guard=[a for a in records(ROOT/'build/logs/resources.jsonl') if any(str(ff/'plates')==b for b in a['args'])]
assert guard
info=read(results/'ffprobe.json')
stream=next(q for q in info['streams'] if q['codec_type']=='video')
assert info['chapters']==sorted(info['chapters'],key=lambda c: float(c['start_time']))
assert len(info['chapters'])==len(SHOTS)
# Presentation timestamps are reordered for B-frames. Compare the sorted list against the 24 fps clock.
packets=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_packets','-show_entries','packet=pts_time,flags,duration_time','-of','json',str(movie)]))['packets']
timeset=sorted(float(i['pts_time']) for i in packets);keys={round(float(i['pts_time'])*FPS)+1 for i in packets if 'K' in i['flags']}
assert len(timeset)==TOTAL
err=max(abs(n/FPS-at) for n,at in enumerate(timeset));assert err<.00001
untargeted=[s['number'] for s in SHOTS if s['start'] not in keys]
assert not untargeted,untargeted
with movie.open('rb') as f:
    header=f.read(262144);assert 0<header.index(b'moov')<header.index(b'mdat')
qc=dict(film=movie.name,bytes=movie.stat().st_size,dimensions=[stream['width'],stream['height']],duration=TOTAL/FPS,fps=FPS,frames=TOTAL,chapters=len(info['chapters']),keyframes=len(keys),chapters_at_keyframe=len(SHOTS),max_pts_error=err,samples=sorted(set(a['samples'] for a in times)),source_bit_depth=16,decoded=True,stills=len(stills),image_resources=len(scene['images']),embedded_sound_frames=scene['audio_frames'],camera_checks=scene['marks'],checked_building_groups=len(matches),projected_coverage_percent=coverage,
    controlled_passes=len(guard),completed_passes=sum(a['code']==0 for a in guard),peak_job_gib=max(a['peak_footprint_gib'] for a in guard),min_headroom_estimate_gib=min(a['min_usable_gib'] for a in guard),max_swap_growth_per_pass_gib=max(a['swap_growth_gib'] for a in guard))
(results/'delivery.json').write_text(json.dumps(qc,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(qc,ensure_ascii=False))
