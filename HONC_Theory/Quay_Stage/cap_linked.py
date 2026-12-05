"""At the exact ring-ring contact: tangents (orientation), Gauss linking number of the touching cap ring with the arm
first ring just above / below the contact height, the admissible region on the linked side, and the spin window there."""
import numpy as np
from scipy.spatial import cKDTree
from common import *
from cap_exact import capgeo, pose, cap_ring, arm_ring, rr_min, others
def poly(f, n=1500):
    t = np.linspace(0, 2*np.pi, n, endpoint=False); return np.array([f(x) for x in t])
def gauss_lk(P, Q):
    dP = np.roll(P, -1, 0) - P; dQ = np.roll(Q, -1, 0) - Q; mP = P + dP/2; mQ = Q + dQ/2
    R = mP[:, None, :] - mQ[None, :, :]; cr = np.cross(dP[:, None, :], dQ[None, :, :])
    return np.sum(np.einsum('ijk,ijk->ij', R, cr)/np.linalg.norm(R, axis=2)**3)/(4*np.pi)
def oriented_poly(g, j, M, s, n=1500):
    f, _ = cap_ring(g, j, M, s); P = poly(f, n); return P if g['rings'][j]['Om'] > 0 else P[::-1]
for beta, phi in ((63.49, 61.0), (65.0, 62.0)):
    g = capgeo(beta)
    from scipy.optimize import minimize_scalar
    a_star = minimize_scalar(lambda a: rr_min(g, *pose(a, phi))[0], bounds=(1.25, 2.0), method='bounded', options=dict(xatol=1e-7)).x
    d, j, (t, u) = rr_min(g, *pose(a_star, phi))
    f, df = cap_ring(g, j, *pose(a_star, phi)); fa, dfa = arm_ring(-1)
    tc, ta = df(t)/np.linalg.norm(df(t)), dfa(u)/np.linalg.norm(dfa(u))
    print(f'beta={beta}, phi={phi}: contact height a*={a_star:.6f}, distance {d:.1e}; cap ring {j} with the - arm first ring')
    print(f'   contact point {f(t).round(4)}; arm-ring parameter u={np.degrees(u)%360:.1f} deg '
          f'(0 = Qs cusp, 180 = outer cusp; forward = increasing u)')
    print(f'   oriented tangents: cap {tc.round(3)}, arm {ta.round(3)}; angle {np.degrees(np.arccos(np.clip(tc@ta, -1, 1))):.1f} deg')
    A = poly(fa)
    for da in (+0.05, -0.05, -0.15):
        M, s = pose(a_star + da, phi); print(f'   a = a*{da:+.2f}: Lk(cap ring {j}, - arm first ring) = {gauss_lk(oriented_poly(g, j, M, s), A):+.3f}')
    # admissible linked region: a below a*, scan phi; record min other gap and min ring-ring (must stay > 0 inside)
    print('   linked side, admissible spins at fixed a (others >= 0 and both cap-arm ring distances > 0):')
    for a in (a_star - 0.02, a_star - 0.06, a_star - 0.10, a_star - 0.15):
        okp = []
        for ph in np.arange(phi - 12, phi + 12.01, 0.5):
            M, s = pose(a, ph); o = others(g, M, s)[0]; r = rr_min(g, M, s)[0]
            lk = gauss_lk(oriented_poly(g, j, M, s, 800), poly(fa, 800))
            if o >= 0 and r > 1e-4 and abs(lk) > 0.5: okp.append(ph)
        print(f'      a={a:.3f}: ' + (f'{min(okp):.1f}..{max(okp):.1f} deg ({len(okp)} of 49 samples)' if okp else 'none'), flush=True)
