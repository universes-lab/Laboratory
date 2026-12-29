import json,itertools,math
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull,cKDTree
p=Path(__file__).parent
j=json.loads((p/'DS-B12_CLAUDE_B_K0_K1.json').read_text()); rel=p/'replay/DS-B12_CLAUDE_B_K0_K1.json'
C=j['cells']; B=np.array(j['lattice_basis']); W=np.array(j['window']); ids=list(C)
# All sites within covering radius of window are in this box. Nearest distance at most half sum basis-vector norms.
r=.5*np.linalg.norm(B,axis=1).sum(); Q=np.array(list(itertools.product(*[(x[0],x[1]) for x in W]))); coeff=Q@np.linalg.inv(B); lower=np.floor(coeff.min(0)-r*np.linalg.norm(np.linalg.inv(B),axis=0)).astype(int); upper=np.ceil(coeff.max(0)+r*np.linalg.norm(np.linalg.inv(B),axis=0)).astype(int); sites=np.array(list(itertools.product(*(range(a,b+1) for a,b in zip(lower,upper)))))@B
T=cKDTree(sites); worst=0.; vol=0.; ve=0.; mutual=0.; nf=0; wh=0; fm=0
for n,c in C.items():
 v=np.array(c['vertices']); a=np.array(c['site']); assert np.all(v>=W[:,0]-1e-8) and np.all(v<=W[:,1]+1e-8)
 d=np.linalg.norm(v-a,axis=1); worst=max(worst,float(np.max(d-T.query(v)[0]))); z=ConvexHull(v).volume;vol+=z;ve=max(ve,abs(z-c['volume']))
 for f in c['faces']:
  x=v[f['vertices']]; fn=f['neighbour']; assert len(x)>=3
  ar=np.linalg.norm(sum(np.cross(x[k]-x[0],x[k+1]-x[0]) for k in range(1,len(x)-1)))/2;fm=max(fm,abs(ar-f['area']))
  if fn=='window': wh+=1;continue
  q=C[fn]; y=np.array(q['vertices'])[next(g['vertices'] for g in q['faces'] if g['neighbour']==n)]; mutual=max(mutual,float(cKDTree(x).query(y)[0].max()),float(cKDTree(y).query(x)[0].max()));nf+=1
assert worst<1e-8 and ve<1e-8 and abs(vol-np.prod(W[:,1]-W[:,0]))<1e-8 and mutual<1e-8 and fm<1e-8
print('candidate sites',len(sites),'cover radius bound',r,'full index bounds',lower,upper); print('cells',len(C),'max nearest-site violation',worst,'volume',vol,'volume error each',ve,'directed matching faces',nf,'window faces',wh,'face geometry error',mutual,'face area error',fm,'det',np.linalg.det(B))
if rel.exists():
 k=json.loads(rel.read_text()); rv=ra=0.; assert C.keys()==k['cells'].keys()
 for n,c in C.items():
  q=k['cells'][n]; x=np.array(c['vertices']); y=np.array(q['vertices']); rv=max(rv,cKDTree(x).query(y)[0].max(),cKDTree(y).query(x)[0].max()); assert sorted(f['neighbour'] for f in c['faces'])==sorted(f['neighbour'] for f in q['faces'])
  for f in c['faces']:
   if f['neighbour']=='window': continue
   g=next(f2 for f2 in q['faces'] if f2['neighbour']==f['neighbour']); a=x[f['vertices']]; b=y[g['vertices']]; ra=max(ra,cKDTree(a).query(b)[0].max(),cKDTree(b).query(a)[0].max())
 print('normalized replay geometry',rv,ra)
# Exact witness: at y=0 of compressed K_H (besides cusp), compare against circle of radius 1 centred at x=-1.
k=1.578247006584918
for m in range(-4,5):
 t=(m*math.pi-math.pi/2)/k
 if -math.pi<t<math.pi:
  rho=(1+math.cos(t))/2; x=rho*(-1)**m;z=math.sin(t)/2; f=(x+1)**2+z*z-1
  print('K_H y=0 non-cusp',m,'theta',t,'circle residual',f);assert abs(f)>1e-3
# torus vs every site's Voronoi boundary, using support analytic
smin=1e9
for n in 'ABCD':
 a=np.array(C[n]['site']); d=sites-a; d=d[np.linalg.norm(d,axis=1)>1e-9]; ll=np.linalg.norm(d,axis=1); u=d/ll[:,None]; gap=ll/2-(.5+.5*np.hypot(u[:,0],u[:,1])); smin=min(smin,float(gap.min()))
print('all-sites analytic tor boundary minimum',smin);assert smin>-1e-12
# Compare HTML display mesh with JSON by embedded data
h=(p/'DS-B12_K0_K1_View_v0_1.html').read_text(); start=h.index('const C=')+len('const C='); vs,end=json.JSONDecoder().raw_decode(h[start:]); err=0
for n,v in vs.items():
 c=C[n];err=max(err,float(np.max(np.abs(np.asarray(v['v'])-np.asarray(c['vertices']))))); assert v['f']==[[x['neighbour'],x['vertices']] for x in c['faces']]
print('HTML subset cells',len(vs),'max rounded vertex delta',err);assert err<=5.01e-6
