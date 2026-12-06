"""Shared geometry for the H-Qs second stage. Unit R = 1 (= lambda/2); horn tori a = b = 1/2.
Gluon: honc_ring_field.build (task R-1 geometry, ring orientation Om: neighbouring rings go 'together').
H-Qs: Qs at origin, axis X; arms along +-Y; arm tori every 2R with axes X; arm rings radius 1 in the XY plane
through neighbouring cusps (tangent to the torus axes there); Qs own ring on its outer equator (YZ plane)."""
import numpy as np, importlib.util, sys, os
from scipy.spatial import cKDTree
LAB = '/home/claude/universes-lab/laboratory/HONC_Theory'
spec = importlib.util.spec_from_file_location('hrf', os.path.join(LAB, 'honc_ring_field.py'))
hrf = importlib.util.module_from_spec(spec); spec.loader.exec_module(hrf)
A = B = 0.5; X = np.array([1., 0, 0]); Y = np.array([0., 1, 0]); Z = np.array([0., 0, 1])

def Rot(ax, ang):
    ax = np.asarray(ax, float)/np.linalg.norm(ax); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    return np.eye(3) + np.sin(ang)*K + (1-np.cos(ang))*K@K

def tor_dist(P, c, ax):
    d = P - c; z = d @ ax; rho = np.linalg.norm(d - np.outer(z, ax), axis=1)
    return np.sqrt((rho - A)**2 + z**2) - B

def tor_surface(c, ax, n=44):
    ax = ax/np.linalg.norm(ax); e1 = np.cross(ax, X)
    if np.linalg.norm(e1) < 1e-6: e1 = np.cross(ax, Z)
    e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1)
    U, V = np.meshgrid(np.linspace(0, 2*np.pi, 2*n, endpoint=False), np.linspace(0, 2*np.pi, n, endpoint=False))
    U, V = U.ravel(), V.ravel(); r = A + B*np.cos(V)
    return c + np.outer(r*np.cos(U), e1) + np.outer(r*np.sin(U), e2) + np.outer(B*np.sin(V), ax)

def gluon(beta, nr=500):
    g = hrf.build(8, beta); t = np.linspace(0, 2*np.pi, nr, endpoint=False); rings = []
    for r in g['rings']:
        P = r['C'] + np.outer(r['p']*np.cos(t), r['u']) + np.outer(r['q']*np.sin(t), r['W'])
        rings.append(P if r['Om'] > 0 else P[::-1])      # oriented point sequence
    tori = [(np.array(a), np.array(T)/np.linalg.norm(T)) for a, T in zip(g['A'], g['T'])]
    return dict(tori=tori, rings=rings, Rc=g['Rc'])

def hqs(kmax=3, sign_rule='together', h2='C2', qs=True, nr=500, stoppers=(), own_ring=True):
    """Oriented H-Qs. Arm ring k joins tori at y=2k and y=2k+2 (k = -kmax..kmax-1).
    h2='C2': both first rings pass the Qs cusp with tangent +X; 'inv': arm at y<0 passes with -X.
    sign_rule: tangents of consecutive rings at their shared cusp equal ('together') or opposite ('alternating')."""
    t = np.linspace(0, 2*np.pi, nr, endpoint=False)
    tori = [(np.array([0., 2.*k, 0.]), X) for k in range(-kmax, kmax+1) if (qs or k != 0)]
    rings = []
    for side in (+1, -1):
        sgn = +1 if (side > 0 or h2 == 'C2') else -1     # tangent sign (along X) at the Qs cusp
        for j in range(kmax):                            # j-th ring from the Qs outward
            yc = side*(2*j + 1)
            # circle centre (0,yc,0) in XY plane: P = c + cos(t)*Y*side' + sin(t)*X ; inner cusp at y = yc - side
            inner = np.array([0., yc - side, 0.])
            P = np.array([0., yc, 0.]) + np.outer(np.cos(t), -side*Y) + np.outer(np.sin(t), X)  # t=0 -> inner cusp
            tan0 = X.copy()                                   # tangent at t=0 is +X
            s_here = sgn if j == 0 else s_next
            if s_here < 0: P = P[::-1]
            # tangent of this ring at its outer cusp (t = pi): -X for the forward traversal
            out_tan = -s_here
            s_next = out_tan if sign_rule == 'together' else -out_tan
            rings.append(P)
    own = None
    if qs and own_ring:
        own = np.outer(np.cos(t), Y) + np.outer(np.sin(t), Z)      # Qs ring, right-handed about +X (spin +X)
    extra_t, extra_r = [], []
    for (ys, dirn) in stoppers:                                    # side latcher on arm torus at y = ys
        c = np.array([0., ys, 0.]) + 2*dirn
        extra_t.append((c, X))
        extra_r.append(np.array([0., ys, 0.]) + dirn + np.outer(np.cos(t), -dirn) + np.outer(np.sin(t), X))
    return dict(tori=tori + extra_t, rings=rings + extra_r, own=own)

class Pair:
    """Fast signed gap between a fixed body F and a moving gluon G (pose: rotation M, shift s)."""
    def __init__(self, F, G, n=44):
        self.F, self.G = F, G
        self.Fs = [tor_surface(c, a, n) for c, a in F['tori']]
        self.Gs = [tor_surface(c, a, n) for c, a in G['tori']]
        self.Fr = F['rings'] + ([F['own']] if F.get('own') is not None else [])
        self.FrP = np.vstack(self.Fr); self.Ftree = cKDTree(self.FrP)
        self.GrP = np.vstack(G['rings'])
        self.Fkind = (['arm']*len(F['rings'])) + (['own'] if F.get('own') is not None else [])
    def gap(self, M, s, detail=False):
        Gt = [(c @ M.T + s, a @ M.T) for c, a in self.G['tori']]
        best = (np.inf, '')
        for (cF, aF), SF in zip(self.F['tori'], self.Fs):
            for (cG, aG), SG in zip(Gt, self.Gs):
                if np.linalg.norm(cF - cG) > 2.05: continue
                g1 = tor_dist(SF, cG, aG).min(); g2 = tor_dist(SG @ M.T + s, cF, aF).min()
                best = min(best, (min(g1, g2), 'torus-torus'))
        GrP = self.GrP @ M.T + s
        for cG, aG in Gt:
            best = min(best, (tor_dist(self.FrP, cG, aG).min(), 'Hring-Gtorus'))
        for cF, aF in self.F['tori']:
            best = min(best, (tor_dist(GrP, cF, aF).min(), 'Gring-Htorus'))
        d, _ = self.Ftree.query(GrP)
        best = min(best, (d.min(), 'ring-ring'))
        return best
