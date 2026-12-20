"""Analytic checks against crown envelopes, buildings and the river."""
from ground import site,height
from meshkit import *
from sequence import SHOTS,sample
from scipy.spatial import cKDTree
data=site()
inst=np.load(OUT/'grove/placements.inst')
pts=[]
for k,a in inst.items():
    if not k.startswith(('华南','大王椰')):continue
    for x,y,z,rx,ry,az,u,v,w in a:
        H=z+(11.77 if k[0]=='华' else 13.9)*w
        pts.append([x,y,H*.74,5.43*(u+v)*.5,H*.6])
pts=np.array(pts);tree=cKDTree(pts[:,:2]);nearby=[]
B=data['real']
for s in SHOTS:
    issues=[]
    for t in np.linspace(0,1,25):
        e,q,lens=sample(s,t);E=np.array(e);T=np.array(q)
        if e[2]>52:continue
        for idx,p in B.items():
            if p.distance(Point(*e[:2]))<1.6:issues.append(('building',idx))
        near=tree.query_ball_point(e[:2],12)
        for i in near:
            x,y,z,w,h=pts[i]
            if np.linalg.norm((E-pts[i,:3])/np.array((w,w,h)))<1.3:
                issues.append(('crown',i,round(x,2),round(y,2)))
        for dist in range(3,31,4):
            off=E+unit(T-E)*dist
            near=tree.query_ball_point(off[:2],9)
            for i in near:
                x,y,z,w,h=pts[i]
                if np.linalg.norm((off-pts[i,:3])/np.array((w,w,h)))<1.11:
                    issues.append(('aim',i,round(x,2),round(y,2)))
    print(s['number'],s['name'],round(np.linalg.norm(np.array(s['e1'])-np.array(s['e0']))/((s['end']-s['start'])/24),1),'m/s',str(list(dict.fromkeys(issues)))[:248])
