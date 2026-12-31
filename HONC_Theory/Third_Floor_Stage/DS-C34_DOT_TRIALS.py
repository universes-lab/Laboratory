"""Independent extension controls, not physical growth."""
from pathlib import Path
src=Path('DS-C34_DOT_CHECK.py').read_text().split("old=json.load")[0]
exec(src)
path=np.array(J['exit_replaced']['path'])
P=np.vstack([x+(y-x)*np.linspace(0,1,int(np.ceil(np.linalg.norm(y-x)/.002))+1)[:,None] for x,y in zip(path,path[1:])])
def free_bound(points,A,T,tree,eps,upper=False):
    V=points[:,None]-A; z=np.einsum('ijk,jk->ij',V,T); rho=np.sqrt(np.maximum(0,(V*V).sum(2)-z*z))
    tor=(np.hypot(rho-.5,z)-.5).min(1)
    ring=tree.query(points)[0]-(0 if upper else eps)
    gst=np.linalg.norm(points[:,None]-guest,axis=2).min(1)-1
    return np.minimum.reduce([tor,ring,gst])
f=free_bound(P,A,T,tree,eps,True)
print('obstruction old exit: upper at sampled point',f.min(),'point',P[f.argmin()]); assert f.min()<1
old=json.load(open('DS-C33_CLAUDE_A_COORDS.json'))
At=np.array([v['A'] for v in old['tori'].values()]); Tt=np.array([v['T'] for v in old['tori'].values()]);Tt/=np.linalg.norm(Tt,axis=1)[:,None]
st={k:sample(r) for k,r in old['rings'].items()}; tr=cKDTree(np.vstack([s[0] for s in st.values()]))
print('old exit before new arc lower', free_bound(P,At,Tt,tr,max(s[1] for s in st.values())).min()-.001)
assert free_bound(P,At,Tt,tr,max(s[1] for s in st.values())).min()-.001>1
# Verify both trial arcs in the same static configuration.
j={k:dict(J[k]) for k in ('tori','rings')}
for p in J['trials'].values():
    for k in ('tori','rings'):
        assert not set(j[k])&set(p[k]); j[k].update(p[k])
a=np.array([v['A'] for v in j['tori'].values()]); t=np.array([v['T'] for v in j['tori'].values()]); t/=np.linalg.norm(t,axis=1)[:,None]
st={k:sample(r) for k,r in j['rings'].items()}; assert len(a)==104 and len(st)==104 and max(abs(x[2]-2*np.pi) for x in st.values())<1e-10
tr=cKDTree(np.vstack([s[0] for s in st.values()])); ep=max(s[1] for s in st.values())
cnt=[]; nn=list(j['tori'])
for k,c in zip(nn,a):
    hits={q for q,(P,e,_) in st.items() if np.linalg.norm(P-c,axis=1).min()<e+1e-8}
    assert hits=={q for q,r in j['rings'].items() if k in r['threads']},(k,hits)
    cnt.append(len(hits))
print('104-latcher trial cusps:',[cnt.count(i) for i in range(1,5)]);assert max(cnt)==3
for key,p in J['trials'].items():
    path=np.array(p['way'])
    P=np.vstack([x+(y-x)*np.linspace(0,1,int(np.ceil(np.linalg.norm(y-x)/.004))+1)[:,None] for x,y in zip(path,path[1:])])
    q=free_bound(P,a,t,tr,ep).min()-.002;print('trial',key,'continuous path lower',q);assert q>1
for key in ('way','branch','link'):
    path=np.array(J[key]);P=np.vstack([x+(y-x)*np.linspace(0,1,int(np.ceil(np.linalg.norm(y-x)/.004))+1)[:,None] for x,y in zip(path,path[1:])])
    q=free_bound(P,a,t,tr,ep).min()-.002;print('old path retained in trials',key,q);assert q>1
