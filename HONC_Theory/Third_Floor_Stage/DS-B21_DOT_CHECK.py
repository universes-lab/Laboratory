"""Independent DS-B21 control: exact embedded data and five continuous routes; uses only original DS-C33 geometry and previous independent analytic formulas."""
import json, re, hashlib, os
from pathlib import Path
D=json.load(open('DS-B21_CLAUDE_B_DATA.json'))
h=Path('DS-B21_Node_v0_1.html').read_text(); m=list(re.finditer(r'const\s+D\s*=\s*(\{)',h))[-1]; embedded,_=json.JSONDecoder().raw_decode(h[m.start(1):]); assert embedded==D
base=Path('../ds-c33/DS-C33_CLAUDE_A_COORDS.json'); J=json.loads(base.read_bytes()); assert hashlib.sha256(base.read_bytes()).hexdigest()==D['sha']; assert all(J[k]==v for k,v in D['source'].items())
print('All embedded dataset and all 9 source fields equal original DS-C33, source SHA verified')
# independent trajectory parameterization, sampling bound and tor distances from DS-C33_DOT_CHECK.py
src=Path('../ds-c33/DS-C33_DOT_CHECK.py').read_text().split('old=json.load')[0].replace("open('DS-C33_CLAUDE_A_COORDS.json')","open('../ds-c33/DS-C33_CLAUDE_A_COORDS.json')")
exec(src)
for r in D['routes']:
    p=np.array(r['path']); lb=path_bound(p)
    d=np.diff(p,axis=0); u=d[np.flatnonzero(np.linalg.norm(d,axis=1)>1e-10)[-1]]; u=u/np.linalg.norm(u); m=min((p[-1]-A)@u); g=min((p[-1]-guest)@u)
    assert lb>1 and m>2 and g>2 and r['low']>.99*lb and r['low']<lb+.001
    print(r['name'], 'continuous clearance >=',round(lb,7),'reported',round(r['low'],7),'end behind all centers min',round(min(m,g),5))
for k,v in D['modes'].items():
    groups=[len(c['windows']) for c in v['cells']]; print(k,'window counts',groups)
    assert groups==({'A':[2,2,2,1],'B':[2,2,2,1],'C':[2,3,2,2]}[k])
