"""Stage 8, task 1: temporal belonging of a ring during the rolling exchange between two touching sphere quantrons.
Spheres radius 1 at (-1,0,0) and (+1,0,0), touching at P = 0. Each sphere's own rotation (spin) is current-like;
with div w = 0, no sources outside the spheres (passive Q3) and decay, its field is unique: uniform inside,
dipole outside. Normalisation: flux through the equatorial disk = pi (B_in = 1); potential outside
s_A = (1/2)(n x (r - c))/|r - c|^3 (for R = 1), inside (1/2) n x (r - c).
Ring A rolls about the Y axis from sphere 1 (theta = 90) to sphere 2 (theta = -90), as in exchange_roll.py.
Readings: flux of each sphere through ring A = loop integral of that sphere's s_A along A (A stays outside both balls).
Sphere 1 spins about +Z (ring A is its equator: Qd). Sphere 2: spin -Z (mirror image under the roll) or +Z (parallel).
If the ring's own reading is kept (own motion and scale unchanged), the remainder D = Gamma_A - Phi_1 - Phi_2 must be
carried by the ring's own effective source I_A = D / L_A; that is what third parties see during the transit."""
import numpy as np, csv
t = np.linspace(0, 2*np.pi, 6000, endpoint=False)
C1, C2 = np.array([-1., 0, 0]), np.array([1., 0, 0])
def ringA(th):
    e = np.array([-np.sin(th), 0, np.cos(th)]); P = np.outer(1 + np.cos(t), e) + np.outer(np.sin(t), [0, 1, 0])
    D = np.roll(P, -1, 0) - P; return P + 0.5*D, D
def sA(P, c, nvec):
    r = P - c; d = np.linalg.norm(r, axis=1)[:, None]; out = 0.5*np.cross(nvec, r)/d**3
    inside = (d[:, 0] < 1); out[inside] = 0.5*np.cross(nvec, r[inside]); return out
rows = []
TH = np.linspace(90, -90, 73)
for th in TH:
    M, D = ringA(np.radians(th))
    f1 = (sA(M, C1, np.array([0, 0, 1.]))*D).sum()
    f2m = (sA(M, C2, np.array([0, 0, -1.]))*D).sum(); f2p = (sA(M, C2, np.array([0, 0, 1.]))*D).sum()
    rows.append((th, f1, f2m, f2p))
R = np.array(rows); G = R[0, 1] + R[0, 2]; Gp = R[0, 1] + R[0, 3]          # each case keeps its own starting reading
print(f'start (theta = 90): Phi_1 = {R[0,1]:+.4f}, Phi_2 = {R[0,2]:+.4f} (mirror) / {R[0,3]:+.4f} (parallel); kept reading Gamma_A = {G:+.4f} (mirror) / {Gp:+.4f} (parallel)')
print(' theta   Phi_1    Phi_2 mirror  D mirror   Phi_2 parallel  D parallel   (D = Gamma_A - Phi_1 - Phi_2)')
for r in R[::6]:
    print(f'{r[0]:6.1f}  {r[1]:+.4f}   {r[2]:+.4f}     {G - r[1] - r[2]:+.4f}     {r[3]:+.4f}       {Gp - r[1] - r[3]:+.4f}')
Dm = G - R[:, 1] - R[:, 2]; Dp = Gp - R[:, 1] - R[:, 3]
print(f'largest |D|/|Gamma_A| on the path: mirror {np.abs(Dm).max()/abs(G):.3f} (at theta {R[np.argmax(np.abs(Dm)),0]:.1f}), parallel {np.abs(Dp).max()/abs(Gp):.3f} (end value {Dp[-1]/Gp:+.3f} Gamma_A: the ring arrives reversed)')
print(f'if instead both spheres scaled their spin to keep the ring compensated (mirror), the factor needed at mid-transit is {G/(R[len(R)//2,1]+R[len(R)//2,2]):.2f}')
for a in (0.1, 0.01, 1e-3):
    L = np.log(8/a) - 2; print(f'   a/R = {a:6.0e}: peak effective source of the ring during transit |I_A| = {np.abs(Dm).max()/L:.3f} (mirror), {np.abs(Dp).max()/L:.3f} (parallel)  [single Qd at rest: 0]')
np.savetxt('/home/claude/results/stage8_exchange.csv', np.c_[R, Dm, Dp], delimiter=',', header='theta_deg,Phi1,Phi2_mirror,Phi2_parallel,D_mirror,D_parallel', comments='')
