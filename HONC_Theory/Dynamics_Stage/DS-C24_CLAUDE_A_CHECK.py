#!/usr/bin/env python3
"""DS-C24 · Claude_A · 29.12.2026 · локальный переключатель при цельности кольца Q2: два сопряжённых контура.

Стандартная библиотека, целые числа, детерминирован. Запуск: python3 -I DS-C24_CLAUDE_A_CHECK.py

Нижнее состояние кольца — показания в P неподвижных адресах. Собственный ход один: на каждом отсчёте адрес получает показание
предыдущего адреса. Граница — место, где соседние показания различны; смена показания в каспе — прохождение границы.
Общий касп A2: адрес 35 у K1 и адрес 0 у K2. Вторые каспы тех же колец: A1 (адрес 0 у K1), A3 (адрес 35 у K2), там сопряжения нет.
Переключатель читает только текущее: сменится ли сейчас показание K1 в A2 и показание K2 в A2. Счётчика, очереди и памяти нет.
Смена в A2 только совместная [Г Автора]. Если сменилось бы одно показание из двух, то у этого кольца:
  B — повторяется весь кадр, все адреса;
  C — ход продолжается, но в адресе каспа остаётся прежнее показание.
A — переключателя нет. Сбой одинаков во всех ветвях: партнёр один раз повторяет свой кадр d лишних отсчётов, начиная с t=400.
Числа 48, 35, 8 — условная координата DS-C23, не длина и не время. t — запись наблюдателя, причиной не служит.
"""
import random
from math import ceil

done = []


def say(*x):
    print(*x, flush=True)


def check(name, c):
    done.append(bool(c))
    say(("  [OK] " if c else "  [FAIL] ") + name)


def head(t):
    say("\n" + "=" * 100 + "\n" + t + "\n" + "=" * 100)


def ring(ser, lead, names="0123456789ab"):
    """Серия k занимает ser[k] адресов; её передний край (граница k) стоит в адресе lead - (сумма предыдущих серий)."""
    P, u = sum(ser), [None] * sum(ser)
    for k, s in enumerate(ser):
        for i in range(s):
            u[(lead - i) % P] = names[k]
        lead -= s
    return "".join(u)


def step(u, c, rule, stop=None):
    """Один отсчёт. u — кадры K1, K2; c — их адреса в A2; stop — кольцо, удержанное сбоем. Второе значение — сделан ли свой шаг."""
    due = [r != stop and u[r][c[r] - 1] != u[r][c[r]] for r in (0, 1)]
    out, own = [], []
    for r in (0, 1):
        v, k = u[r], c[r]
        w = v[-1] + v[:-1]                            # собственный ход: адрес получает показание предыдущего
        if r == stop:
            w = v
        elif rule != "A" and due[r] and not due[1 - r]:
            w = v if rule == "B" else w[:k] + v[k] + w[k + 1:]
        out.append(w)
        own.append(not (r == stop or rule == "B" and w == v))
    return out, own


def run(rule, d=0, late=0, u=None, c=(35, 0), T=560, cut=None):
    """Кадры t=400…T. late — кольцо, повторяющее свой кадр d лишних отсчётов; с момента cut сопряжения нет."""
    u = list(u or (ring([8] * 6, 16), ring([8] * 6, 13)))
    S, own = [u], [(0, 0)]
    for t in range(400, T):
        u, o = step(u, c, "A" if cut is not None and t >= cut else rule, late if t < 400 + d else None)
        S.append(u)
        own.append((own[-1][0] + o[0], own[-1][1] + o[1]))
    return S, own


def changes(S, r, x):
    """Моменты смены показания кольца r в адресе x."""
    return [400 + i for i in range(1, len(S)) if S[i][r][x] != S[i - 1][r][x]]


def moved(S, t, r):
    return sum(p != q for p, q in zip(S[t - 400][r], S[t - 401][r]))


def count(v):
    """Число смен за оборот."""
    return sum(v[i] != v[i - 1] for i in range(len(v)))


def turn(v, w):
    """w получается из v общим сдвигом."""
    return len(v) == len(w) and w in v + v


def order(v):
    """Круговая очередь показаний без длин серий."""
    return "".join(v[i] for i in range(len(v)) if v[i] != v[i - 1])


def gaps(x):
    return [q - p for p, q in zip(x, x[1:])]


def joint(S, c=(35, 0), since=400):
    """(совместных, непарных) смен в A2 после момента since."""
    a, b = (set(t for t in changes(S, r, c[r]) if t > since) for r in (0, 1))
    return len(a & b), len(a ^ b)


# ====================================================================================================================
head("1. Три последовательных полных кадра, t=405, 406, 407; сбой: K1 опаздывает на 4")
F = {m: run(m, 4) for m in "ABC"}
say("  адрес           0         1         2         3         4       \n"
    "                  012345678901234567890123456789012345678901234567\n"
    "                  ^ A2                               ^ A3   (у K1: 0 — A1, 35 — A2)")
for t in (405, 406, 407):
    say(f"  {t} K1  A=B=C  {F['A'][0][t - 400][0]}   в A2: {F['A'][0][t - 400][0][35]}")
for m in "ABC":
    for t in (405, 406, 407):
        v = F[m][0][t - 400][1]
        say(f"  {t} K2  {m}      {v}   в A2: {v[0]}  в A3: {v[35]}  сменилось адресов: {moved(F[m][0], t, 1)}  своих шагов: {F[m][1][t - 400][1]}")
A, B, C = (F[m][0] for m in "ABC")
check("ход K1 (опоздавшего) во всех ветвях одинаков; переключатель удерживает только K2", all(x[0] == y[0] == z[0] for x, y, z in zip(A, B, C)))
rec = {m: [(S[t - 400][1][0], S[t - 400][0][35]) for t in (405, 406, 407)] for m, S in (("A", A), ("B", B), ("C", C))}
check("запись A2 в B и C одна и та же: два одинаковых показания подряд, затем совместная смена (как в DS-C21-A1)",
      rec["B"] == rec["C"] and rec["B"][0] == rec["B"][1] and all(p != q for p, q in zip(rec["B"][1], rec["B"][2])))
check("B, 405→406: весь кадр K2 повторён, 0 адресов из 48; 406→407: общий сдвиг на один адрес",
      B[5][1] == B[6][1] and B[7][1] == B[6][1][-1] + B[6][1][:-1])
check("C, 405→406: в A2 показание прежнее, а пять остальных границ прошли дальше, в том числе через A3; 406→407: прошли все шесть",
      moved(C, 406, 1) == 5 and C[5][1][0] == C[6][1][0] and C[5][1][35] != C[6][1][35] and moved(C, 407, 1) == 6)

# ====================================================================================================================
head("2. Чем платит кольцо: ходом (B) или собственными сериями (C)")
check("C: своих шагов у обоих колец на каждом отсчёте столько же, сколько без сопряжения (A) — адресное соответствие прежнее; B: у K2 на 4 меньше",
      F["C"][1] == F["A"][1] and F["A"][1][-1][1] - F["B"][1][-1][1] == 4)
check("B: узор K2 на каждом отсчёте — только общий сдвиг исходного (сбой 1…47)", all(turn(S[0][1], x[1]) for d in range(1, 48) for S in [run("B", d)[0]] for x in S))
a3 = {m: changes(F[m][0], 1, 35) for m in "ABC"}
same = [i for i in range(len(A)) if F["A"][1][i] == F["C"][1][i] and A[i] != C[i]]
say(f"  A и C: соответствие адресов одинаково на всех {len(A)} кадрах, а кадры различны на {len(same)}; при t=431 следующая смена в A3: "
    + "; ".join(f"{m} — {min(t for t in a3[m] if t > 431)}" for m in "AC"))
check("в C одних собственных шагов недостаточно, чтобы определить продолжение: нужны ещё сами серии", len(same) > 0 and 442 in a3["C"] and 438 in a3["A"])
left = {d: count(run("C", d, T=1100)[0][-1][1]) for d in range(1, 48)}
say("  C, смен за оборот K2 после сбоя d: " + "; ".join(f"d={p}…{q}: {left[p]}" for p, q in ((1, 7), (8, 15), (16, 23), (24, 31), (32, 39), (40, 47))))
check("C: очередь показаний K2 цела на каждом отсчёте, пока сбой короче собственной серии (d < 8); дальше серии исчезают навсегда. B: всегда шесть смен",
      all(turn(order(S[0][1]), order(x[1])) for d in range(1, 8) for S in [run("C", d)[0]] for x in S)
      and all((left[d] == 6) == (d < 8) for d in left) and all(count(run("B", d, T=1100)[0][-1][1]) == 6 for d in left))

# ====================================================================================================================
head("3. Наблюдатель без имён: видны только моменты смен в каспах")
say("  сбой 4      A2 (K2)                    A2 (K1)                    A3 (K2)")
for m in "ABC":
    x = [[t for t in changes(F[m][0], r, k) if t <= 451] for r, k in ((1, 0), (0, 35), (1, 35))]
    say(f"    {m}   " + "   ".join(" ".join(map(str, y[:6])) for y in x) + f"   интервалы A3 от 398: {' '.join(map(str, gaps([398] + x[2])))}")


def lags(S, r, x, y):
    """Сколько отсчётов от каждой смены в адресе x до следующей смены в адресе y того же кольца."""
    b = changes(S, r, y)
    return [(t, min(q for q in b if q >= t) - t) for t in changes(S, r, x) if t <= 500]


one, lag_b, lag_c, win = True, set(), {}, True
for d in range(1, 8):
    b, c = run("B", d)[0], run("C", d)[0]
    one &= changes(b, 0, 35) == changes(c, 0, 35) == changes(c, 1, 0) == changes(b, 1, 0)
    pause = {m: [g for g in gaps([398] + changes(S, 1, 35)) if g != 8] for m, S in (("B", b), ("C", c))}
    one &= pause["B"] == pause["C"] == [8 + d]
    lag_b |= {g for _, g in lags(b, 1, 0, 35)}
    lag_c[d] = {g for t, g in lags(c, 1, 0, 35) if t < 403 + 24 + d}
    t0, x3 = changes(c, 1, 0)[0], changes(c, 1, 35)
    win &= x3[:5] == changes(A, 1, 35)[:5 - 1] + [t0 + 35] and all(b[i] == c[i] for i in range(t0 + 40 - 400, len(b)))
check("сбой 1…7: журнал A2 в B и C одинаков; журнал одного A3 в обеих ветвях — одна пауза 8+d среди восьмёрок. По одному каспу B и C не различить", one)
say(f"  от смены K2 в A2 до следующей смены в A3: B — всегда {sorted(lag_b)}; C после сбоя d: " + ", ".join(f"{d}: {sorted(v)}" for d, v in lag_c.items()))
check("связь двух каспов одного кольца: в B всегда 3, как без сопряжения; в C после любого сбоя 1…7 иная, (3 − d) по модулю 8", lag_b == {3} and all(v == {(3 - d) % 8} for d, v in lag_c.items()))
check("C: четыре смены в A3 проходят в срок (406…430), пятая — сама задержанная граница — через 35 после A2; когда A2 прошли все шесть границ, кадры B и C снова совпадают целиком", win)
back = True
for d in range(1, 8):
    b, c, a = (changes(run(m, d, late=1)[0], 0, 0) for m in "BCA")
    back &= [g for g in gaps([400] + b) if g != 8] == [g for g in gaps([400] + c) if g != 8] == [8 + d] and b[0] == 408 + d and c[:2] == [408, 416 + d]
check("если опаздывает K2, ждёт K1: пауза в его втором каспе A1 приходит со следующей же сменой (B) или с самой задержанной границей, через 13 (C)", back)

# ====================================================================================================================
head("4. Самовосстановление против контроля без связи")


def restored(rule, d, u=None):
    S = run(rule, d, u=u, T=1100)[0]
    return joint(S, since=1000)[1] == 0 and joint(S, since=1000)[0] > 0 and count(S[-1][0]) == count(S[-1][1]) == 6


K1, K2 = ring([8] * 6, 16), ring([8] * 6, 13)
R = {m: ([d for d in range(1, 48) if restored(m, d)], [d for d in range(1, 48) if restored(m, 0, (K1[d:] + K1[:d], K2))]) for m in "ABC"}
for m in R:
    say(f"  {m}: совместность и все шесть смен вернулись после задержки d=1…47: {len(R[m][0])} из 47; после мгновенного сдвига записи: {len(R[m][1])} из 47")
check("A: только сдвиги на целую серию (8, 16, …, 40) — простое совпадение; B: любые; C: любой мгновенный сдвиг, но задержка только короче серии",
      R["A"][0] == R["A"][1] == [8, 16, 24, 32, 40] and len(R["B"][0]) == len(R["B"][1]) == len(R["C"][1]) == 47 and R["C"][0] == list(range(1, 8)))
q1, q2, c2 = ring([9] * 6, 38), ring([8] * 6, 47), (39, 0)
free = {joint(run("A", u=(q1[s:] + q1[:s], q2), c=c2, T=400 + 432)[0], c2) for s in range(54)}
say(f"  кольца 54 и 48 адресов (серии 9 и 8). A: за 432 отсчёта (совместных, непарных) при всех 54 сдвигах: {sorted(free)}")
pas = {}
for m in "ABC":
    S = run(m, u=(q1, q2), c=c2, T=1500)[0]
    pas[m] = (joint(S, c2, 1000)[1], {g for t, g in [(t, min(q for q in changes(S, 1, 35) if q >= t) - t) for t in changes(S, 1, 0) if 1000 < t < 1480]}, count(S[-1][1]))
    say(f"    {m}: непарных после t=1000: {pas[m][0]}; от A2 до A3 у K2: {sorted(pas[m][1])}; смен за оборот K2: {pas[m][2]}")
check("периодические совпадения есть и без связи, при любом сдвиге; совместны все смены только в B и C", free == {(6, 90)} and pas["B"][0] == pas["C"][0] == 0 < pas["A"][0])
check("при разных оборотах B и C различимы и без сбоя: от A2 до A3 — 3 в A и B, 8 в C", pas["A"][1] == pas["B"][1] == {3} and pas["C"][1] == {8})
kept = {s: [count(run(m, u=(ring([s] * 6, 38), q2), c=(39 % (6 * s), 0), T=2600)[0][-1][1]) for m in "BC"] for s in range(8, 17)}
check("серии K1 длиной s = 8…16 против восьмёрок K2: B сохраняет все шесть смен K2, C — ceil(48/s), то есть все шесть только при 6s − 48 < s",
      all(v == [6, ceil(48 / s)] for s, v in kept.items()))

# ====================================================================================================================
head("5. Кольца с разными собственными сериями; снятие сопряжения")
u5 = (ring([8] * 6, 34), ring([5, 11, 10, 6, 9, 7], 47))


def series(v):
    e = [i for i in range(len(v)) if v[i] != v[i - 1]]
    g = [(q - p) % len(v) for p, q in zip(e, e[1:] + e[:1])][::-1]
    return min(g[i:] + g[:i] for i in range(len(g)))


after = {}
for m in "BC":
    S = run(m, u=u5, T=900)[0]
    t = [x for x in changes(S, 1, 0) if x > 600]
    after[m] = {joint(run(m, u=u5, T=k + 145, cut=k)[0], since=k + 1) for k in range(700, 754)}
    say(f"  {m}: непарных после первого оборота {joint(S, since=460)[1]}; оборот в A2: {t[6] - t[0]}; серии K1 {series(S[-1][0])}, K2 {series(S[-1][1])}"
        f"\n     после снятия сопряжения за три оборота совместных: {min(x for x, _ in after[m])}…{max(x for x, _ in after[m])}, непарных: {min(y for _, y in after[m])}…{max(y for _, y in after[m])}")
B5, C5 = (run(m, u=u5, T=900)[0] for m in "BC")
check("B: каждое кольцо сохраняет свои серии, но оборот 54 вместо 48; C: оборот прежний 48, но за один оборот серии обоих колец стали одинаковыми",
      all(turn(u5[r], B5[-1][r]) for r in (0, 1)) and series(C5[-1][0]) == series(C5[-1][1]) != series(u5[1]) and joint(C5, since=460)[1] == 0)
check("после снятия сопряжения: B — непарные смены появляются при любом моменте снятия; C — все смены остаются совместными", min(y for _, y in after["B"]) > 0 and {y for _, y in after["C"]} == {0})
D = {m: run(m, u=(ring([8] * 6, 34), ring([12] * 4, 47)), T=1500)[0][-1] for m in "BC"}
check("шесть смен против четырёх: B сохраняет 6 и 4, C оставляет обоим по 4", [count(v) for v in D["B"]] == [6, 4] and [count(v) for v in D["C"]] == [4, 4])
E = {m: run(m, u=(ring([1] * 12, 2), ring([3] * 4, 11)), c=(3, 0), T=700)[0] for m in "BC"}
check("серии 1 и 3 (пример 10.12 §6.1): общий интервал в B и C — 3, а не 2", all({g for g in gaps(changes(S, r, k)[20:])} == {3} for S in E.values() for r, k in ((0, 3), (1, 0))))

# ====================================================================================================================
head("6. C и Ф: разный нижний смысл, один журнал")


def marks(ser, lead, c, d, late, T):
    """Ф, независимый счёт: границы — отдельные метки. У каспа ждёт только первая метка, остальные идут. Возвращает журналы и момент первой встречи меток."""
    P = [sum(s) for s in ser]
    x = [[(lead[r] - sum(ser[r][:k])) % P[r] for k in range(len(ser[r]))] for r in (0, 1)]
    came = [[k - 99 for k in range(len(s))] for s in ser]
    ev, meet = {}, None
    for t in range(400, T):
        head_ = []
        for r in (0, 1):
            q = [k for k in range(len(x[r])) if x[r][k] == (c[r] - 1) % P[r] and not (r == late and t < 400 + d)]
            head_.append(min(q, key=lambda k: came[r][k]) if q else None)
        go = None not in head_
        for r in (0, 1):
            if r == late and t < 400 + d:
                continue
            for k in range(len(x[r])):
                if x[r][k] == (c[r] - 1) % P[r] and not (go and k == head_[r]):
                    continue
                x[r][k] = (x[r][k] + 1) % P[r]
                came[r][k] = t
                ev.setdefault((r, x[r][k]), []).append(t + 1)
        if meet is None and any(len(set(y)) < len(y) for y in x):
            meet = t + 1
    return ev, meet


eq = True
for late in (0, 1):
    for d in range(1, 8):
        ev, meet = marks(([8] * 6, [8] * 6), (16, 13), (35, 0), d, late, 800)
        S = run("C", d, late, T=800)[0]
        eq &= meet is None and all(changes(S, r, k) == ev[r, k] for r, k in ((0, 0), (0, 35), (1, 0), (1, 35)))
check("сбой 1…7 у любого из колец: журналы всех трёх каспов в C и Ф совпали до t=800", eq)
rng, okC, okM, okB, okE, lost = random.Random(24), True, True, True, True, 0
for n in range(400):
    m1, m2 = rng.randint(3, 7), rng.randint(3, 7)
    s1, s2 = [rng.randint(1, 12) for _ in range(m1)], [rng.randint(1, 12) for _ in range(m2)]
    if n % 2:                                         # у половины пар обороты равны
        s1[-1] += max(0, sum(s2) - sum(s1))
        s2[-1] += max(0, sum(s1) - sum(s2))
    P, late, d = (sum(s1), sum(s2)), rng.randint(0, 1), rng.randint(0, 15)
    lead, c = tuple(map(rng.randrange, P)), tuple(map(rng.randrange, P))
    u0 = (ring(s1, lead[0]), ring(s2, lead[1]))
    S = run("C", d, late, u0, c, 900)[0]
    ev, meet = marks((s1, s2), lead, c, d, late, 900)
    lost += meet is not None
    okM &= next((400 + i for i in range(1, len(S)) if count(S[i][0]) < m1 or count(S[i][1]) < m2), None) == meet
    end = meet or 900
    okC &= all([t for t in changes(S, r, k) if t < end] == [t for t in ev.get((r, k), []) if t < end] for r in (0, 1) for k in range(P[r]))
    okB &= all(turn(u0[r], x[r]) for r in (0, 1) for x in run("B", d, late, u0, c, 900)[0][::7])
    if n % 2:
        z = run("C", d, late, u0, c, 4000)[0][-1]
        okE &= count(z[0]) == count(z[1]) and (count(z[0]) == 0 or series(z[0]) == series(z[1]))
say(f"  400 случайных пар: 3…7 серий длиной от 1, любые адреса каспа, сбой 0…15, у половины пар равные обороты; метки встретились в {lost}")
check("случайные пары: журналы C и Ф одинаковы во всех адресах до первой встречи двух меток; в этот же момент в C исчезает серия", okC and okM)
check("случайные пары: в B узор обоих колец всегда только сдвигается; в C при равных оборотах серии обоих колец в конце одинаковы", okB and okE)
tm = {}
for r in ("R−", "R+"):
    for d in range(1, 8):
        x, y = {8 * k for k in range(6)}, {8 * k + d for k in range(6)}
        for p in range(48):
            if (p in x) != (p in y):
                (x.discard(p), y.discard(p)) if r == "R−" else (x.add(p), y.add(p))
        tm.setdefault(r, set()).add((len(x), len(y)))
check("правила ТМ-1 на том же сдвиге 1…7: R− стирает все смены, R+ удваивает их; задержка границы (C) оставляет по шесть", tm == {"R−": {(0, 0)}, "R+": {(12, 12)}})
say(f"\n  пройдено {sum(done)} из {len(done)}")
