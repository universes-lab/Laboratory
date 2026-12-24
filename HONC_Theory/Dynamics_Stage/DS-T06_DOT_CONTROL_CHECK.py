import numpy as np
from scipy.spatial import HalfspaceIntersection, cKDTree
from scipy.special import ellipe
from scipy.optimize import brentq, minimize
from itertools import product,combinations
p=np.array([(0,0,0),(2,2,2),(1,0,2),(3,0,2),(2,1,0),(2,3,0),(0,2,1),(0,2,3)],float)/4
shift=np.array(list(product([-1,0,1],repeat=3)))
sites=(p[None,:,:]+shift[:,None,:]).reshape(-1,3)
ids=np.tile(np.arange(8),len(shift))
weights=np.r_[np.repeat(.00248026247372,2),np.zeros(6)]
N={}
def faces(i):
 x=p[i];ds=sites-x;keep=np.linalg.norm(ds,axis=1)>1e-10
 d=ds[keep];j=ids[keep];b=(np.sum(d*d,axis=1)+weights[i]-weights[j])/2
 v=HalfspaceIntersection(np.c_[d,-b],np.zeros(3)).intersections
 c=np.abs(v@d.T-b)<1e-9
 F=[k for k in np.flatnonzero(c.sum(0)>=3) if np.linalg.matrix_rank(v[c[:,k]]-v[c[:,k]][0],tol=1e-9)==2]
 return d[F],b[F],j[F]
for i in [0,2]:
 d,b,j=faces(i); print('site',i,'face distances',np.unique(np.round(b/np.linalg.norm(d,axis=1),10),return_counts=True))
 print('neighbor vec x4',d*4)
print('possible all edge angles:', np.arcsin(1/np.array([2,3.2]))*180/np.pi)
L=3.2
A=np.array([[0,0,0],[.8,0,1.6],[-.8,0,-1.6],[1.6,.8,0]])
u=(A[1]-A[0])/np.linalg.norm(A[1]-A[0]);v=(A[3]-A[1])/np.linalg.norm(A[3]-A[1])
ref=np.array([-.11975,.65396,.74699])
tt=np.linspace(0,2*np.pi,12001)[:-1]
def axes(g):
 s0=np.linalg.norm(A[1])-1-g;s1=np.linalg.norm(A[3]-A[1])-1-g
 c0=np.sqrt(1-s0*s0);c1=np.sqrt(1-s1*s1)
 B=np.stack([u,v]);t=B.T@np.linalg.solve(B@B.T,[c0,c1+2*c0*(u@v)])
 n=np.cross(u,v);n/=np.linalg.norm(n);h=np.sqrt(1-t@t)
 T0=min([t+h*n,t-h*n],key=lambda x:np.linalg.norm(x-ref))
 T1=T0-2*(T0@u)*u;T2=T1-2*(T1@v)*v
 return np.array([T0,T1,T1,T2])
def per(a,b):
 z,w=sorted([a,b],reverse=True);return 4*z*ellipe(1-(w/z)**2)
def ellipse(a,b,T):
 u=(b-a)/np.linalg.norm(b-a); c=np.linalg.norm(b-a)/2;cg=abs(T@u);tg=np.sqrt(1-cg**2)/cg
 qof=lambda p:tg*p*np.sqrt(max(p*p/(c*c)-1,0))
 pp=brentq(lambda p:per(p,qof(p))-2*np.pi,c*(1+1e-13),max(3,c*6),xtol=1e-14)
 qq=qof(pp);y0=c*qq**2/(tg*pp**2)
 W=T-(T@u)*u;W/=np.linalg.norm(W)
 for w in [W,-W]:
  C=(a+b)/2-y0*w
  t=np.arctan2(((a-C)@w)/qq,((a-C)@u)/pp)
  k=-pp*np.sin(t)*u+qq*np.cos(t)*w
  if abs(abs(k@T)/np.linalg.norm(k)-1)<1e-10 and np.linalg.norm(C+pp*np.cos(t)*u+qq*np.sin(t)*w-a)<1e-10:
   xx=C+pp*np.outer(np.cos(tt),u)+qq*np.outer(np.sin(tt),w)
   rad=(pp**2*np.sin(t)**2+qq**2*np.cos(t)**2)**1.5/(pp*qq)
   return (C,pp,qq,y0,rad,xx)
 raise ValueError('no ellipse')
def tor_dist(P,a,T):
 d=P-a;z=d@T;rho=np.linalg.norm(d-np.outer(z,T),axis=1);return np.sqrt((rho-.5)**2+z*z)-.5
def hs(T,n):return .5*(np.sqrt(np.maximum(0,1-(n@T)**2))+1)
def spt(a,T,j,N):
 x=a@N+hs(T,N);return x
def test(g):
 T=axes(g);print('\ng=',g,'axes',T,'|T|',np.linalg.norm(T,axis=1))
 X=np.array([1.,0,0]);X-=T[0]*np.dot(X,T[0]);X/=np.linalg.norm(X);Y=np.cross(T[0],X)
 rings=[(np.outer(np.cos(tt),X)+np.outer(np.sin(tt),Y),(0,))]
 for i,j in [(0,1),(0,2),(1,3)]:
  C,pp,qq,y,r,P=ellipse(A[i],A[j],T[i]);print('ellipse',i,j,'p,q,y,r,perim',pp,qq,y,r,per(pp,qq));rings.append((P,(i,j)))
 for i,j in combinations(range(4),2):
  d=A[j]-A[i];n=d/np.linalg.norm(d);gap=np.linalg.norm(d)-hs(T[i],n)-hs(T[j],n);print('projected gap T',i,j,gap)
 for i,(P,owners) in enumerate(rings):
  for j in range(4):
   z=tor_dist(P,A[j],T[j]);sel=np.linalg.norm(P-A[j],axis=1)>.05 if j in owners and i else np.ones(len(P),bool)
   print('ring',i,'tor',j,'min outside cusp',z[sel].min())
 for i,j in combinations(range(4),2):
  P,a=rings[i];Q,b=rings[j];com=set(a)&set(b) if i!=0 else set()
  sel=np.ones(len(P),bool);sel2=np.ones(len(Q),bool)
  for k in com:sel&=np.linalg.norm(P-A[k],axis=1)>.05;sel2&=np.linalg.norm(Q-A[k],axis=1)>.05
  gap=cKDTree(Q[sel2]).query(P[sel])[0].min();print('ring-ring',i,j,gap)
 for k,x in enumerate(A):
  i=int(np.flatnonzero(np.max(np.abs(np.mod(x/L,1)-p),axis=1)<1e-10)[0])
  d,b,_=faces(i);norm=np.linalg.norm(d,axis=1);n=d/norm[:,None];h=b/norm*L
  print('tor',k,'excess over own cell faces',np.max(hs(T[k],n)-h))
 for k,(P,owners) in enumerate(rings):
  covered=np.zeros(len(P),bool)
  for j in owners:
   i=int(np.flatnonzero(np.max(np.abs(np.mod(A[j]/L,1)-p),axis=1)<1e-10)[0]);d,b,_=faces(i)
   covered|=np.all((P-A[j])@d.T<=b*L+1e-10,axis=1)
  print('ring',k,'fraction outside union intended cell(s)',1-np.mean(covered))


from scipy.spatial import ConvexHull
T=axes(.15);X=np.array([1.,0,0]);X-=T[0]*(X@T[0]);X/=np.linalg.norm(X);Y=np.cross(T[0],X)
rings=[(np.outer(np.cos(tt),X)+np.outer(np.sin(tt),Y),(0,))]
for i,j in [(0,1),(0,2),(1,3)]:
 rings.append((ellipse(A[i],A[j],T[i])[-1],(i,j)))
bg=np.array([p for p in product([-5,0,5],repeat=3) if p!=(0,0,0)])
S=np.vstack((A,bg));w=np.r_[.19,np.zeros(len(S)-1)]
for i in range(4):
 d=S-A[i];keep=np.linalg.norm(d,axis=1)>1e-10;d=d[keep];b=(np.sum(d*d,axis=1)+w[i]-w[keep])/2
 n=d/np.linalg.norm(d,axis=1)[:,None]
 print('cell',i,'min support margin',(b/np.linalg.norm(d,axis=1)-hs(T[i],n)).min())
 vertices=HalfspaceIntersection(np.c_[d,-b],np.zeros(3)).intersections
 print('volume',ConvexHull(vertices).volume)
for P,owners in rings:
 power=((P[:,None,:]-S[None,:,:])**2).sum(axis=2)-w
 forbidden=np.array([j for j in range(len(S)) if j not in owners])
 print('ring',owners,'gap all',np.min(np.min(power[:,forbidden],axis=1)-np.min(power[:,owners],axis=1)), 'max norm',np.linalg.norm(P,axis=1).max())

print('--- clipped cells ---')
for i in range(4):
 d=S-A[i];keep=np.linalg.norm(d,axis=1)>1e-10;d=d[keep];b=(np.sum(d*d,axis=1)+w[i]-w[keep])/2
 def vol(h):
  dd=np.vstack([d,np.eye(3),-np.eye(3)]);bb=np.r_[b,np.repeat(h,6)]
  return ConvexHull(HalfspaceIntersection(np.c_[dd,-bb],np.zeros(3)).intersections).volume
 print(i, 'vol1.7',vol(1.7),'vol2',vol(2),'vol3',vol(3))
 h=brentq(lambda h:vol(h)-35,1.7,5) if vol(1.7)<35 else None
 print('h for35',h,vol(h) if h else None)
for P,owners in rings:
 dist2=((P[:,None,:]-A[None,:,:])**2).sum(axis=2)
 win=np.array(owners)[np.argmin(dist2[:,owners]-w[list(owners)],axis=1)]
 print('ring',owners,'max best allowed Euclidean',np.max(np.sqrt(np.min(dist2[:,owners],axis=1))),'chosen max',np.max(np.sqrt(dist2[np.arange(len(P)),win])),'max component',np.max(np.abs(P-A[win])))
# At intended face witnesses, compute power margins to the third sites and both box constraints.
for i,j,x in [(0,1,[.42375,0,.8475]),(0,2,[-.42375,0,-.8475]),(1,3,[1.2,.4,.8])]:
 x=np.array(x);p=np.sum((S-x)**2,axis=1)-w;rest=[k for k in range(len(S)) if k not in [i,j]]
 print('face',i,j,'tie',p[i]-p[j],'third gap',min(p[rest])-p[i], 'box max distance',max(np.max(np.abs(x-A[i])),np.max(np.abs(x-A[j]))))
# Verify that adding more background sites does not change the four cell volumes.
S2=np.vstack((A,np.array([p for p in product(range(-10,11,5),repeat=3) if p!=(0,0,0)]))); w2=np.r_[.19,np.zeros(len(S2)-1)]
for i in range(4):
 d=S2-A[i];keep=np.linalg.norm(d,axis=1)>1e-10;d=d[keep];b=(np.sum(d*d,axis=1)+w2[i]-w2[keep])/2
 vv=HalfspaceIntersection(np.c_[d,-b],np.zeros(3)).intersections
 print('extended',i,ConvexHull(vv).volume,'max |x|',np.linalg.norm(vv+A[i],axis=1).max(),'max |x-A|',np.linalg.norm(vv,axis=1).max())
