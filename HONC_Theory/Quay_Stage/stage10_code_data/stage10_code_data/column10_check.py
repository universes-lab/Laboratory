"""Stage 10, column: control questions (Dot, 2026-12-06).
(1) Does a small axial separation open the joint by an admissible motion?  Exact admissibility gaps along d from d_min(psi)
    to full separation at fixed psi (both relations).  If every pose on the path is admissible, geometry alone does not hold.
(2) Relative twist when engaged: admissible psi-windows at fixed d (from the d_min(psi) curve of column10).
(3) Third copy: at the lowest screw pose and at a ring-contact pose (psi 2, d at the 4-pair meeting), the 24x24 inductive
    matrix (stage-8 premises, a/R = 1e-3): splitting of the lowest single-copy level, and whether each copy of the three
    sits in the same single-copy mode inside every collective mode (Dot: 'both joints of the middle copy at the same own mode')."""
import numpy as np, sys, json
sys.path.insert(0, '/home/claude/work/stage10')
from common10 import *
from readout8 import mutual
ax0 = AXM; perp = np.cross(ax0, X); perp /= np.linalg.norm(perp)
def Rax(v, a):
    v = v/np.linalg.norm(v); K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + np.sin(a)*K + (1 - np.cos(a))*K @ K
def rel(mode, psi): return Rax(ax0, np.radians(psi)) @ (Rax(perp, np.pi) if mode == 'flip' else np.eye(3))
M1 = mol(); C = json.load(open('/home/claude/results/stage10_column.json')); out = {}
for mode in ('screw', 'flip'):
    dm = {round(p, 1): d for p, d, _ in C[mode]['dmin']}
    for ps in (0.0, 10.0, 20.0, 28.0, 36.0, 44.0):
        Ds = np.round(np.arange(dm[ps] + 1e-4, 2.62, 0.01), 4); G = []
        for d in Ds: G.append(gap_between(M1, mol(rel(mode, ps), d*ax0))[0])
        G = np.array(G); out[f'{mode}_{ps:.0f}'] = dict(d=Ds.tolist(), gap=G.tolist())
        print(f'[{mode}] psi {ps:4.0f}: separation path d {Ds[0]:.4f} -> {Ds[-1]:.2f}: min gap {G.min():+.5f} at d {Ds[np.argmin(G)]:.3f}; '
              f'all admissible: {bool((G > 0).all())}')
# (2) twist windows
PS = np.array([p for p, _, _ in C['screw']['dmin']]); DM = np.array([d for _, d, _ in C['screw']['dmin']])
for d in (1.75, 1.80, 1.85, 1.89):
    ok = DM < d; ints = []; i = 0
    while i < len(PS):
        if ok[i]:
            j = i
            while j + 1 < len(PS) and ok[j + 1]: j += 1
            ints.append((PS[i], PS[j])); i = j + 1
        else: i += 1
    print(f'twist windows at d = {d}: psi in {ints} (grid 2 deg, period 90)')
# (3) three copies
n = 2000; t = np.linspace(0, 2*np.pi, n, endpoint=False)
def disc(R, ph):
    Cc, u, W, p, q, sg = R; s = t + ph; P = Cc + np.outer(p*np.cos(s), u) + np.outer(q*np.sin(s), W)
    if sg < 0: P = P[::-1]
    D = np.roll(P, -1, 0) - P; return P + 0.5*D, D
Ls = np.log(8/1e-3) - 2
def modes(copies):
    rings = [disc(R, ((j + c) % 2)*np.pi/n + c*np.pi/(3*n)) for c, A in enumerate(copies) for j, R in enumerate(A['rings'])]
    N = len(rings); Mm = np.zeros((N, N))
    for i in range(N):
        for j in range(i + 1, N): Mm[i, j] = Mm[j, i] = mutual(*rings[i], *rings[j])
    return Mm
e0, v0 = np.linalg.eigh(modes([M1]) + Ls*np.eye(8))
for tag, ps, d in (('lowest pose', 28.0, min(DM) + 1e-4), ('4-pair ring contact', 2.0, 2.212)):
    Mr = rel('screw', ps); A2 = mol(Mr, d*ax0); A3 = mol(Mr @ Mr, 2*d*ax0)
    Mm = modes([M1, A2, A3]); e, v = np.linalg.eigh(Mm + Ls*np.eye(24))
    # in each copy's own frame the single-copy eigenvectors are the same (rigid copies, same ring order)
    W = np.array([[np.sum((v0.T @ v[8*c:8*c + 8, k])**2, axis=None) for c in range(3)] for k in range(24)])
    own = np.array([[np.argmax((v0.T @ v[8*c:8*c + 8, k])**2) for c in range(3)] for k in range(24)])
    same = np.array([len(set(o)) == 1 for o in own])
    low = np.argsort(e)[:3]
    print(f'\nthree copies, {tag} (psi {ps}, d {d:.4f}): lowest levels {np.round(e[low], 4)} vs single {e0[0]:.4f}; '
          f'copy weights in them {np.round(W[low], 3).tolist()}')
    print(f'   collective modes in which all three copies sit in the same single-copy mode: {int(same.sum())} of 24; '
          f'gap copy1-copy3 {gap_between(M1, A3)[0]:+.4f}; inter-copy |M| max {np.abs(Mm[:8, 8:16]).max():.4f}, copy1-copy3 max {np.abs(Mm[:8, 16:]).max():.4f}')
    out[f'three_{tag}'] = dict(levels=e.tolist(), single=e0.tolist(), same_mode=int(same.sum()))
json.dump(out, open('/home/claude/results/stage10_column_check.json', 'w'))
