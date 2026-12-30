"""Independent checks of DS-C33: rebuild cells and identify windows (no Claude code). R=1."""
from pathlib import Path
# Unchanged independent primitive parameterizations and Lipschitz bound from DS-C32.
import json,itertools, numpy as np
from scipy.spatial import HalfspaceIntersection, ConvexHull, cKDTree
from scipy.special import ellipe
J=json.load(open('DS-C33_CLAUDE_A_COORDS.json'))
A=np.array([v['A'] for v in J['tori'].values()])
T=np.array([v['T'] for v in J['tori'].values()]); T=T/np.linalg.norm(T,axis=1)[:,None]
names=list(J['tori']); R=J['rings']; n=len(A)
# Independently parameterize identical analytic primitives.
def sample(r,N=7200):
    if r['kind']=='ellipse':
        t=np.arange(N)*2*np.pi/N; p,q=r['p'],r['q']
        pts=np.array(r['C'])+p*np.cos(t)[:,None]*r['u']+q*np.sin(t)[:,None]*r['W']
        maxarc=2*np.pi*max(p,q)/N
        length=4*max(p,q)*ellipe(1-(min(p,q)/max(p,q))**2)
    else:
        s=.55; g=2*np.pi*(1-s)/(3*np.sqrt(3))
        m=N//6; t=np.arange(m)/m; pts=[]
        for i in range(3):
            phi=2*np.pi*i/3; a=phi-np.pi/3+t*2*np.pi/3
            pts.extend(g*np.array([np.cos(phi),np.sin(phi)])+s*np.c_[np.cos(a),np.sin(a)])
            k=phi+np.pi/3
            pts.extend(g*np.array([np.cos(phi),np.sin(phi)])+s*np.array([np.cos(k),np.sin(k)])+t[:,None]*np.sqrt(3)*g*np.array([-np.sin(k),np.cos(k)]))
        pts=np.array(r['O'])+np.array(pts)@np.array([r['ex'],r['ey']])
        maxarc=max(s*2*np.pi/3,np.sqrt(3)*g)/m
        length=2*np.pi*s+3*np.sqrt(3)*g
    return pts, maxarc/2, length
samples={k:sample(R[k]) for k in names}
assert max(abs(x[2]-2*np.pi) for x in samples.values())<1e-10
print('ring lengths verified:',n)
rings=np.vstack([s[0] for s in samples.values()]); eps=max(s[1] for s in samples.values())
tree=cKDTree(rings)
guest=np.array(list(J['guests'].values()))
def clearance(P):
    V=P[:,None]-A; z=np.einsum('ijk,jk->ij',V,T); rho=np.sqrt(np.maximum(0,(V*V).sum(2)-z*z))
    tor=(np.hypot(rho-.5,z)-.5).min(1)
    ring=tree.query(P)[0]-eps
    gst=np.linalg.norm(P[:,None]-guest,axis=2).min(1)-1
    return np.minimum.reduce([tor,ring,gst])
# sample each polyline with step <=.004R, Lipschitz bound includes arc discretization and all guests.
def path_bound(path,h=.004):
    P=np.vstack([x+(y-x)*np.linspace(0,1,int(np.ceil(np.linalg.norm(y-x)/h))+1)[:,None] for x,y in zip(path,path[1:])])
    return clearance(P).min()-h/2
old=json.load(open('DS-C32_CLAUDE_A_COORDS.json'))
for k in ('tori','rings'):
    assert all(J[k][n]==r for n,r in old[k].items())
assert J['guests']==old['guests']
print('all 80 old tori/rings and both guests unchanged')
cnt=[]
for k,c in zip(names,A):
    hits={q for q,(P,e,_) in samples.items() if np.linalg.norm(P-c,axis=1).min()<e+1e-8}
    assert hits==set(J['cusps'][k]), (k,hits,J['cusps'][k]); cnt.append(len(hits))
print('cusp occupancy 1/2/3/4:',[cnt.count(i) for i in range(1,5)])
for mode in ('foam_control','foam'):
 F=J[mode]; W=np.array(F['sites']); L=F['box_side']; center=np.array(F['box_center']); occ=F['occupied']; size=len(W)
 s=W[:,:3]-center; w=W[:,3]; shifts=np.array(list(itertools.product((-1,0,1),repeat=3)))*L
 im=(s[None]+shifts[:,None]).reshape(-1,3); wi=np.tile(w,27); ids=np.tile(np.arange(size),27)
 VOLS=[]; poredata={}; keep=F['pore_cells']; node_count=80 if mode=='foam_control' else 86
 for i in range(size):
    d=im-s[i]; l=np.linalg.norm(d,axis=1); j=np.flatnonzero(l>1e-10); d=d[j]; l=l[j]
    U=d/l[:,None]; H=(l*l+w[i]-wi[j])/(2*l); use=l<6.2
    pts=HalfspaceIntersection(np.c_[U[use],-H[use]],np.zeros(3)).intersections
    vals=pts@U.T-H; assert vals.max()<1e-8
    VOLS.append(ConvexHull(pts).volume)
    if i in keep:
        on=np.abs(vals)<1e-8; active=np.flatnonzero(on.sum(0)>=3)
        poredata[i]=(s[i]+center,pts,U[active],H[active],ids[j[active]],on[:,active])
 print(mode,'all cells:',size,'volume min/max',min(VOLS),max(VOLS),'total error',sum(VOLS)-L**3)
 assert np.ptp(VOLS)<1e-6 and abs(sum(VOLS)-L**3)<1e-6
 for i,(c,V,U,H,ids0,on) in poredata.items():
    ta=A[:node_count];tt=T[:node_count]
    torsep=((ta-c)@U.T-H-.5-.5*np.sqrt(np.maximum(0,1-(tt@U.T)**2))).max(1).min()
    ringsep=min(((P-c)@U.T-H).max(1).min()-e for k,(P,e,_) in samples.items() if k in names[:node_count])
    gsep=((guest-c)@U.T-H-1).max(1).min()
    assert min(torsep,ringsep,gsep)>0
    active=set(np.flatnonzero(ids0>=len(occ))); groups=[]
    while active:
        connected={active.pop()}
        while True:
            new={k for k in active if any(np.sum(on[:,k]&on[:,j])>=2 for j in connected)}
            if not new:break
            active-=new; connected|=new
        groups.append(sorted(map(int,ids0[list(connected)])))
    print('cell',i,'min sep',round(min(torsep,ringsep,gsep),8),'window groups',groups)
    if i==keep[2]:
        expected=2 if mode=='foam_control' else 3
        assert len(groups)==expected
        assert sum(len(set(g)&(set(keep)-{i})) for g in groups)==3
        if mode=='foam': assert all(len(set(g)&(set(keep)-{i}))==1 for g in groups)
print('old passage clearance >=',path_bound(np.array(J['way'])))
print('third arm clearance >=',path_bound(np.array(J['branch'])))
assert path_bound(np.array(J['way']))>1 and path_bound(np.array(J['branch']))>1
c=np.array([p['site'] for p in J['pores']]); u=c[[0,2,3]]-c[1]; norm=u/np.linalg.norm(u,axis=1)[:,None]
normal=np.cross(norm[0],norm[1]); normal/=np.linalg.norm(normal)
print('departure from prior plane degrees',np.degrees(np.arcsin(abs(norm[2]@normal))))
print('direction matrix determinant',np.linalg.det(norm))
print('direction singular values',np.linalg.svd(norm,compute_uv=False))
# A two-dimensional local node can in principle participate in a 3D graph: three edges in yz plane at B,
# three edges in xy plane at A, shared A-B along y. Only graph illustration, not HONC geometric embedding.
a=np.array([0.,0.,0.]); b=np.array([0.,1.,0.]); p=np.array([np.sqrt(3)/2,-.5,0.]); q=np.array([-np.sqrt(3)/2,-.5,0.]); r=np.array([0.,1.5,np.sqrt(3)/2]); t=np.array([0.,1.5,-np.sqrt(3)/2]);
assert np.linalg.matrix_rank([b-a,p-a,q-a])==2 and np.linalg.matrix_rank([a-b,r-b,t-b])==2
assert np.linalg.matrix_rank([b-a,p-a,r-a])==3
print('graph control: local ranks 2,2; global rank 3 (not a physical packing)')
