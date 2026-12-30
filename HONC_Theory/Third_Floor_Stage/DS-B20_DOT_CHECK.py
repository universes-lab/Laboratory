"""Cross-check rendered payload against source data, both full foam vertex sets and the two side links."""
import json,re,itertools,numpy as np
from pathlib import Path
from scipy.spatial import ConvexHull
src=Path('../ds-c32/DS-C32_CLAUDE_A_COORDS.json')
J=json.loads(src.read_text()); D=json.loads(Path('DS-B20_CLAUDE_B_DATA.json').read_text())
H=Path('DS-B20_Channel_v0_1.html').read_text()
m=re.search(r'(?:const|let|var)\s+D\s*=\s*(\{)',H); emb,end=json.JSONDecoder().raw_decode(H[m.start(1):]);assert emb==D
assert all(J[k]==v for k,v in D['source'].items())
assert D['exits'] and [x['path'][:-1] for x in D['exits']]==[z['path'] for z in J['exits']]
print('HTML embedded data equals DATA; all 80 tor/ring/cusp records, guests, parts, way and four source exits exact')
# Reuse independent analytic primitives, not Claude B or A.
exec(Path('../ds-c32/DS-C32_DOT_CHECK.py').read_text().split("old=json.load")[0].replace("open('DS-C32_CLAUDE_A_COORDS.json')","open('../ds-c32/DS-C32_CLAUDE_A_COORDS.json')"))
for name,source in [('without','foam_control'),('with','foam')]:
 F=J[source]; S=np.array(F['sites'])[:,:3]; w=np.array(F['sites'])[:,3]; n=len(S); L=F['box_side']; mode=D['modes'][name]
 shifts=np.array(list(itertools.product((-1,0,1),repeat=3)))*L; im=(S[None]+shifts[:,None]).reshape(-1,3); wi=np.tile(w,27)
 assert mode['occupied']==F['occupied']; assert mode['ids']==[F['pore_cells'][0],F['pore_cells'][2],F['pore_cells'][1]]
 maxerr=0; vols=[]
 for i,cell in enumerate(mode['all']):
  V=np.array(cell['v']);power=((V-S[i])**2).sum(1)-w[i];comp=((V[:,None]-im)**2).sum(2)-wi
  maxerr=max(maxerr,(power-comp.min(1)).max()); vols.append(ConvexHull(V).volume)
 assert maxerr<1e-4 and max(abs(np.array(vols)-F['cell_volume']))<1e-4
 print(name,len(vols),'cells, all 6912 site halfspaces: max violation',maxerr,'volume extrema',min(vols),max(vols))
# Verify side links independently at the points shown and full piecewise paths.
F=J['foam']; S=np.array(F['sites'])[:,:3]; w=np.array(F['sites'])[:,3]; L=F['box_side']; mode=D['modes']['with']
im=(S[None]+np.array(list(itertools.product((-1,0,1),repeat=3)))[:,None]*L).reshape(-1,3);wi=np.tile(w,27)
for b in D['side']:
 i,j=b['src'],b['id']; p=np.array(b['best'])
 q=((p-S)**2).sum(1)-w; allq=((p-im)**2).sum(1)-wi
 assert abs(q[i]-q[j])<1e-7 and abs(q[i]-allq.min())<1e-7
 face=next(x for c in mode['cells'] if c['id']==i for x in c['faces'] if x['id']==j and x['shift']==0)
 pts=np.array(mode['all'][i]['v'])[face['f']]; u=(S[j]-S[i]);u/=np.linalg.norm(u); e=np.cross(u,[.3,.52,.79]);e/=np.linalg.norm(e);g=np.cross(u,e)
 area=ConvexHull(np.c_[pts@e,pts@g]).volume
 assert abs(area-b['area'])<1e-5
 bound=path_bound(np.vstack([S[i],p,S[j]]))
 assert bound>1 and abs(bound-b['link'])<2e-4
 print('side',i,j,'area',area,'center-to-center lower bound',bound,'point',p.tolist())
print('all four displayed paths with extended rays')
for z in D['exits']:
 val=path_bound(np.array(z['path'])); assert val>1 and val>=z['low']-1e-4
 print(z['name'],val)
print('DONE')

n=np.cross(S[26]-S[28],S[27]-S[28]);n/=np.linalg.norm(n)
for j in [77,166]:print('site offplane',j,abs((S[j]-S[28])@n))
