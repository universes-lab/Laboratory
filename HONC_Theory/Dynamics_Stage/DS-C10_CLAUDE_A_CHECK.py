# DS-C10 / Claude_A — Z: внутренняя осцилляция двух встречных состояний против поступательного перепроявления целого
# Геометрия — реальная Z из DS-B04 (сцена TREE) и функции DS-C09_CLAUDE_A_CHECK.py (та же папка).
# Модель собственного времени — только при объявленных посылках (см. RESULT §2–§3):
#   [Г | G12, C6, событие защёлки 22.10] у Z два бегущих собственных состояния; каждое качается по одной полупетле
#   между каспами Z1 и Z2 и разворачивается (переотображение) в каждом каспе; фаза φ растёт равными добавками 1/M
#   (DS-C07 §4). M — только сетка порядка событий, не физическая константа.
#   [Г | П-я] доворот пары (р22) совершается в событии разворота и закреплён в точке события: целая Z
#   полуповорачивается вокруг оси тора того каспа, где произошло событие, — только если в этом каспе в этот
#   момент находится всё бегущее содержание Z (иначе другое состояние перескочило бы).
# Скрипт не задаёт направление: правило читает только место текущего события. Внешний акт — один, явно указан.
import os, math, runpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CK = runpy.run_path(os.path.join(HERE, 'DS-C09_CLAUDE_A_CHECK.py'), run_name='lib')
load, halfturn, incid, lks, match, xform, frame = (CK[k] for k in
    ('load', 'halfturn', 'incid', 'lks', 'match', 'xform', 'frame'))
M = 12                                    # микрокадров на период собственного состояния (сетка порядка, чётная, кратна 4)

Z0 = load('TREE', 'Z')
C0, F0 = frame(Z0); X0 = F0[0]            # фиксированная система адресов: начало — исходный центр Z, ось — исходная
                                          # линия центров (от Z1 к Z2); адрес = проекция центра тора, в R

def addr(p): return round(float((p-C0)@X0), 6)
def s_of(q): q %= M; return 2*q/M if q <= M//2 else 2*(M-q)/M       # место на полупетле: 0 — касп Z1, 1 — касп Z2
def at_cusp(q):
    q %= M
    return 'Z1' if q == 0 else ('Z2' if q == M//2 else None)

def state_point(L, s):
    """точка полупетли между каспами, по которой качаются состояния (сторона задана направлениями колец)."""
    l = L[0]; return l['C']-math.cos(math.pi*s)*l['u']-math.sin(math.pi*s)*l['W']

def checks_geometry():
    L = Z0; ok1 = np.linalg.norm(state_point(L, 0)-L[0]['A']) + np.linalg.norm(state_point(L, 1)-L[1]['A'])
    l2 = L[1]; err = 0.0
    for s in np.linspace(0, 1, 41):           # та же полупетля по кольцу Z2, пройденная навстречу
        t = math.pi+math.pi*(1-s)
        p2 = l2['C']+math.cos(t)*l2['u']+math.sin(t)*l2['W']
        err = max(err, np.linalg.norm(p2-state_point(L, s)))
    Lh = halfturn(L, L[0]['A'], L[0]['T']); Rm = 2*np.outer(L[0]['T'], L[0]['T'])-np.eye(3)
    rig = max(np.linalg.norm(state_point(Lh, s)-(Rm@(state_point(L, s)-L[0]['A'])+L[0]['A'])) for s in np.linspace(0, 1, 11))
    return ok1, err, rig

# ---------- правила (выбор опоры читает только текущее состояние; кроме контрольных) ----------
def rule_anchor(L, qs):                      # П-я: якорь доворота в месте события, если там всё бегущее содержание
    cusps = {at_cusp(q) for q in qs}
    if not qs or None in cusps or len(cusps) != 1: return None
    return {'Z1': 0, 'Z2': 1}[cusps.pop()]
def rule_clock(L, qs): return None           # контрмодель: тот же собственный ход, адреса не меняются
def rule_label(L, qs):                       # контроль возврата: опора всегда латчер с меткой Z1 (метка, не состояние)
    return 0 if any(at_cusp(q) for q in qs) else None
def rule_mid(L, qs):                         # контроль обмена: опора в центре
    return 'mid' if any(at_cusp(q) for q in qs) else None

def act_toward(side):
    """один внешний акт (вне канона, [Г]): в момент, когда оба состояния на середине полупетли, состояние, идущее
    против стороны side (+1 вправо, −1 влево в фиксированной системе), получает фазу попутного (δ: 1/2 → 0)."""
    def f(L, qs):
        v = [math.copysign(1, (state_point(L, s_of(q+1))-state_point(L, s_of(q)))@X0) for q in qs]
        good = [q for q, vi in zip(qs, v) if vi == side]
        return [good[0]]*len(qs) if good else qs
    return f

def run(qs0, rule, n_micro, act=None):
    L = [dict(l) for l in Z0]; qs = list(qs0); log = []; acted = None
    for k in range(n_micro+1):
        if act and k == act[0]:
            new = act[1](L, qs); acted = (k, qs, new); qs = new
        ev = [at_cusp(q) for q in qs if at_cusp(q)]
        piv = rule(L, qs) if ev else None
        pts_before = [state_point(L, s_of(q)) for q in qs]
        if piv is not None:
            p = (L[0]['A']+L[1]['A'])/2 if piv == 'mid' else L[piv]['A']
            L = halfturn(L, p, L[0]['T'])
        pts_after = [state_point(L, s_of(q)) for q in qs]
        jump = max([np.linalg.norm(a-b) for a, b in zip(pts_before, pts_after)] or [0.0])
        log.append(dict(k=k, qs=list(qs), ev=ev, piv=piv, L=[dict(l) for l in L], jump=jump,
                        a1=addr(L[0]['A']), a2=addr(L[1]['A']), e=int(np.sign((L[1]['A']-L[0]['A'])@X0)),
                        sx=[addr(pt) for pt in pts_after]))
        qs = [(q+1) % M for q in qs]
    return log, acted

def centre(f): return round((f['a1']+f['a2'])/2, 6)

def report(name, log, show=True):
    evs = [f for f in log if f['ev']]
    if show:
        print('   %s:' % name)
        for f in evs:
            piv = {None: '—', 0: 'Z1', 1: 'Z2', 'mid': 'центр'}[f['piv']]
            print('     микрокадр %2d: событие в каспе %-7s опора %-5s → Z1 = %+5.1f, Z2 = %+5.1f, центр %+5.1f, ориентация %+d,'
                  ' места состояний (адрес) %s, скачок состояния %.1e R'
                  % (f['k'], '+'.join(f['ev']), piv, f['a1'], f['a2'], centre(f), f['e'],
                     ['%+.3f' % x for x in f['sx']], f['jump']))
    return [(f['k'], tuple(f['ev'])) for f in evs]

def main():
    ok1, err, rig = checks_geometry()
    print('0. Геометрия полупетли (DS-B04, Z): концы в каспах Z1/Z2 %.1e R; кольцо Z2 проходит те же точки навстречу %.1e R;'
          ' полупетля жёстко переносится полуоборотом %.1e R' % (ok1, err, rig))
    print('   исходно: Z1 = %+.1f, Z2 = %+.1f R; защёлки %.1e; Lk = %s; M = %d микрокадров на период' %
          (addr(Z0[0]['A']), addr(Z0[1]['A']), incid(Z0), lks(Z0), M))

    T = M//4+2*M                                  # акт в M/4, затем два полных цикла собственного состояния
    act_k = M//4
    print('1. Что читает касп: интервалы и кратность событий в каспе Z1 (место фиксировано меткой латчера)')
    for name, qs0 in (('δ = 1/2 (антифаза)', [0, M//2]), ('δ = 0 (в фазе)', [0, 0]), ('δ = 1/6', [0, M//6])):
        log, _ = run(qs0, rule_clock, 2*M)
        ks = [f['k'] for f in log if 'Z1' in f['ev']]; mult = [f['ev'].count('Z1') for f in log if 'Z1' in f['ev']]
        both = sum(1 for f in log if 'Z1' in f['ev'] and 'Z2' in f['ev'])
        print('   %-18s: события в Z1 на микрокадрах %s, кратность %s, интервалы %s; одновременных событий Z1+Z2: %d'
              % (name, ks, mult, np.diff(ks).tolist(), both))
    print('   перестановка Z1↔Z2 переводит δ в −δ: δ = 0 и δ = 1/2 переходят в себя; 1/6 ↔ 5/6 (без меток состояний — одно и то же)')

    print('2. Келли: три истории при одной геометрии и одном правиле П-я; внешний акт только в микрокадре %d' % act_k)
    hist = {}
    for name, act in (('A — акт вправо', (act_k, act_toward(+1))), ('B — акт влево', (act_k, act_toward(-1))),
                      ('C — без акта (симметрично)', None)):
        log, acted = run([0, M//2], rule_anchor, T, act)
        hist[name] = log
        f = log[act_k]
        print('   %s: геометрия в момент акта Z1 = %+.1f, Z2 = %+.1f; фазы состояний до/после акта %s → %s'
              % (name, f['a1'], f['a2'], acted[1] if acted else f['qs'], acted[2] if acted else f['qs']))
    for name, log in hist.items():
        report(name, log)
    print('   итог по центру (адрес, R) в начале и после каждого полного цикла после акта:')
    for name, log in hist.items():
        ref = [act_k, act_k+M, act_k+2*M]
        print('     %s: %s' % (name, [centre(log[k]) for k in ref]))
    A, B = hist['A — акт вправо'], hist['B — акт влево']
    mirror = max(np.abs(np.array(sorted([a['a1'], a['a2']]))-np.array(sorted([-b['a1'], -b['a2']]))).max() for a, b in zip(A, B))
    print('   зеркальность A и B (набор адресов B = −набор адресов A во всех микрокадрах; метки при отражении меняются): '
          'невязка %.1e R' % mirror)
    for name, qs0 in (('δ = 1/6 без акта', [0, M//6]), ('нет бегущих состояний (М0, событий нет)', [])):
        log, _ = run(qs0, rule_anchor, 2*M)
        print('   %s, правило П-я: событий с опорой %d; центр в конце %+.1f R'
              % (name, sum(1 for f in log if f['piv'] is not None), centre(log[-1])))

    print('3. Контрмодели на тех же фазах, что история A')
    logc, _ = run([0, M//2], rule_clock, T, (act_k, act_toward(+1)))
    evA = report('часы (событие без доворота)', logc, show=False); evA2 = [(f['k'], tuple(f['ev'])) for f in A if f['ev']]
    print('   часы: та же последовательность событий, что в A: %s; центр после двух циклов %+.1f R; адреса Z1/Z2 не менялись: %s'
          % (evA == evA2, centre(logc[-1]), all(f['a1'] == logc[0]['a1'] and f['a2'] == logc[0]['a2'] for f in logc)))
    for name, rule in (('опора всегда Z1 (по метке)', rule_label), ('опора в центре (обмен)', rule_mid)):
        log, _ = run([0, M//2], rule, T, (act_k, act_toward(+1)))
        cs = [centre(f) for f in log if f['ev']]
        print('   %s: центр после событий %s; наибольший скачок бегущего состояния %.3f R' % (name, cs, max(f['jump'] for f in log)))

    print('4. Восстановление полного локального состояния после каждого цикла (история A)')
    for c in (1, 2):
        f0, f1 = A[act_k], A[act_k+c*M]
        sh = (f1['L'][0]['A']+f1['L'][1]['A'])/2-(f0['L'][0]['A']+f0['L'][1]['A'])/2
        per = match(xform(f0['L'], np.eye(3), C0, sh), f1['L'], True, True)
        print('   цикл %d: сдвиг центра %+.4f R; торы, оси, кольца с направлениями — исходные со сдвигом, метки на месте: %s;'
              ' фазы состояний %s = %s; Lk %s; защёлки %.1e'
              % (c, float(sh@X0), per == [0, 1], f1['qs'], f0['qs'], lks(f1['L']), incid(f1['L'])))
    vx = []
    for f, g in zip(A[act_k:-1], A[act_k+1:]):
        vx.append(int(np.sign(round(g['sx'][0]-f['sx'][0], 9))))
    vc = []
    for f, g in zip(logc[act_k:-1], logc[act_k+1:]):
        vc.append(int(np.sign(round(g['sx'][0]-f['sx'][0], 9))))
    print('   знак смещения бегущего состояния по фиксированной оси между микрокадрами: A %s; часы %s'
          % (''.join('+' if v > 0 else ('-' if v < 0 else '0') for v in vx),
             ''.join('+' if v > 0 else ('-' if v < 0 else '0') for v in vc)))

    print('5. Следствие для покоя (M-1): одно бегущее состояние без всякого акта')
    log1, _ = run([0], rule_anchor, 2*M)
    print('   центр после событий: %s — при П-я Z с одним состоянием не может стоять' % [centre(f) for f in log1 if f['ev']])

if __name__ == '__main__':
    main()
