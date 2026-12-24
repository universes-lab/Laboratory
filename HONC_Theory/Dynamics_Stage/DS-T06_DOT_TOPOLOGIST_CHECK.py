from pathlib import Path
BASE=Path(__file__).with_name('DS-T06_DOT_CONTROL_CHECK.py')
exec(BASE.read_text().split("print('--- clipped cells ---')")[0])
B=np.array([p for p in product(range(-15,16,5),repeat=3) if p!=(0,0,0)])
S=np.vstack((A,B));w=np.r_[.19,np.zeros(len(S)-1)]
def cell(i,t):
 d=S-A[i];keep=np.linalg.norm(d,axis=1)>1e-10
 d=d[keep];norm=np.linalg.norm(d,axis=1);b=(norm**2+w[i]-w[keep])/2
 bg=(np.arange(len(S))[keep]>=4)
 b[bg]+=t*norm[bg]
 vs=HalfspaceIntersection(np.c_[d,-b],np.zeros(3)).intersections
 return ConvexHull(vs).volume,vs+A[i],d/norm[:,None],b/norm
target=cell(2,0)[0]
for i in range(4):
 t=brentq(lambda t: cell(i,t)[0]-target,0,5,xtol=1e-13) if i!=2 else 0
 V,vs,n,b=cell(i,t)
 print('TOP',i,'t=',t,'V=',V, 'margin',min(b-hs(T[i],n)), 'maxnorm',np.linalg.norm(vs,axis=1).max(),'maxdist',np.linalg.norm(vs-A[i],axis=1).max(),'V at claimed bound',cell(i,[.541,.098,0,.209][i])[0], 'deriv',(cell(i,1e-5)[0]-cell(i,0)[0])/1e-5)
 for j in range(4):
  if i==j:continue
  # Area of shared supporting plane in original and enlarged cells. For actual common face, require both cells.
 print('max displacement bound', (20-np.linalg.norm(A[i])-np.linalg.norm(vs-A[i],axis=1).max()))
### SECOND CONTROL
exec(BASE.read_text().split("print('--- clipped cells ---')")[0])
from scipy.optimize import least_squares
B=bg.copy()
N=len(B)
# Keep original weights on all four occupied centers. Modify only background weights.
upper=np.full(N,1000.)
for i in range(4):
 d=B-A[i];norm=np.linalg.norm(d,axis=1)
 upper=np.minimum(upper,w[i]+norm**2-2*norm*hs(T[i],d/norm[:,None]))
for P,owners in rings:
 best=np.min(((P[:,None,:]-A[None,list(owners),:])**2).sum(axis=2)-w[list(owners)],axis=1)
 diff=((P[:,None,:]-B[None,:,:])**2).sum(axis=2)-best[:,None]
 upper=np.minimum(upper,np.min(diff,axis=0))
# generous margin to cover error from sampling on continuous contour.
upper-=.1
S=np.vstack((A,B))
def volumes(z,return_vertices=False):
 W=np.r_[.19,0,0,0,z]
 ans=[];vlist=[]
 for i in range(4):
  d=S-A[i];keep=np.linalg.norm(d,axis=1)>1e-10
  d=d[keep];b=(np.sum(d*d,axis=1)+W[i]-W[keep])/2
  v=HalfspaceIntersection(np.c_[d,-b],np.zeros(3)).intersections
  ans.append(ConvexHull(v).volume)
  vlist.append(v+A[i])
 return (np.array(ans),vlist) if return_vertices else np.array(ans)
print("bounds",upper.min(),upper.max())
sol=least_squares(lambda z:volumes(z)-35,np.zeros(N),bounds=(np.full(N,-40.),upper),xtol=1e-12,gtol=1e-11,ftol=1e-12,max_nfev=100)
print('SUCCESS',sol.success,'cost',sol.cost,'z',sol.x)
print('V',volumes(sol.x))
print('min upper slack',np.min(upper-sol.x))
# face witnesses preserved?
W=np.r_[.19,0,0,0,sol.x]
for i,j,x in [(0,1,[.42375,0,.8475]),(0,2,[-.42375,0,-.8475]),(1,3,[1.2,.4,.8])]:
 x=np.array(x);p=np.sum((S-x)**2,axis=1)-W;rest=[k for k in range(len(S)) if k not in [i,j]]
 print('face',i,j,'tie',p[i]-p[j],'third gap',min(p[rest])-p[i])
for b,v in zip(B,sol.x):print(tuple(b),v)
vv,vlist=volumes(sol.x,True)
for i in range(4):
 d=S-A[i];keep=np.linalg.norm(d,axis=1)>1e-10
 d=d[keep];norm=np.linalg.norm(d,axis=1);bb=(norm**2+W[i]-W[keep])/2
 print('margin',i,min(bb/norm-hs(T[i],d/norm[:,None])),'maxnorm',np.linalg.norm(vlist[i],axis=1).max(),'maxdist',np.linalg.norm(vlist[i]-A[i],axis=1).max())
for P,owners in rings:
 power=((P[:,None,:]-S[None,:,:])**2).sum(axis=2)-W
 forbidden=[j for j in range(len(S)) if j not in owners]
 gap=power[:,forbidden].min(1)-power[:,owners].min(1)
 # global safe nearest-sample loss bound on pairwise power difference
 distance=np.max(np.linalg.norm(S[None,:,:]-A[np.array(owners),None,:],axis=2))
 loss=2*distance*(np.pi/2)*np.pi/12000
 print('ring',owners,'gap',gap.min(),'between sample bound',loss,'certified',gap.min()-loss)
B2=np.array([p for p in product(range(-10,11,5),repeat=3) if p!=(0,0,0)])
SS=np.vstack((A,B2));wmap={tuple(b):z for b,z in zip(B,sol.x)};WW=np.r_[.19,0,0,0,[wmap.get(tuple(b),0) for b in B2]]
for i in range(4):
 d=SS-A[i];keep=np.linalg.norm(d,axis=1)>1e-10;d=d[keep];b=(np.sum(d*d,axis=1)+WW[i]-WW[keep])/2
 V=ConvexHull(HalfspaceIntersection(np.c_[d,-b],np.zeros(3)).intersections).volume
 print('extended V',i,V)
px=((SS[:len(SS),None,:]-SS[None,:,:])**2).sum(axis=2)-WW[None,:]
np.fill_diagonal(px,np.inf)
print('all sites own at center min gap',np.min(px.min(1)+WW))

# Shared-face areas for the expanded construction (re-initialize its parameters).
exec(BASE.read_text().split("print('--- clipped cells ---')")[0])
B=np.array([p for p in product(range(-15,16,5),repeat=3) if p!=(0,0,0)])
S=np.vstack((A,B));w=np.r_[.19,np.zeros(len(S)-1)]
def ineq(i,t):
 d=S-A[i];keep=np.linalg.norm(d,axis=1)>1e-10
 d=d[keep];norm=np.linalg.norm(d,axis=1);b=(norm**2+w[i]-w[keep])/2
 b[np.arange(len(S))[keep]>=4]+=t*norm[np.arange(len(S))[keep]>=4]
 return d,b+d@A[i]
def area(i,j,x,ti,tj):
 n=(A[j]-A[i]);n=n/np.linalg.norm(n)
 v=np.cross(n,[1.,0,0]);v=v/np.linalg.norm(v); W=np.column_stack([v,np.cross(n,v)])
 d1,b1=ineq(i,ti);d2,b2=ineq(j,tj)
 d=np.vstack([d1,d2]);b=np.r_[b1,b2];D=d@W;B=b-d@x;mask=np.linalg.norm(D,axis=1)>1e-10
 vs=HalfspaceIntersection(np.c_[D[mask],-B[mask]],np.zeros(2)).intersections
 return ConvexHull(vs).volume
t=[1.010619831686055,.11133234695119151,0,.25013706000260544]
for i,j,x in [(0,1,[.42375,0,.8475]),(0,2,[-.42375,0,-.8475]),(1,3,[1.2,.4,.8])]:
 print('face area',i,j,area(i,j,np.array(x),0,0),area(i,j,np.array(x),t[i],t[j]))
