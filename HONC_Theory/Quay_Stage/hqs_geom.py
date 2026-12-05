"""H-Qs and gluon ring: geometry checks for CLAUDE_A_HQS_ARCHITECTURE_2026-12-05.
Unit R = 1 (= lambda/2). Horn tori a = b = 1/2. Gluon ring: formulas of task R-1 (N = 8).
Straight arm (latcher thread): tori every 2R, axes along n (transverse), rings of radius R
through neighbouring cusps, tangent to the torus axes there (passports P1-P4, sect. 4.3).
Signed gap: < 0 penetration, ~0 touching, > 0 clear. Rings are 1D: ring-ring gap unsigned."""
import numpy as np
from scipy.special import ellipe
from scipy.optimize import brentq
from scipy.spatial import cKDTree
A = B = 0.5; Y = np.array([0., 1., 0.])
rh = lambda f: np.array([np.cos(f), 0., np.sin(f)]); th = lambda f: np.array([-np.sin(f), 0., np.cos(f)])

def gluon(beta_deg, npt=900):
    D = np.pi/8; be = np.radians(beta_deg); u = np.sin(be)*np.cos(D)
    h = A*np.sqrt(1-u*u) + B; c = h; Rc = c/np.sin(D); tg = np.sqrt(1-u*u)/u
    q = lambda p: tg*p*np.sqrt(p*p/(c*c)-1)
    def per(p):
        a_, b_ = max(p, q(p)), min(p, q(p)); return 4*a_*ellipe(1-(b_/a_)**2) - 2*np.pi
    p = brentq(per, c*1.0001, 5); qq = q(p); y0 = c*qq*qq/(tg*p*p)
    s = lambda i: 1 if i % 2 == 0 else -1
    C = [Rc*rh(2*D*i) for i in range(8)]
    T = [np.cos(be)*Y + s(i)*np.sin(be)*th(2*D*i) for i in range(8)]
    t = np.linspace(0, 2*np.pi, npt, endpoint=False); rings = []
    for i in range(8):
        fm = 2*D*i + D; M = Rc*np.cos(D)*rh(fm); uh = th(fm)
        w = T[i] + T[(i+1) % 8]; w /= np.linalg.norm(w); W = s(i)*w
        rings.append(M + np.outer(p*np.cos(t), uh) + np.outer(-y0 + qq*np.sin(t), W))
    return dict(C=np.array(C), T=np.array(T), rings=rings, Rc=Rc)

def tor_dist(X, c, ax):
    d = X - c; z = d @ ax; rho = np.linalg.norm(d - np.outer(z, ax), axis=1)
    return np.sqrt((rho - A)**2 + z**2) - B

def tor_surface(c, ax, n=60):
    ax = ax/np.linalg.norm(ax); e1 = np.cross(ax, [1., 0, 0])
    if np.linalg.norm(e1) < 1e-6: e1 = np.cross(ax, [0, 0, 1.])
    e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1)
    U, V = np.meshgrid(np.linspace(0, 2*np.pi, 2*n, endpoint=False), np.linspace(0, 2*np.pi, n, endpoint=False))
    U, V = U.ravel(), V.ravel(); r = A + B*np.cos(V)
    return c + np.outer(r*np.cos(U), e1) + np.outer(r*np.sin(U), e2) + np.outer(B*np.sin(V), ax)

def gap(T1, R1, T2, R2):
    """T: list of (centre, axis); R: list of ring point arrays. Returns min signed gap and kind."""
    best = (np.inf, '')
    for c1, a1 in T1:
        S = tor_surface(c1, a1)
        for c2, a2 in T2:
            if np.linalg.norm(c1-c2) > 2.2: continue
            g = tor_dist(S, c2, a2).min(); best = min(best, (g, 'torus-torus'))
    for Rr in R1:
        for c2, a2 in T2:
            best = min(best, (tor_dist(Rr, c2, a2).min(), 'ring1-torus2'))
    for Rr in R2:
        for c1, a1 in T1:
            best = min(best, (tor_dist(Rr, c1, a1).min(), 'ring2-torus1'))
    P1 = np.vstack(R1) if R1 else None; P2 = np.vstack(R2) if R2 else None
    if P1 is not None and P2 is not None:
        best = min(best, (cKDTree(P2).query(P1)[0].min(), 'ring-ring'))
    return best

def arm(y0, psi, kmin, kmax, nr=400):
    n = np.array([np.cos(psi), 0., np.sin(psi)]); t = np.linspace(0, 2*np.pi, nr, endpoint=False)
    Tl = [(np.array([0., y0 + 2*k, 0.]), n) for k in range(kmin, kmax+1)]
    Rl = [np.array([0., y0 + 2*k + 1, 0.]) + np.outer(np.cos(t), Y) + np.outer(np.sin(t), n) for k in range(kmin, kmax)]
    return Tl, Rl

def glu_lists(g):
    return [(g['C'][i], g['T'][i]) for i in range(8)], g['rings']

if __name__ == '__main__':
    import sys
    # 0. symmetry of the gluon ring: which operations map it onto itself
    g = gluon(65.0)
    def maps(Mx):
        C2 = g['C'] @ Mx.T; T2 = g['T'] @ Mx.T; ok = True
        for c, t in zip(C2, T2):
            j = np.argmin(np.linalg.norm(g['C'] - c, axis=1))
            ok &= np.linalg.norm(g['C'][j] - c) < 1e-9 and abs(abs(g['T'][j] @ t) - 1) < 1e-9
        return ok
    def Rot(ax, ang):
        ax = np.asarray(ax, float)/np.linalg.norm(ax); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
        return np.eye(3) + np.sin(ang)*K + (1-np.cos(ang))*K@K
    sigh = np.diag([1., -1, 1])
    ops = {'inversion': -np.eye(3), 'C4 about Y': Rot(Y, np.pi/2), 'C8 about Y': Rot(Y, np.pi/4),
           'S8 (45 deg + mirror Y)': sigh @ Rot(Y, np.pi/4), 'mirror Y': sigh,
           'C2 about torus-centre direction': Rot(rh(0), np.pi), 'C2 about bisector (22.5 deg)': Rot(rh(np.pi/8), np.pi)}
    print('0. gluon ring symmetry (tori centres and axes):')
    for k, M in ops.items(): print(f'   {k:34s} {"yes" if maps(M) else "no"}')

    # 1. threading a straight arm along the gluon axis
    print('\n1. straight arm along the gluon axis: best and worst signed gap over arm phase y0 (step 0.1)')
    for bdeg in (63.49, 65.0, 66.54, 68.0, 70.0, 71.30):
        g = gluon(bdeg, 700); GT, GR = glu_lists(g); res = []
        for psi in np.radians(np.arange(0, 45.1, 5)):
            gs = [gap(*arm(y0, psi, -3, 3, 300), GT, GR)[0] for y0 in np.arange(0, 2, 0.1)]
            res.append((max(gs), min(gs), np.degrees(psi)))
        bmax = max(res); bslide = max(res, key=lambda r: r[1])
        print(f'   beta={bdeg:6.2f}: best static gap {bmax[0]:+.3f} (psi {bmax[2]:.0f}); '
              f'best sliding (worst over phase) {bslide[1]:+.3f} (psi {bslide[2]:.0f})', flush=True)

    # 2. Qs in the chamber, axis horizontal, two arms out through the throats (y0 = 0: torus at origin = Qs)
    print('\n2. Qs at the centre (axis horizontal at angle psi), arms along +-Y, plus the Qs own equatorial ring')
    tq = np.linspace(0, 2*np.pi, 600, endpoint=False)
    for bdeg in (63.49, 65.0, 66.54, 68.0, 70.0, 71.30):
        g = gluon(bdeg, 700); GT, GR = glu_lists(g); best = None
        for psi in np.radians(np.arange(0, 45.1, 2.5)):
            Tl, Rl = arm(0.0, psi, -3, 3, 400)
            n = np.array([np.cos(psi), 0., np.sin(psi)]); m = np.cross(n, Y)
            own = np.outer(np.cos(tq), Y) + np.outer(np.sin(tq), m)          # Qs ring on its outer equator
            gg = gap(Tl, Rl + [own], GT, GR)
            if best is None or gg[0] > best[0][0]: best = (gg, np.degrees(psi))
        print(f'   beta={bdeg:6.2f}: best gap {best[0][0]:+.3f} ({best[0][1]}) at psi {best[1]:.1f}', flush=True)
    # inside H-Qs: own ring vs first arm rings and arm tori
    Tl, Rl = arm(0.0, 0.0, -1, 1, 2000); own = np.outer(np.cos(tq), Y) + np.outer(np.sin(tq), np.cross([1., 0, 0], Y))
    d_rr = cKDTree(np.vstack(Rl)).query(own)[0].min()
    d_rt = min(tor_dist(own, c, a).min() for c, a in Tl[:1] + Tl[2:])
    print(f'   inside H-Qs: Qs ring to arm rings {d_rr:.3f}; Qs ring to first arm tori {d_rt:+.3f} (touching at y = +-1)')

    # 3. a foreign torus (bead: Z/W/gluon link) hung on an arm ring through its cusp
    print('\n3. bead on an arm ring: cusp at ring point t, axis along the ring tangent; gap to the arm')
    Tl, Rl = arm(0.0, 0.0, -2, 3, 1200); n = np.array([1., 0, 0]); c = np.array([0., 1., 0])
    for tdeg in range(10, 180, 10):
        t = np.radians(tdeg); P = c + np.cos(t)*Y + np.sin(t)*n; tang = -np.sin(t)*Y + np.cos(t)*n
        for side in (+1,):
            gg = gap([(P, tang)], [], Tl, Rl)
            print(f'   t={tdeg:3d} deg: gap {gg[0]:+.3f} ({gg[1]})', flush=True)
