"""Human-readable progress of the two serial passes. No access to other process details."""
import sys,json,statistics,datetime,os
from pathlib import Path
from sequence import ROOT,SHOTS,TOTAL
from chunks import complete,ready
from guard import memory
frames=ROOT/'build/frames';temp=frames/'plates'
done={f for f in range(1,TOTAL+1) if complete(frames,f)}
raw={i for i in range(1,TOTAL+1) if i not in done and ready(temp,i)}
a,b,c,v,d=memory()
print(datetime.datetime.now().strftime('%F %T'), 'Frames',len(done),'plates awaiting post',len(raw),'out of',TOTAL, f'({100*(len(done)+len(raw))/TOTAL:.1f}%)','usable',round(a,2),'pressure',v,'swap',round(d,3))
def timings(f):
    if not f.exists():return []
    return [json.loads(line) for line in f.read_text().splitlines() if line.endswith('}')]
t1=timings(temp/'timing.jsonl');t2=timings(frames/'timing.jsonl')
if t1:print('Most recent',t1[-1]['frame'],t1[-1]['camera'],'Cycles',round(statistics.mean([t['secs'] for t in t1[-60:]]),2),'s per frame')
if t2:print('Last composite',t2[-1]['frame'],'in',t2[-1]['secs'])
if '--list' in sys.argv:
    for q in SHOTS:
        ids=set(range(q['start'],q['end']+1));a=len(ids & done);b=len(ids & raw)
        print(f"{q['number']:02d}  {q['name']}  {a} / {len(ids)}",f"+ {b} in post" if b else ('✓' if a==len(ids) else ''))
