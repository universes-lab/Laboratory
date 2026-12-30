"""Independent checks for DS-C32: all power-cell vertices, continuous-clearance bounds, geometric filling.
Does not read or import Claude's check code. R=1."""
import json,itertools, numpy as np
from scipy.spatial import HalfspaceIntersection, ConvexHull, cKDTree
from scipy.special import ellipe
J=json.load(open('DS-C32_CLAUDE_A_COORDS.json'))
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
old=json.load(open('DS-C31_CLAUDE_A_COORDS.json'))
assert all(J['tori'][k]==old['tori'][k] for k in old['tori'])
assert all(J['rings'][k]==old['rings'][k] for k in old['rings'])
assert J['guests']==old['guests']
assert set(J['tori'])-set(old['tori'])=={'V1','V2','V3','V4','MV'}
print('all 75 old tori/rings and both guests unchanged; 5 new latchers')
# cusp positions from independent samples
cnt=[]
for k,c in zip(names,A):
    hits={q for q,(P,e,_) in samples.items() if np.linalg.norm(P-c,axis=1).min()<e+1e-8}
    assert hits==set(J['cusps'][k]), (k,hits,J['cusps'][k])
    cnt.append(len(hits))
print('cusp occupancy 1/2/3/4:',[cnt.count(i) for i in range(1,5)])
for mode in ('foam_control','foam'):
 F=J[mode]; W=np.array(F['sites']); L=F['box_side']; center=np.array(F['box_center']); occ=F['occupied']; size=len(W)
 s=W[:,:3]-center; w=W[:,3]; shifts=np.array(list(itertools.product((-1,0,1),repeat=3)))*L
 im=(s[None]+shifts[:,None]).reshape(-1,3); wi=np.tile(w,27); ids=np.tile(np.arange(size),27)
 VOLS=[]; maxviolation=-1e9; poredata={}; keep=F['pore_cells']; node_count=75 if mode=='foam_control' else 80
 selected=range(node_count)
 for i in range(size):
    d=im-s[i]; l=np.linalg.norm(d,axis=1); j=np.flatnonzero(l>1e-10); d=d[j]; l=l[j]
    U=d/l[:,None]; H=(l*l+w[i]-wi[j])/(2*l); use=l<6.2
    pts=HalfspaceIntersection(np.c_[U[use],-H[use]],np.zeros(3)).intersections
    vals=pts@U.T-H; maxviolation=max(maxviolation,vals.max())
    assert vals.max()<1e-8
    VOLS.append(ConvexHull(pts).volume)
    if i in keep:
        on=np.abs(vals)<1e-8; active=np.flatnonzero(on.sum(0)>=3)
        poredata[i]=(s[i]+center,pts,U[active],H[active],ids[j[active]],on[:,active])
 print(mode,'all cells:',size,'volume min/max',min(VOLS),max(VOLS),'total error',sum(VOLS)-L**3,'max vertex violation vs all periodic sites',maxviolation)
 assert np.ptp(VOLS)<1e-6 and abs(sum(VOLS)-L**3)<1e-6
 # Independent all-solid clearance and actual connected components of unaddressed faces.
 rooms={}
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
    rooms[i]=groups
    print('cell',i,'faces',len(H),'tor/ring/guest separation',torsep,ringsep,gsep,'window groups',groups)
 # analytic whole-path membership: squared-distance differences linear on segment.
 # Partition exactly by pairwise crossings of the three allowed-site affine powers.
 p=np.array(J['way'])-center
 k=np.array(keep)+13*size; other=np.setdiff1d(np.arange(len(im)),k)
 aff=lambda x:((x-im)**2).sum(1)-wi
 mg=1e9; seq=[]
 for x,y in zip(p,p[1:]):
    a=aff(x);b=aff(y); roots=[0.,1.]
    for i,j in itertools.combinations(k,2):
        df0=a[i]-a[j];df1=b[i]-b[j]
        if df0*df1<0:roots.append(df0/(df0-df1))
    roots=sorted(roots)
    for t in roots:
        q=a+(b-a)*t; mg=min(mg,q[other].min()-q[k].min())
    for lo,hi in zip(roots,roots[1:]):
        q=a+(b-a)*(lo+hi)/2
        cell=int(ids[k[q[k].argmin()]])
        if not seq or seq[-1]!=cell:seq.append(cell)
 print('exact piecewise-linear power comparison; path cells',seq,'min power gap',mg)
 assert seq==[keep[0],keep[2],keep[1]] and mg>0
 mid=keep[2]; left,right=keep[:2]; print('middle windows count',len(rooms[mid]),'left,right',left,right)
 assert len(rooms[mid])==(1 if mode=='foam_control' else 2)
 if mode=='foam': assert any(left in q and right not in q for q in rooms[mid]) and any(right in q and left not in q for q in rooms[mid])
 # Exact neighbour faces, no prescribed site connectivity inferred just from center distance.
 c,V,U,H,ids0,on=poredata[mid]
 for n0 in (left,right):
    iz=np.flatnonzero(ids0==n0); assert len(iz)==1
    j=iz[0]; pts=V[on[:,j]]; e=np.cross(U[j],[.31,.52,.79]);e/=np.linalg.norm(e);g=np.cross(U[j],e)
    area=ConvexHull(np.c_[pts@e,pts@g]).volume
    print('middle common face',n0,area)
print('whole assembly path lower bound:',path_bound(np.array(J['way'])))
assert path_bound(np.array(J['way']))>1
# Guaranteed bilateral escape, independent use of all tori/rings and guests and Lipschitz bound.
for x in J['exits']:
 p=np.array(x['path']); low=path_bound(p); u=p[-1]-p[-2];u/=np.linalg.norm(u)
 need=max(0,np.max((np.vstack([A,guest])-p[-1])@u)+4)
 ray=np.vstack([p[-1],p[-1]+need*u])
 rb=path_bound(ray)
 print('outlet',x['name'],'min clearance',low,'ray clearance',rb)
 assert min(low,rb)>1
print('DONE')
