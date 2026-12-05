"""Contacts between the collar and the H-Qs at the centre (y = 0): for each spin phi where the free region ends,
the touching pairs (within 0.01 of the minimum). Is a ring-ring contact with BOTH arms possible at one pose?"""
import numpy as np
from scipy.spatial import cKDTree
from common import *
def contacts(beta, phi, y=0.0, x=0.0, near=0.01):
    G = gluon(beta, 1500); H = hqs(kmax=3, own_ring=True, nr=1500)
    M = Rot(Y, np.radians(phi)); s = np.array([x, y, 0.])
    GR = [r @ M.T + s for r in G['rings']]; GT = [(c @ M.T + s, a @ M.T) for c, a in G['tori']]
    res = []
    for k, R in enumerate(H['rings']):
        side = '+arm' if R[:, 1].mean() > 0 else '-arm'
        for j, Q in enumerate(GR):
            d = cKDTree(Q).query(R)[0].min(); res.append((d, f'ring-ring {side} ring{k} / gluon ring{j}'))
        for j, (c, a) in enumerate(GT):
            res.append((tor_dist(R, c, a).min(), f'arm ring {side}{k} / gluon torus{j}'))
    for j, Q in enumerate(GR):
        for k, (c, a) in enumerate(H['tori']):
            res.append((tor_dist(Q, c, a).min(), f'gluon ring{j} / H torus at y={c[1]:+.0f}'))
    res.sort(); m = res[0][0]
    return m, [r for r in res if r[0] < m + near]
for beta in (63.49, 65.0):
    # find spins at y=0 with minimal gap (closest approach) on a fine grid
    G = gluon(beta, 500); P = Pair(hqs(kmax=3, own_ring=True), G)
    ph = np.arange(0, 90, 0.5); gaps = np.array([P.gap(Rot(Y, np.radians(p)), np.zeros(3))[0] for p in ph])
    loc = [i for i in range(len(ph)) if gaps[i] <= gaps[i-1] and gaps[i] <= gaps[(i+1) % len(ph)]]
    print(f'beta={beta}: local minima of the gap over spin at y=0:')
    for i in loc:
        m, lst = contacts(beta, ph[i])
        sides = sorted(set(('+' if '+arm' in t or 'y=+' in t else '-' if '-arm' in t or 'y=-' in t else '0') for _, t in lst))
        print(f'   phi={ph[i]:5.1f}: gap {m:+.3f}; arms touched {sides}; pairs: ' + '; '.join(t for _, t in lst[:6]))
