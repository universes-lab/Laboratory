# DS-C09 / Claude_A — Z, W, G как «квантовые гироскопы»: обход, восстановление кадра, перенос адресов
# Геометрия — DS-B04 без изменений (TREE: циклы Z и W; GQ: цикл G; мосты отделены). Закон движения не задаётся:
# скрипт только (1) считает собственные векторы звеньев, (2) находит точные группы симметрии цикла с учётом того,
# какое кольцо чьё (и, отдельно, с ориентациями колец/торов как они записаны в DS-B04), (3) перебирает допустимые
# кадры полного собственного цикла Z (доворот кольца на 180° вокруг оси своего тора при сохранении всех защёлок)
# и сравнивает наборы адресов, (4) проверяет, что меняется у пары циклов.
# Единица длины — R. «Адрес» латчера здесь — положение центра его тора (явная карта, не оценка по пути).
import json, math, os, itertools
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DSB04 = os.environ.get('DSB04_JSON', os.path.join(HERE, 'DS-B04_loaded_gluon_check.json'))
TOL = 1e-6
TPOLAR = False                     # как трактовать знак оси тора в ориентированных вариантах
A_CORE = 0.5                      # радиус осевой окружности рогового тора a = R/2 (гл. 02)

def unit(v): return v/np.linalg.norm(v)

# ---------- загрузка: латчер = тор (A, T) + своё кольцо (C, u, W, p, q); картина 1 — как в DS-B04 ----------
def load(scene, grp):
    g = json.load(open(DSB04))['report'][scene]['geom']
    tori = [t for t in g['tori'] if t['grp'] == grp and t['role'] == 'cycle']
    names = [t['n'] for t in tori]
    rings = {r['owner']: r for r in g['rings'] if r['owner'] in names}
    L = []
    for t in tori:
        r = rings[t['n']]
        other = [j for j in r['threads'] if j in names and j != t['n']]
        L.append(dict(n=t['n'], A=np.array(t['A'], float), T=unit(np.array(t['T'], float)),
                      C=np.array(r['C'], float), u=unit(np.array(r['u'], float)), W=unit(np.array(r['W'], float)),
                      p=float(r['p']), q=float(r['q']), nxt=names.index(other[0])))
    return L

def picture2(L):
    """вторая картина продевания: каждое кольцо остаётся на месте, но своим становится для другого тора, через который
    оно продето (кольцо латчера переходит «на другую сторону» своего тора, гл. 02 §2.6)."""
    M = [dict(l) for l in L]
    for k, l in enumerate(L):
        j = l['nxt']
        M[j].update(C=l['C'], u=l['u'], W=l['W'], p=l['p'], q=l['q'], nxt=k)
    return M

def ring_pts(l, N=600):
    t = np.arange(N)*2*math.pi/N
    return l['C'][None]+l['p']*np.cos(t)[:, None]*l['u'][None]+l['q']*np.sin(t)[:, None]*l['W'][None]

def core_pts(l, N=600):
    T = l['T']; e1 = unit(np.cross(T, [1., 0, 0]) if abs(T[0]) < .9 else np.cross(T, [0, 1., 0])); e2 = np.cross(T, e1)
    t = np.arange(N)*2*math.pi/N
    return l['A'][None]+A_CORE*(np.cos(t)[:, None]*e1[None]+np.sin(t)[:, None]*e2[None])   # ориентирована по T

def gauss_lk(P, Q):
    dP = np.roll(P, -1, 0)-P; dQ = np.roll(Q, -1, 0)-Q
    Pm = P+dP/2; Qm = Q+dQ/2
    r = Pm[:, None]-Qm[None]; d3 = np.linalg.norm(r, axis=2)**3
    return float(np.einsum('ijk,ijk->ij', r, np.cross(dP[:, None], dQ[None]))[...].__truediv__(d3).sum()/(4*math.pi))

def frame(L):
    A = np.array([l['A'] for l in L]); c = A.mean(0)
    if len(L) >= 3:
        _, _, vt = np.linalg.svd(A-c); z = vt[-1]
        if z @ np.cross(L[0]['A']-c, L[1]['A']-c) < 0: z = -z
        x = unit(A[0]-c-((A[0]-c)@z)*z)
    else:                                      # Z: x — линия центров, y — оси торов, z — нормаль кольца
        x = unit(A[1]-A[0]); n = np.cross(L[0]['u'], L[0]['W']); z = unit(n-(n@x)*x)
    return c, np.stack([x, np.cross(z, x), z])

# ---------- собственные векторы звеньев ----------
def superz(L):
    s = np.array([l['C']-l['A'] for l in L]); A = np.array([l['A'] for l in L]); c = A.mean(0)
    return s, s.sum(0), np.cross(A-c, s).sum(0)

# ---------- точное сравнение конфигураций и группа симметрии ----------
def xform(L, g, c, shift=np.zeros(3)):
    d = np.linalg.det(g); M = []
    for l in L:
        M.append(dict(l, A=g@(l['A']-c)+c+shift, T=(g@l['T'] if TPOLAR else d*(g@l['T'])), C=g@(l['C']-c)+c+shift,
                      u=g@l['u'], W=g@l['W']))
    return M   # кольцо переносится как множество точек; его нормаль u×W (направление обхода) выходит аксиальной;
               # ось тора T — аксиальная (направление обхода осевой окружности) или, при TPOLAR, полярная (метка «верх»)

def same_ring(a, b, oriented, eps=1):
    if np.linalg.norm(a['C']-b['C']) > TOL or abs(a['p']-b['p']) > TOL or abs(a['q']-b['q']) > TOL: return False
    na, nb = np.cross(a['u'], a['W']), np.cross(b['u'], b['W'])
    if oriented: ok = np.linalg.norm(eps*na-nb) < 1e-5
    else: ok = min(np.linalg.norm(na-nb), np.linalg.norm(na+nb)) < 1e-5
    if ok and abs(a['p']-a['q']) > 1e-9:       # эллипс: большая ось как прямая
        ma = a['u'] if a['p'] > a['q'] else a['W']; mb = b['u'] if b['p'] > b['q'] else b['W']
        ok = min(np.linalg.norm(ma-mb), np.linalg.norm(ma+mb)) < 1e-5
    return ok

def match(Lsrc, Ldst, owned=True, oriented=False, torus_or=None, eps_free=False):
    """Lsrc и Ldst совпадают как конфигурации (с точностью до перенумерации одинаковых латчеров)? → перестановка или None.
    oriented — учитывать направление обхода колец; torus_or — учитывать знак оси тора (по умолчанию = oriented);
    eps_free — допускается общая смена всех направлений (физичны только относительные направления)."""
    torus_or = oriented if torus_or is None else torus_or
    for eps in ((1, -1) if eps_free else (1,)):
        perm = []
        for l in Lsrc:
            m = int(np.argmin([np.linalg.norm(l['A']-k['A']) for k in Ldst]))
            if np.linalg.norm(l['A']-Ldst[m]['A']) > TOL or m in perm: perm = None; break
            Tm = Ldst[m]['T']
            if (np.linalg.norm(eps*l['T']-Tm) if torus_or else min(np.linalg.norm(l['T']-Tm), np.linalg.norm(l['T']+Tm))) > 1e-5:
                perm = None; break
            if owned:
                if not same_ring(l, Ldst[m], oriented, eps): perm = None; break
            elif not any(same_ring(l, k, oriented, eps) for k in Ldst): perm = None; break
            perm.append(m)
        if perm is not None: return perm
    return None

def candidates(L, Ldst=None):
    Ldst = Ldst or L
    A = np.array([l['A'] for l in L]); c = A.mean(0)
    v0 = L[0]['A']-c; v1 = L[0]['T']
    e1 = unit(v0); e2 = unit(v1-(v1@e1)*e1); E = np.stack([e1, e2, np.cross(e1, e2)])
    out = []
    for j, l in enumerate(Ldst):
        w0 = l['A']-c
        for s1 in (1, -1):
            w1 = s1*l['T']
            if abs(np.linalg.norm(w0)-np.linalg.norm(v0)) > 1e-6 or abs(w0@w1-v0@v1) > 1e-6: continue
            f1 = unit(w0); f2 = unit(w1-(w1@f1)*f1)
            for s3 in (1, -1):
                F = np.stack([f1, f2, s3*np.cross(f1, f2)]); out.append(F.T@E)
    return c, out

def group(L, owned=True, oriented=False, Ldst=None, torus_or=None, eps_free=False):
    c, cand = candidates(L, Ldst)
    G = []
    for g in cand:
        if match(xform(L, g, c), Ldst or L, owned, oriented, torus_or, eps_free) is not None and \
                not any(np.allclose(g, h, atol=1e-6) for h in G):
            G.append(g)
    return c, G

def describe(g, F):
    gf = F@g@F.T; d = np.linalg.det(gf)
    R = gf*d                                   # собственная часть
    ang = math.degrees(math.acos(max(-1, min(1, (np.trace(R)-1)/2))))
    if ang < 1e-3: return 'E' if d > 0 else 'i'
    w, v = np.linalg.eig(R); ax = np.real(v[:, np.argmin(abs(w-1))]); ax = ax/np.linalg.norm(ax)
    if ax[2] < -1e-9 or (abs(ax[2]) < 1e-9 and (ax[1] < -1e-9 or (abs(ax[1]) < 1e-9 and ax[0] < 0))): ax = -ax
    if d > 0: return 'C%g°[%s]' % (round(ang, 2), axis_name(ax))
    return ('σ⊥[%s]' % axis_name(ax)) if abs(ang-180) < 1e-3 else 'S%g°[%s]' % (round(180-ang, 2), axis_name(ax))   # g = i·R

def axis_name(ax):
    if abs(abs(ax[2])-1) < 1e-6: return 'z'
    if abs(ax[2]) < 1e-6: return 'в плоск. %g°' % round(math.degrees(math.atan2(ax[1], ax[0])) % 180, 2)
    return '(%.3f,%.3f,%.3f)' % tuple(ax)

def invariants(G, F):
    gs = [F@g@F.T for g in G]; ds = [np.linalg.det(g) for g in gs]
    Pp = sum(gs)/len(gs); Pa = sum(d*g for d, g in zip(ds, gs))/len(gs)
    Pm = sum(d*np.kron(g, g) for d, g in zip(ds, gs))/len(gs)        # v = M·S: псевдотензор M
    rank = lambda P: int(np.linalg.matrix_rank(P, tol=1e-8))
    comps = [a+b for a in 'xyz' for b in 'xyz']
    allowed = [comps[i] for i in range(9) if Pm[i, i] > 1e-9]
    vecs = lambda P: ['(%s)' % ', '.join('%g' % (round(float(a), 3)+0.0) for a in v) for v in np.linalg.svd(P)[0].T[:rank(P)]]
    return dict(order=len(G), proper=sum(d > 0 for d in ds), chiral=all(d > 0 for d in ds),
                polar=rank(Pp), polar_dirs=vecs(Pp), axial=rank(Pa), axial_dirs=vecs(Pa), M=allowed)

# ---------- кадры Z ----------
def halfturn(L, p, axis):
    Rm = 2*np.outer(axis, axis)-np.eye(3)
    return [dict(l, A=Rm@(l['A']-p)+p, T=Rm@l['T'], C=Rm@(l['C']-p)+p, u=Rm@l['u'], W=Rm@l['W']) for l in L]

def incid(L):
    """защёлки: каждое своё кольцо проходит через касп своего тора и через касп партнёра, касаясь там их осей."""
    worst = 0.0
    for l in L:
        P = ring_pts(l, 20000); dP = np.gradient(P, axis=0)
        for k in (l, L[l['nxt']]):
            i = int(np.argmin(np.linalg.norm(P-k['A'], axis=1)))
            worst = max(worst, np.linalg.norm(P[i]-k['A']), 1-abs(unit(dP[i])@k['T']))
    return worst

def lks(L):
    return [[round(gauss_lk(ring_pts(l), core_pts(k)), 4) for k in L] for l in L]

def addresses(L, c0, x):
    return sorted(round(float((l['A']-c0)@x), 6) for l in L)

def main():
    Z, W, G = load('TREE', 'Z'), load('TREE', 'W'), load('GQ', 'G')
    cyc = dict(Z=Z, W=W, G=G)
    print('1. Свой полёт латчеров в замкнутых циклах (супер-Z = центр своего кольца − центр своего тора)')
    for k, L in cyc.items():
        c, F = frame(L)
        for pic, M in (('картина 1', L), ('картина 2', picture2(L))):
            s, S, K = superz(M)
            print('   %s, %s: |супер-Z| = %.4f R; Σ = %.1e R; обход Σ(x−c)×s в базисе цикла = (%.4f, %.4f, %.4f) R²'
                  % (k, pic, np.linalg.norm(s, axis=1).mean(), np.linalg.norm(S), *(F@K)))
    print('   картина 2 в Z совпадает с картиной 1 (кольца Z совпадают): %s' % (match(picture2(Z), Z) is not None))
    global TPOLAR
    print('2. Точные группы симметрии (собств. — повороты; несобств. — отражения, повороты с отражением, инверсия)')
    print('   v = M·S: какие компоненты псевдотензора, связывающего собственное вращение S с переносом v, не запрещены')
    variants = (('a) только геометрия', dict(owned=False)),
                ('b) + чьё кольцо', dict(owned=True)),
                ('c) + направления обхода колец (только относительные), знак оси тора не учитывается',
                 dict(owned=True, oriented=True, torus_or=False, eps_free=True)),
                ('d) + направления колец и торов, как записаны в DS-B04 (ось тора аксиальная)',
                 dict(owned=True, oriented=True, torus_or=True)),
                ('e) + направления колец и метка «верх» тора, как записаны в DS-B04 (ось тора полярная)',
                 dict(owned=True, oriented=True, torus_or=True, tp=True)))
    for k, L in cyc.items():
        c, F = frame(L)
        for lab, kw in variants:
            kw = dict(kw); TPOLAR = kw.pop('tp', False)
            _, Gs = group(L, **kw); I = invariants(Gs, F); TPOLAR = False
            print('   %s, %s: порядок %d (собств. %d), %s; полярн. инвариантов %d %s; аксиальн. %d %s; M: %s'
                  % (k, lab, I['order'], I['proper'], 'ХИРАЛЕН' if I['chiral'] else 'ахирален', I['polar'], ' '.join(I['polar_dirs']),
                     I['axial'], ' '.join(I['axial_dirs']), ', '.join(I['M']) or 'всё запрещено'))
            print('      операции: %s' % ', '.join(describe(g, F) for g in Gs))
    for k in ('W', 'G'):
        c, F = frame(cyc[k]); tz = [float((F@l['T'])[2]) for l in cyc[k]]
        print('   %s: составляющая записанной оси тора T вдоль оси цикла: %s — все метки «верх» по одну сторону плоскости: %s'
              % (k, np.round(tz, 4).tolist(), all(t > 0 for t in tz) or all(t < 0 for t in tz)))
    print('3. Смена картины в W и G (кольцо переходит на сторону предыдущего соседа): что её реализует')
    for k in ('W', 'G'):
        L = cyc[k]; c, F = frame(L); P2 = picture2(L)
        _, Gs = group(L, True, False, Ldst=P2)
        pro = [describe(g, F) for g in Gs if np.linalg.det(g) > 0]; imp = [describe(g, F) for g in Gs if np.linalg.det(g) < 0]
        print('   %s: картину 1 в картину 2 переводят повороты на месте %s (и отражения %s); центр и набор адресов неподвижны'
              % (k, ', '.join(pro), ', '.join(imp)))
        res = []
        for i, l in enumerate(L):                 # совпадает ли переход кольца с доворотом на 180° вокруг оси своего тора?
            Rm = 2*np.outer(l['T'], l['T'])-np.eye(3)
            r1 = dict(L[i], C=Rm@(L[i]['C']-l['A'])+l['A'], u=Rm@L[i]['u'], W=Rm@L[i]['W'])
            res.append(same_ring(r1, P2[i], False))
        print('      кольцо картины 2 = кольцо картины 1, довёрнутое на 180° вокруг оси своего тора: %s' % res)
        s1, _, _ = superz(L); s2, _, _ = superz(P2)
        an = [math.degrees(math.acos(np.clip(unit(a)@unit(b), -1, 1))) for a, b in zip(s1, s2)]
        print('      угол между своим супер-Z латчера в картинах 1 и 2: %.2f° (у всех латчеров одинаков: %s)'
              % (an[0], np.allclose(an, an[0])))
        Dv = [dict(l, C=(2*np.outer(l['T'], l['T'])-np.eye(3))@(l['C']-l['A'])+l['A'],
                   u=(2*np.outer(l['T'], l['T'])-np.eye(3))@l['u'], W=(2*np.outer(l['T'], l['T'])-np.eye(3))@l['W']) for l in L]
        print('      доворот всех колец на 180° при неподвижных торах: невязка защёлок %.3f R (у исходной %.1e)' % (incid(Dv), incid(L)))
        tum = [match(xform(L, 2*np.outer(l['T'], l['T'])-np.eye(3), c), P2) is not None for l in L]
        print('      кувырок всего цикла на 180° вокруг оси одного тора даёт картину 2 на сдвинутом наборе: %s' % tum)
        ang = [round(math.degrees(math.acos(abs(L[i]['T']@L[j]['T']))), 2) for i in range(len(L)) for j in range(i+1, len(L))]
        print('      углы между осями торов: от %.2f° до %.2f° (кувырок = доворот каждого латчера возможен, только если все оси'
              ' параллельны)' % (min(ang), max(ang)))
    print('4. Z: полный собственный цикл — доворот обоих колец на 180°, все защёлки сохранены')
    c0, F = frame(Z); x, y = F[0], F[1]; T = Z[0]['T']
    print('   оси торов Z параллельны: %s; ось ⟂ линии центров: %.1e; расстояние центров %.6f R'
          % (np.allclose(Z[0]['T'], Z[1]['T']), abs(T@x), np.linalg.norm(Z[1]['A']-Z[0]['A'])))
    print('   исходно: адреса %s R; защёлки (макс. невязка) %.1e; Lk(кольцо_i, тор_j) = %s' % (addresses(Z, c0, x), incid(Z), lks(Z)))
    def dov(l, t=np.zeros(3)):
        Rm = 2*np.outer(l['T'], l['T'])-np.eye(3)
        return dict(l, A=l['A']+t, C=Rm@(l['C']-l['A'])+l['A']+t, u=Rm@l['u'], W=Rm@l['W'])
    print('   доворот обоих колец на 180° вокруг осей своих торов, торы на месте: невязка защёлок %.3f R — связь рвётся'
          % incid([dov(Z[0]), dov(Z[1])]))
    rng = np.random.default_rng(9); worst = 0.0
    for _ in range(3):
        t = rng.normal(size=3)*3
        worst = max(worst, incid([dov(Z[0], t), dov(Z[1], t+2*(Z[0]['A']-Z[1]['A']))]))
    print('   защёлки восстанавливаются, если A2′ − A1′ = −(A2 − A1); общий сдвиг t при этом любой (3 случайных t, невязка %.1e R):'
          ' связь фиксирует только взаимное расположение' % worst)
    for lab, t in (('t = 0 (Z1 на месте)', np.zeros(3)), ('t = d·x (обмен)', 2*x), ('t = 2d·x (Z2 на месте)', 4*x)):
        M = [dov(Z[0], t), dov(Z[1], t+2*(Z[0]['A']-Z[1]['A']))]
        print('      %s: адреса %s R; тот же набор адресов, что исходно: %s'
              % (lab, addresses(M, c0, x), addresses(M, c0, x) == addresses(Z, c0, x)))
    print('   те же три кадра — это кувырок всего Z на 180° вокруг оси, параллельной осям торов:')
    for lab, p in (('опора Z1', Z[0]['A']), ('опора — центр', c0), ('опора Z2', Z[1]['A'])):
        M = halfturn(Z, p, T); cM = np.mean([l['A'] for l in M], 0)
        per = match(xform(Z, np.eye(3), c0, cM-c0), M, True, True)
        dov = all(same_ring(dict(Z[i], C=(2*np.outer(Z[i]['T'], Z[i]['T'])-np.eye(3))@(Z[i]['C']-Z[i]['A'])+M[i]['A'],
                                 u=(2*np.outer(Z[i]['T'], Z[i]['T'])-np.eye(3))@Z[i]['u'], W=Z[i]['W']), M[i], True) for i in range(2))
        print('   %s: адреса %s R; сдвиг центра %+.4f R; защёлки %.1e; Lk = %s; у каждого латчера = перенос + доворот 180°: %s;'
              ' организация = исходная со сдвигом (перестановка меток %s)'
              % (lab, addresses(M, c0, x), (cM-c0)@x, incid(M), lks(M), dov, per))
    pr = dict(Z[0], C=2*Z[0]['A']-Z[0]['C'], u=-Z[0]['u'], W=-Z[0]['W'])
    print('   контроль чтения «на другую сторону»: точечное отражение кольца Z1 через свой касп даёт Lk со своим тором %+.4f'
          ' (было %+.4f) — знак зацепления меняется; доворот 180° вокруг оси его сохраняет'
          % (gauss_lk(ring_pts(pr), core_pts(Z[0])), gauss_lk(ring_pts(Z[0]), core_pts(Z[0]))))
    print('5. Два полных цикла подряд (4 шага, P = 2): центр Z вдоль линии центров, R')
    for lab, rule in (('B: опора чередуется (латчер, не прыгавший на прошлом шаге)', 'alt'),
                      ('A: опора всё время Z1', 'fix'), ('A: опора — центр (обмен)', 'mid')):
        M = [dict(l) for l in Z]; seq = [0.0]; piv = 0
        for step in range(4):
            if rule == 'mid': p = np.mean([l['A'] for l in M], 0)
            else: p = M[piv]['A']
            M = halfturn(M, p, M[0]['T'])
            if rule == 'alt': piv = 1-piv
            seq.append(round(float((np.mean([l['A'] for l in M], 0)-c0)@x), 4))
        back = match(xform(Z, np.eye(3), c0, np.mean([l['A'] for l in M], 0)-c0), M, True, True)
        print('   %s: %s; после 2 циклов метки и ориентации как исходно: %s' % (lab, seq, back == [0, 1]))
    print('   состояние после каждого шага конгруэнтно исходному (то же с переносом и перестановкой меток) — проверено в п.4')
    print('6. Пара двух одинаковых циклов на общей оси (второй сдвинут на 3R вдоль оси и повёрнут)')
    for k, tw_list in (('W', (0, 22.5, 45)), ('G', (0, 11.25, 22.5, 45))):
        L = cyc[k]; c, F = frame(L); z = F[2]
        for pic2 in (False, True):
            for tw in tw_list:
                a = math.radians(tw); K = np.array([[0, -z[2], z[1]], [z[2], 0, -z[0]], [-z[1], z[0], 0]])
                Rz = np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
                L2 = xform(picture2(L) if pic2 else L, Rz, c, 3.0*z)
                for l in L2: l['nxt'] += len(L)
                P = [dict(l) for l in L]+L2
                _, Gs = group(P, True, False); I = invariants(Gs, F)
                _, _, Kp = superz(P)
                print('   %s+%s, поворот %5.2f°: порядок %2d, %s; полярн. %d %s; обход пары вдоль оси %+.4f R²; M_zz %s'
                      % (k, k + ("'(картина 2)" if pic2 else ''), tw, I['order'], 'ХИРАЛЬНА' if I['chiral'] else 'ахиральна',
                         I['polar'], ' '.join(I['polar_dirs']), (F@Kp)[2], 'не запрещён' if 'zz' in I['M'] else 'запрещён'))

if __name__ == '__main__':
    main()
