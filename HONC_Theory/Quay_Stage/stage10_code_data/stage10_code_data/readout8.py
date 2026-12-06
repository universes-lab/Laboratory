"""Stage 8, task 2: what a receiving ring reads from a source ring, with the native definitions of 4 Dec.
Native reading of a closed carrier B: Gamma_B = (t+ - t-)/2 = loop integral of s_A . dl, where s_A is the direction-odd
part of slowness (a 1-form, potential-like). By Stokes it is the FLUX through B of the rotation w = curl s_A
(TD's antisymmetric part). A source whose own circulation is carried by its motion (a current-like source, TD 4.3:
curl w = J) gives w = Biot-Savart field and s_A = its potential; then
    Gamma_B = M_AB * I_A,   M_AB = (1/4 pi) double loop integral dl_A . dl_B / |x_A - x_B|   (Neumann),
    Gamma_A = L_A * I_A,    L_A = R (ln(8R/a) - c_p)  (self term; a = thickness, c_p = profile constant).
Stage 7 instead read loop integral of w . dl along B (tangent projection of the rotation): that equals I_A * Lk(A,B).
This script compares the two on the stage-7 configurations and checks the self term for two core profiles."""
import numpy as np, csv
X, Y, Z = np.eye(3)
def ring(c, e1, e2, n, phase=0.0):
    t = np.linspace(0, 2*np.pi, n, endpoint=False) + phase
    P = c + np.outer(np.cos(t), e1) + np.outer(np.sin(t), e2); D = np.roll(P, -1, 0) - P
    return P + 0.5*D, D                                   # midpoints, segment vectors
def mutual(M1, D1, M2, D2, soft=0.0, chunk=500):
    tot = 0.0
    for i in range(0, len(M1), chunk):
        r = np.linalg.norm(M1[i:i+chunk, None, :] - M2[None, :, :], axis=-1)
        tot += ((D1[i:i+chunk] @ D2.T)/np.sqrt(r**2 + soft**2)).sum()
    return tot/(4*np.pi)
def self_excl(n, a):                                       # Neumann self integral with |x-x'| > a excluded (thin-wire convention)
    M, D = ring(np.zeros(3), X, Y, n); tot = 0.0
    for i in range(0, n, 500):
        r = np.linalg.norm(M[i:i+500, None, :] - M[None, :, :], axis=-1); w = (D[i:i+500] @ D.T)
        tot += np.where(r > a, w/np.where(r > 0, r, 1), 0).sum()
    return tot/(4*np.pi)

if __name__ == '__main__':
    print('(1) self term of a ring R = 1 for two core profiles (slope in ln(1/a) must be the same; constants differ)')
    rows = []
    for a in (0.1, 0.03, 0.01, 0.003):
        n = int(max(4000, 40/a)); M, D = ring(np.zeros(3), X, Y, n)
        Le = self_excl(n, a); Lp = mutual(M, D, M, D, soft=a)
        rows.append((a, Le, Lp)); print(f'   a = {a:6.3f}: exclusion {Le:.4f} (ln(8/a) - 2 = {np.log(8/a) - 2:.4f});  softened {Lp:.4f} (ln(8/a) = {np.log(8/a):.4f})')
    A = np.array(rows); se = np.polyfit(np.log(1/A[:, 0]), A[:, 1], 1); sp = np.polyfit(np.log(1/A[:, 0]), A[:, 2], 1)
    print(f'   fits: exclusion  L = {se[0]:.4f} ln(1/a) + {se[1]:+.4f}  -> L = ln(8/a) - {np.log(8) - se[1]:.3f}')
    print(f'         softened   L = {sp[0]:.4f} ln(1/a) + {sp[1]:+.4f}  -> L = ln(8/a) - {np.log(8) - sp[1]:.3f}')

    print('\n(2) source ring A (XY plane, centre 0); receiver B in the six configurations of stage 7')
    MA, DA = ring(np.zeros(3), X, Y, 3000)
    cfg = [('Lk 0, far', np.array([3., 0, 0]), X, Z, 0), ('Lk 0, gap 0.2', np.array([2.2, 0, 0]), X, Z, 0),
           ('Lk -1', np.array([1., 0, 0]), X, Z, 0), ('Lk +1 (reversed receiver)', np.array([1., 0, 0]), X, -Z, 0),
           ('coaxial above (Lk 0)', np.array([0., 0, 0.5]), X, Y, 0), ('shared points (concentric, XZ)', np.zeros(3), X, Z, 0)]
    out = []
    for name, c, e1, e2, _ in cfg:
        MB, DB = ring(c, e1, e2, 3000, phase=np.pi/3000); m = mutual(MA, DA, MB, DB); out.append((name, m)); print(f'   {name:34s} M_AB / R = {m:+.5f}   (source reversed: {-m:+.5f})')
    print('   (all stage-7 receivers lie in planes perpendicular to the source: the mirror z -> -z keeps A and reverses B,')
    print('    so M_AB = 0 whatever the linking; the native reading sees orientation, not Lk)')
    print('\n(3) a single crossing event: receiver tilted by 40 deg (plane through X and (0, sin40, cos40)), centre (2+d, 0, 0);')
    print('    it pierces the source plane at x = 1+d: inside the source disk for d < 0, outside for d > 0: Lk jumps at d = 0')
    g = np.radians(40); e2 = np.array([0, np.sin(g), np.cos(g)])
    EPS = np.r_[np.linspace(-0.3, -0.02, 15), np.linspace(-0.01, 0.01, 9), np.linspace(0.02, 0.3, 15)] + 2.0; Mm = []; LK = []
    for e in EPS:
        MB, DB = ring(np.array([e, 0, 0]), X, e2, 3000, phase=np.pi/3000); Mm.append(mutual(MA, DA, MB, DB))
        z = MB[:, 2]; k = np.nonzero(np.sign(z) != np.sign(np.roll(z, -1)))[0]; L = 0
        for i in k:
            q = MB[i] + (np.roll(MB, -1, 0)[i] - MB[i])*(z[i]/(z[i] - np.roll(z, -1)[i]))
            if np.hypot(q[0], q[1]) < 1: L += int(np.sign(np.roll(z, -1)[i] - z[i]))
        LK.append(L)
    Mm = np.array(Mm); LK = np.array(LK)
    for e, m, l in list(zip(EPS, Mm, LK))[::4] + [(EPS[-1], Mm[-1], LK[-1])]: print(f'   d = {e-2:+.3f}: Lk = {l:+d}, M_AB/R = {m:+.5f}')
    k0 = np.argmin(abs(EPS - 2)); print(f'   M just before / at / after the crossing: {Mm[k0-1]:+.5f} / {Mm[k0]:+.5f} / {Mm[k0+1]:+.5f}: continuous, no step of the size of a quantum')
    np.savez('/home/claude/results/stage8_readout.npz', eps=EPS, M=Mm, Lk=LK, self=A)
    with open('/home/claude/results/stage8_mutual_cases.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['configuration', 'M_AB_over_R']); [w.writerow([n, f'{m:.6f}']) for n, m in out]
    print('\n(4) coupling g = M_AB / L_A: induced reading of B per own circulation of A (two receivers)')
    m_tilt = Mm[np.argmin(abs(EPS - 1.8))]; m_coax = dict(out)['coaxial above (Lk 0)']
    for a in (0.1, 0.01, 1e-3, 1e-4, 1e-6):
        print(f'   a/R = {a:7.0e} (ln(8R/a) = {np.log(8/a):5.2f}): coaxial g = {m_coax/(np.log(8/a) - 2.0):.4f} / {m_coax/(np.log(8/a) - 1.75):.4f};'
              f'  tilted linked g = {m_tilt/(np.log(8/a) - 2.0):+.4f} / {m_tilt/(np.log(8/a) - 1.75):+.4f}   (c_p = 2 / 1.75)')
