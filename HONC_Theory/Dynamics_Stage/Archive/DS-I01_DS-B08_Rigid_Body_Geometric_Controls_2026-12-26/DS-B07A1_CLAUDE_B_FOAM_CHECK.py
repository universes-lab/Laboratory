# DS-B07-A1 · Claude_B · independent check of the Q3 foam partition (numpy/scipy), R = 1.
import json, math, numpy as np
from scipy.spatial import HalfspaceIntersection, ConvexHull
from scipy import ndimage
import runpy
G=runpy.run_path('/home/claude/ls/ds07/gen7.py', run_name='lib')   # reuses pose(), rigid(), r, q, L (prints its own summary)
rigid, r, q, L = G['rigid'], G['r'], G['q'], G['L']
LO=np.array([-4.,-2.5,-2.5]); HI=np.array([6.,2.5,2.5]); VWIN=250.0
s=20261226
def rnd():
    global s; s=(s*16807)%2147483647; return s/2147483647
seeds=[]; nx,ny,nz=5,3,3; dx,dy,dz=10/nx,5/ny,5/nz
for i in range(nx):
    for j in range(ny):
        for k in range(nz):
            seeds.append([LO[0]+(i+.5)*dx+(rnd()-.5)*.7*dx, LO[1]+(j+.5)*dy+(rnd()-.5)*.7*dy, LO[2]+(k+.5)*dz+(rnd()-.5)*.7*dz])
S=np.array(seeds)
# exact cell volumes: halfspace intersection (box + bisectors)
vols=[]
for i,si in enumerate(S):
    hs=[[-1,0,0,LO[0]],[1,0,0,-HI[0]],[0,-1,0,LO[1]],[0,1,0,-HI[1]],[0,0,-1,LO[2]],[0,0,1,-HI[2]]]
    for j,sj in enumerate(S):
        if j==i: continue
        n=sj-si; d=(sj@sj-si@si)/2; hs.append([*n,-d])
    h=HalfspaceIntersection(np.array(hs,float),si); vols.append(ConvexHull(h.intersections).volume)
assert abs(sum(vols)-VWIN)<1e-8
def Hdef(mode,hist,u,pol='mid'):
    R,t=rigid(u,hist)
    if mode=='P': return ('P',t,R@np.array([1.,0,0])+t)
    if mode=='A':
        c={'mid':0.5,'front':r-1,'back':2-r}[pol]; return ('A',R@np.array([c,0,0])+t)
    return ('B',R@np.array([0.5-L/2,0,0])+t,R@np.array([0.5+L/2,0,0])+t)
def inH(H,P):
    if H[0]=='P': return (np.linalg.norm(P-H[1],axis=-1)<1)|(np.linalg.norm(P-H[2],axis=-1)<1)
    if H[0]=='A': return np.linalg.norm(P-H[1],axis=-1)<r
    a,b=H[1],H[2]; ab=b-a; tt=np.clip(((P-a)@ab)/(ab@ab),0,1); return np.linalg.norm(P-(a+tt[...,None]*ab),axis=-1)<q
hstep=0.0625
gx=[np.arange(LO[k]+hstep/2,HI[k],hstep) for k in range(3)]; X=np.stack(np.meshgrid(*gx,indexing='ij'),-1); dv=hstep**3
LAB=np.empty(X.shape[:3],dtype=np.int16)
for i0 in range(X.shape[0]):
    LAB[i0]=((X[i0][...,None,:]-S)**2).sum(-1).argmin(-1)
def analyse(H):
    m=inH(H,X); out=[]; comps=[]; tiny=[]
    for i in range(len(S)):
        cell=(LAB==i)&~m; out.append(float(cell.sum()*dv)); lab,nc=ndimage.label(cell); sz=np.bincount(lab.ravel())[1:]*dv if nc else np.array([]); comps.append(int((sz>=0.0156).sum())); tiny.append(int((sz<0.0156).sum()))
    return dict(vout=out,comps=comps,tiny=tiny,vH=float(m.sum()*dv),touched=int(sum(1 for i in range(len(S)) if out[i]<vols[i]-2*dv)),split=int(sum(c>1 for c in comps)),sumOut=float(sum(out)))
cases=[('P','OT',0),('P','OT',0.5),('P','OT',1),('P','OT',1.5),('P','OT',2),('P','TO',2),('A','OT',0),('A','OT',1),('B','OT',0),('B','OT',1)]
res=[]
VH={'P':9*math.pi/4,'A':16.0,'B':8*math.pi/3}
for mode,hist,u in cases:
    a=analyse(Hdef(mode,hist,u)); a.update(mode=mode,hist=hist,u=u,cover_err=a['sumOut']+VH[mode]-VWIN,vH_err=a['vH']-VH[mode]); res.append(a)
    print(mode,hist,u,'cover_err %.4f'%a['cover_err'],'touched',a['touched'],'split',a['split'],'comps',sum(a['comps']),'tiny',sum(a['tiny']))
base=analyse(('P',np.array([100.,100,100]),np.array([101.,100,100])))
out=dict(task='DS-B07-A1 Q3 foam independent check (Claude_B 2026-12-26)',window=[LO.tolist(),HI.tolist()],seeds=S.tolist(),cell_volumes=vols,grid_step=hstep,
         no_H=dict(maxdev=float(max(abs(a-b) for a,b in zip(base['vout'],vols))),split=base['split']),cases=res)
json.dump(out,open('/home/claude/ls/ds07/DS-B07A1_foam_check.json','w'))
print('sum vols',sum(vols),'no-H grid dev',out['no_H'])
