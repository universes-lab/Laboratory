"""Closed route arm(-) -> cap -> arm(+) -> cap -> arm(-) at the exact contact pose, transfer through the Qs cusp OFF.
Rules (reading R1, [G]): forward along ring orientation; at a cusp where the ring is incoming switch to the torus'
own ring; at its own cusp continue; at a ring-ring touching point pass to the other ring and go forward on it.
Arm first rings: own ring of the arm torus at y = +-2 (arrows toward Qs), so the outer cusp is their own cusp."""
import numpy as np
from scipy.optimize import minimize_scalar
from common import *
from cap_exact import capgeo, pose, cap_ring, arm_ring, rr_min
NR = 6000
def cap_polys(g):
    t = np.linspace(0, 2*np.pi, NR, endpoint=False); rings = []
    for r in g['rings']:
        P = r['C'] + np.outer(r['p']*np.cos(t), r['u']) + np.outer(r['q']*np.sin(t), r['W'])
        rings.append(P if r['Om'] > 0 else P[::-1])
    A = [np.array(a) for a in g['A']]
    cusp = [(int(np.argmin(np.linalg.norm(P - A[i], axis=1))), int(np.argmin(np.linalg.norm(P - A[(i+1) % 8], axis=1)))) for i, P in enumerate(rings)]
    ds = [np.linalg.norm(np.roll(P, -1, 0) - P, axis=1) for P in rings]
    return rings, cusp, ds
def arc(ds, i0, i1): return ds[i0:i1].sum() if i1 >= i0 else ds[i0:].sum() + ds[:i1].sum()
def walk(rings, cusp, ds, r, k, tr, tk):
    L = 0.0
    for _ in range(40):
        own, nxt = cusp[r]
        if r == tr and arc(ds[r], k, tk) <= arc(ds[r], k, nxt): return L + arc(ds[r], k, tk)
        L += arc(ds[r], k, nxt); r = (r + 1) % 8; k = cusp[r][0]
    return np.inf
for beta, phi in ((63.49, 61.0), (65.0, 62.0)):
    g = capgeo(beta)
    a = minimize_scalar(lambda a: rr_min(g, *pose(a, phi))[0], bounds=(1.25, 2.0), method='bounded', options=dict(xatol=1e-7)).x
    M, s = pose(a, phi)
    dm, jm, (tm, um) = rr_min(g, M, s, side=-1); dp, jp, (tp, up) = rr_min(g, M, s, side=+1)
    rings, cusp, ds = cap_polys(g)
    loc = lambda j, t: int(np.argmin(np.linalg.norm(rings[j] - M.T @ (cap_ring(g, j, M, s)[0](t) - s), axis=1)))
    km, kp = loc(jm, tm), loc(jp, tp)
    L_mp = walk(rings, cusp, ds, jm, km, jp, kp); L_pm = walk(rings, cusp, ds, jp, kp, jm, km)
    Lcyc = sum(arc(ds[i], *cusp[i]) for i in range(8))
    print(f'beta={beta}, phi={phi}, a*={a:.5f}: contacts cap ring {jm} / arm(-) at u={np.degrees(um)%360:.1f} deg (d={dm:.1e}); '
          f'cap ring {jp} / arm(+) at u={np.degrees(up)%360:.1f} deg (d={dp:.1e})')
    print(f'   cap route arm(-) contact -> arm(+) contact: {L_mp:.4f} R; back: {L_pm:.4f} R; closed cap route {Lcyc:.4f} R')
    arm_loop = 2*np.pi
    to_outer = np.radians((180 - np.degrees(um) % 360) % 360); to_qs = np.radians((360 - np.degrees(um) % 360) % 360)
    T = 2*arm_loop + L_mp + L_pm
    print(f'   on the arm ring from the contact (forward): to outer cusp {to_outer:.4f} R, to Qs cusp {to_qs:.4f} R, full loop {arm_loop:.4f} R')
    print(f'   closed route: 2*2pi + {L_mp:.3f} + {L_pm:.3f} = {T:.3f} R; half period {T/2:.3f} R/v;')
    print(f'   events at the Qs cusp: arm(-) at t0 + {to_qs:.3f}, arm(+) at t0 + {arm_loop + L_mp + to_qs:.3f} (R/v), period {T:.3f}: '
          f'spacing {arm_loop + L_mp:.3f} and {arm_loop + L_pm:.3f}')
