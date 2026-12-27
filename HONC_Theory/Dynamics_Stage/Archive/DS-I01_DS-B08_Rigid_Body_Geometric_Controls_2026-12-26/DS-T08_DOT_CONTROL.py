import numpy as np
from math import sin,cos,pi,sqrt
# R=1. Each complete Qf is described in the common xy-plane by
# cusp t and outward unit vector e from cusp to its own ring centre.
# Tor is rotationally invariant about z. Ring points: t+(1+cos u)e+sin u z.
P0=np.array([[0.,0.],[-2.,0.],[-4.,0.]])
E0=np.tile([1.,0.],(3,1))
def rot(theta):
    return np.array([[cos(theta),-sin(theta)],[sin(theta),cos(theta)]])
def act(P,E,pivot,ids,theta):
    Q=P.copy(); F=E.copy(); M=rot(theta)
    Q[ids]=P[pivot]+(P[ids]-P[pivot])@M.T
    F[ids]=E[ids]@M.T
    return Q,F
def check(P,E):
    assert np.max(abs(np.linalg.norm(E,axis=1)-1))<1e-10
    # ring K_i contains two antipodal cusps P_i and P_i+2e_i;
    # all actual named cusp incidences, not only count.
    names=[[j for j in range(3) if min(np.linalg.norm(P[i]-P[j]),np.linalg.norm(P[i]-P[j]-2*E[j]))<1e-9] for i in range(3)]
    assert names==[[0,1],[1,2],[2]]
    # Toroidal bodies enclosed in radius 1 balls, so nonadjacent d>=2 suffices.
    d=np.linalg.norm(P[0]-P[2]); assert d>=2-1e-10
    # Exact min distance non-linked ring to tor centre, via projection
    # onto vertical ring plane: |O-T|²+1-2|dot(O-T,e)|.
    for j in range(3):
        O=P[j]+E[j]
        for i in range(3):
            if j in names[i]:continue
            v=O-P[i]
            assert v@v+1-2*abs(v@E[j])>=1-1e-10
    # Any pair of distinct ring planes intersects along a vertical line.
    # Their intersection lies in both xy-projection segments iff segment
    # intersection; then equal z² only if radial coordinates match.
    for i in range(3):
        for j in range(i+1,3):
            M=np.column_stack([E[i],-E[j]])
            if abs(np.linalg.det(M))>1e-9:
                a,b=np.linalg.solve(M,P[j]-P[i])
                if -1e-9<=a<=2+1e-9 and -1e-9<=b<=2+1e-9:
                    if abs((a-1)**2-(b-1)**2)<1e-8:
                        assert (abs(a)<1e-8 or abs(a-2)<1e-8) and (abs(b)<1e-8 or abs(b-2)<1e-8)
            else:
                # Parallel ring planes are disjoint unless collinear.
                if abs(E[i,0]*(P[j,1]-P[i,1])-E[i,1]*(P[j,0]-P[i,0]))<1e-9:
                    # intervals can touch at endpoint only
                    u=np.dot(P[j]-P[i],E[i]);v=u+2*np.dot(E[j],E[i])
                    assert min(2,max(u,v))-max(0,min(u,v))<=1e-8
    return d-2
for ang in [60,119,120,121]:
    q,e=act(P0,E0,1,[2],ang*pi/180)
    print('angle',ang,'T0-T2',np.linalg.norm(q[0]-q[2]),'tor gap',np.linalg.norm(q[0]-q[2])-2)
    if ang<120: check(q,e)
for ang in [60,-60]:
    P,E=act(P0,E0,1,[0,1],ang*pi/180)
    check(P,E)
    print('head-side act with tail fixed',ang,'head',P[0],'tail',P[2])
# A finite four-subact sequence: two rotations about different named cusps,
# each split into complementary parts, with at least one fixed cusp.
# Assumes local changes can use different pivots; this is geometry only.
P,E=P0.copy(),E0.copy()
steps=[(0,[0],1),(0,[1,2],1),(1,[2],-1),(1,[0,1],-1)]
for sign in [1,-1]:
    for pivot,ids,factor in steps:
        theta=sign*factor*pi/3
        gaps=[]
        for u in np.linspace(0,1,121):
            Q,F=act(P,E,pivot,ids,theta*u);gaps.append(check(Q,F))
        P,E=act(P,E,pivot,ids,theta)
        print('sign',sign,'pivot',pivot,'moving',ids,'min gap',min(gaps),'head',np.round(P[0],9))
    assert np.allclose(E,E0)
    print('net displacements after four acts',np.round(P-P0,9))
assert np.allclose(P-P0,[2,0])
print('All 968 test poses: named incidences preserved; final translation +2R.')
