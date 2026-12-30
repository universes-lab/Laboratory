"""Independent checks for DS-B18 drawing geometry. Data only, no dynamics."""
import json,itertools
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
d=Path(__file__).parent
b=json.loads((d/'DS-B18_CLAUDE_B_DATA.json').read_text())
src=d/'DS-C30_CLAUDE_A_COORDS.json'
if not src.exists(): src=d.parent/'ds-c30'/src.name
c=json.loads(src.read_text())
assert all(b['source'][k]==c[k] for k in ('tori','rings','cusps','guests','contour'))
print('Exact source fields: 62 tori, 62 rings, 2 guests, casps, contour')
f=c['foam']; S=np.asarray(f['sites']); L=f['box_side']; X=np.concatenate([S[:,:3]+L*np.array(sh) for sh in itertools.product((-1,0,1),repeat=3)]); W=np.tile(S[:,3],27)
cells=b['foam']['cells']; dif=0.; volumes=[]; areaerr=0.; nf=0
for i,cell in enumerate(cells):
    v=np.asarray(cell['v']); q=((v[:,None]-X[None])**2).sum(2)-W; own=((v-S[i,:3])**2).sum(1)-S[i,3]; dif=max(dif,(own-q.min(1)).max()); volumes.append(ConvexHull(v).volume)
    for j,inds,area in cell['f']:
        p=v[inds]; a=np.linalg.norm(np.cross(p,np.roll(p,-1,axis=0)).sum(0))/2; areaerr=max(areaerr,abs(a-area)); nf+=1
print('128 convex hulls: volume min/max',min(volumes),max(volumes),'sum vs cube',sum(volumes)-L**3)
print('All vertices tested against all 3456 periodic sites; worst excess R^2',dif)
print('Face areas',nf,'max error R^2',areaerr)
assert dif<2e-6 and np.ptp(volumes)<2e-6 and areaerr<6e-6
# independent rejected ellipse sampling; run all nearest site tests not just B1 prime
r=b['reject']; R=r['rings'][r['ring']]; N=100000; t=np.arange(N)*2*np.pi/N; p=np.asarray(R['C'])+R['p']*np.cos(t)[:,None]*R['u']+R['q']*np.sin(t)[:,None]*R['W']; keys=list(r['tori']); A=np.asarray([r['tori'][n]['A'] for n in keys]); ix=keys.index(r['cell']); q=((p[:,None]-A[None])**2).sum(2); allowed=[keys.index(n) for n in R['threads']]; inside=q.argmin(1)==ix; ds=np.linalg.norm(np.roll(p,-1,axis=0)-p,axis=1)
ax=np.array(r['tori'][r['cell']]['T']); delta=p-A[ix]; z=delta@ax; gap=np.hypot(np.sqrt(np.maximum(0,(delta*delta).sum(1)-z*z))-.5,z).min()-.5
print('Rejected arc length / fraction',ds[inside].sum(),ds[inside].sum()/ds.sum(),'nearest allowed difference', (q[:,ix]-q[:,allowed].min(1)).min(),'tor gap',gap)
assert .14<ds[inside].sum()/ds.sum()<.15 and gap>.25
print('PASS: rejected address entry is not tor penetration in this pose.')
