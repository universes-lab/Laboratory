"""Stage 7, items 1, 2, 4: elementary mutual temporal circulation of two 1D carriers.
Source A: ring R = 1 in the XY plane, centre 0, circulation Gamma = 1 (right-handed about +Z).
Premises (stated in the note):
 P1 [TD 4.3, Ampere form; 4 Dec]: the source's circulation induces a rotational (antisymmetric) addition s in the
    surrounding cells with curl s = Gamma * (line delta on A), div s = 0 (TD: no monopoles) and s -> 0 at infinity
    (the third condition, named by the Topologist: without it s + const is also a solution). Together they fix
    the Biot-Savart form s(x) = Gamma/(4 pi) * loop integral of dl' x r / |r|^3.
 CORE PROFILE (named explicitly): Plummer softening of Biot-Savart, |r|^2 -> |r|^2 + a_c^2 in the kernel.
    div s = 0 holds exactly for any a_c (s is the curl of a softened potential); the curl is spread over a tube
    around the line with an algebraic tail ~ a_c^2/rho^5. Near a straight piece |s|(rho) = (Gamma/2 pi) rho/(rho^2 + a_c^2):
    peak Gamma/(4 pi a_c) at rho = a_c. Second-order integral for one transversal pass through the core: Gamma^2/(8 pi a_c).
    K, the step width (~2.7 a_c) and the peak/asymptote factor 1/2 are properties of THIS profile, not of HONC.
 P2 [readout, G]: a receiver's traversal times sum the local dt/dx along its locus; its asymmetry
    Gamma_B = (t+ - t-)/2 = loop integral of s . dl; its symmetric time gets a second-order part ~ loop integral |s|^2 dl.
Receiver B: closed curves; Lk counted independently by signed piercings of A's disk."""
import numpy as np, csv

def ring(c, e1, e2, n):
    t = np.linspace(0, 2*np.pi, n, endpoint=False)
    P = c + np.outer(np.cos(t), e1) + np.outer(np.sin(t), e2); D = np.roll(P, -1, 0) - P
    return P, D
A_P, A_D = ring(np.zeros(3), np.array([1., 0, 0]), np.array([0., 1, 0]), 6000)

def field(X, Gam=1.0, ac=0.0, chunk=400):
    X = np.atleast_2d(X); out = np.zeros_like(X); mid = A_P + 0.5*A_D
    for i in range(0, len(X), chunk):
        r = X[i:i+chunk, None, :] - mid[None, :, :]; d2 = (r**2).sum(-1) + ac**2
        out[i:i+chunk] = Gam/(4*np.pi)*(np.cross(A_D[None, :, :], r)/d2[..., None]**1.5).sum(1)
    return out
def readings(P, D, Gam=1.0, ac=0.0):
    M = P + 0.5*D; s = field(M, Gam, ac)
    return (s*D).sum(), ((s**2).sum(1)*np.linalg.norm(D, axis=1)).sum()     # asymmetry Gamma_B, second-order symmetric integral
def lk_disk(P):
    z = P[:, 2]; z2 = np.roll(z, -1); k = np.nonzero(np.sign(z) != np.sign(z2))[0]; L = 0
    for i in k:
        q = P[i] + (P[(i+1) % len(P)] - P[i])*(z[i]/(z[i] - z2[i]))
        if np.hypot(q[0], q[1]) < 1: L += int(np.sign(z2[i] - z[i]))
    return L

X, Y, Z = np.eye(3)
print('(1) four cases, source reversal, deformation at fixed Lk (thin source, a_c = 0.01; receiver 3000 points)')
cases = []
cases.append(('Lk 0, far (centre (3,0,0))', *ring(np.array([3., 0, 0]), X, Z, 3000)))
cases.append(('Lk 0, near (gap 0.2)', *ring(np.array([2.2, 0, 0]), X, Z, 3000)))
cases.append(('Lk +1 (centre (1,0,0), XZ plane)', *ring(np.array([1., 0, 0]), X, Z, 3000)))
P, D = ring(np.array([1., 0, 0]), X, Z, 3000); cases.append(('Lk -1 (same circle, reversed)', P[::-1].copy(), np.roll(P[::-1], -1, 0) - P[::-1]))
t = np.linspace(0, 2*np.pi, 3000, endpoint=False)
W = np.c_[1.0 + 1.4*np.cos(t), 0.35*np.sin(3*t), 0.6*np.sin(t) + 0.15*np.cos(5*t)]
cases.append(('Lk +1, deformed (ellipse + wobble)', W, np.roll(W, -1, 0) - W))
cases.append(('permanent intersection (concentric, XZ plane)', *ring(np.zeros(3), X, Z, 3000)))
rows = []
for name, P, D in cases:
    g1, q1 = readings(P, D, 1.0, 0.01); g2, _ = readings(P, D, -1.0, 0.01)
    rows.append((name, lk_disk(P) if 'permanent' not in name else 'undef', g1, g2, q1))
    print(f'   {name:46s} Lk={str(rows[-1][1]):>5s}  Gamma_B = {g1:+.4f}  (source reversed: {g2:+.4f})   second-order integral {q1:.4f}')

print('\n(2) profile: |s| of the thin ring (Biot-Savart) against Gamma/(2 pi rho), in the plane of the ring')
for side, sg in (('inside', -1), ('outside', +1)):
    for rho in (0.01, 0.03, 0.1, 0.3, 0.6):
        x = np.array([[1 + sg*rho, 0, 0]]); m = np.linalg.norm(field(x)[0]); print(f'   {side:7s} rho={rho:4.2f}: |s| = {m:9.4f}   Gamma/(2 pi rho) = {1/(2*np.pi*rho):9.4f}   ratio {m*2*np.pi*rho:.4f}')
m0 = np.linalg.norm(field(np.zeros((1, 3)))[0]); print(f'   centre (rho = 1): |s| = {m0:.4f} (exact Gamma/2R = 0.5); Gamma/(2 pi R) = {1/(2*np.pi):.4f}; ratio {m0*2*np.pi:.4f} (= pi)')

print('\n(3) transition through the core: concentric XZ circle shifted along X by eps (permanent intersection at eps = 0)')
EPS = np.r_[-np.geomspace(0.3, 1e-4, 40), 0.0, np.geomspace(1e-4, 0.3, 40)]
trans = {}
for ac in (0.01, 0.03, 0.1):
    G = []
    for e in EPS:
        P, D = ring(np.array([e, 0, 0]), X, Z, 4000); g, q = readings(P, D, 1.0, ac); G.append((e, g, q))
    G = np.array(G); trans[ac] = G
    # 10-90 % width of the step from -1 to +1
    gg = G[:, 1]; o = np.argsort(gg); lo = np.interp(-0.8, gg[o], G[o, 0]); hi = np.interp(0.8, gg[o], G[o, 0])
    print(f'   a_c = {ac:4.2f}: Gamma_B at eps=0: {G[len(G)//2, 1]:+.4f}; at eps=+-0.3: {gg[-1]:+.4f} / {gg[0]:+.4f}; 10-90% width {hi - lo:.4f} = {(hi - lo)/ac:.2f} a_c;'
          f' second-order integral at eps=0: {G[len(G)//2, 2]:.2f}, at eps=0.3: {G[-1, 2]:.2f}')
np.savez('/home/claude/results/stage7_transition.npz', **{f'ac_{k}': v for k, v in trans.items()})
with open('/home/claude/results/stage7_cases.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['case', 'Lk', 'Gamma_B', 'Gamma_B_source_reversed', 'second_order_integral'])
    [w.writerow([r[0], r[1], f'{r[2]:.5f}', f'{r[3]:.5f}', f'{r[4]:.5f}']) for r in rows]

print('\n(4) vacuum control: curl and divergence of the induced addition, thin source (a_c = 0) and Plummer cores')
h = 1e-4
for x0 in (np.array([0.4, 0.3, 0.5]), np.array([1.0, 0.0, 0.1])):
    rho0 = np.hypot(np.hypot(x0[0], x0[1]) - 1, x0[2])
    for ac in (0.0, 0.03, 0.1):
        J = np.zeros((3, 3))
        for k in range(3):
            dx = np.zeros(3); dx[k] = h; J[:, k] = (field(x0 + dx, 1.0, ac)[0] - field(x0 - dx, 1.0, ac)[0])/(2*h)
        curl = np.array([J[2, 1] - J[1, 2], J[0, 2] - J[2, 0], J[1, 0] - J[0, 1]])
        print(f'   at {x0} (distance from the ring {rho0:.3f}), a_c = {ac:4.2f}: |s| = {np.linalg.norm(field(x0, 1.0, ac)[0]):.4f}, |curl s| = {np.linalg.norm(curl):.2e}, div s = {np.trace(J):+.1e}')
for name, c in (('small loop not linked (r 0.2 at (0.4,0.3,0.5))', np.array([0.4, 0.3, 0.5])), ('small loop around the line (r 0.2 at (1,0,0))', np.array([1., 0, 0]))):
    e1, e2 = (X, Y) if 'not' in name else (X, Z)
    P, D = ring(c, 0.2*e1, 0.2*e2, 2000); print(f'   {name:48s}: circulation {readings(P, D, 1.0, 0.0)[0]:+.4f}')
