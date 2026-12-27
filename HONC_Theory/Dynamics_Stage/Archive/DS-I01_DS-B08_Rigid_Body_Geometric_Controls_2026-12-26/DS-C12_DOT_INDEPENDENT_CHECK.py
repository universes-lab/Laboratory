"""Independent replay of stored DS-C12 profiles and exactly named endpoint incidences.
No import from Claude_A's implementation. R=1."""
import numpy as np
from math import pi, acos, degrees
from scipy.integrate import quad
from numpy.polynomial import Polynomial as P
from pathlib import Path
D=np.load(Path(__file__).with_name('DS-C12_CLAUDE_A_DATA.npz'),allow_pickle=False)
s=1.1
p=P([0,s,-s/4])+(6/pi-s)*P([0,4,-4,1])
q=P([s,0,0.474296585513720,0.350703414486280,-0.362675853621570])
area=2*pi*sum(quad(lambda t:np.sqrt(v(t)+v.deriv()(t)**2/4),0,2,epsabs=1e-10)[0] for v in [p,q])
print('Dot analytic area:',area)
assert abs(area-34.076258)<1e-6
for k, breaks in [('M1',[-1,1,2,3]),('M2',[-1,1,2,3]),('M3',[-1,2,3]),('M5',[-1.5,-1,.5,2,2.5]),('M6',[-4,1,2,5])]:
    x,r=D[k+'_x'],D[k+'_r']
    dx=np.diff(x); a,b=r[:-1],r[1:]
    area=pi*np.sum((a+b)*np.hypot(dx,b-a))+pi*(r[0]**2+r[-1]**2)
    vol=pi*dx*(a*a+a*b+b*b)/3
    mid=(x[1:]+x[:-1])/2
    v=[vol[(mid>=l)&(mid<h)].sum() for l,h in zip(breaks,breaks[1:])]
    xx=np.linspace(-1,2,300001)
    required=np.sqrt(np.maximum(0,np.maximum(1-xx**2,1-(xx-1)**2)))
    margin=(np.interp(xx,x,r)-required).min()
    print(k,'area',round(area,6),'vols',np.round(v,6),'containment margin',margin)
    assert margin>=-1e-10
    if k=='M1':
        assert np.allclose(v,[8,4,4],atol=1e-6)
        assert abs(area-33.232416)<1e-6
        region=(x>1.1)&(x<1.9);print('M1 neck',x[region][np.argmin(r[region])])
        u=x[(x>=-1)&(x<=1)]; z=np.interp(u+2,x,r); w=np.interp(u,x,r)
        overlap=0.
        for l,h,a,b,c,d in zip(u[:-1],u[1:],w[:-1],w[1:],z[:-1],z[1:]):
            cuts=[0.,1.]
            if (a-c)*(b-d)<0: cuts.insert(1,(c-a)/((b-a)-(d-c)))
            for l0,h0 in zip(cuts[:-1],cuts[1:]):
                y0=min(a+(b-a)*l0,c+(d-c)*l0); y1=min(a+(b-a)*h0,c+(d-c)*h0)
                overlap+=pi*(h-l)*(h0-l0)*(y0*y0+y0*y1+y1*y1)/3
        print('M1 overlap shift 2R',overlap)
    if k=='M2':assert abs(area-32.127260)<1e-6
# exact endpoint data: a latcher ring on the xz plane has endpoints at its own cusp
# and a second cusp 2e away. e is +1 or -1; update (T,e), O=T+e.
# The same labeled ring is retained only if membership of each set persists.
N=7
p0=[(-2*i,1) for i in range(N)]
def update(p,act,indices):
    return [(t+2*e,-e) if act=='O' else (t,-e) if act=='T' else (t,e) for i,(t,e) in enumerate(p)] if len(indices)==N else [(t+2*e,-e) if i in indices and act=='O' else (t,-e) if i in indices and act=='T' else (t,e) for i,(t,e) in enumerate(p)]
def names(p):return [[j for j,(u,e) in enumerate(p) if t in (u,u+2*e)] for t,_ in p]
def coinc(p):
    ts=[t for t,e in p];os=[t+e for t,e in p];return len(set(ts))<len(ts),len(set(os))<len(os)
n0=names(p0)
print('Initial names',n0)
for i in [0,3,6]:
 for a in 'OT':
    p1=update(p0,a,[i])
    print('Local',i,a,'coincident (T,K)',coinc(p1),'named link retained',names(p1)==n0)
    assert names(p1)!=n0 or any(coinc(p1))
for cycle in ['OT','TO','OO','TT']:
    p1=update(p0,cycle[0],range(N));p2=update(p1,cycle[1],range(N))
    print(cycle,'shift',p2[0][0]-p0[0][0],'mid names',names(p1),'end restored',names(p2)==n0)
    assert names(p1)!=n0 and names(p2)==n0
print('Compact axisymmetric mandatory volume',9*pi/4,'vs',2*pi)
assert 9*pi/4>2*pi
print('Head T threshold from far ring point in equator',degrees(2*acos(.25)))
# Recompute the area of each explicit triangulated C1/C2 surface and enclosed
# slab volumes via oriented tetrahedra, independently assembled mesh.
for k, breaks in [('C1',[-np.inf,1,2,np.inf]),('C2',[-np.inf,-1,0,np.inf])]:
    x,r=D[k+'_x'],D[k+'_r']
    a=np.arange(r.shape[1])*2*pi/r.shape[1]
    pts=np.stack([np.broadcast_to(x[:,None],r.shape),r*np.cos(a),r*np.sin(a)],axis=-1)
    bottom=pts[:-1]; top=pts[1:]
    bn=np.roll(bottom,-1,axis=1);tn=np.roll(top,-1,axis=1)
    area=.5*(np.linalg.norm(np.cross(tn-bottom,top-bottom),axis=2).sum()+np.linalg.norm(np.cross(bn-bottom,tn-bottom),axis=2).sum())
    cap=.5*np.sin(2*pi/r.shape[1])*np.sum(r*np.roll(r,-1,axis=1),axis=1)
    area+=cap[0]+cap[-1]
    # signed integral from triangles; use local x-origin on first face
    ref=np.zeros_like(bottom);ref[:,:,0]=x[:-1,None]
    p0,p1,p2,p3=bottom-ref,top-ref,tn-ref,bn-ref
    vol=(np.sum(p0*np.cross(p2,p1),axis=(1,2))+np.sum(p0*np.cross(p3,p2),axis=(1,2)))/6+cap[1:]*np.diff(x)/3
    mid=(x[1:]+x[:-1])/2
    v=[vol[(mid>=l)&(mid<h)].sum() for l,h in zip(breaks,breaks[1:])]
    print(k,'triangle area',round(area,6),'slab volumes',np.round(v,6))
    assert abs(area-{'C1':22.98190,'C2':22.88516}[k])<1e-5
