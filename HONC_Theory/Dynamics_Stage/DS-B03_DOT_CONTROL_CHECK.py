from pathlib import Path
import json, numpy as np, itertools, math
from scipy.special import ellipe
from scipy.spatial import cKDTree
from scipy.optimize import minimize_scalar
D=json.load(open(Path(__file__).with_name('DS-B03_connection_check.json')))
def arr(x):return np.array(x,float)
def norms(x):return np.linalg.norm(x,axis=-1)
def distance(X,A,T): 
 V=X-A;z=V@T;rho=norms(V-z[...,None]*T);return np.hypot(rho-.5,z)-.5
def samples(r,N=12000):
 if r['kind']=='ellipse':
  t=np.arange(N)*2*np.pi/N; return arr(r['C'])+r['p']*np.cos(t)[:,None]*arr(r['u'])+r['q']*np.sin(t)[:,None]*arr(r['W'])
 s=.55; d=(2*np.pi*(1-s))/(3*np.sqrt(3)); z=[];m=N//6
 for k in range(3):
  ph=2*np.pi*k/3;c=d*arr([np.cos(ph),np.sin(ph)]);a=ph+np.arange(m)*2*np.pi/(3*m)-np.pi/3;z.append(c+s*np.stack([np.cos(a),np.sin(a)],axis=1)); b=ph+np.pi/3; p0=c+s*arr([np.cos(b),np.sin(b)]);p1=d*arr([np.cos(ph+2*np.pi/3),np.sin(ph+2*np.pi/3)])+s*arr([np.cos(b),np.sin(b)]);z.append(p0+(p1-p0)*np.arange(m)[:,None]/m)
 z=np.vstack(z);return arr(r['O'])+z[:,0,None]*arr(r['ex'])+z[:,1,None]*arr(r['ey'])
def support(A,T,B,U): 
 m=(B-A)/norms(B-A)
 return (B-A)@m-1-.5*np.sqrt(max(0,1-(T@m)**2))-.5*np.sqrt(max(0,1-(U@m)**2))
def link_ellipse(a,b):
 # intersection b with plane a; count signed intersections within ellipse a
 C=arr(a['C']);u=arr(a['u']);w=arr(a['W']);n=np.cross(u,w)
 D=arr(b['C']);v=arr(b['u'])*b['p'];h=arr(b['W'])*b['q'];f=(D-C)@n;x=v@n;y=h@n;r=np.hypot(x,y)
 if r<1e-10 or abs(f)>=r-1e-10:return None
 p=np.arctan2(y,x);alpha=np.arccos(-f/r);count=0;points=[]
 for t in (p+alpha,p-alpha):
  P=D+v*np.cos(t)+h*np.sin(t);q=P-C;rr=(q@u/a['p'])**2+(q@w/a['q'])**2
  sign=int(np.sign((-v*np.sin(t)+h*np.cos(t))@n))
  points.append((rr,sign))
  if rr<1-1e-9:count+=sign
 return count,points
for nm,p in D['poses'].items():
 T={t['n']:t for t in p['geom']['tori']};R={r['n']:r for r in p['geom']['rings']};S={n:samples(r) for n,r in R.items()}
 assert set(T)=={r['owner'] for r in R.values()} and len(T)==len(R)
 adj={t:set() for t in T};edges=0
 for n,r in R.items():
  for j in r['threads']:
   if j!=r['owner']:adj[j].add(r['owner']);adj[r['owner']].add(j);edges+=1
 seen=set();cc=0
 for n in T:
  if n in seen:continue
  cc+=1;todo=[n]
  while todo:
   j=todo.pop()
   if j in seen:continue
   seen.add(j);todo.extend(adj[j]-seen)
 lengths=[4*max(r['p'],r['q'])*ellipe(1-(min(r['p'],r['q'])/max(r['p'],r['q']))**2) if r['kind']=='ellipse' else 2*np.pi for r in R.values()]
 print('\n',nm,'owners',len(T),'edges',edges,'components',cc,'b1',edges-len(T)+cc,'cusp max',max(sum(j in r['threads'] for r in R.values()) for j in T),'length error',max(abs(np.array(lengths)-2*np.pi)))
 tt=[(support(arr(a['A']),arr(a['T']),arr(b['A']),arr(b['T'])),a['n'],b['n']) for a,b in itertools.combinations(T.values(),2)]
 print('support minima',sorted(tt)[:10])
 rt=[];cusp=[]
 for n,r in R.items():
  P=S[n]
  for j,t in T.items():
   A=arr(t['A']);ax=arr(t['T']);g=distance(P,A,ax)
   if j in r['threads']:
    mask=norms(P-A)>.05;cusp.append((min(g[mask]),n,j))
   elif j==r['owner'] and not r['threads']: continue
   else:rt.append((min(g),n,j))
 print('RT foreign minimum',min(rt),'declared cusp outside 0.05 min',min(cusp))
 rr=[]
 for a,b in itertools.combinations(R.values(),2):
  A=S[a['n']];B=S[b['n']];shared=set(a['threads'])&set(b['threads'])
  if shared:
   for j in shared:
    c=arr(T[j]['A']);A=A[norms(A-c)>.05];B=B[norms(B-c)>.05]
  q=cKDTree(A).query(B)[0].min();rr.append((q,a['n'],b['n'],bool(shared)))
 print('RR minimum no shared',min(x for x in rr if not x[3]) if any(not x[3] for x in rr) else None)
 if nm in ['Gg','Gh']:
  assert all(t==D['poses']['G']['geom']['tori'][i] for i,t in enumerate(p['geom']['tori'][:8]))
  assert p['geom']['rings'][:8]==D['poses']['G']['geom']['rings']
  Y=np.linspace(-2.2,2.2,881);P=np.stack([Y*0,Y,Y*0],axis=1)
  gdist=np.min([distance(P,arr(t['A']),arr(t['T'])) for t in T.values() if t['grp']=='G']+[cKDTree(S[n]).query(P)[0] for n,r in R.items() if r['owner'].startswith('G')],axis=0)
  adist=np.min([distance(P,arr(t['A']),arr(t['T'])) for t in T.values() if t['grp']!='G']+[cKDTree(S[n]).query(P)[0] for n,r in R.items() if not r['owner'].startswith('G')],axis=0)
  print('G unchanged, chamber center',gdist[440],'margin',min(adist-gdist))
  if nm=='Gh': print('analytic Lk K_G1,K_H:',link_ellipse(R['K_G1'],R['K_H']))
