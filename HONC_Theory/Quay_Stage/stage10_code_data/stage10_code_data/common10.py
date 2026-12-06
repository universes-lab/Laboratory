"""Stage 10 shared tools: rigid copies of the 8-ring lambda-molecule (beta = 63.49), exact admissibility gaps
(torus-torus refined by minimisation, ring-torus exact distance on dense rings), ring-ring linking of planar ellipses."""
import numpy as np, sys
from scipy.optimize import minimize
sys.path.insert(0, '/home/claude/work/hqs6'); sys.path.insert(0, '/home/claude/work/stage8')
from stage6 import Cap, Rot, tor_dist, tor_surface, TA, TB, X, Y, Z
cap = Cap(63.49); O = cap.TA.mean(0)                      # molecule centre; molecule axis = Y in the molecule frame
AXM = np.linalg.svd(cap.TA - O)[2][-1]; AXM = AXM*np.sign(AXM @ Y)
tt = np.linspace(0, 2*np.pi, 2000, endpoint=False)
def mol(M=np.eye(3), s=np.zeros(3)):
    """posed molecule: tori (centre, axis), rings (C, u, W, p, q, sign) and dense ring points"""
    tori = [((c - O) @ M.T + s, ax @ M.T) for c, ax in zip(cap.TA, cap.TT)]
    rings = [((cap.C[j] - O) @ M.T + s, cap.u[j] @ M.T, cap.W[j] @ M.T, cap.p[j], cap.q[j], cap.sg[j]) for j in range(cap.N)]
    pts = [C + np.outer(p*np.cos(tt), u) + np.outer(q*np.sin(tt), W) for C, u, W, p, q, _ in rings]
    return dict(tori=tori, rings=rings, pts=pts)
def frame(ax):
    ax = ax/np.linalg.norm(ax); e1 = np.cross(ax, X)
    if np.linalg.norm(e1) < 1e-6: e1 = np.cross(ax, Z)
    e1 /= np.linalg.norm(e1); return ax, e1, np.cross(ax, e1)
def tpoint(c, ax, u, v):
    ax, e1, e2 = frame(ax); r = TA + TB*np.cos(v); return c + r*np.cos(u)*e1 + r*np.sin(u)*e2 + TB*np.sin(v)*ax
def tt_gap(c1, a1, c2, a2, n=40):
    best = np.inf
    U, V = np.meshgrid(np.linspace(0, 2*np.pi, 2*n, endpoint=False), np.linspace(0, 2*np.pi, n, endpoint=False))
    for (ca, aa, cb, ab) in ((c1, a1, c2, a2), (c2, a2, c1, a1)):
        S = tor_surface(ca, aa, n); d = tor_dist(S, cb, ab)
        for i in np.argsort(d)[:3]:
            if d[i] > 6e-3:
                best = min(best, d[i]); continue
            r = minimize(lambda p: tor_dist(tpoint(ca, aa, p[0], p[1])[None, :], cb, ab)[0], [U.ravel()[i], V.ravel()[i]],
                         method='Nelder-Mead', options=dict(xatol=1e-10, fatol=1e-12, maxiter=400))
            best = min(best, r.fun)
    return best
def gap_between(A, B, extra_tori=(), extra_rings=()):
    """smallest signed gap over 2D-2D and 1D-2D pairs between organisation A and organisation B (+ extra bodies on B's side)"""
    best = (np.inf, '')
    TB_ = list(B['tori']) + list(extra_tori); RB_ = list(B['pts']) + list(extra_rings)
    for i, (c, ax) in enumerate(A['tori']):
        for k, (c2, ax2) in enumerate(TB_):
            if np.linalg.norm(c - c2) < 2.05:
                g = tt_gap(c, ax, c2, ax2)
                if g < best[0]: best = (g, f'torus {i} / torus {k}')
        for k, P in enumerate(RB_):
            g = tor_dist(P, c, ax).min()
            if g < best[0]: best = (g, f'torus {i} / ring {k}')
    for i, P in enumerate(A['pts']):
        for k, (c2, ax2) in enumerate(TB_):
            if np.linalg.norm(P.mean(0) - c2) < 3.5:
                g = tor_dist(P, c2, ax2).min()
                if g < best[0]: best = (g, f'ring {i} / torus {k}')
    return best
def lk_ellipse(R1, R2):
    """Lk of planar ellipse R1 = (C,u,W,p,q,sg) with oriented curve R2 (same tuple) by signed piercings of R1's disk"""
    C, u, W, p, q, sg = R1; n = sg*np.cross(u, W); n /= np.linalg.norm(n)
    C2, u2, W2, p2, q2, sg2 = R2
    al = n @ (C2 - C); be = p2*(n @ u2); ga = q2*(n @ W2); Rr = np.hypot(be, ga)
    if abs(al) >= Rr: return 0, []
    de = np.arctan2(ga, be); ac = np.arccos(-al/Rr); L = 0; hits = []
    for t in (de + ac, de - ac):
        P = C2 + p2*np.cos(t)*u2 + q2*np.sin(t)*W2; T = sg2*(-p2*np.sin(t)*u2 + q2*np.cos(t)*W2)
        x, y = (P - C) @ u, (P - C) @ W; r = (x/p)**2 + (y/q)**2
        hits.append((P, T, r - 1))
        if r < 1: L += int(np.sign(T @ n))
    return L, hits
def lk_core(R, torus):
    """Lk of an oriented ellipse with the axial (core) circle of a horn torus (radius TA): signed piercings of the core disk"""
    c, ax = torus; ax = ax/np.linalg.norm(ax); C2, u2, W2, p2, q2, sg2 = R
    al = ax @ (C2 - c); be = p2*(ax @ u2); ga = q2*(ax @ W2); Rr = np.hypot(be, ga)
    if abs(al) >= Rr: return 0
    de = np.arctan2(ga, be); ac = np.arccos(-al/Rr); L = 0
    for t in (de + ac, de - ac):
        P = C2 + p2*np.cos(t)*u2 + q2*np.sin(t)*W2; T = sg2*(-p2*np.sin(t)*u2 + q2*np.cos(t)*W2)
        if np.linalg.norm(P - c) < TA: L += int(np.sign(T @ ax))
    return L
