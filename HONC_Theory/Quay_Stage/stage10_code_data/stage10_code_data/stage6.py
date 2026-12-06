"""Stage 6 shared geometry (H-Qs: from structural link to temporal interaction).
Builds on the stage 4/5 modules (common.py, cap.py) already delivered: H2 = symmetric H-Qs (C2 type), cap =
lambda-molecule N = 8 coaxial with the Qs axis X, centre (a, 0, 0), spin phi about X. Unit R = lambda/2.
New here: exact (analytic) ring-plane piercing, linking numbers by signed piercings of a spanning disk,
1D-2D / 2D-2D admissibility gap (ring-ring pairs excluded: crossings of 1D carriers are permitted, Author 05.12)."""
import numpy as np, sys
sys.path.insert(0, '/home/claude/work/hqs5')
from common import hrf, Rot, tor_dist, tor_surface, X, Y, Z, hqs, A as TA, B as TB

R0 = Rot(Z, -np.pi/2)                                   # molecule axis Y -> X (as in stage 4)
def pose(a, phi_deg): return Rot(X, np.radians(phi_deg)) @ R0, np.array([a, 0., 0.])

class Cap:
    def __init__(self, beta, N=8):
        g = hrf.build(N, beta); self.g, self.N, self.beta = g, N, beta
        R = g['rings']
        self.C = np.array([r['C'] for r in R]); self.u = np.array([r['u'] for r in R]); self.W = np.array([r['W'] for r in R])
        self.p = np.array([r['p'] for r in R], float); self.q = np.array([r['q'] for r in R], float)
        self.sg = np.array([np.sign(r['Om']) for r in R], float)
        self.TA = np.array(g['A'], float); self.TT = np.array([np.array(t)/np.linalg.norm(t) for t in g['T']])
    def ring(self, j, t, M=np.eye(3), s=np.zeros(3)):
        """points and unit tangents oriented along the ring's traversal (sign of Om)."""
        t = np.atleast_1d(np.asarray(t, float))
        P = self.C[j] + np.outer(self.p[j]*np.cos(t), self.u[j]) + np.outer(self.q[j]*np.sin(t), self.W[j])
        D = self.sg[j]*(np.outer(-self.p[j]*np.sin(t), self.u[j]) + np.outer(self.q[j]*np.cos(t), self.W[j]))
        D /= np.linalg.norm(D, axis=1)[:, None]
        return P @ M.T + s, D @ M.T
    def tori(self, M, s): return [(c @ M.T + s, ax @ M.T) for c, ax in zip(self.TA, self.TT)]
    def plane_roots(self, j, M, s, n, d):
        """parameters t where ring j (posed) crosses the plane n.x = d: n.(M(C+p cos t u+q sin t W)+s) = d, exactly."""
        al = n @ (M @ self.C[j]) + n @ s - d; be = self.p[j]*(n @ (M @ self.u[j])); ga = self.q[j]*(n @ (M @ self.W[j]))
        Rr = np.hypot(be, ga)
        if Rr < 1e-14 or abs(al) >= Rr: return []
        de = np.arctan2(ga, be); ac = np.arccos(-al/Rr)
        return [(de + ac) % (2*np.pi), (de - ac) % (2*np.pi)]

# H2 rings: first arm rings (side -1 / +1) and the Qs own ring, as planar circles with spanning disks
def arm_point(side, u):
    c = np.array([0., side, 0.]); e = -side*Y
    return c + np.cos(u)*e + np.sin(u)*X, -np.sin(u)*e + np.cos(u)*X
ARM = {s: dict(c=np.array([0., s, 0.]), n=s*Z, plane=(Z, 0.0)) for s in (-1, +1)}   # right-hand normal of the oriented ring
QS = dict(c=np.zeros(3), n=X, plane=(X, 0.0))                                      # Qs own ring, spin +X

def link_disk(cap, j, M, s, circ):
    """Lk(circle, cap ring j) = sum over piercings of the circle's disk of sign(t_cap . n_circle).
    Returns Lk and the list of piercing points (point, tangent, radial distance - 1)."""
    n, d = circ['plane']; out = []; lk = 0
    for t in cap.plane_roots(j, M, s, n, d):
        P, D = cap.ring(j, t, M, s); P, D = P[0], D[0]
        rr = np.linalg.norm(P - circ['c']) - 1.0
        if rr < 0: lk += int(np.sign(D @ circ['n']))
        out.append((P, D, rr, t))
    return lk, out

class Admissible:
    """Signed gap of the cap against H2 over all 1D-2D and 2D-2D pairs (ring-ring excluded)."""
    def __init__(self, cap, nr=2000, ns=60, nc=1500):
        self.cap = cap; H = hqs(kmax=3, own_ring=True, nr=nr); self.H = H
        self.Ht = H['tori']; self.Hr = H['rings'] + [H['own']]
        self.Hname = ['arm+ ring 1', 'arm+ ring 2', 'arm+ ring 3', 'arm- ring 1', 'arm- ring 2', 'arm- ring 3', 'Qs ring']
        self.HS = [tor_surface(c, ax, ns) for c, ax in self.Ht]
        self.CS0 = [tor_surface(c, ax, ns) for c, ax in zip(cap.TA, cap.TT)]
        tc = np.linspace(0, 2*np.pi, nc, endpoint=False); self.CR0 = [cap.ring(j, tc)[0] for j in range(cap.N)]
    def gap(self, a, phi):
        M, s = pose(a, phi); best = (np.inf, '')
        for k, (c, ax) in enumerate(self.cap.tori(M, s)):
            S = self.CS0[k] @ M.T + s
            for m, (c2, ax2) in enumerate(self.Ht):
                if np.linalg.norm(c - c2) < 2.05:
                    g = min(tor_dist(S, c2, ax2).min(), tor_dist(self.HS[m], c, ax).min())
                    if g < best[0]: best = (g, f'cap torus {k} / H torus y={c2[1]:+.0f}')
            for i, Rh in enumerate(self.Hr):
                g = tor_dist(Rh, c, ax).min()
                if g < best[0]: best = (g, f'{self.Hname[i]} / cap torus {k}')
        for j in range(self.cap.N):
            Rc = self.CR0[j] @ M.T + s
            for m, (c2, ax2) in enumerate(self.Ht):
                g = tor_dist(Rc, c2, ax2).min()
                if g < best[0]: best = (g, f'cap ring {j} / H torus y={c2[1]:+.0f}')
        return best
    def a_min(self, phi, lo=0.3, hi=4.0, it=30):
        for _ in range(it):
            m = 0.5*(lo + hi)
            if self.gap(m, phi)[0] > 0: hi = m
            else: lo = m
        return hi, self.gap(hi, phi)[1]

def cap_cycle(cap, nr=6000):
    """closed cap route by cusp switching (stage 4 rule): arc from own cusp to next cusp on each ring.
    Returns oriented polylines (molecule frame) of the route and arc lengths."""
    t = np.linspace(0, 2*np.pi, nr, endpoint=False); segs = []; L = []
    for i in range(cap.N):
        P, _ = cap.ring(i, t)
        if cap.sg[i] < 0: P = P[::-1]
        i0 = int(np.argmin(np.linalg.norm(P - cap.TA[i], axis=1))); i1 = int(np.argmin(np.linalg.norm(P - cap.TA[(i+1) % cap.N], axis=1)))
        idx = np.arange(i0, i1 if i1 >= i0 else i1 + nr) % nr; Q = P[np.r_[idx, i1 % nr]]
        segs.append(Q); L.append(np.linalg.norm(np.diff(Q, axis=0), axis=1).sum())
    return segs, np.array(L)
