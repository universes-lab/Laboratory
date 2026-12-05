"""Event timelines (times in R/v) for (a) a standalone gluon, (b) symmetric H2 (alternatives A and B),
(c) H2 with the cap at the exact contact (beta 63.49, phi 61), transfer through the Qs cusp OFF.
Events: cusp passages, contact transfers. Route rules as in stage 4 (reading R1, [G])."""
import numpy as np
from scipy.optimize import minimize_scalar
from common import *
from cap_exact import capgeo, pose, cap_ring, rr_min
from cap_route import cap_polys, arc
beta, phi = 63.49, 61.0
g = capgeo(beta); rings, cusp, ds = cap_polys(g)
fwd = [arc(ds[i], *cusp[i]) for i in range(8)]; Lc = sum(fwd)
print(f'(a) standalone gluon, beta={beta}: closed route {Lc:.3f}; cusp events every {fwd[0]:.3f} (8 per period); period {Lc:.3f}')
print(f'(b) symmetric H2: A (transfer at Qs): one loop 4*pi = {4*np.pi:.3f}, Qs events every {2*np.pi:.3f} alternating arms;')
print(f'                  B (no transfer): two independent loops 2*pi = {2*np.pi:.3f}; Qs events from each arm every {2*np.pi:.3f}, relative phase free')
a = minimize_scalar(lambda a: rr_min(g, *pose(a, phi))[0], bounds=(1.25, 2.0), method='bounded', options=dict(xatol=1e-7)).x
M, s = pose(a, phi)
dm, jm, (tm, um) = rr_min(g, M, s, side=-1); dp, jp, (tp, up) = rr_min(g, M, s, side=+1)
loc = lambda j, t: int(np.argmin(np.linalg.norm(rings[j] - M.T @ (cap_ring(g, j, M, s)[0](t) - s), axis=1)))
km, kp = loc(jm, tm), loc(jp, tp)
ev = []; tcur = 0.0
def cap_half(r, k, tr, tk, label):
    global tcur
    for _ in range(20):
        own, nxt = cusp[r]
        if r == tr and arc(ds[r], k, tk) <= arc(ds[r], k, nxt):
            tcur += arc(ds[r], k, tk); ev.append((tcur, f'contact: cap ring {tr} -> arm {label}')); return
        tcur += arc(ds[r], k, nxt); r = (r + 1) % 8; k = cusp[r][0]; ev.append((tcur, f'cap cusp {r} (ring {r-1 if r else 7} -> {r})'))
def arm_loop(u0, label):
    global tcur
    to_outer = np.radians((180 - np.degrees(u0)) % 360); to_qs = np.radians((360 - np.degrees(u0)) % 360)
    ev.append((tcur + to_outer, f'outer cusp of arm {label} (own, continue)')); ev.append((tcur + to_qs, f'Qs cusp from arm {label} (transfer off)'))
    tcur += 2*np.pi; ev.append((tcur, f'contact: arm {label} -> cap ring {jm if label == "-" else jp}'))
ev.append((0.0, f'contact: arm - -> cap ring {jm}'))
cap_half(jm, km, jp, kp, '+'); arm_loop(up % (2*np.pi), '+'); cap_half(jp, kp, jm, km, '-'); arm_loop(um % (2*np.pi), '-')
print(f'(c) H2 + cap (beta {beta}, phi {phi}, a* {a:.4f}): one closed route, period {tcur:.3f}')
for t, e in sorted(ev): print(f'      t = {t:7.3f}  {e}')
qs = [t for t, e in ev if e.startswith('Qs')]
print(f'    Qs events at {[round(x, 3) for x in sorted(qs)]}: spacing {np.diff(sorted(qs))[0]:.3f} and {tcur - np.diff(sorted(qs))[0]:.3f}')
for b2 in (63.0, 64.0, 65.0, 66.0):
    g2 = capgeo(b2); r2, c2, d2 = cap_polys(g2); L2 = sum(arc(d2[i], *c2[i]) for i in range(8))
    print(f'    cap beta {b2}: L_cyc {L2:.3f} -> composite period {4*np.pi + L2:.3f}, Qs interval {2*np.pi + L2/2:.3f}')
