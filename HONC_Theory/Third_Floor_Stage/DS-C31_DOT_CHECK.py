"""Independent checks for DS-C31: all power-cell vertices, continuous-clearance bounds, geometric filling.
Does not read or import Claude's check code. R=1."""
import json,itertools, numpy as np
from scipy.spatial import HalfspaceIntersection, ConvexHull, cKDTree
from scipy.special import ellipe
J=json.load(open('DS-C31_CLAUDE_A_COORDS.json'))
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
F=J['foam']; W=np.array(F['sites']); L=F['box_side']; center=np.array(F['box_center']); occ=F['occupied']; size=len(W)
s=W[:,:3]-center; w=W[:,3]; shifts=np.array(list(itertools.product((-1,0,1),repeat=3)))*L
im=(s[None]+shifts[:,None]).reshape(-1,3); wi=np.tile(w,27); ids=np.tile(np.arange(size),27)
VOLS=[]; maxviolation=-1e9; poredata={}
for i in range(size):
    d=im-s[i]; l=np.linalg.norm(d,axis=1); keep=(l>1e-10); j=np.flatnonzero(keep); d=d[j]; l=l[j]
    U=d/l[:,None]; H=(l*l+w[i]-wi[j])/(2*l)
    use=l<6.2
    pts=HalfspaceIntersection(np.c_[U[use],-H[use]],np.zeros(3)).intersections
    vals=pts@U.T-H; maxviolation=max(maxviolation,vals.max())
    assert vals.max()<1e-8
    VOLS.append(ConvexHull(pts).volume)
    if i in F['pore_cells']:
        on=np.abs(vals)<1e-8; active=np.flatnonzero(on.sum(0)>=3)
        poredata[i]=(s[i]+center,pts,U[active],H[active],ids[j[active]],on[:,active])
print('all cells:',size,'volume min/max',min(VOLS),max(VOLS),'total error',sum(VOLS)-L**3,'max vertex violation vs every periodic site',maxviolation)
assert np.ptp(VOLS)<1e-6 and abs(sum(VOLS)-L**3)<1e-6
for k,(i,z) in enumerate(zip(F['pore_cells'],J['pores']),1):
    c,V,U,H,ids0,on=poredata[i]
    # exact separation: convex cell lies behind each face; tor support is analytic.
    torsep=((A-c)@U.T-H-.5-.5*np.sqrt(np.maximum(0,1-(T@U.T)**2))).max(1).min()
    ringsep=min(((P-c)@U.T-H).max(1).min()-e for P,e,_ in samples.values())
    gsep= ((guest-c)@U.T-H-1).max(1).min()
    assert min(torsep,ringsep,gsep)>0
    print('pore',k,'faces',len(H),'tor/ring/guest separation',torsep,ringsep,gsep)
    for q,path in enumerate(z['ways_out'],1):
        p=np.array(path); b=path_bound(p)
        # Identify first exit from convex cell: analytic ray-plane intersection, not sign of direction only.
        crossing=None
        for a,bp in zip(p,p[1:]):
            if ((bp-c)@U.T>H+1e-9).any():
                vv=(bp-a)@U.T; ts=np.divide(H-(a-c)@U.T,vv,out=np.full_like(vv,np.inf),where=vv>1e-12)
                idx=np.argmin(ts); crossing=(int(ids0[idx]),float(ts[idx]));break
        assert crossing and crossing[0]>=len(occ)
        # try straightforward extension of final outward segment until entire structure's bounding sphere is behind endpoint
        u=p[-1]-p[-2];u/=np.linalg.norm(u)
        # projection bound: every tor, ring and guest within 2.2R from corresponding cusp/center conservatively
        end=p[-1]; need=max(0,np.max((np.vstack([A,guest])-end)@u)+4.)
        ray=np.vstack([end,end+need*u]); rb=path_bound(ray) if need>0 else clearance(end[None])[0]
        print('  window',q,'path lower bound',b,'exit face empty site',crossing[0], 'straight extension to beyond all projections',rb)
        assert b>1
print('DONE')
