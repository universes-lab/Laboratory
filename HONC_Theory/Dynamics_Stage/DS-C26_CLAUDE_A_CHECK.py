#!/usr/bin/env python3
"""DS-C26 · Claude_A · 29.12.2026 · переносится ли У1 на среднее кольцо: звенья A–B–C, два раздельных каспа B. Условная модель.

Стандартная библиотека, целые числа, детерминирован. Запуск: python3 -I DS-C26_CLAUDE_A_CHECK.py

Кольцо проходит свои целые кадры k = 0, 1, 2, … по порядку; кадр повторяется N раз, i — пройденный повтор. Кадр завершён, если i = N.
i — средство расчёта, а не физический счётчик; t — запись наблюдателя.
Смена кольца видна в левом каспе (L), в правом (R), в обоих (сквозная) или ни в одном: это свойство узора кольца и места каспа.
У1 для пары (DS-C25): завершили оба — меняются вместе; завершил один — он повторяет кадр, а другой проходит до двух повторов за отсчёт,
но не дальше последнего. Смена в каспе только совместная [Г Автора]; право на второй повтор назначено.
"""
import itertools
import math
import random

done = []


def say(*x):
    print(*x, flush=True)


def check(name, c):
    done.append(bool(c))
    say(("  [OK] " if c else "  [FAIL] ") + name)


def head(t):
    say("\n" + t + "\n" + "=" * 100)


BOTH = (frozenset("LR"),)


def ring(N, see=BOTH, k=0, i=1):
    """N — повторы кадров по кругу; see — в каких каспах видна смена каждого кадра; d — повторов за последний отсчёт."""
    return dict(N=N if isinstance(N, tuple) else (N,), see=see, k=k, i=i, d=0)


def size(r):
    return r["N"][r["k"] % len(r["N"])]


def full(r):
    return r["i"] == size(r)


def shows(r, side):
    return side in r["see"][r["k"] % len(r["see"])]


def seen(p, left, right):
    """Узор p сдвигается на один адрес за смену. Где видна каждая смена, если каспы стоят в адресах left и right."""
    out = []
    for _ in p:
        q = p[-1] + p[:-1]
        out.append(frozenset(s for s, a in (("L", left), ("R", right)) if p[a] != q[a]))
        p = q
    return tuple(out)


def sides(C, on):
    """Все (кольцо, сторона, сосед, его сторона) по действующим каспам; касп e соединяет кольца e и e + 1."""
    return [x for e in range(len(C) - 1) if on[e] for x in ((e, "R", e + 1, "L"), (e + 1, "L", e, "R"))]


def movers(C, on, stop=(), near=False):
    """Кто сменит кадр: завершён, и в каждом каспе, где смена видна, сосед меняется тоже. Второе число — сколько раз за отсчёт
    соседям пришлось переспросить друг друга. near — один обмен: проверить только, готов ли сосед в этом каспе."""
    go, n = {j for j, r in enumerate(C) if full(r) and j not in stop}, 0
    while True:
        bad = {a for a, s, b, z in sides(C, on) if a in go and shows(C[a], s) and not (b in go and shows(C[b], z))}
        go, n = go - bad, n + bool(bad)
        if near or not bad:
            return go, n


def awaited(C, on, j, right=any):
    """Ждёт ли меня сосед: он завершён и его смена видна в нашем каспе, а я в этом каспе ещё не готов."""
    q = [full(C[b]) and shows(C[b], z) and not (full(C[a]) and shows(C[a], s)) for a, s, b, z in sides(C, on) if a == j]
    return bool(q) and right(q)


def step(C, on, stop=(), extra=1, near=False, right=any):
    go, out = movers(C, on, stop, near)[0], []
    for j, r in enumerate(C):
        r = dict(r)
        if j in go:
            r.update(k=r["k"] + 1, i=1, d=1)
        elif j in stop or full(r):
            r["d"] = 0
        else:
            r["d"] = min(1 + (extra if awaited(C, on, j, right) else 0), size(r) - r["i"])
            r["i"] += r["d"]
        out.append(r)
    return out


def run(C, T=60, on=None, stops=(), **kw):
    """on — действующие каспы: набор или функция отсчёта; stops — {отсчёт: кольца, повторившие кадр из-за внешнего сбоя}."""
    H, stops, on = [C], dict(stops), on or (1,) * (len(C) - 1)
    for t in range(T):
        H.append(step(H[-1], on(t) if callable(on) else on, stops.get(t, ()), **kw))
    return H


def chain(N, start=None):
    return [ring(n, i=q) for n, q in zip(N, start or (1,) * len(N))]


def starts(N):
    return itertools.product(*(range(1, n + 1) for n in N))


def when(H, j, side=None):
    """Отсчёты смен кольца j; side — только видимых в этом каспе."""
    return [t for t in range(1, len(H)) if H[t][j]["k"] != H[t - 1][j]["k"] and (side is None or shows(H[t - 1][j], side))]


def cusps(H):
    return [(when(H, e, "R"), when(H, e + 1, "L")) for e in range(len(H[0]) - 1)]


def gaps(x):
    return [q - p for p, q in zip(x, x[1:])]


def steps(X):
    return tuple(r["i"] for r in X)


def clash(C):
    """Коллизия: одну и ту же смену завершённого кольца один касп требует (сосед готов), другой запрещает (сосед не готов)."""
    return any(len({full(C[b]) and shows(C[b], z) for a, s, b, z in sides(C, (1,) * (len(C) - 1)) if a == j and full(r) and shows(r, s)}) == 2 for j, r in enumerate(C))


def clashes(H, T=20):
    return [t for t, X in enumerate(H[:T]) if clash(X)]


def pair(x, y):
    return min(x, y) + math.ceil(abs(x - y) / 2)


def frame(r, j):
    v, n = ("123", "789", "456")[j], r["k"] % 3
    return v[-n:] + v[:-n] if n else v


def picture(X, frames, ab, bc):
    return "   ".join(f"{n} {f} {r['i']}/{size(r)}{' завершён' if full(r) else ''}" for n, f, r in zip("ABC", frames, X)) + f"   AB: {frames[0][0]} {frames[1][ab]}   BC: {frames[1][bc]} {frames[2][0]}"


# ====================================================================================================================
head("1. Камера 1: изолированная пара AB, калибровка по DS-C25")
check("общий интервал пары = меньшее N + ceil(разность/2) при всех N = 1…12", all(when(H, 0)[0] == when(H, 1)[0] == pair(x, y) for x in range(1, 13) for y in range(1, 13) for H in [run(chain((x, y)), 20)]))
H = run(chain((2, 4)), 30, on=lambda t: (t < 12,))
say(f"  N = 2, 4: смены A {when(H, 0)[:8]}, B {when(H, 1)[:8]}; связь снята в t = 12")
H = run(chain((2, 5)), 4)
check("поправка Dot: N = 2, 5 → 4, 4; за цикл 7 собственных повторов на 8 мест", when(H, 0) == [4] and [sum(r["d"] for r in X) for X in H[1:]] == [2, 2, 1, 2])
check("поправка Dot: при одних и тех же картинах 123 и 789 продолжение разное — (312, 978) или (123, 789)",
      [[frame(r, j) for j, r in enumerate(step(chain((2, 6), (2, q)), (1,)))] for q in (6, 4)] == [["312", "978"], ["123", "789"]])

# ====================================================================================================================
head("2. Чего требуют от B два каспа при буквальном У1, если каждая смена B сквозная")
ask = {(1, 1): "сменить", (0, 1): "держать", (1, 0): "2 повтора", (0, 0): "1 повтор"}
rows = {(a, b, c): (ask[a, b], ask[c, b]) for a, b, c in itertools.product((0, 1), repeat=3)}
for (a, b, c), (p, q) in rows.items():
    say(f"  завершены A B C = {a}{b}{c}: AB требует «{p}», BC — «{q}»" + ("   ← КОЛЛИЗИЯ" if {p, q} == {"сменить", "держать"} else ""))
check("противоположные требования к кадру B ровно в двух случаях, 110 и 011; в случаях 100 и 001 спор только о числе повторов, картина та же",
      [x for x, v in rows.items() if set(v) == {"сменить", "держать"}] == [(0, 1, 1), (1, 1, 0)] and [x for x, v in rows.items() if set(v) == {"2 повтора", "1 повтор"}] == [(0, 0, 1), (1, 0, 0)])
say("  N = (2, 4, 6), состояние (2, 4, 3), восемь исходов следующего отсчёта:")
faults = {}
for a, b, c in rows:
    faults[a, b, c] = ["AB: оба завершили, но не сменились"] * (not a & b) + ["AB: непарная смена"] * (a != b) + ["BC: непарная смена"] * (b != c) + ["C не прошло 3 повтора из 6"] * c
    say(f"    меняются {''.join(n for n, q in zip('ABC', (a, b, c)) if q) or 'никто':5s} — " + "; ".join(faults[a, b, c]))
check("допустимого исхода нет; ровно одно нарушение у трёх: никто, A и B, все трое", all(faults.values()) and [x for x, f in faults.items() if len(f) == 1] == [(0, 0, 0), (1, 1, 0), (1, 1, 1)])

# ====================================================================================================================
head("3. Достижимость коллизии")
N0 = (2, 4, 6)
for nm, rt in (("любой ждущий сосед", any), ("только оба соседа", all)):
    H = run(chain(N0), 12, right=rt)
    say(f"  право на второй повтор даёт {nm}: {' → '.join(str(steps(X)) for X in H[:6])}; коллизия в t = {clashes(H, 5)}")
check("N = (2, 4, 6), общее начало: коллизия уже в t = 2, а состояние поручения (2, 4, 5) — следующее", clash(run(chain(N0), 2)[2]) and steps(run(chain(N0), 3)[3]) == (2, 4, 5))
pre = [s for s in starts(N0) for Y in [step(chain(N0, s), (1, 1))] if not clash(chain(N0, s)) and steps(Y) == (2, 4, 5) and not any(r["k"] for r in Y)]
say(f"  бесконфликтные состояния, из которых (2, 4, 5) получается за один отсчёт: {pre}")
R = [run(chain(N0, s), 40, right=rt) for rt in (any, all) for s in starts(N0)]
early = sum(bool(clashes(H, when(H, 0)[0])) for H in R[:48])
check(f"запретов на начальные состояния не вводил: коллизия наступает из всех 48 начал, {early} — до первой смены всей цепи, остальные — сразу после неё", len(pre) == 4 and all(clashes(H, 12) for H in R))
ok, crit, calm = True, True, 0
for N in itertools.product(range(1, 13), repeat=3):
    H = run(chain(N), 26)
    (lo, hi), b, n = sorted((N[0], N[2])), N[1], when(H, 0)[0]
    m = b if b <= lo else pair(lo, b)                               # самый ранний срок смены B
    ok &= when(H, 0) == when(H, 1) == when(H, 2) and n == m + math.ceil(max(0, hi - m) / 2)
    crit &= bool(clashes(H, n)) == (hi > m if b > lo else math.ceil((hi - b) / 2) != math.ceil((lo - b) / 2))
    calm += not clashes(H, n)
check(f"все N = 1…12: из общего начала коллизии нет, только если B завершает не раньше обоих соседей или соседи завершают вместе ({calm} наборов из 1728)", crit)

# ====================================================================================================================
head("4. Двойной допуск: B меняет кадр, только когда его допускают оба каспа")
H = run(chain(N0), 40)
for t in range(1, 6):
    say(f"  t={t}  " + picture(H[t], [frame(r, j) for j, r in enumerate(H[t])], 0, 2) + "   коллизия" * clash(H[t]))
check("общий интервал при всех N = 1…12: m + ceil((N медленного соседа − m)/2), где m — самый ранний срок смены B", ok)
table = {N: when(run(chain(N), 30), 0)[0] for N in (N0, (6, 4, 2), (2, 6, 4), (4, 2, 6), (2, 4, 4), (3, 5, 9), (3, 9, 5), (5, 3, 9))}
say("  общий интервал: " + "; ".join(f"{N} → {n}" for N, n in table.items()))
check("при одном наборе N важно, кто в середине: 5 или 4; сумма N не сохраняется: 2 + 4 + 6 = 12, 5 + 5 + 5 = 15", (table[N0], table[2, 6, 4], table[4, 2, 6]) == (5, 4, 4))
check("после сбоя любого кольца на один отсчёт, из любого из 48 начал, интервал 5 возвращается",
      all(gaps([q for q in when(run(chain(N0, s), 60, stops={t: (j,)}), 0) if q > t + 6])[:3] == [5, 5, 5] for s in starts(N0) for t in (3, 11, 12, 13, 14) for j in range(3)))

# ====================================================================================================================
head("5. Камеры 2 и 3: зеркало, равные N, сдвиг фазы, снятая связь")
for nm, on in (("без связи", (0, 0)), ("обе связи", (1, 1)), ("BC снята с 10 до 25", lambda t: (1, 0) if 10 <= t < 25 else (1, 1))):
    H = run(chain(N0), 40, on=on)
    say(f"  (2, 4, 6), {nm}: " + "; ".join(f"{n} {when(H, j)[:9]}" for j, n in enumerate("ABC")))
check("касп AB меняет интервал 5 → 3 → 5, хотя в самом AB ничего не менялось", gaps(when(H, 0))[:2] == [5, 3] and gaps(when(H, 0))[-1] == 5)
H = run(chain(N0), 40, on=lambda t: (t < 20, t < 20))
check("после снятия обеих связей сразу возвращаются 2, 4, 6", [set(gaps(when(H, j)[3:])) for j in range(3)] == [{2}, {4}, {6}])
E = {(N, q): run(chain(N, (1, 1, q)), 40) for N, q in (((2, 4, 4), 1), ((2, 4, 4), 2), ((4, 4, 4), 1), ((4, 4, 4), 3))}
for (N, q), H in E.items():
    say(f"  N = {N}, C начинает с повтора {q}: коллизии в t = {clashes(H)}, смены {when(H, 0)[:5]}")
check("равенство N у B и C не спасает: при (2, 4, 4) коллизия в каждом цикле; если равны все три, она бывает один раз, от сдвига фазы",
      [clashes(H) for H in E.values()] == [[2, 6, 10, 14, 18], [5, 9, 13, 17], [], [2]])
check("зеркало A ↔ C даёт зеркальный журнал при всех N = 1…4 и всех фазах", all([when(run(chain(N, s), 20), j) for j in range(3)] == [when(run(chain(N[::-1], s[::-1]), 20), 2 - j) for j in range(3)] for N in itertools.product(range(1, 5), repeat=3) for s in starts(N)))
last, alone = 0, []
for t in when(run(chain((2, 4)), 30), 1):                           # приоритет AB: B меняется вместе с A и не ждёт C
    if t - last >= 6:
        last = t
    else:
        alone.append(t)
check(f"приоритет каспа AB рвёт совместность в BC: B меняется там один в t = {alone[:4]}", alone[:3] == [3, 9, 15])

# ====================================================================================================================
head("6. Ограничение или передача")
check("касп AB одинаков в (2, 4, 5) и (2, 4, 6) — те же картины, A и B завершены, — а нужное действие разное: держать или сменить",
      [movers(chain(N0, (2, 4, q)), (1, 1))[0] for q in (5, 6)] == [set(), {0, 1, 2}])
H = run(chain(N0), 6, near=True)
check("правило одного обмена («сосед завершил — меняюсь») при сквозной смене рвёт касп AB: в t = 3 меняется одно A", when(H, 0)[0] == 3 and 3 not in when(H, 1))
check("четыре звена, N = (2, 4, 4, 6), состояния (2, 4, 4, 5) и (2, 4, 4, 6): у B одинаковы все входы, а действие разное; двух своих каспов B уже мало",
      [movers(chain((2, 4, 4, 6), (2, 4, 4, q)), (1, 1, 1))[0] for q in (5, 6)] == [set(), {0, 1, 2, 3}])
TWO = seen("7788", 0, 1)                                            # кольцо из четырёх адресов: смены видны в каспах по очереди
say("  звеньев | обменов в одном отсчёте: сквозные, раздельные | отставание дальнего каспа от ближнего после сбоя: сквозные, раздельные")
far = []
for n in range(3, 8):
    bits = list(itertools.product((0, 1), repeat=n))
    ex = [max(movers([ring(2, i=1 + b) for b in x], (1,) * (n - 1))[1] for x in bits), max(movers([ring((2,) * 4, TWO, k, 1 + b) for k, b in zip(y, x)], (1,) * (n - 1))[1] for x in bits for y in bits)]
    for C in ([ring(4) for _ in range(n)], [ring((2,) * 4, TWO) for _ in range(n)]):
        C = run(C, 200)[-1]
        first = [next(v for v, w in zip(h[0], b[0]) if v != w) for h, b in zip(cusps(run(C, 60, stops={0: (n - 1,)})), cusps(run(C, 60)))]
        ex.append(first[0] - first[-1])
    far.append(ex)
    say(f"  {n:7d} | {ex[0]}, {ex[1]} | {ex[2]}, {ex[3]}")
check("сквозные: дальний касп отзывается в том же отсчёте при любой длине, а обменов нужно на один меньше числа звеньев; раздельные: обмен один, отклик отстаёт на 2 отсчёта на каждое промежуточное кольцо",
      far == [[n - 1, 1, 0, 2 * (n - 2)] for n in range(3, 8)])

# ====================================================================================================================
head("7. Раздельные смены: то же кольцо B, тот же порядок, другой адрес второго каспа")
B4 = ("7788", "8778", "8877", "7887")


def mid(q, k=0):
    return [ring(2), ring((2,) * 4, seen(B4[0], 0, q), k), ring(6)]


for q in (2, 1):
    H = run(mid(q), 40)
    say(f"  каспы B в адресах 0 и {q}: смены видны в " + ", ".join({"LR": "обоих", "L": "AB", "R": "BC", "": "ни в одном"}["".join(sorted(v))] for v in H[0][1]["see"])
        + f"; AB {cusps(H)[0][1][:5]}, BC {cusps(H)[1][0][:5]}; коллизии в t = {clashes(H)}")
for t in range(3, 8):
    say(f"  t={t}  " + picture(H[t], (frame(H[t][0], 0), B4[H[t][1]["k"] % 4], frame(H[t][2], 2)), 0, 1))
cnt = bad = 0
for NA, NC, n1, n2, k in itertools.product(range(1, 7), range(1, 7), range(1, 4), range(1, 4), range(4)):
    for iA, iB, iC in itertools.product(range(1, NA + 1), range(1, (n1, n2)[k % 2] + 1), range(1, NC + 1)):
        X = [ring(NA, i=iA), ring((n1, n2, n1, n2), TWO, k, iB), ring(NC, i=iC)]
        go, cnt = movers(X, (1, 1))[0], cnt + 1
        bad += clash(X) or go != movers(X, (1, 1), near=True)[0] or any(full(X[a]) and shows(X[a], s) and full(X[b]) and shows(X[b], z) and not {a, b} <= go for a, s, b, z in sides(X, (1, 1)))
check(f"все {cnt} состояний: коллизий нет, буквальное «оба готовы — меняются» выполняется всегда, хватает данных одного каспа", not bad)
for nm, C in (("сквозные", chain(N0)), ("раздельные", mid(1))):
    d = [next((w, v) for v, w in zip(h[0], b[0]) if v != w) for h, b in zip(cusps(run(C, 60, stops={23: (2,)})), cusps(run(C, 60)))]
    say(f"  {nm}: сбой C в t = 23, первая сдвинутая смена (было, стало): AB {d[0]}, BC {d[1]}")
rng, okj, okn = random.Random(26), True, True
for _ in range(400):
    n, cut = rng.randint(3, 5), rng.randint(100, 120)
    C = [ring(tuple(rng.randint(1, 7) for _ in range(4)), rng.choice((BOTH, TWO)) if j in (0, n - 1) else TWO, rng.randrange(4)) for j in range(n)]
    for r in C:
        r["i"] = rng.randint(1, size(r))
    H = run(C, 300, on=lambda t: (t < cut,) * (n - 1), stops={rng.randint(5, 60): (rng.randrange(n),)})
    okj &= not clashes(H, cut) and all([t for t in a if t <= cut] == [t for t in b if t <= cut] and any(60 < t <= cut for t in a) for a, b in cusps(H))
    for j in range(n):
        t = [q for q in when(H, j) if q > cut]
        okn &= all(g == size(H[q][j]) for q, g in zip(t, gaps(t))) and all((q["k"] == p["k"] and 0 <= q["i"] - p["i"] <= 2) or (q["k"] == p["k"] + 1 and q["i"] == 1 and full(p)) for p, q in ((x[j], y[j]) for x, y in zip(H, H[1:])))
check("400 случайных цепей из 3–5 звеньев, свои серии 1…7, любые фазы, один сбой: коллизий нет, все смены в каспах совместны, цепь не останавливается", okj)
check("те же цепи: кадры идут подряд без пропуска, не чаще одного за отсчёт; после снятия связи у каждого кольца свои серии", okn)

# ====================================================================================================================
head("8. Возврат к карусели: запись DS-C24 — 48 адресов, шесть серий по 8, каспы 0 и 35")
PAT = "".join(c * 8 for c in "012345")
K = seen(PAT, 0, 35)
say(f"  из 48 собственных смен видны: только в своём каспе {K.count(frozenset('L'))}, только в каспе соседа {K.count(frozenset('R'))}, в обоих {K.count(frozenset('LR'))}, ни в одном {K.count(frozenset())}")
say(f"  сквозные смены были бы при расстоянии между каспами {[d for d in range(1, 48) if frozenset('LR') in seen(PAT, 0, d)]}")
same, quiet, still = {}, True, 0
for n in (1, 2, 3, 4):
    same[n] = True
    for ph in itertools.product(range(8), repeat=3):
        X = [ring(n, K, k) for k in ph]
        H = run(X, 30 * n)
        same[n] &= H == run(X, 30 * n, extra=0)
        quiet &= not clashes(H, len(H))
        still += n == 1 and all(r["d"] for Z in H[1:] for r in Z)
check("три звена карусели, все 512 относительных фаз, 1–4 повтора целого кадра: коллизий нет", quiet and K.count(frozenset("LR")) == 0)
check("У1 совпадает с простым ожиданием при одном и двух повторах целого кадра и отличается с трёх", same == {1: True, 2: True, 3: False, 4: False})

# ====================================================================================================================
head("9. Строгий предел: N = 1, повторять кадр нельзя (отдельная камера, не G8)")
lim = {N for N in itertools.product(range(1, 6), repeat=3) for j in (0, 1) if N[j] == 1 and any(all(X[j]["d"] for X in run(chain(N, s), 40)[1:]) for s in starts(N))}
check("сквозная смена: если A или B в строгом пределе, предельной обязана быть вся цепь — остаётся только (1, 1, 1)", lim == {(1, 1, 1)})
check(f"раздельные смены (три звена карусели, N = 1): без единого лишнего повтора цепь идёт лишь при {still} фазах из 512", still == 8)

# ====================================================================================================================
head("10. Завершение: мгновение или длящееся состояние")


def flash(N, s, T=400):
    """Завершение — только момент: если общей смены в нём нет, кольцо проходит свою серию заново."""
    i, out = list(s), []
    for t in range(T):
        f = [p == n for p, n in zip(i, N)]
        out += [t + 1] * all(f)
        i = [1 if x else p + 1 for p, x in zip(i, f)]
    return out


say(f"  мгновенный признак: N = (2, 4, 6) — смены всей цепи {flash(N0, (1, 1, 1))[:4]}; N = (2, 4, 4) со сдвигом C на 1 — {flash((2, 4, 4), (1, 1, 2))[:3]}")
check("мгновенный признак даёт вместо 5 НОК(2, 4, 6) = 12, и смена всей цепи достижима лишь из 12 начал из 48", flash(N0, (1, 1, 1))[0] == math.lcm(*N0) == 12 and sum(bool(flash(N0, s)) for s in starts(N0)) == 12)
say(f"\n  пройдено {sum(done)} из {len(done)}")
