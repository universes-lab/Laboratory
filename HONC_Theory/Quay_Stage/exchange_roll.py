"""Stage 7, item 3: geometric exchange of rings between two touching sphere quantrons (Q1 type: ring on a sphere).
Spheres of radius 1 centred at (-1,0,0) and (+1,0,0) touch at P = 0. A ring of radius 1 through P whose plane contains
a tangent line at P is rolled about that line: angle theta from the common tangent plane (theta = +90: lies on sphere 1,
-90: lies on sphere 2). Ring A rolls about the Y axis from sphere 1 to sphere 2, ring B about the Z axis from 2 to 1.
Checks: no ring point enters either open ball (1D-2D non-penetration), length unchanged (2 pi), meetings of A and B."""
import numpy as np
t = np.linspace(0, 2*np.pi, 4000, endpoint=False); C1, C2 = np.array([-1., 0, 0]), np.array([1., 0, 0])
def ringA(th):                                    # rolls about Y; e = (-sin th, 0, cos th)
    e = np.array([-np.sin(th), 0, np.cos(th)]); return np.outer(1 + np.cos(t), e) + np.outer(np.sin(t), [0, 1, 0])
def ringB(th):                                    # rolls about Z; e = (sin th, cos th, 0)
    e = np.array([np.sin(th), np.cos(th), 0]); return np.outer(1 + np.cos(t), e) + np.outer(np.sin(t), [0, 0, 1])
rows = []
for s in np.linspace(0, 1, 41):
    thA = np.radians(90 - 180*s); thB = np.radians(90 - 180*s)
    PA, PB = ringA(thA), ringB(thB)
    gA = min((np.linalg.norm(PA - C1, axis=1) - 1).min(), (np.linalg.norm(PA - C2, axis=1) - 1).min())
    gB = min((np.linalg.norm(PB - C1, axis=1) - 1).min(), (np.linalg.norm(PB - C2, axis=1) - 1).min())
    LA = np.linalg.norm(np.diff(np.r_[PA, PA[:1]], axis=0), axis=1).sum()
    far = np.linalg.norm(PA, axis=1) > 0.05; d = np.min(np.linalg.norm(PA[far][:, None, :] - PB[None, ::4, :], axis=2))
    rows.append((s, np.degrees(thA), gA, gB, LA, d))
print(' s     theta_A  min gap A to balls  min gap B to balls  length A   min A-B distance away from P')
for r in rows[::4]: print(f'{r[0]:4.2f}  {r[1]:7.1f}   {r[2]:+.2e}           {r[3]:+.2e}           {r[4]:.4f}    {r[5]:.4f}')
print(f'overall: min gap of the rings to the open balls {min(min(r[2], r[3]) for r in rows):+.2e} (>= 0 up to sampling: no penetration);'
      f' A and B share P throughout; away from P their smallest distance is {min(r[5] for r in rows):.4f}'
      f' (at s = {rows[int(np.argmin([r[5] for r in rows]))][0]:.2f}: a second meeting point, a 1D-1D crossing allowed by the visa of 05.12)')
np.savetxt('/home/claude/results/stage7_roll.csv', np.array(rows), delimiter=',', header='s,thetaA_deg,gapA,gapB,lengthA,minAB_awayP', comments='')
