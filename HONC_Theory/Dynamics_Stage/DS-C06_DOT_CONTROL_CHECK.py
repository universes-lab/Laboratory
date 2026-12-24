"""Independent exact controls, not a physical law. Uses only Python stdlib."""
from fractions import Fraction as F

def wrap(x,M): return (x+F(M,2))%M-F(M,2)
def phase(j,n,L,M,s,continuous):
    k=F(j*M,L) if continuous else (j*M)//L
    return (n-s*k)%M
def simulate(L,M,s,delta,W,continuous=True,initial=F(0)):
    j=0; psi=initial; moves=0; dirs=[]
    for n in range(1,W+1):
        psi+=1+delta
        errs={d:abs(wrap(psi-phase((j+d)%L,n,L,M,s,continuous),M)) for d in (0,-1,1)}
        mn=min(errs.values())
        winners=[d for d,e in errs.items() if e==mn]
        d=winners[0] if len(winners)==1 else 0
        if d: j+=d; moves+=1;dirs.append(d)
    return moves,F(j,L),set(dirs)
for L in (8,16,32,64,128,256):
    print("CONT",L,simulate(L,16,1,F(1,4),128))
for L in (8,16,17,18,24,32,64):
    print("FLOOR",L,simulate(L,16,1,F(1,4),128,False))
for s in (1,-1,0):
    print("SIGN",s,simulate(16,16,s,F(1,4),128),simulate(16,16,s,-F(1,4),128))
for s in (1,-1):
    print("alias L4",s,wrap(phase(1,0,4,16,s,True)-phase(3,0,4,16,s,True),16)/2)
print("zero delta, initially mismatched",simulate(16,16,1,F(0),16,True,F(3,2)))
# Local phase chart in a hypothetical 2D adjacency graph, no preselected ring.
# from X (radius r, azimuth 0) two adjacent candidate sites share azimuth -2pi/16,
# but have distinct radii; phase as in P2' depends only on angle.
M=16;n=3;psi=F(15,4)
for label,phase_delay in [('current',0),('right',-1),('left same radius',1),('left inward',1)]:
    print('neighbor',label,'P=',n+phase_delay,'error=',abs(wrap(psi-(n+phase_delay),M)))
