"""Independent finite tests for DS-C23. No physics or new rules asserted."""
from fractions import Fraction as F
from itertools import product

# A half-unit lattice. Fixed relative addresses cannot occupy both cusps.
assert not any({0,70} <= {(u+16*k)%96 for k in range(6)} for u in range(96))
print("Fixed equally spaced marks: 0/96 simultaneous phases.")
# Exhaust all strictly ordered 6-tuples of positive half-unit gaps with both cusps.
# Four gaps on length 35 and two on length 13.
def compositions(total,n):
    if n==1:
        yield (total,)
    else:
        for i in range(1,total-n+2):
            for rest in compositions(total-i,n-1):
                yield (i,)+rest
a=max(min(g) for g in compositions(70,4))
b=max(min(g) for g in compositions(26,2))
assert (a,b)==(17,13)
print("Spatial bound on half-unit grid:", F(min(a,b),2))
witness=(F(35,4),)*4+(F(13,2),)*2
assert sum(witness)==48 and min(witness)==F(13,2)
print("Exact continuous witness:", ', '.join(map(str,witness)))
# Full and exclusive assignment with immediate next-or-stay steps.
for n in range(2,15):
    valid=[v for v in product((0,1),repeat=n) if len({(i+d)%n for i,d in enumerate(v)})==n]
    assert len(valid)==2
print("Full exclusive nearest-neighbor ring: two admissible updates, N=2..14.")
# Kelly third case: full spatial support does not alone identify state changes.
# Ordered identities remain at every site; a local value changes.
old=tuple((i,0) for i in range(6))
new=tuple((i,int(i==2)) for i in range(6))
assert tuple(i for i,_ in old)==tuple(i for i,_ in new)
assert len({i for i,_ in new})==6 and old!=new
assert old[0]==new[0] and old[2]!=new[2]
print("Full occupancy and fixed ordering coexist with a local change of value; not an address move.")
