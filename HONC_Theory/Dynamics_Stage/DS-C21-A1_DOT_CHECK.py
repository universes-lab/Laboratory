#!/usr/bin/env python3
"""Independent return-map control of DS-C21-A1; not a physical law."""
from math import gcd

def release(b,pb,W):
    for _ in range(pb):
        if b not in W: return b
        b=(b+1)%pb
    raise ValueError("no release")

def cycles(pb,pc,W):
    # Return map of arrival of C at its distinguished position.
    # A and B have no feedback; C advances pc positions from release to next arrival.
    F={b:(release(b,pb,W)+pc)%pb for b in range(pb)}
    loops=set()
    for b in F:
        seen={}; seq=[]
        while b not in seen:
            seen[b]=len(seq);seq.append(b);b=F[b]
        loops.add(frozenset(seq[seen[b]:]))
    return loops

def all_W(pb):
    for mask in range(1,1<<pb):
        W={b for b in range(pb) if (mask>>b)&1}
        if len(W)<=pb-2: yield W

cases=list(all_W(10))
assert len(cases)==1012 and all(len(cycles(10,12,W))==1 for W in cases)
print("Return map 10/12: all starting B phases, all 1012 allowed W have unique recurrent arrival cycle.")
checks=0
for pb in range(3,41):
    for pc in range(2,41):
        for N in range(1,pb):
            assert (len(cycles(pb,pc,set(range(N-1))))==1)==(N>=gcd(pb,pc))
            checks+=1
print("Single-series criterion confirmed independently:",checks,"period/length cases, PB=3..40, PC=2..40.")
assert len(cycles(5,6,set()))==1
print("Coprime 5/6: even N=1 gives unique recurrent joint cycle; a free coincidence is not holding.")
for pb in range(3,11):
    found=False
    for pc in range(2,13):
        for W in all_W(pb):
            # Two or more separated runs; a larger gcd than the largest repeat series.
            starts=[b for b in W if (b-1)%pb not in W]
            if len(starts)<2: continue
            Nmax=max(next(i for i in range(1,pb) if (b+i)%pb not in W)+1 for b in starts)
            if gcd(pb,pc)>Nmax and len(cycles(pb,pc,W))>1:
                print("Different periods, nonempty W not sufficient:",pb,pc,sorted(W),"Nmax",Nmax,"gcd",gcd(pb,pc),"cycles",sorted(map(sorted,cycles(pb,pc,W))))
                found=True;break
        if found: break
    if found: break
assert found

# Actual projected pair frames of W3 (F across the wrap), using the
# source rule solely to show ambiguity in upper observation.
W={9,0,1,2,3,4}
def proj_b(b):return 'F' if b in W or b==5 else str(b)
def step(s):
    a,b,c=s
    return (a+1)%6,(b+1)%10,c if c==0 and b in W else (c+1)%12
s=(0,0,0); states=[]
while s not in states:
    states.append(s);s=step(s)
assert s==states[0] and len(states)==30
terminal=[(s,step(s)) for s in states if s[1] in (4,5) and s[2]==0]
assert len(terminal)==2 and terminal[0][0][2]==terminal[1][0][2]==0
for s,t in terminal:
    print("Actual ABC transition",s,"->",t,": projected BC",(proj_b(s[1]),s[2]),"->",(proj_b(t[1]),t[2]))
print("Same projected BC, distinct continuations; A advances in both.")
