"""《从江岸到东园》. Original 36-bar instrumental miniature, 80 bpm, 48 kHz stereo.
Plays individual CC0 notes from VSCO 2 CE. The recorded performances/films used
as visual reference supply no part of this soundtrack.
"""
import numpy as np,soundfile as sf
from scipy import signal
import random,re,math,functools,json
from pathlib import Path
DIR=Path(__file__).resolve().parents[1]
A=DIR/'assets/audio'
SR=48000;B=.75;DUR=108
rng=random.Random(871)
gen=np.random.default_rng(182)
out=np.zeros((DUR*SR,2),dtype='f')
notes={}
for f in A.glob('*.wav'):
    name=f.stem
    k=re.search(r'_([A-G])(#?)([0-7])',name)
    typ=next((code for pre,code in [('UR1','p' if '_pp_' in name else 'strong'),('KSHarp','harp'),('susvib','vc'),('ViolaEns','va'),('VlnEns','vn'),('LDFlute','fl'),('glock','gl'),('Violas_spic','sp'),('bdrum2','dr'),('bdrum3','bd')] if name.startswith(pre)),None)
    if not typ:continue
    note=12*(int(k[3])+1)+dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)[k[1]]+(k[2]=='#')+(12 if typ in ('vc','va','vn','fl','gl','sp') else 0) if k else 0
    notes.setdefault(typ,{})[note]=f
@functools.lru_cache(13)
def load(f):
    t,fs=sf.read(f,dtype='float32',frames=461000,always_2d=True)
    if t.shape[1]==1:t=np.repeat(t,2,1)
    q=t.mean(axis=1);high=np.max(abs(q));onset=np.flatnonzero(abs(q)>high*.016)
    start=max(0,onset[0]-int(fs*.012)) if len(onset) else 0
    return t[start:,:2],fs
def filt(x,freq,mode='lowpass',order=2):
    return signal.sosfilt(signal.butter(order,freq,btype=mode,output='sos',fs=SR).astype('f'),x,axis=0)
def layer(code,t,n,dur,gain,pan=0.,start=0.,at=.004,rel=.43,cut=None):
    if gain<=0:return
    key=min(notes[code],key=lambda a:abs(a-n));a,fs=load(notes[code][key])
    k=fs/SR*2**((n-key)/12)
    count=int(min((len(a)-start*fs-2)/k,(dur+rel)*SR))
    if count<1:return
    tt=np.arange(count,dtype='f')*k+start*fs
    i=tt.astype(np.int32);frac=(tt-i).astype('f')[:,None]
    y=a[i]+(a[i+1]-a[i])*frac
    if cut:y=filt(y,cut)
    skip=int(max(0.,-t)*SR);pos=max(0,int(t*SR))
    if pos>=len(out):return
    stp=int(SR*.07)
    z=y[:len(y)//stp*stp] if len(y)>=stp else y
    rms=np.max(np.sqrt(np.mean(z.reshape(-1,min(len(z),stp),2)**2,axis=(1,2))))
    y*=gain/max(.00073,rms)
    y[:,0]*=math.sqrt(1.-pan);y[:,1]*=math.sqrt(1.+pan)
    na=min(len(y),int(at*SR));nr=min(len(y),int(rel*SR))
    if na:y[:na]*=np.linspace(0,1,na,dtype='f')[:,None]**1.5
    if nr:y[-nr:]*=(.5+.5*np.cos(np.linspace(0,np.pi,nr,dtype='f')))[:,None]
    y=y[skip:skip+len(out)-pos];out[pos:pos+len(y)]+=y
def play(code,t,n,dur,v=1.,pan=0):
    off=rng.uniform(-.012,.012)
    t+=off;v*=rng.uniform(.933,1.053)
    if code in ('p','strong'):layer(code,t,n,dur,.069*v,pan+max(-.25,min(.25,(n-61)/81)),at=.0035,rel=1.02,cut=5700 if code=='p' else 6100)
    if code=='harp':layer(code,t,n,dur,.038*v,.235+pan,at=.003,rel=.91,cut=6460)
    if code=='gl':layer(code,t,n,dur,.013*v,-.198+pan,at=.023,rel=1.72,cut=5280)
    if code=='sp':layer(code,t-.039,n,dur,.022*v,pan-.243,at=.023,rel=.214,cut=4200)
    if code=='fl':layer(code,t-.11,n,dur+.12,.039*v,.151+pan,at=.19,rel=.261,cut=4840)
    if code in ('vn','va','vc'):
        pan0,vol,attack={'vn':(-.24,.016,.46),'va':(.127,.018,.49),'vc':(.312,.028,.36)}[code]
        layer(code,t-.28,n,dur+.06,vol*v,pan+pan0,start=rng.uniform(.0,.24),at=attack,rel=.69,cut=4600 if code=='vn' else 3218)
    if code in ('dr','bd'):layer(code,t-.015,n,dur,.035*v,pan,at=.014,rel=.83,cut=1200)
H={
'D':(38,[45,50,54,57,62,66,69]),'D9':(38,[45,50,54,61,64,66,69]),
'Bm':(35,[42,47,50,54,57,62,66]),'G':(31,[43,50,54,59,62,66,69]),'G6':(31,[43,50,55,59,62,64,69]),
'A':(33,[45,52,57,61,64,69,73]),'As':(33,[45,52,57,62,64,69,71]),
'F':(30,[42,45,50,57,62,66,69]),'F7':(30,[42,49,52,57,61,64,69]),
'E':(40,[47,52,55,59,62,66,71]),'Gd':(38,[45,50,55,59,62,67,71]),'Ad':(37,[45,52,57,61,64,69,73]),
'B9':(35,[47,50,54,57,61,66,71]),'Am':(33,[45,50,54,59,62,66,69])}
progress='D9 Gd Bm As D9 F G6 A Bm F7 G D9 E Bm G6 As B9 G D Ad Bm F7 G6 As G A Bm F G6 A D9 D'.split()
melody=[
 [(0,69,1.63),(2,66,1.1),(3.5,64,.5)],
 [(0,62,2.3),(2.5,64,.5),(3,66,1.3)],
 [(0,71,1.55),(1.5,69,.5),(2,66,1.13),(3,62,1.)],
 [(0,64,2.),(2.75,57,.45),(3.5,61,.5)],
 [(0,62,1.25),(1.5,66,.44),(2,69,1.29),(3.5,73,.48)],
 [(0,74,1.46),(1.5,73,.49),(2,69,.75),(3,66,.97)],
 [(0,71,1.41),(1.5,69,.5),(2,67,.8),(3,64,.86)],
 [(0,61,1.38),(1.49,64,.42),(2,69,1.73)],
 [(0,66,.91),(1,69,.46),(1.5,71,1.42),(3,74,.84)],
 [(0,73,1.72),(2,69,1.45),(3.5,66,.46)],
 [(0,67,1.28),(1.5,69,.48),(2,71,1.21),(3.5,76,.49)],
 [(0,74,2.35),(2.5,73,.44),(3,69,1.1)],
 [(0,71,1.21),(1.5,74,.47),(2,76,1.67)],
 [(0,78,.98),(1,76,.9),(2,74,1.5)],
 [(0,71,1.45),(1.5,69,.37),(2,67,.94),(3,66,.82)],
 [(0,64,2.7),(3.5,69,.49)],
 [(0,71,.96),(1,74,.78),(2,78,1.3),(3.5,76,.46)],
 [(0,74,1.35),(1.5,71,.42),(2,69,1.69)],
 [(0,66,.92),(1,69,.49),(1.5,74,1.31),(3,69,.97)],
 [(0,73,1.74),(2,71,.89),(3,69,.88)],
 [(0,66,.68),(.75,69,.54),(1.5,71,.84),(2.5,74,.51),(3,78,1.11)],
 [(0,76,1.36),(1.5,73,.43),(2,69,1.46),(3.5,66,.36)],
 [(0,67,.89),(1,71,.59),(2,74,1.2),(3.5,76,.5)],
 [(0,76,1.38),(1.5,74,.46),(2,73,1.38),(3.5,69,.48)],
 [(0,71,1.51),(2,67,.75),(3,69,.81)],
 [(0,73,2.),(2.5,76,.39),(3,81,1.17)],
 [(0,78,1.42),(1.5,76,.5),(2,74,1.5),(3.5,69,.53)],
 [(0,66,2.12),(2,62,.89),(3,64,1.1)],
 [(0,67,1.39),(1.5,69,.51),(2,71,1.55)],
 [(0,69,1.18),(1.5,64,.48),(2,61,.92),(3,57,1)],
 [(0,62,2.015),(2.5,69,.51),(3,74,2.0)],
 [(0,78,1.5),(1,81,1.69)]]
# Four bars of quieter countermelody carry us from the athletic fields across the ring road.
progress[24:24]=['D9','F7','G6','A']
melody[24:24]=[
    [(0,69,1.3),(1.5,66,.49),(2,64,.87),(3,62,.92)],
    [(0,61,1.67),(2,66,.75),(3,69,.97)],
    [(0,71,.87),(1,74,1.32),(2.5,71,.43),(3,69,.91)],
    [(0,64,1.39),(1.5,66,.42),(2,69,1.59)]]
for bar,key in enumerate(progress):
    i=bar if bar<24 else bar-4 if bar>=28 else (12,13,14,15)[bar-24]
    root,vo=H[key];t=.27+3*bar
    heat=min(1.,max(0.,(i-1)/6))*(1-.70*max(0,i-27)/4)
    motion=1 if 16<=i<24 else 0
    # Intro motif, lyrical wind answer, development and return.
    for j,(bt,n,lenb) in enumerate(melody[bar]):
        tt=t+B*bt
        emph=.86 if j==0 else .67 if bt%1==0 else .52
        if i<4:emph*=.75
        if i==31:emph*=.49
        if 8<=i<16:
            play('fl',tt,n,lenb*B-.008,1.31*emph)
            if bt<.1 or bt==2:play('p',tt+.07,n-12,.71,emph*.52)
        else:
            play('strong' if motion else 'p',tt,n,lenb*B+.29,emph)
            if motion and j==0:play('harp',tt+.032,n+12,1.6,.7)
        if (not j and i in (0,4,7,8,12,16,18,21,24,26,30)) or (j==2 and i==30):
            play('gl',tt+.04,n+12,1.9,.64)
    if i==31:
        play('p',t,38,1.6,.43);play('p',t+.047,50,1.87,.4);play('harp',t+.093,66,1.5,.54);continue
    play('p',t,root,2.36,.52+.17*heat)
    pattern=([0,2,3,1,4,3,2],[1,2,3,4,1,2,4],[2,3,4,2,5,4,2],[0,2,4,5,3,2,4])[i%4]
    for j,num in enumerate(pattern):
        if i<4 and j not in (0,2,3,5):continue
        if i in (15,29,30) and j>3:continue
        if j in (2,4,6) and i%4==3 and i<15:continue
        when=t+B*(j+1)*.5
        play('harp' if i in range(8,16) or j in (3,6) else 'p',when,vo[num],1.07,.29+.09*(j%3==0)+.09*heat)
    if i in (3,7,11,15,19,23,29):
        for j in range(6):
            play('harp',t+2.184+j*.119,vo[j+1],.96,.415+.044*j)
    if i>=2:
        play('vc',t,root+12 if root<33 else root,2.72,.42+.42*heat)
        play('va',t,vo[2],2.78,.34+.49*heat)
        play('vn',t+.02,vo[4],2.81,.23+.55*heat)
        if i>=6:play('vn',t+.078,vo[3]+12,2.62,.42*heat,.18)
    if 12<=i<27:
        for j,idx in enumerate(([1,2,3,2,1,3,2,4] if i%2==0 else [1,2,4,3,2,1,3,4])):
            if not motion and j%2:continue
            play('sp',t+B*.5*j,vo[idx],.21,.54 if motion else .322)
    if i in (4,8,12,16,18,20,22,24,26,30):play('bd',t,-1,1.64,.47+.19*motion)
    if motion:
        play('dr',t+.021,0,.58,.64);play('dr',t+1.51,0,.54,.41)
        if i%2==1:play('dr',t+2.623,3,.42,.38)
    if i in (16,20,24,28):
        play('vn',t,vo[4]+12,1.48,.48);play('vn',t+1.49,vo[5]+12,1.42,.421)
load.cache_clear()
# Short, stereo early reflections and a diffused two-second tail.
out=filt(out,32,'highpass')
for j in range(2):
    t=np.arange(round(2.78*SR),dtype='f')/SR
    ir=gen.normal(0,1,len(t)).astype('f')*np.exp(-3.35*t)
    ir[:1260]=0;ir=filt(ir,5250);ir=filt(ir,130,'highpass');ir*=.274/np.linalg.norm(ir)
    for dt,v in [(.018,.065),(.038,.071),(.071,.085),(.093,.068),(.167,.043)]:ir[int((dt+.003*j)*SR)]+=v
    wet=signal.oaconvolve(out[:,j]*.75+out[:,1-j]*.25,ir)[:len(out)]
    out[:,j]+=wet
    del wet
# Very quiet campus air and distant, synthesized calls, most audible during the opening/close.
for j in range(2):
    air=gen.normal(0,.006,(SR*DUR,)).astype('f')
    air=filt(filt(air,3300),345,'highpass')
    out[:,j]+=air
    del air
def chirp(t,f,change,sec,v,side):
    tm=np.arange(round(sec*SR),dtype='f')/SR
    freq=f+change*(tm/sec)+np.sin(37*tm)*87.+315.*np.sin(np.pi*tm/sec)
    q=np.cumsum(freq)*2*np.pi/SR
    snd=(np.sin(q)+.137*np.sin(q*2))*(np.sin(np.pi*tm/sec)**2)
    i=int(t*SR);out[i:i+len(snd),side]+=v*snd;out[i+384:i+384+len(snd),1-side]+=.50*v*snd
for t,side in [(.22,0),(.83,1),(7.13,0),(20.7,1),(36.6,0),(50.31,1),(57.46,1),(69.19,1),(80.47,0),(96.17,0),(104.83,1),(106.23,0)]:
    for k in range(3):chirp(t+k*.188,1995+43*k,[-650,441,-885][k],.128+.028*k,.009 if t<1 or t>102 else .004,side)
out[:int(.58*SR)]*=np.linspace(0,1,int(.58*SR),dtype='f')[:,None]
out[-int(2.15*SR):]*=np.linspace(1,0,int(2.15*SR),dtype='f')[:,None]**1.36
out*=.92/np.max(abs(out));out[:]=np.tanh(out*1.26)
sf.write(DIR/'build/score.wav',out,SR,subtype='PCM_24')
print('score seconds',len(out)/SR,'true sample peak',abs(out).max(),flush=True)
