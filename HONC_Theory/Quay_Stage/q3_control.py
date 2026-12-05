"""Item 2: Q3 as the control case of crossing independent 1D carriers.
Three rings of radius R = 1, common centre, normals X, Y, Z, each traversed right-handed about its normal.
Checks:
 (1) the six shared points and the angle of the oriented tangents there;
 (2) what the R1 route rule 'switch at every ring-ring meeting' does to Q3;
 (3) whether markers moving along the rings (equal speed) ever meet at a shared point, for C3-symmetric and random phases;
 (4) small displacements and tilts of one ring: linking class and tangent product at the crossing."""
import numpy as np
rng = np.random.default_rng(1)
E = np.eye(3); Xv, Yv, Zv = E
# ring k: normal n_k, P(t) = cos t a_k + sin t b_k with a_k x b_k = n_k
RING = {'X': (Yv, Zv, Xv), 'Y': (Zv, Xv, Yv), 'Z': (Xv, Yv, Zv)}
P = lambda k, t: np.cos(t)*RING[k][0] + np.sin(t)*RING[k][1]
D = lambda k, t: -np.sin(t)*RING[k][0] + np.cos(t)*RING[k][1]
def tpar(k, x):                                   # parameter of point x on ring k
    a, b, _ = RING[k]; return np.arctan2(x @ b, x @ a) % (2*np.pi)

print('(1) shared points and tangent products')
for k1, k2 in (('X', 'Y'), ('Y', 'Z'), ('Z', 'X')):
    n1, n2 = RING[k1][2], RING[k2][2]; ax = np.cross(n1, n2)
    for v in (ax, -ax):
        w = D(k1, tpar(k1, v)) @ D(k2, tpar(k2, v)); print(f'    {k1}-{k2} at {v.astype(int)}: t1.t2 = {w:+.3f}')

print('(2) R1 rule: switch to the other ring at every shared point, forward along its orientation')
verts = {k: [] for k in RING}
for k1, k2 in (('X', 'Y'), ('Y', 'Z'), ('Z', 'X')):
    ax = np.cross(RING[k1][2], RING[k2][2])
    for v in (ax, -ax): verts[k1].append((tpar(k1, v), k2, v)); verts[k2].append((tpar(k2, v), k1, v))
state = ('X', 1e-9); route = []; L = 0.0
for _ in range(12):
    k, t = state; nxt = min(verts[k], key=lambda x: (x[0] - t) % (2*np.pi) if (x[0] - t) % (2*np.pi) > 1e-12 else 9)
    dt = (nxt[0] - t) % (2*np.pi); L += dt; route.append(f'{k}->{nxt[1]} at {nxt[2].astype(int)}')
    state = (nxt[1], tpar(nxt[1], nxt[2]) + 1e-12)
    dd = state[1] % (2*np.pi)
    if state[0] == 'X' and min(dd, 2*np.pi - dd) < 1e-6: break
print('    route:', '; '.join(route)); print(f'    closes after {len(route)} quarter arcs, length {L:.4f} = {L/np.pi:.3f} pi;'
      ' it visits all three rings and never completes any one of them')

print('(3) markers (one per ring, equal speed, period 2 pi): do two markers ever stand at the same shared point at once?')
def min_sep(ps):                                   # smallest time separation of two markers at a common shared point
    best = np.inf
    for k1, k2 in (('X', 'Y'), ('Y', 'Z'), ('Z', 'X')):
        ax = np.cross(RING[k1][2], RING[k2][2])
        for v in (ax, -ax):
            t1 = (tpar(k1, v) - ps[k1]) % (2*np.pi); t2 = (tpar(k2, v) - ps[k2]) % (2*np.pi)
            d = abs(t1 - t2) % (2*np.pi); best = min(best, min(d, 2*np.pi - d))
    return best
sym = min_sep(dict(X=0.3, Y=0.3, Z=0.3))
print(f'    C3-symmetric phases: smallest separation {sym:.4f} = {sym/np.pi:.3f} pi (quarter period: they never meet)')
for dl in (0.01, 0.05):
    f = np.mean([min_sep(dict(zip('XYZ', rng.uniform(0, 2*np.pi, 3)))) < dl for _ in range(20000)])
    print(f'    random phases: share with a meeting within {dl} of the period-2pi clock: {f:.4f}  (codimension 1: grows ~ linearly with tolerance)')

print('(4) one ring moved slightly (Y ring): linking class with the X ring, tangent product at the crossing')
def lk_xy(c, n):                                    # Y ring: centre c, normal n; Lk with X ring via piercings of the X disk (plane x=0)
    a = np.cross(n, Xv) if abs(n @ Xv) < 0.99 else np.cross(n, Zv); a /= np.linalg.norm(a); b = np.cross(n, a)
    t = np.linspace(0, 2*np.pi, 200001); Q = c + np.outer(np.cos(t), a) + np.outer(np.sin(t), b); x = Q[:, 0]
    i = np.nonzero(np.sign(x[:-1]) != np.sign(x[1:]))[0]; lk = 0
    for j in i:
        q = Q[j] + (Q[j+1] - Q[j])*(x[j]/(x[j] - x[j+1]))
        if np.hypot(q[1], q[2]) < 1: lk += int(np.sign(Q[j+1][0] - Q[j][0]))
    return lk
for lab, c, n in (('shift +0.05 along Z (vertex axis)', 0.05*Zv, Yv), ('shift -0.05 along Z', -0.05*Zv, Yv),
                  ('shift 0.05 along X', 0.05*Xv, Yv), ('shift 0.05 along Y (own normal)', 0.05*Yv, Yv),
                  ('tilt 3 deg about Z (towards X)', np.zeros(3), np.array([np.sin(np.radians(3)), np.cos(np.radians(3)), 0]))):
    print(f'    {lab:36s}: Lk(X, Y) = {lk_xy(c, n):+d}')
print('    a translated Y ring does not meet the X ring at all (no common point, so no tangent product is defined there);')
print('    it only changes the linking class: -1 / +1 along the vertex axis, 0 otherwise.')
print('    a centred tilt keeps both rings great circles of one sphere: they keep two common points permanently (no crossing event, Lk undefined),')
print('    but the tangent product there becomes sin(tilt):')
for dg in (1, 3, 10):
    d = np.radians(dg); n = np.array([np.sin(d), np.cos(d), 0.]); v = np.cross(Xv, n); v /= np.linalg.norm(v)   # common point of the two great circles
    ty = np.cross(n, v); tx = D('X', tpar('X', v))
    print(f'      tilt {dg:2d} deg: common point {np.round(v, 3)}, |t_X . t_Y| = {abs(ty @ tx):.4f} (sin tilt = {np.sin(d):.4f})')
print('    => a projection rule alone would switch exchange on in a slightly tilted Q3; a rule tied to crossing events (change of Lk) never does.')
