"""Stage 9: one data package for Claude_B's 3D visualisations (faithful to the stage 4-8 calculations).
Writes stage9_vis_data.json: lambda-molecule (8 tori + 8 oriented rings, beta = 63.49), symmetric H2 (tori + first arm
rings + Qs ring), the cap pose rule and the stage-6 linking events, the rolling exchange of stage 7-8 with the flux shares,
and a two-ring table of the native reading M_AB against receiver tilt and position (stage 8). Units: R = lambda/2 = 1."""
import numpy as np, sys, json, csv
sys.path.insert(0, '/home/claude/work/hqs6'); sys.path.insert(0, '/home/claude/work/stage8')
from stage6 import Cap, hqs, R0, X, Y, Z, TA as TOR_A, TB as TOR_B
from readout8 import ring, mutual
r3 = lambda a: np.round(np.asarray(a, float), 5).tolist()
t = np.linspace(0, 2*np.pi, 241)
cap = Cap(63.49)
mol = dict(status='[Д] geometry of stage 4-6 (honc_ring_field.build(8, 63.49)); orientation = direction of traversal',
           torus=dict(axial_radius=TOR_A, tube_radius=TOR_B, note='horn torus: axial radius = tube radius = R/2; cusp at the centre'),
           tori=[dict(centre=r3(c), axis=r3(ax)) for c, ax in zip(cap.TA, cap.TT)],
           rings=[])
for j in range(cap.N):
    P, _ = cap.ring(j, t)
    if cap.sg[j] < 0: P = P[::-1]
    mol['rings'].append(dict(index=j, polyline=r3(P), passes_cusps_of_tori=[j, (j + 1) % cap.N]))
H = hqs(kmax=3, own_ring=True)
h2 = dict(status='[Д] symmetric H-Qs, C2 type (stage 2-6); Qs at the origin, axis X; arm tori at y = 2k',
          tori=[dict(centre=r3(c), axis=r3(ax), role=('Qs' if abs(c[1]) < 1e-9 else f'arm y={c[1]:+.0f}')) for c, ax in H['tori']],
          rings=[dict(name=nm, polyline=r3(P[::max(1, len(P)//240)])) for nm, P in zip(
              ['arm+ ring 1', 'arm+ ring 2', 'arm+ ring 3', 'arm- ring 1', 'arm- ring 2', 'arm- ring 3'], H['rings'])] + [dict(name='Qs own ring', polyline=r3(H['own'][::max(1, len(H['own'])//240)]))])
ev = [r for r in csv.DictReader(open('/home/claude/results/stage6_events_beta63.49.csv'))]
am = [r for r in csv.DictReader(open('/home/claude/results/stage6_amin_beta63.49.csv'))]
capd = dict(status='[Д] stage 6 geometry; the temporal reading of linking (stage 6-7) is WITHDRAWN (stage 8): show linking as geometry only',
            pose_rule='cap point = Rot(X, phi) @ R0 @ p_molecule + (a, 0, 0); R0 = Rot(Z, -90 deg); molecule = the lambda-molecule above',
            R0=r3(R0), a_free_rotation=1.7141, a_min_by_phi=[dict(phi=float(r['phi_deg']), a_min=float(r['a_min']), contact=r['limiting_pair']) for r in am],
            linking_events=[dict(path=r['path'], phi=float(r['phi_deg']), a=float(r['a']), cap_ring=int(r['cap_ring']), lk_from=int(r['lk_from']), lk_to=int(r['lk_to']),
                                 tangent_angle_deg=float(r['tangent_angle_deg'])) for r in ev],
            note='events repeat every 90 deg (C4); both arms simultaneous; cap ring j crosses arm(-), ring j+4 arm(+)')
ex = np.loadtxt('/home/claude/results/stage8_exchange.csv', delimiter=',', skiprows=1)
roll = dict(status='[Д] geometry (stage 7, Topologist proof); flux shares [Д | spinning-sphere source law = Г, Integrator note]',
            spheres=[dict(centre=[-1, 0, 0], radius=1, spin_axis=[0, 0, 1]), dict(centre=[1, 0, 0], radius=1, spin_axis_mirror=[0, 0, -1], spin_axis_parallel=[0, 0, 1])],
            ringA='p(t) = e(theta)(1 + cos t) + sin t * Y, e(theta) = (-sin theta, 0, cos theta); theta: +90 (on sphere 1) -> -90 (on sphere 2); rolls about the Y axis',
            ringB='p(t) = e(theta)(1 + cos t) + sin t * Z, e(theta) = (sin theta, cos theta, 0); theta: +90 (on sphere 2) -> -90 (on sphere 1); rolls about the Z axis',
            second_meeting='rings A and B share P = 0 throughout; a second common point exists only at theta = 0 (both in the tangent plane)',
            shares=[dict(theta=float(r[0]), sphere1=float(r[1]/(ex[0, 1] + ex[0, 2])), sphere2_mirror=float(r[2]/(ex[0, 1] + ex[0, 2])),
                         ring_itself_mirror=float(r[4]/(ex[0, 1] + ex[0, 2])), ring_itself_parallel=float(r[5]/(ex[0, 1] + ex[0, 3]))) for r in ex])
MA, DA = ring(np.zeros(3), X, Y, 1500); tilt = []
for chi in np.arange(0, 181, 10):
    c = np.radians(chi); e2 = np.array([0, np.cos(c), np.sin(c)]); MB, DB = ring(np.array([0, 0, 0.5]), X, e2, 1500, phase=np.pi/1500)
    tilt.append(dict(tilt_deg=int(chi), M_over_R=round(float(mutual(MA, DA, MB, DB)), 5)))
two = dict(status='[Д | stage-8 premises N1-N3]; reading of receiver B = M_AB * I_A (Neumann coefficient); sees orientation, not linking',
           source='ring R = 1 in the XY plane, centre 0, traversed counter-clockwise seen from +Z',
           receiver_tilt='ring R = 1, centre (0, 0, 0.5), plane spanned by X and (0, cos chi, sin chi)', tilt_table=tilt,
           crossing_family='receiver tilted 40 deg (plane X, (0, sin40, cos40)), centre (2+d, 0, 0): Lk -1 for d<0, 0 for d>0',
           crossing_table=[dict(d=round(float(e - 2), 4), Lk=int(l), M_over_R=round(float(m), 5)) for e, l, m in zip(*[np.load('/home/claude/results/stage8_readout.npz')[k] for k in ('eps', 'Lk', 'M')])])
remap = dict(status='[К] part 2, 1.5 step 3: meridional "rotation" is a frame-to-frame remapping, not motion; carries orientation sign and count, no mass',
             rule='each step tau0 the ring (and torus) is turned by 180 deg about a diameter; it maps onto itself, only the direction of traversal reverses',
             show='discrete frames only: no continuous rotation between frames (a continuous turn would need rim speed pi C / 2 > C)')
out = dict(units='R = lambda/2 = 1', molecule8=mol, H2=h2, cap_on_H2=capd, rolling_exchange=roll, two_rings=two, meridional_remapping=remap)
json.dump(out, open('/home/claude/results/stage9_vis_data.json', 'w'), ensure_ascii=False)
print('written; tilt table:', [(d['tilt_deg'], d['M_over_R']) for d in tilt])
