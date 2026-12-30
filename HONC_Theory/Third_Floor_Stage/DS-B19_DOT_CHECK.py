"""Independent data/render payload and local-foam boundary control. Run from directory of DS-B19 files."""
from pathlib import Path
import re, json, numpy as np
from scipy.spatial import HalfspaceIntersection
import itertools
from scipy.special import ellipe
J=json.loads(Path('../ds-c31/DS-C31_CLAUDE_A_COORDS.json').read_text())
D=json.loads(Path('DS-B19_CLAUDE_B_DATA.json').read_text())
H=Path('DS-B19_Two_Pores_v0_1.html').read_text()
assert all(D['source'][k]==J[k] for k in ('tori','rings','cusps','guests','parts'))
# extract the inline JSON payload from the visible HTML file, exact equality
m=re.search(r'(?:const|let|var)\s+D\s*=\s*(\{)',H)
if not m: raise ValueError('inline D not found')
embedded,end=json.JSONDecoder().raw_decode(H[m.start(1):])
assert embedded==D
print('75 tori/rings and all source fields identical; inline HTML data byte-equivalent as parsed JSON')
F=J['foam']; W=np.array(F['sites']); S=W[:,:3]; w=W[:,3]; n=len(S); L=F['box_side']; center=np.array(F['box_center']); occ=F['occupied']
names=list(J['tori']); A=np.array([J['tori'][k]['A'] for k in names]); T=np.array([J['tori'][k]['T'] for k in names]); T/=np.linalg.norm(T,axis=1)[:,None]
def ring(r,N=7200):
 if r['kind']=='ellipse':
  t=np.arange(N)*2*np.pi/N; p,q=r['p'],r['q'];return np.array(r['C'])+p*np.cos(t)[:,None]*r['u']+q*np.sin(t)[:,None]*r['W'],np.pi*max(p,q)/N
 s=.55;g=2*np.pi*(1-s)/(3*np.sqrt(3));m=N//6;t=np.arange(m)/m; pts=[]
 for i in range(3):
  f=2*np.pi*i/3; a=f-np.pi/3+t*2*np.pi/3;k=f+np.pi/3; e=g*np.array([np.cos(f),np.sin(f)])
  pts.extend(e+s*np.c_[np.cos(a),np.sin(a)])
  pts.extend(e+s*np.array([np.cos(k),np.sin(k)])+t[:,None]*np.sqrt(3)*g*np.array([-np.sin(k),np.cos(k)]))
 return np.array(r['O'])+np.array(pts)@np.array([r['ex'],r['ey']]),max(s*2*np.pi/3,np.sqrt(3)*g)/(2*m)
RP={k:ring(J['rings'][k]) for k in names}; guests=np.array(list(J['guests'].values()))
# face support separation from all tori; analytic arc-discretization lower bound
shifts=np.array(list(itertools.product((-1,0,1),repeat=3)))*L; im=(S[None]+shifts[:,None]).reshape(-1,3); wi=np.tile(w,27)
win=[]
for pore in D['pores']:
 site=pore['cell']; assert len(pore['faces'])==15 and len(pore['windows'])==2
 win+= [pore['faces'][j]['id'] for group in pore['windows'] for j in group]
 assert [p['path'][:-1] for p in pore['ways']]==J['pores'][site-21]['ways_out']
 # independent check of actual rendered cell vertices against all power inequalities
 for p in pore['v']:
  delta=((np.array(p)-S[site])**2).sum()-w[site]
  assert delta-(((p-im)**2).sum(1)-wi).min()<1e-5
assert len(set(win))==12
for i in win:
 # evaluate using all 6912 sites, select true supporting planes from stored cell vertices
 P=np.array(D['cells'][i]['v']); c=S[i]; d=im-c; l=np.linalg.norm(d,axis=1); idx=np.where((l>1e-10)&(l<6.2))[0]; U=d[idx]/l[idx,None]; h=(l[idx]**2+w[i]-wi[idx])/(2*l[idx]); active=(abs((P-c)@U.T-h)<1e-6).sum(0)>=3; U=U[active];h=h[active]
 t=((A-c)@U.T-h-.5-.5*np.sqrt(np.maximum(0,1-(T@U.T)**2))).max(1).min()
 r=min(((p-c)@U.T-h).max(1).min()-eps for p,eps in RP.values())
 g=((guests-c)@U.T-h-1).max(1).min()
 assert min(t,r,g)>0
 print('window cell',i,'rigorous separation',round(min(t,r,g),6))
# Independent witnesses: exact analytic tor surface and ring sample, strictly interior to a cell.
# periodic closest-image evaluation is identical to 27 images inside the cubical period.
busy={}; edge={}
for k in names:
 if k in occ:continue
 a=A[names.index(k)];t=T[names.index(k)]; e=np.cross(t,[.3,.9,.2]);e/=np.linalg.norm(e);g=np.cross(t,e);x,y=[v.ravel()[:,None] for v in np.meshgrid(*[2*np.pi*np.arange(48)/48]*2)];r=.5+.5*np.cos(y)
 for kind,points in [('T',a+r*np.cos(x)*e+r*np.sin(x)*g+.5*np.sin(y)*t),('K',RP[k][0][::20])]:
  points=points[(abs(points-center)<L/2-1e-9).all(1)]
  if not len(points):continue
  z=points[:,None,:]-S[None,:,:];z-=L*np.rint(z/L);pow=(z*z).sum(2)-w
  pair=np.argpartition(pow,1,axis=1)[:,:2]; m=pow[np.arange(len(points))[:,None],pair];winid=pair[np.arange(len(points)),m.argmin(1)]; gap=np.ptp(m,axis=1)
  for i,q,di in zip(winid,points,gap):
   if di<=1e-8:continue
   cand=(float(di),kind+'_'+k,q.tolist())
   if i>22 and (i not in busy or cand[0]>busy[i][0]):busy[int(i)]=cand
   if i<21 and (kind!='K' or occ[i] not in J['rings'][k]['threads']):
    v=(occ[i],kind+'_'+k)
    if v not in edge or edge[v][0]<di:edge[v]=cand
assert set(D['box']['busy'])<=set(busy)
print('strict interior of unaddressed cells:',len(busy),'minimum positive certificate margin',min(busy[i][0] for i in D['box']['busy']))
for (cell,name),v in edge.items():print('edge cell',cell,'actual locus',name,'strict margin',v[0])
Path('DS-B19_DOT_CELL_WITNESSES.json').write_text(json.dumps({'unaddressed':busy,'edge':[{'cell':k[0],'locus':k[1],'margin':v[0],'point':v[2]} for k,v in edge.items()]},ensure_ascii=False,indent=2))
