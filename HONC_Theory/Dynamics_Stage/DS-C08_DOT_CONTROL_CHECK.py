"""Independent checks: geometry of named poses, count semantics, radial role exchange.
No physical transition law, no use of phase history as state."""
import importlib.util
from pathlib import Path
import numpy as np
from math import pi
spec=importlib.util.spec_from_file_location('c08',Path(__file__).with_name('DS-C08_CLAUDE_A_CHECK.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
T,R,names=m.load_G()
A=np.array([T[n]['A'] for n in names]);c=A.mean(0)
_,_,v=np.linalg.svd(A-c);z=v[-1];z*=1 if z[2]>=0 else -1
x=(A[0]-c)/np.linalg.norm(A[0]-c); y=np.cross(z,x)
rot=np.stack([x,y,z]);c0=np.array([8.,0.,0.]);T0,R0=m.transform(T,R,rot,c0-rot@c)
P=np.array([T0[n]['A'] for n in names]);r=np.linalg.norm(P[:,:2],axis=1)
d=2*pi/64
print('B floor(path/2):',np.floor(64*2*r*np.sin(d/2)/2).astype(int))
print('C floor(path/2):',int(64*8*np.sin(d/2)))
print('C movement first frame despite zero reported address changes:',2*8*np.sin(d/2))
# Symmetric relocation of complete assembly, exact distances; distinguish tor axes and own rings.
for k in (1,2,4):
 Q=m.rotz(k*pi/4);t,q=m.transform(T0,R0,Q,c0-Q@c0)
 err=0
 for n in names:
  dest=min(names,key=lambda j:np.linalg.norm(t[n]['A']-T0[j]['A']))
  src=next(v for v in q.values() if v['owner']==n)
  target=next(v for v in R0.values() if v['owner']==dest)
  e=np.linalg.norm(src['C']-target['C'])
  a=abs(src['u']@target['u']);b=abs(src['W']@target['W'])
  err=max(err,e,1-a,1-b,abs(src['p']-target['p']),abs(src['q']-target['q']))
 print('ring matching at spin',k*45,'deg: max error',err)
# Actual G centre path C: radial-only additive exposure; roles exchange every 8 frames.
theta=np.arange(64)*d
radial_samples=np.linalg.norm((P-c0)[None,:,:2]+8*np.column_stack((np.cos(theta),np.sin(theta)))[:,None,:],axis=2)
print('C radial exposure sums (sample f=1/r^2):',np.round(np.sum(1/radial_samples**2,axis=0),12))
print('C first-frame local f spread:',np.ptp(1/radial_samples[0]**2))
print('C spread after one complete cycle:',np.ptp(np.sum(1/radial_samples**2,axis=0)))
# Actual Q1 stationary at old centre: clearance in the next B and C positions.
B=m.rotz(d);c1=B@c0
for kind,rot,shift in [('B',B,np.zeros(3)),('C',np.eye(3),c1-c0)]:
 t,q=m.transform(T0,R0,rot,shift)
 print(kind,'clearance for old Q1 centre:',m.free_radius(t,q,c0),'new centre:',m.free_radius(t,q,c1))
# Witness actual overlapping solid tor neighbourhood for partial pose:
for frac in (0.25,1.0):
 Rb=m.rotz(d*frac);v=T0[names[0]];a=Rb@v['A'];u=Rb@v['T']
 # sample points strictly inside moved torus and measure signed distance to remaining tori
 e=np.cross(u,[0,0,1.]);e/=np.linalg.norm(e);f=np.cross(u,e)
 angles=np.arange(720)*2*pi/720
 centers=a+0.5*(np.cos(angles)[:,None]*e+np.sin(angles)[:,None]*f)
 dist=[]
 for j in names[1:]:
  dist.append((float(m.tdist(centers,T0[j]['A'],T0[j]['T']).min()),j))
 # if tube-center witness is not enough, search sampled points along cross-section inside moved torus
 phi=np.arange(360)*2*pi/360; nr=np.cos(angles)[:,None]*e+np.sin(angles)[:,None]*f
 samples=(a+np.expand_dims(nr,1)*(0.5+0.49*np.cos(phi)[None,:,None])+0.49*np.sin(phi)[None,:,None]*u).reshape(-1,3)
 vals=[(float(m.tdist(samples,T0[j]['A'],T0[j]['T']).min()),j) for j in names[1:]]
 print('partial',frac,'sample actual signed distance from interior of moved tor to other tor:',min(vals))
