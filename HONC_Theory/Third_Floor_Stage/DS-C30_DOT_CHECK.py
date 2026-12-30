"""Independent static controls on C30 published coordinates. No dynamics."""
import json, itertools, numpy as np
from pathlib import Path
from scipy.spatial import cKDTree
j=json.loads(Path(__file__).with_name('DS-C30_CLAUDE_A_COORDS.json').read_text())
A={n:np.array(t['A']) for n,t in j['tori'].items()}
T={n:np.array(t['T']) for n,t in j['tori'].items()}
S=.55
G=2*np.pi*(1-S)/(3*np.sqrt(3))
def points(r,N=14400):
    if r['kind']=='ellipse':
        t=np.arange(N)*2*np.pi/N
        return np.array(r['C'])+r['p']*np.cos(t)[:,None]*r['u']+r['q']*np.sin(t)[:,None]*r['W']
    # rounded triangle from exact arc/segment endpoints; independently sample each.
    out=[]
    for k in range(3):
        angle=2*np.pi*k/3
        v=np.array([np.cos(angle),np.sin(angle)])
        p=np.linspace(angle-np.pi/3,angle+np.pi/3,N//6,endpoint=False)
        out.extend(G*v+S*np.c_[np.cos(p),np.sin(p)])
        ep=G*v+S*np.array([np.cos(angle+np.pi/3),np.sin(angle+np.pi/3)])
        v2=np.array([np.cos(angle+2*np.pi/3),np.sin(angle+2*np.pi/3)])
        start=G*v2+S*np.array([np.cos(angle+np.pi/3),np.sin(angle+np.pi/3)])
        out.extend(ep+(start-ep)*np.linspace(0,1,N//6,endpoint=False)[:,None])
    out=np.asarray(out)
    return np.array(r['O'])+out[:,0,None]*r['ex']+out[:,1,None]*r['ey']
P={n:points(r) for n,r in j['rings'].items()}
def tdist(p,n):
    x=p-A[n];z=x@T[n]
    return np.hypot(np.sqrt(np.maximum(0,(x*x).sum(axis=-1)-z*z))-.5,z)
def core(n,N=7200):
    t=T[n]; v=np.cross(t,[.3,.52,.7]);v/=np.linalg.norm(v);w=np.cross(t,v); ph=np.arange(N)*2*np.pi/N
    return A[n]+.5*(np.cos(ph)[:,None]*v+np.sin(ph)[:,None]*w)
# Include every close tor pair, not excluding intended attachment.
ans=[]
for a,b in itertools.combinations(A,2):
    if np.linalg.norm(A[a]-A[b])<2.1:
        ans.append((min(tdist(core(a),b).min(),tdist(core(b),a).min())-1,a,b))
print('All close tor pairs (sampled, including intended junctions):',len(ans),'minimum',min(ans))
print('Negative below 1e-6:',[g for g in ans if g[0]<-1e-6])
print('All guest sphere clearances (tor then ring):')
for n,g in j['guests'].items():
    g=np.array(g)
    a=min((tdist(g,k)-1.5,k) for k in A)
    b=min(((np.linalg.norm(p-g,axis=1)-1).min(),k) for k,p in P.items())
    print(n,a,b)
# Full periodic point power assignment along bridge; equal arc length sampling weights.
foam=j['foam']; s=np.asarray(foam['sites']); L=foam['box_side']; X=np.concatenate([s[:,:3]+L*np.array(sh) for sh in itertools.product((-1,0,1),repeat=3)]); w=np.tile(s[:,3],27)
for n in ('B1','N',"N'"):
    p=P[n]; d=np.linalg.norm(np.roll(p,-1,axis=0)-p,axis=1); ix=[]
    for part in np.array_split(p,48):
        ix.extend(np.argmin(((part[:,None]-X[None])**2).sum(2)-w,axis=1))
    ix=np.asarray(ix)%len(s); counts={foam['occupied'][i] if i<8 else str(i):float(d[ix==i].sum()/d.sum()) for i in np.unique(ix)}
    print('address length shares',n,counts)
