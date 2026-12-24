"""Independent checks for DS-C07; not a new physics law."""
from fractions import Fraction as F
import json
from pathlib import Path
import numpy as np
B=Path(__file__).parent
D=json.load(open(B/'DS-B04_loaded_gluon_check.json'))['report']['TREE']['geom']
T=sorted([t for t in D['tori'] if t['grp']=='W' and t['role']=='cycle'],key=lambda t:t['n'])
P=np.array([t['A'] for t in T]); U=np.array([t['T'] for t in T]); U /= np.linalg.norm(U,axis=1)[:,None]
C=np.array([r['C'] for t in T for r in D['rings'] if r['owner']==t['n']])
print('W sum super-Z:', np.linalg.norm(np.sum(C-P,axis=0)))
print('W inversion of centres:',np.max(np.linalg.norm(P+np.roll(P,2,axis=0)-2*P.mean(0),axis=1)))
print('W opposite axes |dot|:',np.abs(np.sum(U*np.roll(U,2,axis=0),axis=1)))
print('W inversion-odd tensor norm (r_i tensor u_i tensor u_i):',np.linalg.norm(np.einsum('ia,ib,ic->abc',P-P.mean(0),U,U)))
# A2: phase increments do not change relative phase when equal.
for s in (1,-1):
 for delta in (F(1,4),-F(1,4)):
  psi=[-s*j for j in range(3)]
  init=psi[-1]-psi[0]
  fin=(psi[-1]+64*(1+delta))-(psi[0]+64*(1+delta))
  print('phase tilt',s,delta,'initial',init,'exit',fin)
# P5: use exact arithmetic, contrast frozen grad to reading current arithmetic endpoints.
for sign in (1,-1):
 x=list(range(3)); c=[F(1,2)+sign*F(1,4)*(i-1) for i in range(3)]
 for n in range(4):
  slope=c[-1]-c[0]
  arc=[(c[i+1]-c[i]+F(1,2))%1-F(1,2) for i in range(2)]
  print('P5',sign,n,tuple(x),tuple(c),'endpoint slope',slope,'modular pair gradients',arc)
  c=[ci+F(1,2) for ci in c]
  for i in range(3):
   if c[i]>=1: c[i]-=1; x[i]+=sign
# Static constraints invariant under translating all coordinates; check W full ring data
shift=np.array([7.0,-2.0,4.0]); P2=P+shift; C2=C+shift
print('translated W max change relative positions',np.max(np.abs((P2[:,None,:]-C2[None,:,:])-(P[:,None,:]-C[None,:,:]))))
