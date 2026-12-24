# DS-C07 / Claude_A — малая проверка: вовлечение, выход и следующие кадры свободной сборки X
# Части 1–2: факты стенда DS-B05 и замкнутость суммы супер-Z.  Части 3–5: правило DS-C06 (П1–П3)
# при выходе.  Часть 6: ДЕМОНСТРАЦИЯ ПОСЫЛКИ П5 (не вывод): ступенчатый перенос с остатком по частям.
# Выход («исчезновение знакового предъявления») — контрольный предел s→0 или ν-чтение, не выключатель Qs.
import json, math, os, itertools
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
STAND = os.environ.get('DSB05_JSON', os.path.join(HERE, 'DS-B05_foam_control_data.json'))

def wrap(x, M): return (x + M/2) % M - M/2

def part1_2():
    d = json.load(open(STAND)); S = np.array(d['sites'])
    print('1. Стенд DS-B05: где центр кольца относительно двух торов звена')
    for i, r in enumerate(d['rings']):
        P = np.array(r['points']); c = P.mean(axis=0); own = r['owners']
        mid = S[own].mean(axis=0)
        dd = [np.linalg.norm(c-S[k]) for k in own]
        print('   кольцо %d, владельцы %s: расстояния центроида до центров торов %s R; смещение от середины звена %.4f R'
              % (i, own, np.round(dd, 4), np.linalg.norm(c-mid)))
    print('2. Алгебра: супер-Z_i = (половина звена) + (поперечное смещение w_i); половины звеньев замкнутого цикла')
    print('   в сумме дают 0 при любой форме; ниже — та часть, что держится на одной замкнутости (w_i = 0)')
    rng = np.random.default_rng(7)
    C = rng.normal(size=(4, 3))*1.3                      # произвольный неправильный замкнутый 4-цикл (условный)
    e = [np.linalg.norm(C[(i+1) % 4]-C[i]) for i in range(4)]
    z1 = sum((C[(i+1) % 4]-C[i])/2 for i in range(4))     # картина 1: кольцо к следующему соседу
    z2 = sum((C[(i-1) % 4]-C[i])/2 for i in range(4))     # картина 2: к предыдущему
    zo = sum((C[i+1]-C[i])/2 for i in range(3))           # открытая цепь из тех же центров
    print('   длины звеньев %s' % np.round(e, 3))
    print('   замкнутый цикл: |Σ| картина 1 = %.1e, картина 2 = %.1e; открытая цепь: Σ = %s = (конец − начало)/2: %s'
          % (np.linalg.norm(z1), np.linalg.norm(z2), np.round(zo, 4), np.allclose(zo, (C[3]-C[0])/2)))

def part2b():
    path = os.environ.get('DSB04_JSON', os.path.join(HERE, 'DS-B04_loaded_gluon_check.json'))
    D = json.load(open(path))
    print('2b. Реальные циклы DS-B04 (G, W, Z, H): Σ (центр своего кольца − центр своего тора) по звеньям цикла')
    for nm, p in D['report'].items():
        T = {t['n']: t for t in p['geom']['tori']}; R = {r['n']: r for r in p['geom']['rings']}
        for tag in sorted(set(t['grp'] for t in T.values() if t['role'] == 'cycle')):
            cyc = [t for t in T.values() if t['grp'] == tag and t['role'] == 'cycle']; names = {t['n'] for t in cyc}
            V = []; perp = []
            for r in R.values():
                if r['owner'] not in names: continue
                a = np.array(T[r['owner']]['A']); c = np.array(r['C'] if r['kind'] == 'ellipse' else r['O']); v = c-a; V.append(v)
                oth = [j for j in r['threads'] if j != r['owner']]
                if oth:
                    e = np.array(T[oth[0]]['A'])-a; perp.append(np.linalg.norm(v-(v@e)/(e@e)*e))
            print('   %s/%s: звеньев %d, |супер-Z| %.3f R, поперёк звена %.3f R, |Σ| = %.1e R'
                  % (nm, tag, len(cyc), np.mean([np.linalg.norm(v) for v in V]), np.mean(perp), np.linalg.norm(np.sum(V, axis=0))))

def presented(j, n, L, M, s):                        # П2′: фаза с долей шага, жёсткая проекция по углу
    return (n - s*j*M/L) % M if s != 0 else n % M

def run_entrain_release(L, M, s_in, delta, W1, W2, parts=1, release='s0'):
    """X из parts частей подряд по азимуту; П3 для каждой части, переход только единогласный (целостность)."""
    js = list(range(parts)); psi = [presented(j, 0, L, M, s_in) for j in js]
    moves_in = []; moves_out = []; disagree = 0
    for n in range(1, W1+W2+1):
        s = s_in if n <= W1 else 0
        psi = [p+1+delta for p in psi]
        def err(j, p):
            if n > W1 and release == 'nu': return abs(wrap(p - n, M))   # ν-чтение: одинаково везде
            return abs(wrap(p - presented(j % L, n, L, M, s), M))
        choice = []
        for j, p in zip(js, psi):
            e = {d: err(j+d, p) for d in (0, -1, 1)}
            best = min(e.values()); win = [d for d in e if e[d] == best]
            choice.append(win[0] if (len(win) == 1 and win[0] != 0 and e[win[0]] < e[0]-1e-12) else 0)
        if len(set(choice)) > 1: disagree += 1; d = 0
        else: d = choice[0]
        if d: js = [j+d for j in js]
        (moves_in if n <= W1 else moves_out).append(d)
    mu = [round(wrap(p - presented(j % L, W1, L, M, s_in), M), 3) for j, p in zip(js, psi)]
    tilt = round(wrap(psi[-1]-psi[0], M), 3) if parts > 1 else None
    return dict(in_moves=sum(abs(x) for x in moves_in), in_net=sum(moves_in), out_next3=moves_out[:3],
                out_total=sum(abs(x) for x in moves_out), disagree=disagree, tilt_last_minus_first=tilt)

def part3_4():
    M, L, W1, W2 = 16, 16, 64, 16
    print('3. Правило DS-C06 (П1–П3, П2′): вовлечение 64 кадра, затем выход; одна часть')
    for name, s, dl in (('A', +1, 0.25), ('B', -1, 0.25), ('C', 0, 0.25)):
        for rel in ('s0', 'nu'):
            r = run_entrain_release(L, M, s, dl, W1, W2, 1, rel)
            print('   %s s=%+d δ=%+.2f выход=%s: при вовлечении переносов %d (чисто %+d); кадры +1..+3 %s; после выхода всего %d'
                  % (name, s, dl, rel, r['in_moves'], r['in_net'], r['out_next3'], r['out_total']))
    print('4. Та же схема, X из 3 частей подряд (единогласный переход): наклон собственных фаз при выходе')
    for s, dl in ((+1, 0.25), (+1, -0.25), (-1, 0.25)):
        r = run_entrain_release(L, M, s, dl, W1, W2, 3)
        print('   s=%+d δ=%+.2f: при вовлечении чисто %+d ячеек; наклон ψ(последняя)−ψ(первая) = %+.3f; '
              'расхождений решений частей %d; после выхода переносов %d'
              % (s, dl, r['in_net'], r['tilt_last_minus_first'], r['disagree'], r['out_total']))

def part5():
    # условный локальный граф: три кольца k=-1,0,+1 с одинаковым угловым шагом 2π/L (не пена DS-B05)
    M, L, n, s = 16, 16, 3, +1
    psi = presented(0, 0, L, M, s) + n*1.25                       # X в (k=0, j=0), δ=+0.25, после 3 кадров
    print('5. Условный локальный граф (кольца k=−1,0,+1, одинаковый угловой шаг): кадр n=3, δ=+0.25, s=+1')
    rows = []
    for dk, dj in itertools.product((-1, 0, 1), (-1, 0, 1)):
        P = presented(dj, n, L, M, s); rows.append(((dk, dj), round(abs(wrap(psi-P, M)), 3)))
    best = min(e for _, e in rows); win = [a for a, e in rows if e == best]
    print('   ошибка по соседям (Δk,Δj): %s' % rows)
    print('   наименьшая ошибка %.3f у %d адресов: %s  → единственного адреса нет' % (best, len(win), win))
    print('   после выхода (s=0): ошибки у всех 9 адресов равны: %s'
          % (len({round(abs(wrap(psi - presented(dj, n, L, M, 0), M)), 6) for dk, dj in itertools.product((-1, 0, 1), (-1, 0, 1))}) == 1))

def part6():
    # П5 (посылка, демонстрация): у каждой части свой остаток A2, общий собственный вклад a за кадр;
    # ступенька f между соседними частями; завершённая единица переносит часть на одну ячейку
    # в сторону роста остатка; без ступеньки стороны нет — событие на месте.
    a, f, steps = 0.5, 0.25, 6
    print('6. ДЕМОНСТРАЦИЯ ПОСЫЛКИ П5 после выхода (a=%.2f за кадр, ступенька %.2f; 3 части на линии)' % (a, f))
    for name, sig in (('A', +1), ('B', -1), ('C', 0)):
        x = [0, 1, 2]; c = [0.5 + sig*f*(p-1) for p in range(3)]
        hist = [tuple(x)]
        for t in range(steps):
            c = [ci + a for ci in c]
            grad = sig
            for p in sorted(range(3), key=lambda q: -c[q]*(1 if grad >= 0 else 1)):
                if c[p] >= 1 - 1e-12:
                    c[p] -= 1
                    if grad != 0: x[p] += grad
            hist.append(tuple(x))
        print('   %s: положения частей по кадрам %s' % (name, hist))

if __name__ == '__main__':
    part1_2(); part2b(); part3_4(); part5(); part6()
