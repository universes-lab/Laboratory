"""Independent closed-form spatial meeting check, not a physical HONC operator."""
from fractions import Fraction as F
from math import gcd,lcm
from collections import defaultdict

def events(m,n,eps):
    # Solve equality of the two opposite presentations on one period
    d=defaultdict(set)
    for i in range(m):
        for j in range(n):
            pos=(F(j,n)-F(i,m)+eps)/2 % F(1,2)
            d[pos].add((i,j))
    return dict(d)
for m,n in [(6,10),(6,4),(8,12)]:
    L=lcm(m,n);g=gcd(m,n)
    orig=events(m,n,F(0))
    assert len(orig)==L and all(len(v)==g for v in orig.values())
    moved=events(m,n,F(1,L))
    assert orig.keys()==moved.keys() and all(orig[p].isdisjoint(moved[p]) for p in orig)
    halfway=events(m,n,F(1,2*L))
    w=min(min(p,F(1,2)-p) for p in halfway)
    assert w==F(1,4*L)
    print(f'{m}/{n}: {L} sites (mod half-turn), {g} pairs per site; aliases 1/{L}; w={w}')

# Different individual pairs at successive events do not track the same position.
# In free motion with eps=0 the positions of all pairs are fixed, but differ.
d=events(6,10,F(0)); p=F(0);q=F(1,60)
assert p in d and q in d and d[p].isdisjoint(d[q])
print('Same undisturbed free pattern: different pairs at 0 and 1/60. Not correction.')
# Recurrence of finite reversible evolution: any initially observed disagreement returns
# within the orbit length. A hidden degree may temporarily absorb difference.
from itertools import permutations
S=tuple(range(6)); agree={0,1}; max_interval=0
for P in permutations(S):
    for initial in set(S)-agree:
        x=P[initial]; seen=set(); streak=0
        while x not in seen and x!=initial:
            seen.add(x)
            streak=streak+1 if x in agree else 0
            max_interval=max(max_interval,streak)
            x=P[x]
        assert x==initial
print('All 720 permutations: every disturbed state returns; max consecutive agreement:',max_interval)
