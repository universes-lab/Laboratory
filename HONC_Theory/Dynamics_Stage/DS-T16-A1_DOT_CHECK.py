# independent ellipse and phase control, R=1
from math import pi, sin, cos, hypot
from scipy.integrate import quad
from scipy.optimize import brentq
D=2.3
def ellipse(p):
    q=brentq(lambda q:quad(lambda t:hypot(p*sin(t),q*cos(t)),0,2*pi,epsabs=1e-12)[0]-2*pi,.1,3)
    return q
def minimum(a,b,c,lo,hi):
    xs=[lo,hi]
    if a>0 and lo < -b/(2*a) < hi:xs.append(-b/(2*a))
    return min(a*x*x+b*x+c for x in xs)
for p in [(D-1)/2,D/2]:
    q=ellipse(p);L=2*p
    # distance s from own cusp, z^2=(q/p)^2*s*(2p-s)
    A=1-(q/p)**2
    own=minimum(A,2*q*q/p-1,0,0,L)
    foreign=minimum(A,2*q*q/p+1-2*D,D*D-D,0,L)
    print(f'p={p:.9f} q={q:.9f} own min F={own:.3e} foreign min F={foreign:.3e}')
    assert min(own,foreign)>-1e-12
    assert (D-L<.5)==(p==D/2)
# Both traces arranged fixed; cyclic order of K1 unchanged. K2 reaches foreign cusp
# at fraction 24 on its second turn. Vary only the phase of K1 relative to K2.
M=48
for phase in (0,24):
    k=(M//2+phase)%M
    pos=(-1+cos(2*pi*k/M),0,sin(2*pi*k/M))
    dist=hypot(*pos)
    print(f'K2 in foreign cusp: K1 phase {phase}, fraction {k}, distance to cusp {dist:.6f}R')
    assert abs(dist-(2 if phase==0 else 0))<1e-12
print('same two intact upper traces; lower co-presence in the cusp not determined')
