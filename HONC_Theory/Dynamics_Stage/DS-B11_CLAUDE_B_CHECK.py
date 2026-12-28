#!/usr/bin/env python3
"""DS-B11 · Claude_B · independent reference for G8_Event_Frame_Study_v0_1 exports.
Usage: python3 check.py DS-B11_control_experiments.json DS-B11_control_events.csv PATH_TO_Dynamics_Stage
Events: own pair/ring solver in exact fractions (different data layout from the page), then cross-check against DS-C22_DOT_CHECK.py.
Geometry: own numpy reconstruction from the contact rule, not the page code. Needs numpy, scipy."""
import sys, json, csv, io, runpy, contextlib
from fractions import Fraction as Q
import numpy as np
from scipy.optimize import brentq
from scipy.special import ellipe, ellipeinc
J = json.load(open(sys.argv[1])); CSV = list(csv.DictReader(open(sys.argv[2]))); SRC = sys.argv[3]
out = []
def chk(c, m): out.append(bool(c)); print(('OK   ' if c else 'FAIL ') + m, flush=True)
ELL = {'60': Q(3), '65': Q(35675130064, 10**10), '69': Q(4)}; T0 = Q(400)
# --- own solver: per-ring dict {next cusp, ready}; a passage list is grouped by time ---
class Sim:
    def __init__(s, model, pose, w):
        s.model = model; s.ell = ELL[pose] if model == 'IV' else Q(3); L = max(Q(8), 8*s.ell/w, 8*(8-s.ell)/(8-w)) if model == 'IV' else Q(8); psi = w*L/8 if model == 'IV' else Q(3)
        s.far, s.rdy = [], []
        for i in range(8):
            a = (i*psi) % L - L; g = a + psi >= 0; s.far.append(g); s.rdy.append(a + s.ell if g else a + psi + 8 - s.ell)
        s.log = []
    def copy(s): c = object.__new__(Sim); c.model, c.ell, c.far, c.rdy, c.log = s.model, s.ell, s.far[:], s.rdy[:], s.log[:]; return c
    def peek(s):
        r = [(max(s.rdy[c], s.rdy[c-1]), (c, c-1)) for c in range(8) if not s.far[c] and s.far[c-1]] if s.model == 'IV' else [(s.rdy[i], (i,)) for i in range(8)]
        t = min(x[0] for x in r); return t, sorted({i % 8 for x in r if x[0] == t for i in x[1]})
    def step(s):
        t, rings = s.peek(); hit = {}
        for i in rings:
            f = s.far[i]; hit.setdefault((i+1) % 8 if f else i, set()).add('g' if f else 'o'); s.far[i] = not f; s.rdy[i] = t + (8 - s.ell if f else s.ell)
        s.log.append((t, tuple(sorted((c, ''.join(sorted(v))) for c, v in hit.items())), ''.join('Ч' if x else 'С' for x in s.far)))
    def to(s, t):
        while s.peek()[0] <= t: s.step()
        return s
    def kick(s, i, t, d): s.rdy[i] = max(s.rdy[i], t) + d; return s
    def key(s, t): return tuple((f, max(Q(0), r - t)) for f, r in zip(s.far, s.rdy))
    def cycle(s):
        c = s.copy(); c.log = []; seen = {}; keys = []
        while True:
            c.step(); t = c.log[-1][0]; k = c.key(t)
            if k in seen:
                n = seen[k]; lp = c.log[n:-1]; ts = [x[0] for x in lp] + [t]; own = sum(('o' in v) for _, h, _ in lp for cc, v in h if cc == 0)
                return dict(t0=ts[0], dur=t - ts[0], mean=(t - ts[0])/own, seq=[(b - a, x[1]) for a, b, x in zip(ts, ts[1:], lp)], st=keys[n:], sizes=sorted({len(x[1]) for x in lp}), n=len(lp))
            seen[k] = len(keys); keys.append(k)
rot = lambda a, b: len(a) == len(b) and any(a[i:] + a[:i] == b for i in range(len(a)))
# --- 1. all exported event logs, exact ---
n = bad = 0
for e in J['experiments']:
    for sc in e['scenes']:
        s = Sim(sc['model'], e['pose']['id'], e['w']); p = sc['perturbation']
        if p: s.to(Q(p['t_exact'])).kick(int(p['ring'][1]) - 1, Q(p['t_exact']), Q(str(p['delay'])))
        ev = sc['events']; s.to(Q(ev[-1]['t_exact'])); mine = [x for x in s.log if x[0] >= Q(ev[0]['t_exact'])]
        page = [(Q(x['t_exact']), tuple(sorted((int(c['cusp'][1]) - 1, ('g' if c['guest'] else '') + ('o' if c['host'] else '')) for c in x['cusps'])), x['roles_after']) for x in ev]
        n += len(page); bad += mine != page
        c0 = (Sim(sc['model'], e['pose']['id'], e['w']).to(T0) if not p else Sim(sc['model'], e['pose']['id'], e['w']).to(Q(p['t_exact'])).kick(int(p['ring'][1]) - 1, Q(p['t_exact']), Q(str(p['delay'])))).cycle(); F = sc['full_relative_cycle']
        bad += (c0['t0'], c0['dur'], c0['n'], c0['sizes']) != (Q(F['start_t_exact']), Q(F['duration_exact']), F['event_groups'], F['group_sizes']) or abs(float(c0['mean']) - F['mean_interval']) > 1e-12
chk(bad == 0, f"все выгруженные журналы ({sum(len(e['scenes']) for e in J['experiments'])} сцен, {n} групп событий) и полные циклы совпали точно, в дробях, с собственным решателем")
# --- 2. first differences ---
bad = 0
for e in J['experiments']:
    if not e['response']: continue
    for m, r in e['response'].items():
        p = next(s['perturbation'] for s in e['scenes'] if s['perturbation']); t, i, d = Q(p['t_exact']), int(p['ring'][1]) - 1, Q(str(p['delay'])); a = Sim(m, e['pose']['id'], e['w']).to(t); b = a.copy().kick(i, t, d); a.to(t + 300); b.to(t + 300)
        def ring(s, k): return [(x[0], c) for x in s.log if x[0] > t for c, v in x[1] if (c == k and 'o' in v) or (c == (k+1) % 8 and 'g' in v)]
        for k in range(8):
            f = next(((x, y) for x, y in zip(ring(a, k), ring(b, k)) if x != y), None); g = r['first_difference'][k]
            bad += (g['t'] is not None) if f is None else (g['t'] is None or abs(float(f[0][0]) - g['reference_t']) + abs(float(f[1][0]) - g['perturbed_t']) > 1e-9)
chk(bad == 0, 'первое отличие каждого звена (IV и II, все контрольные опыты) совпало')
# --- 3. sensitivity table: own solver and Dot's solver ---
with contextlib.redirect_stdout(io.StringIO()): D = runpy.run_path(SRC + '/DS-C22_DOT_CHECK.py')
PRE = {'60': [[4,0]*4, [0,4]*4, [4,0]*4, [0]*8], '65': [[1,0]*4, [0,1]*4, [1,0]*4, [0]*8], '69': [[15]*8]*4}
for T in J['control_table_w4']:
    p = T['pose']['id']; mine, dot, page = [], [], [r['full_cycle_restored_of_15_by_ring'] for r in T['rows']]
    for r in T['rows']:
        t = Q(r['t_exact']); s = Sim('IV', p, 4).to(t); o = s.cycle(); ds = D['reach'](D['start'](ELL[p], 4), ELL[p], t); do = D['orbit'](ds, ELL[p]); m, q = [], []
        for i in range(8):
            a = b = 0
            for k in range(1, 16):
                x = s.copy().kick(i, t, Q(k, 2)).cycle(); assert x['mean'] == o['mean']; a += rot(x['st'], o['st']) and rot(x['seq'], o['seq'])
                z = list(ds); z[i] = (z[i][0], max(z[i][1], t) + Q(k, 2)); y = D['orbit'](tuple(z), ELL[p]); b += y[1] == do[1] and y[2] == do[2]
            m.append(a); q.append(b)
        mine.append(m); dot.append(q)
    chk(mine == dot == page == PRE[p], f"{T['pose']['name']}, w = 4: 480 опытов — страница = собственный решатель = решатель Dot = таблица предварительной сверки ({', '.join(str(sum(x)) for x in page)} из 120)")
# --- 3b. what "restored" means at w = 4: delay absorbed by waiting, or a real response followed by the same cycle? ---
for T in J['control_table_w4']:
    p = T['pose']['id']; tab = {}; fit = 0
    for r in T['rows']:
        t = Q(r['t_exact'])
        for i in range(8):
            for k in range(1, 16):
                a = Sim('IV', p, 4).to(t); nx = a.peek()[0]; slack = max(a.rdy[i], t) + Q(k, 2) <= nx; b = a.copy().kick(i, t, Q(k, 2)); full = rot(b.cycle()['st'], a.cycle()['st']); a.to(t + 300); b.to(t + 300)
                same = a.log == b.log; tab[full, same] = tab.get((full, same), 0) + 1; fit += slack == same
    f1, f0 = tab.get((True, True), 0), tab.get((True, False), 0)
    chk(fit == 480 and (f0 == 0 if p != '69' else f1 == 0), f"{T['pose']['name']}, w = 4: полный цикл вернулся в {f1 + f0} из 480; из них журнал вообще не изменился в {f1}, отклик был и цикл вернулся в {f0}; «журнал не изменился» = «задержка не больше запаса ожидания» в {fit} из 480")
# --- 4. CSV = JSON ---
rows = [(str(k), sc['model'], 'perturbed' if sc['perturbation'] else 'reference', x['t_exact'], c['cusp'], c['host'] or '', c['guest'] or '', x['roles_after']) for k, e in enumerate(J['experiments'], 1) for sc in e['scenes'] for x in sc['events'] for c in x['cusps']]
chk(rows == [(r['run'], r['model'], r['scene'], r['t_exact'], r['cusp'], r['host'], r['guest'], ''.join(r[f'role_K{i}'] for i in range(1, 9))) for r in CSV], f'CSV ({len(CSV)} строк) построчно совпадает с JSON')
sg = [tuple(r[f'own_sign_K{i}'] for i in range(1, 9)) for r in CSV]; chk(len(set(sg)) == 1 and sg[0] == ('+++', '--+', '+--', '-+-') * 2, 'собственные знаки неизменны во всех строках и совпадают с таблицей DS-C22-A1')
# --- 5. geometry, own reconstruction ---
def geom(beta):
    b = np.radians(beta); dl = np.pi/8; cg = np.sin(b)*np.cos(dl); sg_ = np.sqrt(1 - cg*cg); c = sg_*.5 + .5; Rc = c/np.sin(dl); tg = sg_/cg
    per = lambda p, q: (lambda h, s: np.pi*s*(1 + 3*h/(10 + np.sqrt(4 - 3*h))))(((p - q)/(p + q))**2, p + q)
    qof = lambda p: tg*p*np.sqrt(max(p*p/c/c - 1, 0)); p = brentq(lambda x: per(x, qof(x)) - 2*np.pi, c*(1 + 1e-9), 3); q = qof(p); y0 = c*q*q/(tg*p*p)
    ph = np.arange(8)*2*dl; A = Rc*np.stack([np.cos(ph), 0*ph, np.sin(ph)], 1); s = np.where(np.arange(8) % 2, -1, 1); th = np.stack([-np.sin(ph), 0*ph, np.cos(ph)], 1); T = np.cos(b)*np.array([0, 1, 0]) + (s*np.sin(b))[:, None]*th
    m, M = min(p, q), max(p, q); k = 1 - (m/M)**2; E = 4*M*ellipe(k); t1 = np.arctan2(y0/q, c/p)
    f = lambda t: q*ellipeinc(t, 1 - (p/q)**2) if q > p else p*(ellipeinc(t + np.pi/2, 1 - (q/p)**2) - ellipeinc(np.pi/2, 1 - (q/p)**2))
    arc = abs(f(np.pi - t1) - f(t1)); lam = min(arc, E - arc)/E; R = []; t = np.linspace(0, 2*np.pi, 4001)[:-1]
    for i in range(8):
        pm = (2*i + 1)*dl; u = np.array([-np.sin(pm), 0, np.cos(pm)]); w = T[i] + T[(i+1) % 8]; w /= np.linalg.norm(w); w = w if T[i] @ u > 0 else -w; R.append(Rc*np.cos(dl)*np.array([np.cos(pm), 0, np.sin(pm)]) + np.outer(p*np.cos(t), u) + np.outer(q*np.sin(t) - y0, w))
    return dict(c=c, Rc=Rc, p=p, q=q, y0=y0, A=A, T=T, R=R, lam=lam, E=E)
for pz, beta in (('60', 60.14129759), ('65', 65.)):
    g = geom(beta); G = J['geometry_checks'][pz]; cus = max(min(np.linalg.norm(g['R'][i] - g['A'][j % 8], axis=1).min() for _ in [0]) for i in range(8) for j in (i, i+1)); F = lambda i, j: (lambda d, z: (lambda r2: r2 + z*z - np.sqrt(r2))(np.maximum((d*d).sum(1) - z*z, 0)))(g['R'][i] - g['A'][j], (g['R'][i] - g['A'][j]) @ g['T'][j])
    mF = min(F(i, j).min() for i in range(8) for j in range(8)); far = min(np.linalg.norm(g['R'][i][::4][:, None] - g['R'][j][::4][None], axis=2).min() for i in range(8) for j in range(i) if (i - j) % 8 not in (1, 7))
    chk(abs(2*g['c'] - G['d']) < 1e-9 and abs(g['Rc'] - G['Rc']) < 1e-9 and abs((48*(1 - g['lam'])) % 8 - float(ELL[pz])) < 1e-6 and cus < 2e-3 and mF > -1e-6 and far > .28 and abs(far - G['rrF']) < 2e-3 and g['Rc'] > 2 and 2*g['c'] < 2,
        f"{beta}°: d = {2*g['c']:.7f}, Rc = {g['Rc']:.7f}, p = {g['p']:.7f}, q = {g['q']:.7f}; длина {g['E']:.8f}; λ_S = {g['lam']:.10f} → ℓ = {(48*(1-g['lam'])) % 8:.8f}; каспы пройдены, проникновений нет (min F = {mF:.1e}), несоседние кольца ≥ {far:.4f}R")
print(f'ИТОГО: {sum(out)} OK, {len(out) - sum(out)} FAIL'); sys.exit(not all(out))
