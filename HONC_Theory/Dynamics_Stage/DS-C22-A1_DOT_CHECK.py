#!/usr/bin/env python3
"""Read-only comparison of author-provided XLS and DS-C22 conditional model IV."""
from itertools import permutations, product
from fractions import Fraction as Q
import runpy, contextlib, io, xlrd, sys
from pathlib import Path
base=Path(__file__).parent
source=Path(sys.argv[1]) if len(sys.argv)>1 else base/'gluon1.xls'
s=xlrd.open_workbook(str(source)).sheet_by_index(0)
sg=lambda st: tuple(1 if c=='+' else -1 for c in st.strip())
rows=[]
for i in range(8):
 x=sg(s.cell_value(5,1+2*i))[0]; yz=sg(s.cell_value(6,2+2*i)); xn=sg(s.cell_value(5,3+2*i))[0]
 rows.append((int(s.cell_value(8,1+2*i)),(x,*yz),s.cell_value(9,1+2*i)))
 rows.append((int(s.cell_value(10,2+2*i)),(xn,*yz),s.cell_value(11,2+2*i)))
d={}
for i,v,f in rows:
 assert d.get(v,f)==f
 d[v]=f
 print(i,''.join('+' if x==1 else '-' for x in v),f)
sym=[(p,a) for p in permutations(range(3)) for a in product([-1,1],repeat=3)
 if all(d[tuple(a[i]*v[p[i]] for i in range(3))]==f for v,f in d.items())]
assert sym==[((0,1,2),(1,1,1)),((1,0,2),(-1,-1,-1))]
print('48 signed permutations: stabilizer',sym)
for axes in [(0,1),(0,2),(1,2)]:
 v={}
 for k,f in d.items():v.setdefault(tuple(k[i] for i in axes),set()).add(f)
 print('axes',axes,'ambiguous pairs',sum(len(fs)>1 for fs in v.values()))
for i,v,f in rows[::2]:
 t=(-v[1],-v[0],-v[2]); print('own',i,'maps to', [j for j,u,_ in rows if u==t])
# Static table unchanged under choices of Ch/C; preserving the repeated four-link pattern:
counts={}
for v in product([0,1],repeat=4):
 w=2*sum(v); counts[w]=counts.get(w,0)+1
print('half-turn symmetric binary records, w counts',counts)

with contextlib.redirect_stdout(io.StringIO()):
 prior=base/'DS-C22_DOT_CHECK.py'
 if not prior.exists():prior=base.parent/'ds-c22'/'DS-C22_DOT_CHECK.py'
 a=runpy.run_path(str(prior))
for label,ell in [('60.1413',Q(3)),('65',Q(35675130064,10**10)),('69.08',Q(4))]:
 st=a['reach'](a['start'](ell,4),ell,Q(400)); orig=a['orbit'](st,ell)
 same=[0,0,0]; restored=[]
 for i in range(8):
  for q in range(1,16):
   st2=list(st);kind,d2=st2[i];st2[i]=(kind,max(d2,Q(400))+Q(q,2))
   x=a['orbit'](tuple(st2),ell)
   same=[n+int(x[j]==orig[j]) for j,n in enumerate(same)]
   if x[1]==orig[1]:restored.append((i+1,str(Q(q,2))))
 print(label,'mean',float(orig[0]),'same mean/journal/full relative cycle',same,'of 120')
 if len(restored)<120:print('restored cases (K, delay):',restored)
