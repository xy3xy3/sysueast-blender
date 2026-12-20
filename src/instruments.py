"""Fetch the small subset of the CC0 VSCO 2 CE library used to perform the original score."""
import os,requests,sys,time,json,urllib.parse,concurrent.futures,re
from pathlib import Path
BASE=Path(__file__).resolve().parent.parent
target=BASE/'assets/audio'
def download(pair):
    rel,size=pair
    name=rel.split('/')[-1]
    dest=target/name
    if dest.exists() and dest.stat().st_size==size:return
    for trial in range(4):
        try:
            url='https://raw.githubusercontent.com/sgossner/VSCO-2-CE/master/'+urllib.parse.quote(rel,safe='/')
            r=requests.get(url,timeout=50)
            if r.status_code==200 and len(r.content)==size:
                dest.write_bytes(r.content);print('OK',name,len(r.content),flush=True);return
        except Exception:pass
    print('missing',name,flush=True)
def select():
    fi=BASE/'build/vsco.json'
    if not fi.exists():fi.write_bytes(requests.get('https://api.github.com/repos/sgossner/VSCO-2-CE/git/trees/master?recursive=1',timeout=45).content)
    mask=['UR1_[CG][1-6]_pp_RR1','UR1_[CG][2-5]_mf_RR1','KSHarp_[ACDEG][2345]_mf',
        'ViolaEns_susvib_[ACDEG][234]_v1_1','susvib_[ACDEG][123]_v1_1','VlnEns_susVib_[ACDEG][234]_v1',
        'LDFlute_susNV_[ACE][34]_v1_1','glock_medium_[CG][45]','Violas_spic_[ACDEG][234]_v1_rr1',
        'bdrum2_pp_1','bdrum3_p_1','susCym_roll_pp_1']
    files=[]
    for f in json.load(open(fi))['tree']:
        rel=f['path'];name=rel.split('/')[-1]
        if name.endswith('.wav') and any(re.fullmatch(k,name[:-4]) for k in mask):files.append((rel,f['size']))
    (target/'catalog.json').write_text(json.dumps(files,ensure_ascii=False,indent=1))
    return files
if __name__=='__main__':
    pairs=select()
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:list(ex.map(download,pairs))
