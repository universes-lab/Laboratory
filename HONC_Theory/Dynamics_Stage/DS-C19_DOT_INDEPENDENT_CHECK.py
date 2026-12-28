"""DS-C19 independent check. Conditional geometry, not an HONC law."""
from math import *
from scipy.optimize import brentq
from scipy.special import ellipe, ellipeinc

def lam(beta):
    g=sin(radians(beta))*cos(pi/8)
    c=(1+sqrt(1-g*g))/2
    # Use endpoint angle rather than Claude's p-root; solve stand perimeter.
    def perimeter(p,q):
        h=((p-q)/(p+q))**2
        return pi*(p+q)*(1+3*h/(10+sqrt(4-3*h)))
    if not g:
        p=c;q=brentq(lambda q: perimeter(p,q)-2*pi,1.e-6,10);theta=0
    else:
        slope=sqrt(1-g*g)/g
        def pq(theta):
            p=c/cos(theta);return p,p*slope*tan(theta)
        theta=brentq(lambda theta:perimeter(*pq(theta))-2*pi,1.e-10,pi/2-1.e-8)
        p,q=pq(theta)
    # Exact elliptic-integral normalization, no Simpson grid.
    # speed p sqrt(1-(1-q²/p²) cos²θ)
    m=1-(q/p)**2
    return ellipeinc(pi/2-theta,m)/(2*ellipe(m))

for beta in (0,30,60,63.49,65,66.54,67,71.3):
    print(f'beta={beta:.2f} lambda={lam(beta):.10f}')
for n,m in [(6,13),(10,21),(12,26),(12,25)]:
    beta=brentq(lambda b:lam(b)-m/(8*n),59,68)
    print(f'N={n} m={m} beta={beta:.8f} residual={abs(8*n*lam(beta)-m):.3g}')
l=lam(65);n=6
gap=abs(8*n*l-round(8*n*l))
print(f'beta=65, N=6 closure error {gap/n:.8f} turns = {gap:.8f} passage periods')
assert abs(lam(60)-.271193)<1e-6 and abs(lam(65)-.259010)<1e-6
# Each fully occupied ring has one visiting fraction per slot at each cusp;
# relative correspondence is an additional physical premise, not arbitrary labels.
def pairsets(m,n):
    A={(k%m,k%n) for k in range(lcm(m,n))}
    B={((k+m//2)%m,(k+n//2)%n) for k in range(lcm(m,n))}
    return A,B
for m,n in [(6,10),(6,4),(8,12),(4,8)]:
    A,B=pairsets(m,n)
    g=gcd(m,n)
    assert (A==B)==((m//2-n//2)%g==0)
    assert len(A)==len(B)==lcm(m,n)
    assert A==B or not A&B
    print(f'Z {m}/{n}: {len(A)} pairs per cusp, common {len(A&B)}, gcd={g}')
