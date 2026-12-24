# DS-C06 / Claude_A — малая проверка: что может выбрать сторону перепроявления около Qs
# Часть 1 — факты стенда DS-B05 (JSON без изменений). Части 2–5 — условная дискретная модель.
# ПРЕДПОСЫЛКИ (задаются, не выводятся):
#  П1  собственный порядок K0 (экваториальное 1D Qs) — обход M мест с направлением s∈{+1,−1}
#      (s=0 — стоячий порядок: все места меняются одновременно); один собственный шаг K0 на общий кадр;
#  П2  предъявление в окружающих адресах несёт ФАЗУ и азимутальную привязку:
#      адрес j кольца из L адресов получает фазу места k(j)=floor(j*M/L)  («жёсткая радиальная проекция»);
#      вариант ν-чтения: адрес получает только темп смены (одинаковый для всех мест);
#  П3  непрерывность переносимого состояния: организация X с собственным темпом ν_X сравнивает своё
#      состояние с предъявленным; рассогласование копится (перенос с остатком A2); X перепроявляется
#      в соседнюю ячейку (не дальше одной за кадр — предел C), только если там рассогласование меньше.
# ВЫВОДИТСЯ: знак и величина контраста, сторона, число переносов/обходов, предел C.
import json, math, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
STAND = os.environ.get('DSB05_JSON', os.path.join(HERE, 'DS-B05_foam_control_data.json'))

def part1():
    d = json.load(open(STAND)); S = np.array(d['sites']); A = np.array(d['axes'])
    n = A[0]/np.linalg.norm(A[0]); c = S[0]
    R = [np.array(r['points']) for r in d['rings']]
    k0 = R[0]-c
    print('1a. K0 (кольцо 0, владелец Qs): макс |отклонение от экв. плоскости| = %.2e R, радиус %.6f..%.6f R'
          % (np.abs(k0@n).max(), np.linalg.norm(k0, axis=1).min(), np.linalg.norm(k0, axis=1).max()))
    for i in (1, 2):
        P = R[i]; j = np.argmin(np.linalg.norm(P-c, axis=1))
        t = P[(j+1) % len(P)]-P[j-1]; t /= np.linalg.norm(t)
        print('1b. K%d у каспа Qs: расстояние %.2e R, |cos(касательная, ось Qs)| = %.6f' % (i, np.linalg.norm(P[j]-c), abs(t@n)))
    e1 = np.cross(n, [1, 0, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(n, e1)
    allp = np.vstack(R); best = (9, 0)
    for ang in np.linspace(0, math.pi, 721):
        m = math.cos(ang)*e1+math.sin(ang)*e2
        mis = 0
        for X in R:
            Y = (X-c)-2*((X-c)@m)[:, None]*m+c
            mis = max(mis, np.min(np.linalg.norm(allp[None, :, :]-Y[:, None, :], axis=2), axis=1).max())
        best = min(best, (mis, ang))
    print('1c. Лучшее зеркало через ось Qs: несовпадение колец %.3f R (зеркальной плоскости через ось нет)' % best[0])

def smod(x, M):
    y = (x+M/2) % M - M/2
    return y

def presented(L, M, s, j, n, mode='phase'):
    if mode == 'nu': return 0.0                       # ν-чтение: одинаковый темп везде, фаза не передаётся
    if mode == 'cont':                                 # вариант П2′: фаза предъявляется с долей шага (без «плато»)
        return (n - s*j*M/L) % M if s != 0 else n % M
    k = (j*M)//L if L >= M else j*(M//L)
    return (n - s*k) % M if s != 0 else n % M

def part2_3():
    M = 16
    print('2. ν-чтение: контраст правый−левый у всех адресов, s=+1 и s=−1:',
          {s: set(smod(presented(L, M, s, (j+1) % L, 0, 'nu')-presented(L, M, s, (j-1) % L, 0, 'nu'), M)
                  for L in (8, 16, 32) for j in range(L)) for s in (1, -1)})
    print('3. Фазовое чтение: знаки и величины контраста (правый−левый)/2 на ячейку, по всем адресам и 3 кадрам')
    for L in (8, 16, 32, 64):
        for s in (1, -1, 0):
            vals = set()
            for n in range(3):
                for j in range(L):
                    vals.add(smod(presented(L, M, s, (j+1) % L, n)-presented(L, M, s, (j-1) % L, n), M)/2)
            print('   L=%3d s=%+d: %s' % (L, s, sorted(vals)))
    # порядок собственных смен трёх мест K0 (левое, среднее, правое) за один обход
    for s in (1, -1):
        t = {name: (s*k) % M for name, k in (('лев', -1), ('ср', 0), ('прав', 1))}
        print('   порядок смен мест K0 при s=%+d:' % s, ' → '.join(sorted(t, key=t.get)))

def run_R(L, M, s, nuX, W, mode='phase', j0=0):
    """П3: перенос по непрерывности состояния; возвращает (собственных единиц X, переносов, чистый обход)."""
    j = j0; psi = presented(L, M, s, j, 0, mode) if mode != 'nu' else 0.0
    moves = 0; disp = 0
    for n in range(W):
        psi += nuX
        def mis(jj):
            P = presented(L, M, s, jj % L, n+1, mode) if mode != 'nu' else (n+1)*1.0
            return abs(smod(psi-P, M))
        cand = [(mis(j), 0)]
        for d in (+1, -1): cand.append((mis(j+d), d))
        here = cand[0][0]; best = min(cand[1:])
        if best[0] < here-1e-12 and not (abs(cand[1][0]-cand[2][0]) < 1e-12):
            j += best[1]; moves += 1; disp += best[1]
    return int(math.floor(nuX*W+1e-9)), moves, disp/L

def part4_5():
    M = 16; W = 128
    print('4. Правило П3 (непрерывность), M=16, W=128 общих кадров; δ = ν_X − 1')
    for dl in (+0.25, -0.25, 0.0):
        for s in (1, -1, 0):
            row = []
            for L in (8, 16, 32, 64, 128):
                u, mv, rev = run_R(L, M, s, 1+dl, W)
                row.append('L=%d: пер.%d обх.%+.2f' % (L, mv, rev))
            print('   δ=%+.2f s=%+d | ' % (dl, s)+' | '.join(row))
    print('   ν-чтение, δ=+0.25, s=+1, L=16:', run_R(16, M, 1, 1.25, W, 'nu'))
    print('4b. Вариант П2′ (фаза с долей шага), δ=+0.25, s=+1: предел C — не больше одного переноса за кадр')
    row = []
    for L in (8, 16, 32, 64, 128, 256):
        u, mv, rev = run_R(L, M, 1, 1.25, W, 'cont')
        row.append('L=%d: пер.%d обх.%+.2f' % (L, mv, rev))
    print('   '+' | '.join(row))
    print('5. Ближний/дальний (L1=8, L2=16, тот же X: ν_X=1.25, W=128): собственные единицы / переносы / обходы')
    for L in (8, 16):
        u, mv, rev = run_R(L, M, 1, 1.25, W)
        g_tr = 16                           # G: постоянный темп переноса, как у ближнего в R
        k_tr = int(16*8/L)                  # K: темп ∝ контрасту на ячейку M/L, нормирован на ближний
        print('   L=%2d  R: %d / %d / %.2f   G: %d / %d / %.2f   K: %d / %d / %.3f'
              % (L, u, mv, abs(rev), u, g_tr, g_tr/L, u, k_tr, k_tr/L))

if __name__ == '__main__':
    part1(); part2_3(); part4_5()
