from pathlib import Path
import json, numpy as np, itertools, math
from scipy.special import ellipe
from scipy.spatial import cKDTree
from scipy.optimize import minimize_scalar
D=json.load(open(Path(__file__).with_name('DS-B04_loaded_gluon_check.json')))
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

# independent default-pose checks; solid horn tor support and curve samples
for nm,p in D['report'].items():
 T={t['n']:t for t in p['geom']['tori']};R={r['n']:r for r in p['geom']['rings']};S={n:samples(r,12000) for n,r in R.items()}
 assert set(T)=={r['owner'] for r in R.values()} and len(T)==len(R)
 adj={t:[] for t in T};edges=0
 for n,r in R.items():
  for j in r['threads']:
   if j!=r['owner']:adj[j].append(r['owner']);adj[r['owner']].append(j);edges+=1
 seen=set();cc=0
 for n in T:
  if n in seen:continue
  cc+=1;todo=[n]
  while todo:
   j=todo.pop()
   if j in seen:continue
   seen.add(j);todo.extend(set(adj[j])-seen)
 lengths=[4*max(r['p'],r['q'])*ellipe(1-(min(r['p'],r['q'])/max(r['p'],r['q']))**2) if r['kind']=='ellipse' else 2*np.pi for r in R.values()]
 print('\n',nm,'owners',len(T),'edges',edges,'components',cc,'b1',edges-len(T)+cc,'cusp max',max(sum(j in r['threads'] for r in R.values()) for j in T),'length error',max(abs(np.array(lengths)-2*np.pi)))
 print('cusp hist',np.bincount([sum(j in r['threads'] for r in R.values()) for j in T]))
 tt=[(support(arr(a['A']),arr(a['T']),arr(b['A']),arr(b['T'])),a['n'],b['n']) for a,b in itertools.combinations(T.values(),2)]
 print('support lower bound all',min(tt),'contacts',sum(abs(t[0])<1e-8 for t in tt),'negative',sum(t[0]<-1e-8 for t in tt),'positive min',min(t for t in tt if t[0]>1e-8))
 rt=[];cusp=[];cusp_err=[];rc=[]
 for n,r in R.items():
  P=S[n]
  for j,t in T.items():
   A=arr(t['A']);ax=arr(t['T']);g=distance(P,A,ax)
   if j in r['threads']:
    mask=norms(P-A)>.05;cusp.append((min(g[mask]),n,j))
    if r['kind']=='ellipse':
     w=arr(r['W']);u=arr(r['u']);x=A-arr(r['C']);th=np.arctan2((x@w)/r['q'],(x@u)/r['p'])
     at=arr(r['C'])+r['p']*np.cos(th)*u+r['q']*np.sin(th)*w
     tang=-r['p']*np.sin(th)*u+r['q']*np.cos(th)*w;tang/=norms(tang)
     cusp_err.append((norms(at-A),1-abs(tang@ax),n,j));rc.append((r['p']**2*np.sin(th)**2+r['q']**2*np.cos(th)**2)**1.5/(r['p']*r['q']))
    else:
     c=arr(r['O']);e=arr(r['ex']);f=arr(r['ey']);th=np.arctan2((A-c)@f,(A-c)@e)
     rho=.55+2*np.pi*(1-.55)/(3*np.sqrt(3));at=c+rho*(np.cos(th)*e+np.sin(th)*f);tang=-np.sin(th)*e+np.cos(th)*f
     cusp_err.append((norms(at-A),1-abs(tang@ax),n,j));rc.append(.55)
   elif j==r['owner'] and not r['threads']: continue
   else:rt.append((min(g),n,j))
 print('RT foreign minimum',min(rt),'declared cusp outside 0.05 min',min(cusp),'point/tangent err',max(x[0] for x in cusp_err),max(abs(x[1]) for x in cusp_err),'curvature radius min',min(rc))
 rr=[];coinc=[];bounds={n:(P.min(axis=0),P.max(axis=0)) for n,P in S.items()}; best={True:np.inf,False:np.inf}
 for a,b in itertools.combinations(R.values(),2):
  P=S[a['n']];Q=S[b['n']];shared=set(a['threads'])&set(b['threads']);lo1,hi1=bounds[a['n']];lo2,hi2=bounds[b['n']];lower=norms(np.maximum(0,np.maximum(lo1-hi2,lo2-hi1)))
  if lower>best[bool(shared)]:continue
  if len(shared)>=2 and cKDTree(P).query(Q)[0].max()<1e-8:
   coinc.append((a['n'],b['n']));continue
  for j in shared:
   c=arr(T[j]['A']);P=P[norms(P-c)>.05];Q=Q[norms(Q-c)>.05]
  q=cKDTree(P).query(Q)[0].min();rr.append((q,a['n'],b['n'],bool(shared)));best[bool(shared)]=min(best[bool(shared)],q)
 print('RR coincident',coinc,'min no shared',min(x for x in rr if not x[3]),'shared outside .05',min(x for x in rr if x[3]))
 print('center rank',np.linalg.svd(np.array([t['A'] for t in T.values()]),compute_uv=False))
 centres=[]
 for tag in p['q1']:
  cyc=[t for t in T.values() if t['grp']==tag and t['role']=='cycle'];C=np.mean([t['A'] for t in cyc],axis=0);centres.append((tag,C))
  _,_,vt=np.linalg.svd(np.array([t['A'] for t in cyc])-C);axis=vt[-1]
  GR=[r['n'] for r in R.values() if r['owner'] in {q['n'] for q in cyc}]
  qdist=min([(float(distance(C,arr(t['A']),arr(t['T']))),t['n']) for t in T.values()]+[(float(norms(S[n]-C).min()),n) for n in R])
  y=np.linspace(-2.2,2.2,881);P=C+y[:,None]*axis
  gdist=np.min([distance(P,arr(t['A']),arr(t['T'])) for t in cyc]+[cKDTree(S[n]).query(P)[0] for n in GR],axis=0)
  adist=np.min([distance(P,arr(t['A']),arr(t['T'])) for t in T.values() if t['n'] not in {q['n'] for q in cyc}]+[cKDTree(S[n]).query(P)[0] for n in R if n not in GR],axis=0)
  print(tag,'sphere bound gap',qdist[0]-1,qdist[1],'center radius',gdist[440],'neck',min(gdist),'adist minus gdist',min(adist-gdist))
 for (g,c),(h,d) in itertools.combinations(centres,2):print('loaded Q1 ball-ball gap',g,h,norms(c-d)-2)
