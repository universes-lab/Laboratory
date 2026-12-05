"""Oriented symmetry check for the cap: C2 about the Qs axis maps (cap + C2-type H-Qs) onto itself,
rings compared as oriented curves, Qs spin as an axial vector. Any spin phi of the cap."""
import numpy as np
from scipy.spatial import cKDTree
from common import *
from cap import molecule, R0
def tang(P): return np.roll(P, -1, 0) - np.roll(P, 1, 0)
def check(M, conf):
    for c, a in conf['tori']:
        if not any(np.linalg.norm(cc - M @ c) < 1e-6 and abs(abs(aa @ (M @ a)) - 1) < 1e-6 for cc, aa in conf['tori']): return 'no (tori)'
    rings = conf['rings'] + [conf['own']]; rev = 0
    for P in rings:
        Pm = P @ M.T; hit = None
        for R in rings:
            d, i = cKDTree(R).query(Pm)
            if d.max() < 2e-3: hit = np.sum(np.einsum('ij,ij->i', tang(Pm), tang(R)[i])) > 0; break
        if hit is None: return 'no (ring shapes)'
        rev += (not hit)
    spin_ok = np.linalg.det(M) * (M @ X) @ X > 0
    return 'yes' if (rev == 0 and spin_ok) else f'shapes yes; reversed rings {rev}; spin kept {spin_ok}'
H = hqs(kmax=3, sign_rule='together', h2='C2', nr=2000)
for N in (4, 8):
    Gm = molecule(N, 65.0, 2000)
    for phi in (0.0, 13.0, 73.5):
        M = Rot(X, np.radians(phi)) @ R0; s = np.array([1.47, 0, 0])
        C = dict(tori=[(c @ M.T + s, a @ M.T) for c, a in Gm['tori']] + H['tori'],
                 rings=[r @ M.T + s for r in Gm['rings']] + H['rings'], own=H['own'])
        print(f'cap N={N}, phi={phi:5.1f}: C2 about the Qs axis -> {check(Rot(X, np.pi), C)}')
