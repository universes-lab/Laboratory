"""Independent checks of DS-C34: rebuild cells and identify windows (no Claude code). R=1."""
from pathlib import Path
# Unchanged independent primitive parameterizations and Lipschitz bound from DS-C32.
import json,itertools, numpy as np
from scipy.spatial import HalfspaceIntersection, ConvexHull, cKDTree
from scipy.special import ellipe
J=json.load(open('DS-C34_CLAUDE_A_COORDS.json'))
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

old=json.load(open('DS-C33_CLAUDE_A_COORDS.json'))
assert all(J[k][n]==r for k in ('tori','rings') for n,r in old[k].items())
assert J['guests']==old['guests'] and J['pores'][:4]==old['pores'] and J['way']==old['way'] and J['branch']==old['branch']
print('all 86 predecessors, both guests and old geometry exactly preserved')
cnt=[]
for k,c in zip(names,A):
    hits={q for q,(P,e,_) in samples.items() if np.linalg.norm(P-c,axis=1).min()<e+1e-8}
    assert hits==set(J['cusps'][k]), (k,hits,J['cusps'][k]); cnt.append(len(hits))
print('cusp occupancy 1/2/3/4:',[cnt.count(i) for i in range(1,5)])
assert [cnt.count(i) for i in range(1,5)]==[9,64,19,0]
def cycle_rank(data):
    n=len(data['tori']); ed=[(k,t) for k,r in data['rings'].items() for t in r['threads'] if k!=t]; p={k:k for k in data['tori']}
    def root(k):
        while p[k]!=k:k=p[k]
        return k
    for a,b in ed:p[root(a)]=root(b)
    return len(ed)-n+len({root(k) for k in p})
print('cycle ranks',cycle_rank(old),cycle_rank(J)); assert (cycle_rank(old),cycle_rank(J))==(12,13)
for key in ('way','branch','link','up','down','back'):
    l=path_bound(np.array(J[key])); print('continuous path',key,'lower bound',l); assert l>1
for d in J['exits']:
    l=path_bound(np.array(d['path'])); print('exit',d['name'],l); assert l>1
print('old exit only at polyline vertices (not passage test)',clearance(np.array(J['exit_replaced']['path'])).min())
# Independently reconstruct periodic power cells from all 27 image blocks.
for mode in ('foam_control','foam'):
 F=J[mode]; W=np.array(F['sites']); L=F['box_side']; center=np.array(F['box_center']); occ=F['occupied']; size=len(W)
 s=W[:,:3]-center; w=W[:,3]; shifts=np.array(list(itertools.product((-1,0,1),repeat=3)))*L
 im=(s[None]+shifts[:,None]).reshape(-1,3); wi=np.tile(w,27); ids=np.tile(np.arange(size),27)
 VOLS=[]; data={}; keep=F['pore_cells']; node_count=86 if mode=='foam_control' else 92
 for i in range(size):
    d=im-s[i]; l=np.linalg.norm(d,axis=1); j=np.flatnonzero(l>1e-10); d=d[j]; l=l[j]
    U=d/l[:,None]; H=(l*l+w[i]-wi[j])/(2*l); use=l<6.2
    pts=HalfspaceIntersection(np.c_[U[use],-H[use]],np.zeros(3)).intersections
    vals=pts@U.T-H; assert vals.max()<1e-8
    VOLS.append(ConvexHull(pts).volume)
    on=np.abs(vals)<1e-8; active=np.flatnonzero(on.sum(0)>=3)
    data[i]=(s[i]+center,pts,U[active],H[active],ids[j[active]],on[:,active])
 print(mode,'cell volumes',min(VOLS),max(VOLS),'total error',sum(VOLS)-L**3)
 assert np.ptp(VOLS)<1e-6 and abs(sum(VOLS)-L**3)<1e-6
 def sep(i):
    c,V,U,H,ix,on=data[i]; ta=A[:node_count];tt=T[:node_count]
    torsep=((ta-c)@U.T-H-.5-.5*np.sqrt(np.maximum(0,1-(tt@U.T)**2))).max(1).min()
    ringsep=min(((P-c)@U.T-H).max(1).min()-e for k,(P,e,_) in samples.items() if k in names[:node_count])
    gsep=((guest-c)@U.T-H-1).max(1).min()
    return min(torsep,ringsep,gsep)
 for i in keep:
    c,V,U,H,ix,on=data[i]
    active=set(np.flatnonzero(ix>=len(occ))); groups=[]
    while active:
       connected={active.pop()}
       while True:
          new={k for k in active if any(np.sum(on[:,k]&on[:,j])>=2 for j in connected)}
          if not new:break
          active-=new; connected|=new
       groups.append(sorted(map(int,ix[list(connected)])))
    st=sep(i); assert st>0
    print('cell',i,'min sep',st,'windows',groups)
    if i==keep[4]:
       assert len(groups)==(2 if mode=='foam_control' else 3)
       dest=[set(g)&{keep[1],keep[5],keep[6]} for g in groups]
       assert sum(map(len,dest))==3
       assert sorted(map(len,dest))==([1,2] if mode=='foam_control' else [1,1,1])
    if i==keep[2]:assert len(groups)==3
    if mode=='foam' and i==keep[1]:assert len(groups)==2 and any(set(g)=={keep[4]} for g in groups)
 if mode=='foam':
    nbr=set(int(q) for i in keep for q in data[i][4] if q>=len(occ))-set(keep)
    vals=[sep(i) for i in nbr]; print('window neighbors',len(nbr),'lowest separation',min(vals));assert len(nbr)==26 and min(vals)>0
    # Actual power-cell path: independently determine every crossing along the link by linear interpolation of differences.
    P=np.array(J['link']); ss=np.linspace(0,1,10001); xx=P[0]+ss[:,None]*(P[1]-P[0]); sites=im+center
    win=[]
    for q in np.array_split(xx,50):
        dist=((q[:,None]-sites[None])**2).sum(2)-wi
        win.extend(ids[dist.argmin(1)])
    seq=[int(q) for q in win if not False]
    seq=[q for i,q in enumerate(seq) if i==0 or q!=seq[i-1]]
    print('power cells along shared link',seq);assert seq==[keep[1],keep[4]]
c={p['name']:np.array(p['site']) for p in J['pores']}
for node,nbr in [('узел',('пора 1','пора 2','третье плечо')),('второй узел',('пора 2','верхнее плечо','нижнее плечо'))]:
    u=np.array([c[k]-c[node] for k in nbr]);u/=np.linalg.norm(u,axis=1)[:,None]
    print(node,'det',np.linalg.det(u),'singular values',np.linalg.svd(u,compute_uv=False))
    assert np.linalg.matrix_rank(u)==3
