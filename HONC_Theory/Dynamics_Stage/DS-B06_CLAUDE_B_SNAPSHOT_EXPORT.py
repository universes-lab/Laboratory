# DS-B06 data export: reproduce DS-C10 histories with Claude_A's own functions (no change of rules), export snapshots.
import runpy, json, math, numpy as np, hashlib
D='/home/claude/ls/Lab/HONC_Theory/Dynamics_Stage/'
C10=runpy.run_path(D+'DS-C10_CLAUDE_A_CHECK.py', run_name='lib')
run, rule_anchor, rule_clock, act_toward, state_point, s_of, at_cusp = (C10[k] for k in ('run','rule_anchor','rule_clock','act_toward','state_point','s_of','at_cusp'))
Z0, C0, X0, M = C10['Z0'], C10['C0'], C10['X0'], C10['M']
CK = runpy.run_path(D+'DS-C09_CLAUDE_A_CHECK.py', run_name='lib')
frame, incid, lks, same_ring, ring_pts, halfturn = (CK[k] for k in ('frame','incid','lks','same_ring','ring_pts','halfturn'))
_, F0 = frame(Z0)                      # rows: x (line of centres), y, z
def P(v): return [float(x) for x in F0@(np.asarray(v)-C0)]          # point -> frame coords
def Vv(v): return [float(x) for x in F0@np.asarray(v)]               # vector -> frame coords
act_k = M//4; T = act_k+2*M
hist = {'A': run([0, M//2], rule_anchor, T, (act_k, act_toward(+1))),
        'B': run([0, M//2], rule_anchor, T, (act_k, act_toward(-1))),
        'C': run([0, M//2], rule_anchor, T, None),
        'D': run([0, M//2], rule_clock,  T, (act_k, act_toward(+1)))}
lk0 = lks(Z0)
def rigid_ok(L):
    # one rigid motion carries BOTH original latchers (torus + own ring) onto the current ones
    A0 = np.array([l['A'] for l in Z0]); A1 = np.array([l['A'] for l in L])
    # rotation from torus axis + centre line
    def fr(Lx):
        x = Lx[1]['A']-Lx[0]['A']; x/=np.linalg.norm(x); y = Lx[0]['T']; z = np.cross(x, y); return np.stack([x, y, z]).T
    R = fr(L)@fr(Z0).T; t = A1.mean(0)-R@A0.mean(0); err = 0.0
    for l0, l in zip(Z0, L):
        err = max(err, np.linalg.norm(R@l0['A']+t-l['A']), np.linalg.norm(R@l0['T']-l['T']), np.linalg.norm(R@l0['C']+t-l['C']),
                  np.linalg.norm(R@l0['u']-l['u']), np.linalg.norm(R@l0['W']-l['W']), abs(l0['p']-l['p']), abs(l0['q']-l['q']))
    return err
out = {'task': 'DS-B06 snapshots (Claude_B), produced with DS-C10_CLAUDE_A_CHECK.py functions unchanged',
       'sources': {f: hashlib.sha256(open(D+f,'rb').read()).hexdigest() for f in ('DS-C10_CLAUDE_A_CHECK.py','DS-C09_CLAUDE_A_CHECK.py','DS-B04_loaded_gluon_check.json','DS-C10_CLAUDE_A_CHECK_OUTPUT.txt')},
       'M': M, 'act_k': act_k, 'T': T, 'unit': 'R', 'frame': 'x = initial line of centres Z1->Z2, y = torus axes, z = ring normal; origin = initial centre of Z',
       'torus': {'a': 0.5, 'b': 0.5}, 'histories': {}}
names = [l['n'] for l in Z0]
for H, (log, acted) in hist.items():
    fr_ = []
    for f in log:
        L = f['L']
        fr_.append(dict(k=f['k'], qs=f['qs'], ev=f['ev'], piv=f['piv'], a1=f['a1'], a2=f['a2'], e=f['e'], sx=f['sx'], jump=f['jump'],
            centre=round((f['a1']+f['a2'])/2, 6),
            lat=[dict(n=l['n'], A=P(l['A']), T=Vv(l['T']), C=P(l['C']), u=Vv(l['u']), W=Vv(l['W']), p=l['p'], q=l['q']) for l in L],
            states=[P(state_point(L, s_of(q))) for q in f['qs']],
            incid=float(incid(L)), lk=lks(L), rigid=float(rigid_ok(L)),
            ring_coincide=bool(same_ring(L[0], L[1], False)), ring_oriented_same=bool(same_ring(L[0], L[1], True)),
            names=[l['n'] for l in L]))
    out['histories'][H] = dict(frames=fr_, acted=None if not acted else dict(k=acted[0], before=acted[1], after=acted[2]))
# summary checks
h = out['histories']; ev = lambda H: [(f['k'], tuple(f['ev'])) for f in h[H]['frames'] if f['ev']]
S = {}
S['events_A_eq_D'] = ev('A') == ev('D')
S['events_A'] = ev('A'); S['events_C'] = ev('C'); S['events_B'] = ev('B')
S['centres'] = {H: [f['centre'] for f in h[H]['frames'] if f['ev']] for H in h}
S['pos_A_after'] = [(f['a1'], f['a2']) for f in h['A']['frames'] if f['piv'] is not None]
S['pos_D'] = sorted({(f['a1'], f['a2']) for f in h['D']['frames']})
S['max_incid'] = max(f['incid'] for H in h for f in h[H]['frames'])
S['lk_constant'] = all(f['lk'] == lk0 for H in h for f in h[H]['frames']); S['lk'] = lk0
S['max_rigid'] = max(f['rigid'] for H in h for f in h[H]['frames'])
S['rings_coincide_all'] = all(f['ring_coincide'] for H in h for f in h[H]['frames'])
S['rings_same_orientation_any'] = any(f['ring_oriented_same'] for H in h for f in h[H]['frames'])
S['names_kept'] = all(f['names'] == names for H in h for f in h[H]['frames'])
S['max_state_jump'] = {H: max(f['jump'] for f in h[H]['frames']) for H in h}
S['pivots'] = {H: [(f['k'], f['piv']) for f in h[H]['frames'] if f['piv'] is not None] for H in h}
# own-ring direction sign along the half-loop and torus distance
S['torus_dist'] = max(abs(np.linalg.norm(np.array(f['lat'][1]['A'])-np.array(f['lat'][0]['A']))-2) for H in h for f in h[H]['frames'])
# perturbation (optional panel): one grid step off after the act, rule unchanged
def run_q(q0):
    log, _ = run(list(q0), rule_anchor, 2*M)
    return dict(start=list(q0), pivots=sum(1 for f in log if f['piv'] is not None), centre_end=round((log[-1]['a1']+log[-1]['a2'])/2, 6))
S['perturbation'] = [run_q(q) for q in ((3, 3), (3, 4), (3, 2))]
# state displacement sign series after the act
def sgn(H):
    fr_ = h[H]['frames']; s = ''
    for a, b in zip(fr_[act_k:-1], fr_[act_k+1:]):
        d = round(b['sx'][0]-a['sx'][0], 9); s += '+' if d > 0 else ('-' if d < 0 else '0')
    return s
S['sign_series'] = {H: sgn(H) for H in h}
out['summary'] = S
json.dump(out, open('/home/claude/ls/ds06/DS-B06_snapshots.json', 'w'), ensure_ascii=False)
print(json.dumps(S, ensure_ascii=False, indent=0)[:4000])
