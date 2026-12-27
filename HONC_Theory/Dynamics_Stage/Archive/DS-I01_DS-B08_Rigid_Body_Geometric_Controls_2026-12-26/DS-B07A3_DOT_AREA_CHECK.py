import numpy as np
from scipy.integrate import quad
from numpy.polynomial import Polynomial as P
for s in (1.1,1.15):
    A=6/np.pi-s
    b,c,d=np.linalg.solve([[4,8,16],[1/3,1/4,1/5],[7/3,15/4,31/5]],[-s,4/np.pi-s,4/np.pi-s])
    t=P([0,1]); l=s*(t-t*t/4)+A*t*(2-t)**2;r=s+b*t*t+c*t**3+d*t**4
    area=lambda p: np.pi*quad(lambda t: np.sqrt(max(0,4*p(t)+p.deriv()(t)**2)),0,2,epsabs=1e-10)[0]
    vol=lambda q,a,b: np.pi*(q.integ()(b)-q.integ()(a))
    V=[vol(l,0,2),vol(r,0,1),vol(r,1,2)]
    assert np.allclose(V,[8,4,4])
    assert abs(l(2)-r(0))<1e-12 and abs(l.deriv()(2))<1e-12 and abs(r.deriv()(0))<1e-12
    assert min(l.deriv(2)(2),r.deriv(2)(0))>0
    assert s/2-(s/4-1)**2/(4*A)>0 and A>s/4
    assert min(b,b+c+d)>0 and d<0 and s>1
    quotient,rem=np.polynomial.polynomial.polydiv([s,0,b,c,d],[2,-1])
    assert min(quotient)>0 and np.max(np.abs(rem))<1e-12
    print(s,V,area(l)+area(r),l.deriv(2)(2),r.deriv(2)(0))
