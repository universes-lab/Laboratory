from pathlib import Path
import json,re,numpy as np
from scipy.spatial import ConvexHull
base=Path(__file__).parent
old=(base/'Quantum_Foamsoap_Study_v0_1.html').read_text()
new=(base/'Quantum_Foamsoap_Study_v0_2.html').read_text()
def extract(s,name):
    return re.search(r'^  const '+name+r' = (.*);$',s,re.M).group(1)
for name,source in [('CTRL','DS-B05_foam_control_data.json'),('SMALL','DS-B05_foam_small_Q3.json')]:
    a,b=extract(old,name),extract(new,name)
    assert a==b
    assert json.loads(b)==json.loads((base/source).read_text())
    print(name,'raw identical, matches source')
D=json.loads(extract(new,'CTRL'));S=json.loads(extract(new,'SMALL'))
for m,C in [('A',D['modes']['unequal']),('B',D['modes']['equal']),('C',D['modes']['equal'][:4]+S)]:
    vv=[ConvexHull(c['vertices']).volume for c in C]
    print(m,len(C),sum(vv),max(abs(v-c['volume']) for v,c in zip(vv,C)),vv[:4])
    def hull(i):
        return ConvexHull(C[i]['vertices']).equations
    for i in range(4):
        H=hull(i);n=H[:,:3];ax=np.array(D['axes'][i]);ax/=np.linalg.norm(ax)
        support=np.array(D['sites'][i])@n.T+.5+.5*np.sqrt(np.maximum(0,1-(n@ax)**2))
        print('tor',i,(-H[:,3]-support).min())
    for r in D['rings']:
        P=np.array(r['points'])
        allowed=np.any([np.max(P@hull(i)[:,:3].T+hull(i)[:,3],axis=1)<1e-8 for i in r['owners']],axis=0)
        print('ring',r['owners'],sum(allowed),np.linalg.norm(np.diff(np.r_[P,P[:1]],axis=0),axis=1).sum())
    if m=='C':
        parent={str(c['id']):ConvexHull(c['vertices']).equations for c in D['modes']['equal'] if c['id']>=4}
        print('parent coverage max',max(np.max(np.array(c['vertices'])@parent[str(c['parent'])][:,:3].T+parent[str(c['parent'])][:,3]) for c in S),'small max',max(vv[4:]))
for i,s in enumerate(D['sites']):
    ds=[]
    for ring in D['rings']:
        P=np.array(ring['points']);d=np.roll(P,-1,axis=0)-P
        u=np.clip(((np.array(s)-P)*d).sum(1)/(d*d).sum(1),0,1)
        ds.append(np.linalg.norm(P+u[:,None]*d-s,axis=1).min())
    print('cusp',i,ds,'rings <.01',np.flatnonzero(np.array(ds)<.01).tolist())
assert '2/3 занято' in new and 'Крупный план каспа Qs' in new
