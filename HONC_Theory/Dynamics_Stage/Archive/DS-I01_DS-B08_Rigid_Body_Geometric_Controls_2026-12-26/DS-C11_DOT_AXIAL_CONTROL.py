"""Independent exact axial containment for two standard bubbles; R=1."""
import math
from scipy.optimize import brentq, minimize_scalar
from math import pi,sqrt
def cap(r,h): return pi*h*h*(r-h/3)
def shapes(r,s):
    d=sqrt(r*r+s*s-r*s); x=(d*d+r*r-s*s)/(2*d); a=sqrt(max(0,r*r-x*x))
    p,q=r-x,s-(d-x)
    if abs(r-s)<1e-10: w=0; ap=pi*a*a
    else:
        z=r*s/(s-r); h=a*a/(z+sqrt(max(0,z*z-a*a))); w=cap(z,h); ap=2*pi*z*h
    v=4*pi*r**3/3-cap(r,p)+w; u=4*pi*s**3/3-cap(s,q)-w
    return d,v,u,2*pi*(r*(2*r-p)+s*(2*s-q))+ap
def scaled(k,V):
    d,v,u,A=shapes(k,1.); f=(V/(v+u))**(1/3)
    return k*f,f,d*f,v/(v+u),A*f*f
def clearance(c,r,s,d):
    # At axial coordinate x the maximum y^2+z^2 required by the tor
    # and ring equals that of the corresponding unit balls.
    # Their squared cross-sectional radius functions have a common -x^2 term.
    # Difference from covering pair is convex piecewise linear; minimum occurs
    # at interval endpoints or the pair's crossing. Unit-ball envelopes cross at .5.
    X=c+(d*d+r*r-s*s)/(2*d)
    result=[]
    for a,b,o in [(-1.,.5,0.),(.5,2.,1.)]:
        for x in [a,b]+([X] if a<X<b else []):
            result.append(max(r*r-(x-c)**2,s*s-(x-c-d)**2)-(1-(x-o)**2))
    return min(result)
def best(r,s,d):
    # To cover extrema -1 and +2, centers lie within a bounded interval.
    # dense grid + refinement of each local peak, not assuming convexity.
    import numpy as np
    xx=np.linspace(-2,2,2001); yy=[clearance(c,r,s,d) for c in xx]; j=int(np.argmax(yy))
    rr=minimize_scalar(lambda c:-clearance(c,r,s,d),bounds=(xx[max(0,j-1)],xx[min(j+1,len(xx)-1)]),method='bounded',options={'xatol':1e-13})
    return max(yy[j],-rr.fun)
for V in [9*pi/4,8*pi/3]:
    for k in [1.,.99,.98,.95,.90,.80,.6,.4,.1]:
        r,s,d,t,A=scaled(k,V)
        print(f'V={V:.9f} t={t:.9f} r={r:.9f} s={s:.9f} min clearance^2={best(r,s,d):+.9f} A={A:.9f}')
    if V>8:
        k=brentq(lambda k:scaled(k,V)[0]-1,.5,1)
        r,s,d,t,A=scaled(k,V)
        print('exact r_small=1 threshold',r,s,d,t,A,'margin',best(r,s,d))
    else:
        print('equal pair: exact clearance',clearance(0,1,1,1))
# Centroid offset of free region for compact pair, if U=solid torus:
V=9*pi/4; U=pi*pi/4
print('free centroid offset if U=solid torus=',(.5*V)/(V-U)-.5)
print('proportional volume compact=',V/(8*pi/3),'equal bubble area=',27*pi/4)
