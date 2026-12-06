"""Stage 9, data package v2 for Claude_B (answers to his questions 1-6 of 06.12).
Adds to stage9_vis_data.json:
 (1) orientation check of the H2 arm-ring polylines against the parametrisation used for linking;
 (2) Lk(phi) of every cap ring with the FIRST ring of each arm, full turn, 1 deg, both height modes;
 (3) rolling exchange: shares for parallel spins (normalised by their own starting reading) and a 'crossed'
     configuration where each sphere spins about the normal of its own starting ring, giving shares for ring B too."""
import numpy as np, sys, json, csv
sys.path.insert(0, '/home/claude/work/hqs6')
from stage6 import Cap, hqs, pose, link_disk, ARM, arm_point, X, Y, Z
D = json.load(open('/home/claude/results/stage9_vis_data.json'))
H = hqs(kmax=3, own_ring=True)
# (1) orientation: tangent of the stored polyline vs the parametrisation P(u) = c + cos u e + sin u X (e = -side Y), increasing u
orient = {}
for name, idx, side in (('arm+ ring 1', 0, +1), ('arm- ring 1', 3, -1)):
    P = H['rings'][idx]; k = int(np.argmin(np.linalg.norm(P, axis=1))); T = P[(k + 1) % len(P)] - P[k - 1]
    _, Tpar = arm_point(side, 0.0)
    orient[name] = dict(polyline_order_matches_parametrisation=bool(T @ Tpar > 0), tangent_at_Qs_cusp=np.round(T/np.linalg.norm(T), 3).tolist(),
                        parametrisation='P(u) = (0, side, 0) + cos u (-side Y) + sin u X, increasing u; passes the Qs cusp (origin) at u = 0 with tangent +X',
                        right_hand_normal=[0, 0, side])
print('orientation check:', orient)
# (2) Lk tables
cap = Cap(63.49)
am = [r for r in csv.DictReader(open('/home/claude/results/stage6_amin_beta63.49.csv'))]
PH = np.array([float(r['phi_deg']) for r in am]); AM = np.array([float(r['a_min']) for r in am])
riding = lambda p: float(np.interp(p % 90.0, np.r_[PH, 90.0], np.r_[AM, AM[0]])) + 1e-4
tables = {}
for mode, path in (('fixed_a_1.7141', lambda p: 1.7141), ('riding_a_min', riding)):
    rows = []
    for ph in np.arange(0, 360, 1.0):
        M, s = pose(path(ph), ph)
        rows.append(dict(phi=float(ph), a=round(path(ph), 5),
                         lk_arm_minus=[link_disk(cap, j, M, s, ARM[-1])[0] for j in range(cap.N)],
                         lk_arm_plus=[link_disk(cap, j, M, s, ARM[+1])[0] for j in range(cap.N)]))
    tables[mode] = rows
    thr = [(r['phi'], [j for j, l in enumerate(r['lk_arm_minus']) if l]) for r in rows[:90:5]]
    print(mode, 'threading cap rings of arm(-) every 5 deg, first quarter:', thr)
# rule check: the ring threading arm(-) at phi is the one threading it at phi-90 shifted by 2 (mod 8); arm(+) = arm(-) + 4
ok = True
for mode, rows in tables.items():
    for i, r in enumerate(rows):
        m = [j for j, l in enumerate(r['lk_arm_minus']) if l]; p = [j for j, l in enumerate(r['lk_arm_plus']) if l]
        if sorted(p) != sorted([(j + 4) % 8 for j in m]): ok = False
        if i >= 90:
            m0 = [j for j, l in enumerate(rows[i - 90]['lk_arm_minus']) if l]
            if sorted(m) != sorted([(j + 2) % 8 for j in m0]) and sorted(m) != sorted([(j - 2) % 8 for j in m0]): ok = False
print('C4 / C2 rule holds on all nodes:', ok)
# (3) exchange shares
t = np.linspace(0, 2*np.pi, 6000, endpoint=False); C1, C2 = np.array([-1., 0, 0]), np.array([1., 0, 0])
def ringA(th):
    e = np.array([-np.sin(th), 0, np.cos(th)]); P = np.outer(1 + np.cos(t), e) + np.outer(np.sin(t), [0, 1, 0]); Dl = np.roll(P, -1, 0) - P; return P + 0.5*Dl, Dl
def ringB(th):
    e = np.array([np.sin(th), np.cos(th), 0]); P = np.outer(1 + np.cos(t), e) + np.outer(np.sin(t), [0, 0, 1]); Dl = np.roll(P, -1, 0) - P; return P + 0.5*Dl, Dl
def flux(M, Dl, c, n):
    r = M - c; d = np.linalg.norm(r, axis=1)[:, None]; s = 0.5*np.cross(n, r)/d**3
    ins = d[:, 0] < 1; s[ins] = 0.5*np.cross(n, r[ins]); return float((s*Dl).sum())
TH = np.linspace(90, -90, 73); z, y = np.array([0, 0, 1.]), np.array([0, 1., 0])
par = []; crossed = []
for th in TH:
    MA, DA = ringA(np.radians(th)); MB, DB = ringB(np.radians(th))
    par.append((th, flux(MA, DA, C1, z), flux(MA, DA, C2, z)))
    crossed.append((th, flux(MA, DA, C1, z), flux(MA, DA, C2, -y), flux(MB, DB, C1, z), flux(MB, DB, C2, -y)))
par = np.array(par); Gp = par[0, 1] + par[0, 2]; cr = np.array(crossed); GA = cr[0, 1] + cr[0, 2]; GB = cr[0, 3] + cr[0, 4]
print(f'parallel: start reading {Gp:+.4f}; crossed: ring A start {GA:+.4f}, ring B start {GB:+.4f}')
print(f'crossed, end: ring A share from sphere 2 = {cr[-1,2]/GA:+.3f}, ring B share from sphere 1 = {cr[-1,3]/GB:+.3f} (each ring arrives as a meridian of its new sphere)')
re = D['rolling_exchange']
re['traversal'] = 'rings A and B are traversed along increasing t in their formulas'
re['reversed_means'] = ('ring A oriented normal: -Z at theta = +90, +Z at theta = -90 (it flips with the roll). Sphere 1 spins +Z: at the start the normal is '
                        'antiparallel to the spin. Mirror case (sphere 2 spins -Z): antiparallel again at the end, same relation, reading unchanged. '
                        'Parallel case (sphere 2 spins +Z): parallel at the end, the relation is reversed, reading changes sign.')
re['shares_parallel'] = [dict(theta=float(r[0]), sphere1=r[1]/Gp, sphere2_parallel=r[2]/Gp, ring_itself=(Gp - r[1] - r[2])/Gp) for r in par]
re['crossed_configuration'] = dict(
    status='[Д | spinning-sphere source law = Г]; extra case requested for colouring ring B',
    spins='sphere 1 spins +Z (normal of ring A at its start), sphere 2 spins -Y (normal of ring B at its start): both rings start as equators (Qd)',
    note='after the exchange each ring lies on its new sphere as a meridian (its normal is perpendicular to the new spin): the parallel/perpendicular relation changes (Topologist 06.12)',
    shares=[dict(theta=float(r[0]), A_sphere1=r[1]/GA, A_sphere2=r[2]/GA, A_itself=(GA - r[1] - r[2])/GA,
                 B_sphere1=r[3]/GB, B_sphere2=r[4]/GB, B_itself=(GB - r[3] - r[4])/GB) for r in cr])
re['ringB_in_main_configurations'] = 'with both spheres spinning about Z, ring B (rolling about Z) starts as a meridian of sphere 2 (reading ~0): no shares, draw it as geometry'
D['H2']['arm_ring_orientation'] = orient
D['cap_on_H2']['lk_tables'] = dict(note='Lk of each cap ring (index 0-7, molecule order) with the FIRST ring of arm(-) and arm(+); sign convention: right-hand normal of the arm ring = side*Z, cap rings oriented as in molecule8',
                                   rule='verified on all nodes: arm(+) threading ring = arm(-) ring + 4 (mod 8); after 90 deg the threading ring index shifts by 2', **tables)
D['cap_on_H2']['boundary_path'] = 'path "boundary" in linking_events = riding along a_min(phi) (+1e-4); its two events have the same a = 1.4683 only by the mirror symmetry about phi = 67.5 deg. Paths a_rot + 0.02 / 0.1 / 0.25 are reference only'
D['two_rings']['status'] = '[Д | N1-N2]: M_AB is the geometric (Neumann) coefficient; reading = M_AB * I_A. The link of I_A to the motion of the source (N3) is [Г] and is not needed for the table'
D['two_rings']['traversal'] = 'source: X cos t + Y sin t; receiver: c + X cos t + e2 sin t, increasing t (readout8.py, ring(c, e1, e2, n)); crossing mode e2 = (0, sin 40, cos 40)'
D['meridional_remapping']['which_elements'] = '[К] part 2 table: ring remaps in Qu and Qc, torus in Qt, both in Qb; Qd and Qs have no meridional remapping'
json.dump(D, open('/home/claude/results/stage9_vis_data_v2.json', 'w'), ensure_ascii=False)
print('written v2')
