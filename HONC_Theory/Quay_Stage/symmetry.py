"""Symmetry of oriented configurations: tori (centres, axis lines), rings as ORIENTED curves,
Qs spin (axial vector +X) and the Qs own ring. beta = 63.49, gluon at spin 0 (torus 0 along +X)."""
import numpy as np
from scipy.spatial import cKDTree
from common import *
def tangents(P):
    return np.roll(P, -1, 0) - np.roll(P, 1, 0)
def ring_match(Pm, rings, tol=2e-3):
    for R in rings:
        tr = cKDTree(R); d, idx = tr.query(Pm)
        if d.max() < tol:
            same = np.sum(np.einsum('ij,ij->i', tangents(Pm), tangents(R)[idx]))
            return 'same' if same > 0 else 'reversed'
    return None
def check(M, conf, spin=True):
    det = np.linalg.det(M); ok = True; notes = []
    for c, a in conf['tori']:
        c2, a2 = M @ c, M @ a
        hit = [1 for cc, aa in conf['tori'] if np.linalg.norm(cc - c2) < 1e-6 and abs(abs(aa @ a2) - 1) < 1e-6]
        if not hit: return 'no (tori)'
    rings = conf['rings'] + ([conf['own']] if conf.get('own') is not None else [])
    rev = 0
    for P in rings:
        r = ring_match(P @ M.T, rings)
        if r is None: return 'no (ring shapes)'
        rev += (r == 'reversed')
    if conf.get('own') is not None and spin:
        S2 = det * (M @ X)
        if S2 @ X < 0: notes.append('Qs spin reversed')
    if rev: notes.append(f'{rev} ring(s) reversed')
    return 'yes' if not notes else 'shapes yes; ' + ', '.join(notes)
ops = {'C2(X) = Qs axis': Rot(X, np.pi), 'C2(Y) = gluon axis': Rot(Y, np.pi), 'C2(Z)': Rot(Z, np.pi),
       'C4(Y)': Rot(Y, np.pi/2), 'S8(Y)': np.diag([1., -1, 1]) @ Rot(Y, np.pi/4), 'inversion': -np.eye(3),
       'mirror z->-z': np.diag([1., 1, -1]), 'mirror x->-x': np.diag([-1., 1, 1]), 'mirror y->-y': np.diag([1., -1, 1]),
       'C2 about torus-centre dir. 45 deg': Rot(np.array([np.cos(np.pi/4), 0, np.sin(np.pi/4)]), np.pi)}
G = gluon(63.49, 2000)
print('Gluon alone (oriented rings):')
for k, M in ops.items(): print(f'   {k:34s} {check(M, G, spin=False)}')
for h2 in ('C2', 'inv'):
    for rule in ('together', 'alternating'):
        H = hqs(kmax=3, sign_rule=rule, h2=h2, nr=2000)
        print(f'\nH-Qs alone, H2 = {h2}, sign rule = {rule}:')
        for k in ('C2(X) = Qs axis', 'C2(Y) = gluon axis', 'C2(Z)', 'inversion', 'mirror z->-z', 'mirror x->-x', 'mirror y->-y'):
            print(f'   {k:34s} {check(ops[k], H)}')
        C = dict(tori=G['tori'] + H['tori'], rings=G['rings'] + H['rings'], own=H['own'])
        print(f'Collar (gluon + H-Qs), H2 = {h2}, {rule}:')
        for k in ('C2(X) = Qs axis', 'C2(Y) = gluon axis', 'C2(Z)', 'inversion', 'mirror z->-z', 'mirror x->-x', 'mirror y->-y'):
            print(f'   {k:34s} {check(ops[k], C)}')
