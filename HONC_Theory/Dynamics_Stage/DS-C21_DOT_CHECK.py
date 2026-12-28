#!/usr/bin/env python3
"""Independent exact finite-state check of DS-C21 V1. t is a conditional observer index."""
from math import gcd

# (A,B,C,r) records all three ordered positions and C's repeat counter.
def step(s):
    a,b,c,r=s
    wait=c==0 and b!=5 and r<1
    return ((a+1)%6,(b+1)%10,c if wait else (c+1)%12,r+1 if wait else 0)

def orbit(start):
    seen={}; seq=[]; s=start
    while s not in seen:
        seen[s]=len(seq); seq.append(s); s=step(s)
    k=seen[s]
    return seq,k,seq[k:]

base,k,cyc=orbit((0,0,0,0))
assert k==0 and len(cyc)==90
at=lambda t:cyc[t%90]
base_bc={s[1:] for s in cyc}; base_abc=set(cyc)
print('baseline cycle',len(cyc),'A at BC',[s[0] for s in cyc if s[1:3]==(5,0)])
print('d  first_BC  same_BC_cycle  same_ABC_cycle  fixed_frame  A_at_BC  cyclic_shift')
counts=[0,0,0]
for d in range(1,12):
    a,b,c,_=at(300)
    seq,tr,loop=orbit((a,b,(c+d)%12,0))
    first=next(i for i,s in enumerate(seq) if s[1:3]==(5,0))
    same_bc={s[1:] for s in loop}==base_bc
    same_abc=set(loop)==base_abc
    shifts=[j for j in range(90) if all(s==at(300+tr+i+j) for i,s in enumerate(loop))]
    fixed=0 in shifts
    counts=[x+y for x,y in zip(counts,(same_bc,same_abc,fixed))]
    print(d,first,same_bc,same_abc,fixed,[s[0] for s in loop if s[1:3]==(5,0)],shifts)
assert counts==[11,4,1]
print('totals',counts)

# First-contact coverage of D(w): union of w+1 consecutive residues modulo gcd(PB,PC+w).
# Check exact modular hits independently of Claude's loop search.
for pb in range(2,31):
    for pc in range(2,31):
        for w in range(31):
            g=gcd(pb,pc+w)
            n=sum(any((a+k)%g==0 for k in range(w+1)) for a in range(pb))
            assert n==pb*min(w+1,g)//g
print('coverage formula: PB,PC=2..30; w=0..30 passed')
pb,pc,w=6,5,1; g=gcd(pb,pc+w)
print('w=1 is not universal: PB,PC,w=',pb,pc,w,'covered',pb*min(w+1,g)//g,'of',pb)
