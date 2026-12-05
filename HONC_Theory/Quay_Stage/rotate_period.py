"""If the whole node co-rotates about the Qs axis with Omega and the running state keeps the budget
v_rel^2 + (Omega*rho)^2 = C^2 (D3 applied to the running state, [G]), the composite period becomes
T(Omega) = integral dl / sqrt(1 - (Omega*rho)^2) along the closed route (C = 1). rho = distance from the X axis."""
import numpy as np
from scipy.optimize import minimize_scalar
from common import *
from cap_exact import capgeo, pose, cap_ring, rr_min
from cap_route import cap_polys, arc
beta, phi = 63.49, 61.0
g = capgeo(beta); rings, cusp, ds = cap_polys(g)
a = minimize_scalar(lambda a: rr_min(g, *pose(a, phi))[0], bounds=(1.25, 2.0), method='bounded', options=dict(xatol=1e-7)).x
M, s = pose(a, phi)
dm, jm, (tm, um) = rr_min(g, M, s, -1); dp, jp, (tp, up) = rr_min(g, M, s, +1)
loc = lambda j, t: int(np.argmin(np.linalg.norm(rings[j] - M.T @ (cap_ring(g, j, M, s)[0](t) - s), axis=1)))
km, kp = loc(jm, tm), loc(jp, tp)
pts = []
def seg(r, i0, i1):
    n = len(rings[r]); idx = np.arange(i0, i1 if i1 >= i0 else i1 + n) % n; pts.append((rings[r][idx] @ M.T) + s)
def half(r, k, tr, tk):
    for _ in range(20):
        own, nxt = cusp[r]
        if r == tr and arc(ds[r], k, tk) <= arc(ds[r], k, nxt): seg(r, k, tk); return
        seg(r, k, nxt); r = (r + 1) % 8; k = cusp[r][0]
def armloop(side, u0):
    u = np.linspace(u0, u0 + 2*np.pi, 4000); c = np.array([0., side, 0.]); e = -side*Y
    pts.append(c + np.outer(np.cos(u), e) + np.outer(np.sin(u), X))
half(jm, km, jp, kp); armloop(+1, up); half(jp, kp, jm, km); armloop(-1, um)
P = np.vstack(pts); dl = np.linalg.norm(np.diff(P, axis=0), axis=1); rho = np.hypot(P[:-1, 1], P[:-1, 2])
T0 = dl.sum(); print(f'route length {T0:.3f}; max distance from the Qs axis along the route {rho.max():.3f} (cap outer radius limits Omega < {1/3.04:.3f})')
for Om in (0.05, 0.1, 0.2, 0.3):
    T = np.sum(dl/np.sqrt(1 - (Om*rho)**2)); print(f'   Omega = {Om:.2f} C/R: T = {T:.3f} R/C (x{T/T0:.4f}); Qs event interval {T/2:.3f}')
