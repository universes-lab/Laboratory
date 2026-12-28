#!/usr/bin/env python3
"""DS-C20 · Claude_A · 28.12.2026 · Z: два самостоятельных 1D-кольца, две касповые области, истории А/Б/В.

Стандартная библиотека, точные дроби, детерминирован. Запуск: python3 -I DS-C20_CLAUDE_A_CHECK.py
G — геометрия Z по стенду (build(2)): совпадение колец, каспы на половине длины, свои и чужие каспы.
S — счётная модель DS-C19-A1 (один шаг на место, периоды m и n): воспроизведение; встречный обход.
T — модель равных периодов: m и n — только ЧИСЛА фракций, оборот общий (T=1).
P — место встречи как показание относительного сдвига; зависимость от направления и периодов.
H — истории А, Б, В: первая различимая запись. Отображения В — пробники класса, НЕ закон HONC.
R — что обязана иметь эволюция, чтобы точно восстановить согласование (полный перебор малых систем).
Место на общем кольце — доля длины; A = 0, B = 1/2. eps — сдвиг кольца 2 в долях оборота.
"""
import math
from fractions import Fraction as Fr
from itertools import product, permutations

done = []
H2 = Fr(1, 2)


def say(*a):
    print(*a, flush=True)


def check(name, cond):
    done.append(bool(cond))
    say(("  [OK] " if cond else "  [FAIL] ") + name)


def head(t):
    say("\n" + "=" * 78 + "\n" + t + "\n" + "=" * 78)


CASES = [(6, 10), (6, 4), (8, 12)]

# =============================================================================
head("G. Геометрия Z (стенд, build(2, 0))")
Rc = 1.0                                   # c = support(0) = 1, Rc = c / sin(pi/2)
A = [(Rc * math.cos(math.pi * i), 0.0, Rc * math.sin(math.pi * i)) for i in range(2)]
AX = (0.0, 1.0, 0.0)                       # beta = 0: обе оси торов параллельны Y


def ring(i, th):                           # M = 0; u_i = that(pi*i + pi/2); W = Y; окружность радиуса 1
    pm = math.pi * i + math.pi / 2
    u = (-math.sin(pm), 0.0, math.cos(pm))
    return tuple(u[k] * math.cos(th) + AX[k] * math.sin(th) for k in range(3))


N = 720
pts = [[ring(i, 2 * math.pi * k / N) for k in range(N)] for i in range(2)]
gap = max(min(math.dist(p, q) for q in pts[1]) for p in pts[0])
hole = [[min(math.dist(p, a) for p in pts[i]) for a in A] for i in range(2)]
check(f"локусы двух колец совпадают целиком (макс. расстояние {gap:.0e})", gap < 1e-12)
check("каждое кольцо проходит оба каспа: один — своего тора, другой — чужого; A свой для K1 и чужой для K2",
      max(max(h) for h in hole) < 1e-12)
check("каспы делят длину окружности ровно пополам (центры торов диаметральны)", abs(math.dist(A[0], A[1]) - 2 * Rc) < 1e-12)

# =============================================================================
head("S. Счётная модель DS-C19-A1: периоды m и n слотов, один шаг на место")


def rec(m, n, d, s=1):
    L = math.lcm(m, n)
    a = [(j % m, (s * j + d) % n) for j in range(L)]
    b = [((j + m // 2) % m, (s * (j + n // 2) + d) % n) for j in range(L)]
    return a, b


def common_shift(r0, r1):
    L = len(r0[0])
    return [q for q in range(L) if all(r1[c][j] == r0[c][(j + q) % L] for c in (0, 1) for j in range(L))]


say("   m/n   d  набор A  набор B  обмен A<->B  общий сдвиг, слотов")
table = {}
for (m, n), ds in zip(CASES, [(1, 2), (1, 2), (2, 4)]):
    r0 = rec(m, n, 0)
    for d in ds:
        r = rec(m, n, d)
        sa, sb = set(r[0]) == set(r0[0]), set(r[1]) == set(r0[1])
        ex = set(r[0]) == set(r0[1]) and set(r[1]) == set(r0[0]) and not sa
        table[m, n, d] = (sa, sb, ex, common_shift(r0, r))
        say(f"  {m}/{n:<3d}  {d}   {'прежн.' if sa else 'иной  '}   {'прежн.' if sb else 'иной  '}   {'да ' if ex else 'нет'}         {table[m, n, d][3]}")
check("таблица DS-C19-A1 воспроизведена (сдвиги 12; 6; 16; обмен при 6/4 d=1 и 8/12 d=2)",
      table[6, 10, 2][3] == [12] and table[6, 4, 2][3] == [6] and table[8, 12, 4][3] == [16]
      and table[6, 4, 1][2] and table[8, 12, 2][2] and not any(table[6, 10, 1][:3]))
same = True
for m, n in CASES:
    for d in range(n):
        p, q = rec(m, n, d, 1), rec(m, n, (-d) % n, -1)
        same &= all([(x, (-y) % n) for x, y in q[c]] == p[c] for c in (0, 1))
check("встречный обход даёт в самих каспах те же записи с точностью до переименования y -> -y:"
      " каспы ровно на половине направление не различают", same)


def first_meet(m, n, d):
    a, b = rec(m, n, d)
    hit = [(j, "A") for j, p in enumerate(a) if p == (0, 0)] + [(j, "B") for j, p in enumerate(b) if p == (0, 0)]
    return min(hit) if hit else None


say("  отмеченная пара (0,0), СВОБОДНЫЙ обход после сдвига d: первая новая встреча")
fm = {(m, n, d): first_meet(m, n, d) for (m, n), ds in zip(CASES, [(1, 2), (1, 2), (2, 4)]) for d in ds}
for k_, v in fm.items():
    say(f"    {k_[0]}/{k_[1]} d={k_[2]}: " + (f"слот {v[0]}, касп {v[1]}" if v else "не встречается никогда"))
check("при неравных периодах встреча отмеченной пары часто возвращается без всякого сопряжения:"
      " одиночный возврат пары не свидетельствует о В", sum(v is not None for v in fm.values()) >= 4 and fm[6, 10, 1] is None)

# =============================================================================
head("T. Равный период оборота (T=1), m и n — только числа фракций")


def coincide(m, n, eps):
    """Пары (i, j), одновременно проходящие касп: i/m = j/n + eps (mod 1); в B обе приходят на 1/2 позже."""
    at = {}
    for name, h in (("A", Fr(0)), ("B", H2)):
        at[name] = {(i, j) for i in range(m) for j in range(n)
                    if (Fr(i, m) + h - Fr(j, n) - eps - h) % 1 == 0}
    return at


ok_g = ok_same = ok_cls = ok_off = True
for m, n in CASES:
    g, L = math.gcd(m, n), math.lcm(m, n)
    sets = []
    for k in range(L):
        c = coincide(m, n, Fr(k, L))
        ok_g &= len(c["A"]) == g
        ok_same &= c["A"] == c["B"]
        sets.append(frozenset(c["A"]))
    ok_cls &= len(set(sets)) == L and len(frozenset().union(*sets)) == m * n
    ok_off &= not coincide(m, n, Fr(1, 2 * L))["A"]
    say(f"  {m}/{n}: совпадений в каждом каспе {g} за оборот ({g} из {m} и {g} из {n}); классов пар {L}")
check("частичное согласование возникает само: gcd(m,n) встреч за оборот; полное совпадение всех посещений"
      " требует m=n", ok_g and all(math.gcd(m, n) < max(m, n) for m, n in CASES))
check("состав пар в A и B одинаков при любой чётности (различие классов 6/4 и 8/12 — свойство неравных периодов)", ok_same)
check("сдвиг на k/L: число встреч прежнее, состав другой; исходный состав — только при целом обороте", ok_cls)
check("сдвиг не из решётки 1/L: встреч в каспах нет вовсе", ok_off)

# =============================================================================
head("P. Место встречи как показание относительного сдвига")


def places(i, j, m, n, eps, s, P1=Fr(1), P2=Fr(1), count=6):
    """Места встреч пары на кольце. p1 = t/P1 - i/m ; p2 = s*(t/P2 - j/n - eps)."""
    rate = 1 / P1 - s / P2
    c = Fr(i, m) - s * (Fr(j, n) + eps)
    if rate == 0:
        return None if c % 1 else "всегда вместе"
    out = []
    for q in range(count):
        t = (c + q) / rate
        p1, p2 = (t / P1 - Fr(i, m)) % 1, (s * (t / P2 - Fr(j, n) - eps)) % 1
        assert p1 == p2
        out.append(p1)
    return out


e0 = Fr(1, 20)
two = all(len(set(places(i, j, 6, 10, e, -1))) == 2 and abs(places(i, j, 6, 10, e, -1)[0] - places(i, j, 6, 10, e, -1)[1]) == H2
          for i in range(6) for j in range(10) for e in (Fr(0), e0))
check("встречный обход, равные периоды: каждая пара встречается ровно в ДВУХ диаметральных местах, неподвижных"
      " относительно Z", two)
shift = all((places(i, j, 6, 10, e0, -1)[0] - places(i, j, 6, 10, Fr(0), -1)[0]) % H2 == e0 / 2 for i in range(6) for j in range(10))
check("сдвиг кольца на eps поворачивает весь узор встреч на eps/2 относительно каспов: сдвиг читается как МЕСТО, без часов", shift)
check("попутный обход, равные периоды: пара либо всегда вместе, либо никогда; места сдвиг не показывают",
      places(0, 0, 6, 10, Fr(0), 1) == "всегда вместе" and places(0, 0, 6, 10, e0, 1) is None)
say("  встречный обход, периоды P1:P2 — число разных мест встречи одной пары:")
npl = {}
for P1, P2 in ((1, 1), (3, 5), (3, 2), (2, 3)):
    npl[P1, P2] = len(set(places(0, 0, 6, 10, Fr(0), -1, Fr(P1), Fr(P2), 40)))
    say(f"    {P1}:{P2} -> {npl[P1, P2]}")
check("два закреплённых места встречи — только при равных периодах (иначе P1+P2 мест для взаимно простых)",
      npl == {(1, 1): 2, (3, 5): 8, (3, 2): 5, (2, 3): 5})


def pattern(m, n, eps):
    return {((Fr(j, n) - Fr(i, m) + eps) / 2) % H2 for i in range(m) for j in range(n)}


lab = all(pattern(m, n, Fr(1, math.lcm(m, n))) == pattern(m, n, Fr(0)) and pattern(m, n, Fr(1, 3 * math.lcm(m, n))) != pattern(m, n, Fr(0))
          for m, n in CASES)
check("без меток узор различает eps только по модулю 1/L; сдвиг, кратный 1/L, без тождественности фракций невидим", lab)


def pattern2(m, n, e1, e2):                 # сдвиг e1 у кольца 1 и e2 у кольца 2
    return {((Fr(j, n) + e2 - Fr(i, m) - e1) / 2) % H2 for i in range(m) for j in range(n)}


check("общий сдвиг обоих колец узор не меняет; сдвиг K1 на +e неотличим от сдвига K2 на -e (видна только разность)",
      all(pattern2(m, n, e0, e0) == pattern(m, n, Fr(0)) and pattern2(m, n, e0, Fr(0)) == pattern2(m, n, Fr(0), -e0) for m, n in CASES))

# =============================================================================
head("H. Истории А, Б, В (6/10, равные периоды, встречный обход, L=30)")
L = 30
eps = Fr(1, 100)                            # меньше 1/(2L) = 1/60
steps = 8                                   # записи: касповые области A, B, A, B, ... через пол-оборота


def near(e):                                # отклонение от ближайшего согласованного положения
    r = e % Fr(1, L)
    return r if r <= Fr(1, 2 * L) else r - Fr(1, L)


def run(e, act):
    out = []
    for _ in range(steps):
        out.append(near(e))
        e = act(e)
    return out


free = lambda e: e
probes = {                                  # пробники класса "сдвиг меняется в касповой области"; не законы HONC
    "В1 половина отклонения": lambda e: e - near(e) / 2,
    "В2 полный возврат": lambda e: e - near(e),
    "В3 малый шаг 1/400": lambda e: e - max(-Fr(1, 400), min(Fr(1, 400), near(e))),
}
hist = {"А": run(Fr(0), free), "Б": run(eps, free)}
hist.update({k_: run(eps, f) for k_, f in probes.items()})
for k_, v in hist.items():
    say(f"  {k_:24s}: " + "  ".join(f"{float(x):+.5f}" for x in v))
check("А и Б: отклонение постоянно; Б отличается от А с первой записи и не возвращается никогда",
      set(hist["А"]) == {Fr(0)} and set(hist["Б"]) == {eps})
first = {k_: next(q for q in range(steps) if v[q] != hist["Б"][q]) for k_, v in hist.items() if k_[0] == "В"}
check("Б и В: первая запись после нарушения одинакова; первое различие — вторая запись (для той же пары:"
      " противоположный касп, через пол-оборота), при всех трёх пробниках", set(first.values()) == {1})
trig = lambda e: e - near(e) / 2 if coincide(6, 10, e)["A"] else e   # действует только при состоявшейся точной встрече
check("сопряжение, запускаемое только точной встречей в каспе: при eps вне решётки встреч нет, запуска нет, В тождественна Б",
      run(eps, trig) == hist["Б"] and not coincide(6, 10, eps)["A"])
wmin = max(min((p % H2), H2 - (p % H2)) for k in range(0, 201)
           for p in [min(pattern(6, 10, Fr(k, 200 * L)), key=lambda z: min(z % H2, H2 - z % H2))])
check(f"чтобы при любом сдвиге в касповую область попадала хотя бы одна встреча, её полуширина должна быть не меньше"
      f" 1/(4L) длины кольца: {wmin} = 1/{4 * L}", wmin == Fr(1, 4 * L))
big = Fr(1, 40)                             # больше 1/60
fin = big - near(big)
check("сдвиг больше 1/(2L): узор и число встреч возвращаются, но состав пар уже другой —"
      f" возврат встреч != возврат соответствия (итог {fin})",
      near(fin) == 0 and len(coincide(6, 10, fin)["A"]) == 2 and coincide(6, 10, fin)["A"] != coincide(6, 10, Fr(0))["A"])

# =============================================================================
head("R. Какая эволюция способна точно восстановить согласование")
n = 5
tot = rest = inj = 0
for tail in product(range(n), repeat=n - 1):
    F = (0,) + tail                         # согласованное состояние 0 сохраняется
    tot += 1

    def lands(x):
        for _ in range(n):
            x = F[x]
        return x == 0
    hit = [x for x in range(1, n) if lands(x)]
    if len(hit) == n - 1:
        rest += 1
    if len(set(F)) == n:
        inj += 1
        assert not hit
check(f"5 состояний сдвига, все {tot} правил с сохранением согласия: восстанавливают из любого нарушения {rest};"
      f" среди {inj} обратимых — ни одного, ни из одного нарушения", rest == 125 and inj == 24)
S = [(dl, r) for dl in range(3) for r in range(2)]
S0 = {s for s in S if s[0] == 0}
cnt = bad = 0
for perm in permutations(S):
    F = dict(zip(S, perm))
    if {F[s] for s in S0} != S0:
        continue
    cnt += 1
    bad += any(F[s] in S0 for s in S if s not in S0)
check(f"то же с третьим участником (3x2 состояний): {cnt} обратимых правил, сохраняющих согласие; входа в согласие"
      f" извне — {bad}. Замкнутая обратимая конечная организация навсегда не восстанавливает", cnt == 48 and bad == 0)
F = lambda s: (s[1], s[0])                  # обмен сдвига с третьим участником
tr = [(1, 0)]
for _ in range(4):
    tr.append(F(tr[-1]))
check(f"передача сдвига третьему участнику обратимым обменом возвращает согласие лишь временно: {[s[0] for s in tr]}",
      [s[0] for s in tr] == [1, 0, 1, 0, 1])

say(f"\n  пройдено {sum(done)} из {len(done)}")
