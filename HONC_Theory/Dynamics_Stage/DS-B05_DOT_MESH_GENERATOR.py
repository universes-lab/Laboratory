from pathlib import Path
BASE=Path(__file__).with_name('DS-T06_DOT_CONTROL_CHECK.py')
CHECK=Path(__file__).with_name('DS-T06_DOT_TOPOLOGIST_CHECK.py')
exec(CHECK.read_text().split('### SECOND CONTROL')[1].split('for b,v in zip')[0])
import json
from scipy.optimize import linprog
from itertools import product
B2=np.array([p for p in product(range(-10,11,5),repeat=3) if p!=(0,0,0)])
SS=np.vstack((A,B2));wmap={tuple(b):float(z) for b,z in zip(B,sol.x)}
BB=np.vstack((np.eye(3),-np.eye(3)))
BH=np.repeat(6.,6)
def poly(d,b,interior=None):
 norm=np.linalg.norm(d,axis=1)
 d=d/norm[:,None];b=b/norm
 if interior is None or np.min(b-d@interior)<=1e-8:
  lp=linprog([0,0,0,-1],A_ub=np.c_[d,np.ones(len(d))],b_ub=b,bounds=[(None,None)]*3+[(0,None)],method='highs')
  if not lp.success or lp.x[3]<1e-8:return None
  interior=lp.x[:3]
 v=HalfspaceIntersection(np.c_[d,-b],interior).intersections
 hull=ConvexHull(v)
 fac=[]
 for k,n in enumerate(d):
  idx=np.flatnonzero(abs(v@n-b[k])<1e-7)
  if len(idx)<3 or np.linalg.matrix_rank(v[idx]-v[idx[0]],tol=1e-8)<2:continue
  least=np.eye(3)[np.argmin(abs(n))]
  e=np.cross(n,least);e/=np.linalg.norm(e);f=np.cross(n,e)
  order=ConvexHull(v[idx]@np.column_stack([e,f])).vertices
  face=[int(k) for k in idx[order]]
  if set(face) not in [set(x) for x in fac]:fac.append(face)
 return dict(vertices=v.tolist(),faces=fac,volume=float(hull.volume))
def make(W,sub=False):
 out=[];small=[]
 for i,s in enumerate(SS):
  # remove impossible far regions quickly if cell center far; still solve LP
  d=SS-s;keep=np.linalg.norm(d,axis=1)>1e-10
  d=d[keep];b=(np.sum(d*d,axis=1)+W[i]-W[keep])/2 +d@s
  d=np.vstack((d,BB));b=np.r_[b,BH]
  p=poly(d,b,s)
  if p is None:continue
  p.update(id=int(i),site=s.tolist(),weight=float(W[i]),kind='Qs' if i==0 else 'Q2' if i<4 else 'Q3');out.append(p)
  if sub and i>=4:
   vv=np.array(p['vertices'])
   for ijk in product(range(6),repeat=3):
    low=np.array(ijk)*2-6;high=low+2
    if np.any(vv.max(0)<=low+1e-8) or np.any(vv.min(0)>=high-1e-8):continue
    q=poly(np.vstack((d,BB)),np.r_[b,high,-low])
    if q is None:continue
    q.update(id=f'{i}:{ijk}',parent=int(i),kind='Q3')
    small.append(q)
 return out,small
w_a=np.r_[.19,0,0,0,np.zeros(len(B2))]
w_b=np.r_[.19,0,0,0,[wmap.get(tuple(b),0) for b in B2]]
ca,_=make(w_a)
cb,sm=make(w_b,True)
def vs(q):return [z['volume'] for z in q if z['id'] in [0,1,2,3]]
print('A',len(ca),sum(x['volume'] for x in ca),vs(ca))
print('B',len(cb),sum(x['volume'] for x in cb),vs(cb))
print('Small',len(sm),sum(x['volume'] for x in sm),max(x['volume'] for x in sm))
data=dict(description='DS-T06 static geometrical illustration; no physical timestep or scale law',R=1,window=[-6,6],sites=A.tolist(),axes=T.tolist(),torus_major=.5,torus_minor=.5,rings=[dict(owners=list(o),points=P[::30].tolist()) for P,o in rings],modes=dict(unequal=ca,equal=cb,equal_small_Q3=sm))
def rnd(o):
 if isinstance(o,float):return round(o,10)
 if isinstance(o,list):return [rnd(x) for x in o]
 if isinstance(o,dict):return {k:rnd(v) for k,v in o.items()}
 return o
small=data['modes'].pop('equal_small_Q3')
Path('DS-B05_foam_control_data.json').write_text(json.dumps(rnd(data),ensure_ascii=False,separators=(',',':'))+'\\n')
Path('DS-B05_foam_small_Q3.json').write_text(json.dumps(rnd(small),ensure_ascii=False,separators=(',',':'))+'\\n')
