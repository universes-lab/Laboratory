#!/usr/bin/env python3
"""DS-C22 · Claude_A · 28.12.2026 · восемь латчеров G: независимые ритмы, одностороннее и взаимное переключение.

Стандартная библиотека, точные дроби, детерминирован. Запуск: python3 -I DS-C22_CLAUDE_A_CHECK.py
Единица отсчёта — 1/48 свободного оборота кольца; 6 прохождений за оборот идут через 8 единиц. t — запись наблюдателя.
Звено i (0…7) = кольцо K_i с ОДНОЙ историей: свой касп A_i (событие "o"), затем через ell единиц чужой касп A_(i+1)
(событие "g"), затем через 8-ell снова свой. ell — длинная дуга по модулю 8. Ожидание = повтор собственного кадра.
Угол и радиус не меняются: только две фиксированные позы DS-C19.
  I/II  независимый ход;  IIIг — гость ждёт хозяина;  IIIх — хозяин ждёт гостя;  IV — оба ждут;  V — допуск вместо строгого совпадения.
Правила III и IV назначены, не выведены.
"""
from fractions import Fraction as F
import random

done = []
N = 8


def say(*x):
    print(*x, flush=True)


def check(name, cond):
    done.append(bool(cond))
    say(("  [OK] " if cond else "  [FAIL] ") + name)


def head(t):
    say("\n" + "=" * 78 + "\n" + t + "\n" + "=" * 78)


LS65 = F(2590101457, 10 ** 10)                  # доля короткой дуги при 65 град (Dot, DS-C19)
ELL = {"60,14°": F(35) % 8, "65°": (48 * (1 - LS65)) % 8}


def state(ell, psi, L):
    """Начальные состояния равномерного режима: K_i проходит свой касп при t = i*psi (mod L), чужой — через psi."""
    out = []
    for i in range(N):
        last = (i * psi) % L - L                # последнее прохождение своего каспа (t < 0)
        out.append(("g", last + ell) if last + psi >= 0 else ("o", last + psi + 8 - ell))
    return out


def run(mode, ell, start, T, closed=True, kick=None, slow=None):
    """start[i] = (к какому каспу идёт K_i: 'o' свой / 'g' чужой, момент готовности). kick=(t, i, d): однократно задержать
    готовность K_i на d. slow=(i, e): собственный интервал K_i длиннее на e.
    Возвращает события [(t, касп, 'o'/'g', кольцо)], итоговые состояния и признак остановки."""
    nxt = [(k, F(x)) for k, x in start]
    ev = []
    kicked = False
    while True:
        cand = []
        t_ready = [n[1] for n in nxt]
        for i in range(N):                      # самый ранний момент, когда допустимо прохождение K_i
            kind, a = nxt[i]
            if kind == "o":
                j = (i - 1) % N                 # гость в каспе A_i
                partner = closed or i > 0
                need = mode in ("IIIх", "IV") and partner
                want = "g"
            else:
                j = (i + 1) % N                 # хозяин каспа A_(i+1)
                partner = closed or i < N - 1
                need = mode in ("IIIг", "IV") and partner
                want = "o"
            if not need:
                cand.append((a, i))
            elif nxt[j][0] == want:             # партнёр идёт к тому же каспу: совместный момент
                cand.append((max(a, t_ready[j]), i))
        if not cand:
            return ev, nxt, True                # остановка: никому не разрешено
        t = min(c[0] for c in cand)
        if kick and not kicked and t >= kick[0]:
            k, a = nxt[kick[1]]
            nxt[kick[1]] = (k, max(a, F(kick[0])) + kick[2])
            kicked = True
            continue
        if t > T:
            return ev, nxt, False
        go = [i for a, i in cand if a == t]     # все допустимые прохождения этого момента — одновременно
        for i in go:
            kind = nxt[i][0]
            ev.append((t, i if kind == "o" else (i + 1) % N, kind, i))
            e = slow[1] if slow and slow[0] == i else 0
            nxt[i] = ("g", t + ell) if kind == "o" else ("o", t + 8 - ell + e)


def own(ev, i, t0=0):
    return [t for t, c, k, r in ev if r == i and k == "o" and t >= t0]


def mean_period(ev, i, m=24):
    x = own(ev, i)
    return (x[-1] - x[-1 - m]) / m


def joint(ev, t0):
    """Число каспов, где после t0 все прохождения парные."""
    ok = 0
    for c in range(N):
        o = {t for t, cc, k, r in ev if cc == c and k == "o" and t >= t0}
        g = {t for t, cc, k, r in ev if cc == c and k == "g" and t >= t0}
        hi = min(max(o), max(g))
        ok += {t for t in o if t <= hi} == {t for t in g if t <= hi}
    return ok


def settle(mode, ell, start, closed=True, slow=None):
    """Точный установившийся цикл: повторение относительного состояния сразу после прохождения K1 своего каспа.
    Возвращает (средний интервал, w, доля непарных прохождений в цикле) либо None при остановке."""
    nxt = [(k, F(x)) for k, x in start]
    seen, n, lone, tot = {}, 0, 0, 0
    while True:
        cand = []
        for i in range(N):
            kind, a = nxt[i]
            j = (i - 1) % N if kind == "o" else (i + 1) % N
            need = {"o": mode in ("IIIх", "IV"), "g": mode in ("IIIг", "IV")}[kind]
            if not closed and (kind, i) in (("o", 0), ("g", N - 1)):
                need = False
            if not need:
                cand.append((a, i))
            elif nxt[j][0] != kind:
                cand.append((max(a, nxt[j][1]), i))
        if not cand:
            return None
        t = min(c[0] for c in cand)
        go = {i for a, i in cand if a == t}
        for i in go:
            kind = nxt[i][0]
            mate = (i - 1) % N if kind == "o" else (i + 1) % N
            tot += 1
            lone += not (mate in go and nxt[mate][0] != kind)
        for i in go:
            e = slow[1] if slow and slow[0] == i else 0
            nxt[i] = ("g", t + ell) if nxt[i][0] == "o" else ("o", t + 8 - ell + e)
        if 0 in go and nxt[0][0] == "g":
            n += 1
            key = tuple((k, max(a - t, F(0))) for k, a in nxt)
            if key in seen:
                n0, t0, l0, m0 = seen[key]
                return (t - t0) / (n - n0), nF(nxt), F(lone - l0, tot - m0)
            seen[key] = (n, t, lone, tot)


def nF(nxt):
    return sum(k == "g" for k, _ in nxt)        # колец на пути "свой -> чужой"


# =============================================================================
head("1. Какие каспы активны в кадре (60,14°; те же фазы — модель II при 65° с назначенной долей 35/48)")
ph = [(3 * i) % 8 for i in range(N)]
ev, nx, _ = run("II", F(3), state(F(3), F(3), F(8)), 60)
jr = []
say("  отсчёт | активный касп | сменились | состояние K1…K8 перед сменой (Ч: идёт к чужому каспу, С: к своему)")
for t in range(24, 32):
    now = [(c, k, r) for tt, c, k, r in ev if tt == t]
    st = ["Ч" if (t - 1 - ph[i]) % 8 < 3 else "С" for i in range(N)]
    c = {x[0] for x in now}
    jr.append(sorted(c))
    say(f"    {t - 24}    |      A{min(c) + 1}       | K{sorted(x[2] for x in now if x[1] == 'g')[0] + 1} (гость) и K{sorted(x[2] for x in now if x[1] == 'o')[0] + 1} (хозяин) | {' '.join(st)}")
check("в каждом отсчёте активен ровно один касп; журнал 1–4–7–2–5–8–3–6", [x[0] + 1 for x in jr] == [1, 4, 7, 2, 5, 8, 3, 6])
check("ни одно кольцо не проходит свой и чужой касп в один момент: 6*(1-lambda_S) не целое в обеих позах,"
      " поэтому мгновенная круговая зависимость e_i=r_i*e_(i-1) на все восемь здесь не возникает", all(e != 0 for e in ELL.values()))

# =============================================================================
head("2. Модели I, II, V: независимый ход")
for name, ell in ELL.items():
    ev, _, _ = run("II", ell, state(ell, ell, F(8)), 400)
    say(f"  I, {name}: ell={float(ell):.6f}; строго совпадают {joint(ev, 50)} каспов из 8")
    if name == "65°":
        j65 = joint(ev, 50)
    else:
        j60 = joint(ev, 50)
check("I: 8 из 8 при 60,14° и 7 из 8 при 65°", (j60, j65) == (8, 7))
ell = ELL["65°"]
dev = min(abs(8 * ell - 8 * w) for w in range(8)) / 8
say(f"  V, 65°: если разложить рассогласование поровну, в каждом каспе остаётся {float(dev):.4f} единицы = {float(dev / 8) * 100:.2f}% интервала прохождений")
check("V: при допуске не меньше этой величины 'встречаются' все восемь каспов без всякого переключения", 0 < dev < 1)

# =============================================================================
head("3. IV, взаимное переключение: сохраняющееся число w и режимы")


def lam(ell, w):
    return max(F(8), 8 * ell / w, 8 * (8 - ell) / (8 - w))


rng = random.Random(22)
okw = True
seen, nstop = {}, 0
for name, ell in ELL.items():
    for trial in range(300):
        st = [(rng.choice("og"), F(rng.randrange(0, 800), 100)) for _ in range(N)]
        w0 = nF(st)
        ev, nx, stop = run("IV", ell, st, 1500)
        okw &= nF(nx) == w0 and stop == (w0 in (0, 8))
        nstop += stop
        if not stop:
            seen.setdefault((name, w0), set()).add(mean_period(ev, 0, w0 * (8 - w0)) == lam(ell, w0))
check(f"w — число колец на пути от своего каспа к чужому — не меняется ни в одной из 600 случайных историй;"
      f" остановка ({nstop} историй) — только при w=0 или 8", okw)
say("  установившийся интервал между прохождениями (свободный = 8) по формуле max(8, 8*ell/w, 8*(8-ell)/(8-w)):")
for name, ell in ELL.items():
    say(f"    {name}: " + "  ".join(f"w={w}: {float(lam(ell, w)):.3f}" for w in range(1, 8)) + "   w=0 и w=8: остановка")
check("формула подтверждена событийным расчётом для всех встретившихся w", all(v == {True} for v in seen.values()) and len(seen) == 14)
stops = {}
for name, ell in ELL.items():
    ev0, _, s0 = run("IV", ell, [("o", F(i, 3)) for i in range(N)], 500)
    ev8, _, s8 = run("IV", ell, [("g", F(i, 3)) for i in range(N)], 500)
    stops[name] = s0 and s8 and not ev0 and not ev8
check("остановка: если все восемь ждут в одном и том же состоянии (w=0 или 8), ни одна смена не допустима", stops["60,14°"] and stops["65°"])
best = {name: min(range(1, 8), key=lambda w: lam(ell, w)) for name, ell in ELL.items()}
check(f"самый быстрый режим: w={best['60,14°']} при 60,14° (без ожиданий) и w={best['65°']} при 65° (с ожиданием)", best == {"60,14°": 3, "65°": 4})

# =============================================================================
head("4. Замкнутая восьмёрка и разомкнутая цепь; односторонность и взаимность")


def regular(mode, ell, w):
    L = {"IV": lam(ell, w), "IIIг": 8 + 8 * (w - ell) / (8 - w), "IIIх": 8 + 8 * (ell - w) / w}[mode]
    return L, state(ell, w * L / 8, L)


res = {}
for name, ell in ELL.items():
    for mode in ("IIIг", "IIIх", "IV"):
        row = []
        for w in range(1, 8):
            if mode == "IIIг" and w < ell or mode == "IIIх" and w > ell:
                continue
            L, p = regular(mode, ell, w)
            ev, nx, stop = run(mode, ell, p, 900)
            tail = own(ev, 0)[-10:]
            good = not stop and all(own(ev, i)[-1] - own(ev, i)[-2] == L for i in range(N)) and joint(ev, 500) == 8
            row.append((w, L, good))
        res[name, mode] = row
        say(f"  {name} {mode:4s}: равномерные режимы " + ", ".join(f"w={w} ({float(L):.3f}{'' if g else ' — не держится'})" for w, L, g in row))
check("все перечисленные режимы — точные повторяющиеся решения: 8 каспов из 8 совместны, стоящих звеньев нет", all(g for r in res.values() for _, _, g in r))
check("65°: когда ждёт гость, возможны только w>=4; когда ждёт хозяин — только w<=3; при взаимности — все w=1…7",
      [w for w, _, _ in res["65°", "IIIг"]] == [4, 5, 6, 7] and [w for w, _, _ in res["65°", "IIIх"]] == [1, 2, 3] and len(res["65°", "IV"]) == 7)
opn = {}
for name, ell in ELL.items():
    for mode in ("IIIг", "IIIх", "IV"):
        ev, _, stop = run(mode, ell, state(ell, ell, F(8)), 900, closed=False)
        opn[name, mode] = {mean_period(ev, i) for i in range(N)}
        assert not stop
check("разомкнутая цепь всегда приходит к свободному интервалу 8, в обеих позах и при всех трёх правилах", all(v == {F(8)} for v in opn.values()))
say(f"  замыкание при 65° удлиняет интервал: гость ждёт {float(lam(ELL['65°'], 4)):.4f} (+{float(lam(ELL['65°'], 4) / 8 - 1) * 100:.1f}%),"
    f" хозяин ждёт {float(lam(ELL['65°'], 3)):.4f} (+{float(lam(ELL['65°'], 3) / 8 - 1) * 100:.1f}%); при 60,14° и w=3 — 8,0000 (0%)")

# =============================================================================
head("5. Журнал событий при сопряжении")


def journal(mode, ell, w):
    L, p = regular(mode, ell, w)
    ev, _, _ = run(mode, ell, p, 900)
    s = min(t for t in own(ev, 0) if t > 500)
    out = {}
    for t, c, k, r in ev:
        if s <= t < s + L and k == "o":
            out.setdefault(t, []).append(c + 1)
    return [tuple(sorted(out[t])) for t in sorted(out)]


J = {("60,14°", "IV", 3): None, ("65°", "IIIх", 3): None, ("65°", "IV", 3): None, ("65°", "IIIг", 4): None, ("65°", "IV", 4): None}
for k in J:
    J[k] = journal(k[1], ELL[k[0]], k[2])
    say(f"  {k[0]} {k[1]:4s} w={k[2]}: " + " → ".join("+".join(map(str, x)) for x in J[k]))
base = [(1,), (4,), (7,), (2,), (5,), (8,), (3,), (6,)]
check("w=3: журнал 1–4–7–2–5–8–3–6 сохраняется; w=4: исчезает, вместо него 1+3+5+7 → 2+4+6+8",
      J["60,14°", "IV", 3] == J["65°", "IIIх", 3] == J["65°", "IV", 3] == base and J["65°", "IIIг", 4] == J["65°", "IV", 4] == [(1, 3, 5, 7), (2, 4, 6, 8)])
L, p = regular("IV", ELL["60,14°"], 3)
ev, _, _ = run("IV", ELL["60,14°"], p, 200)
s = 80
marks, pos, t = [], None, None
for tt, c, k, r in sorted(ev):                  # прослеживаем состояние "Ч": в каспе c оно уходит у K_(c-1) и появляется у K_c
    if k == "o" and tt >= s:
        if pos is None or (c == (pos + 1) % N and tt == t + 3):
            pos, t = c, tt
            marks.append((int(tt - s), c + 1))
say("  одно состояние 'Ч' (отсчёт, звено): " + ", ".join(f"{a}:K{b}" for a, b in marks[:9]))
check("каждая совместная смена снимает состояние 'Ч' у гостя и создаёт его у хозяина: оно идёт к СОСЕДУ (+1), полный круг — 24 отсчёта"
      " = половина собственного оборота; '+3' — чередование трёх таких состояний", [b for _, b in marks[:9]] == [(marks[0][1] - 1 + q) % 8 + 1 for q in range(9)] and marks[8][0] - marks[0][0] == 24)

# =============================================================================
head("6. Однократная задержка одного звена: кто откликнулся")


def response(mode, ell, w, closed, k=3, d=F(3, 2), T=1500, tk=400):
    p = regular(mode, ell, w)[1] if mode in ("IIIг", "IIIх", "IV") else state(ell, ell, F(8))
    a, na, _ = run(mode, ell, p, T, closed)
    b, nb, stop = run(mode, ell, p, T, closed, kick=(F(tk), k, d))
    ch = [i for i in range(N) if i != k and own(a, i, tk) != own(b, i, tk)]
    per = {(own(b, i)[-1] - own(b, i)[-2]) for i in range(N)}
    return ch, joint(b, 1200) if closed else None, per, stop


say("  модель, поза           | цепь         | изменился ход других звеньев (сбит K4)      | совместных каспов после | интервал после")
R = {}
for name, mode, w in (("60,14°", "II", 3), ("65°", "II", 3), ("60,14°", "IIIг", 3), ("60,14°", "IIIх", 3), ("60,14°", "IV", 3),
                      ("65°", "IIIг", 4), ("65°", "IIIх", 3), ("65°", "IV", 4), ("65°", "IV", 3)):
    for closed in (False, True):
        e = ELL[name] if mode != "II" else F(3)     # II: назначенная доля 35/48 в обеих позах
        ch, j, per, stop = R[name, mode, w, closed] = response(mode, e, w, closed)
        say(f"  {name:6s} {mode:4s} w={w}        | {'замкнутая  ' if closed else 'разомкнутая'}  | {len(ch)}/7: {', '.join('K' + str(i + 1) for i in ch) or 'никто':34s} | {j if closed else '—'} | "
            + ", ".join(f"{float(x):.4f}" for x in sorted(per)))
check("II: не откликнулся никто, а два каспа сбитого звена остались рассогласованы навсегда",
      all(R[n, "II", 3, c][0] == [] for n in ELL for c in (False, True)) and R["65°", "II", 3, True][1] == 6)
check("разомкнутая цепь: гость ждёт — отклик только у K1–K3; хозяин ждёт — только у K5–K8; взаимно — у всех семи",
      R["60,14°", "IIIг", 3, False][0] == [0, 1, 2] and R["60,14°", "IIIх", 3, False][0] == [4, 5, 6, 7] and len(R["60,14°", "IV", 3, False][0]) == 7)
check("замкнутая восьмёрка: при любом сопряжении откликнулись все семь, все восемь каспов снова совместны, никто не остановился",
      all(len(v[0]) == 7 and v[1] == 8 and not v[3] for k, v in R.items() if k[1] != "II" and k[3]))

say("  точный установившийся режим после задержек 1/2, 1, …, 15/2 (15 опытов): средний интервал")
after = {}
for name, mode, w in (("60,14°", "IIIг", 3), ("60,14°", "IIIх", 3), ("60,14°", "IV", 3), ("65°", "IIIг", 4), ("65°", "IIIх", 3), ("65°", "IV", 4), ("65°", "IV", 3)):
    ell = ELL[name]
    L0 = regular(mode, ell, w)[0]
    o = []
    for q in range(1, 16):
        nx = run(mode, ell, regular(mode, ell, w)[1], 400)[1]
        k, a = nx[3]
        nx[3] = (k, max(a, F(400)) + F(q, 2))
        o.append(settle(mode, ell, nx))
    after[name, mode, w] = (L0, o)
    say(f"    {name:6s} {mode:4s} w={w}: до {float(L0):.4f}; после — прежний в {sum(x[0] == L0 for x in o):2d}/15, иначе до {float(max(x[0] for x in o)):.4f};"
        f" w после: {sorted({x[1] for x in o})}; непарных прохождений: {float(max(x[2] for x in o)):.2f}")
check("IV: после любой однократной задержки прежние средний интервал и w возвращаются в 15 из 15, непарных прохождений нет",
      all(all(x[0] == L and x[2] == 0 for x in o) for k, (L, o) in after.items() if k[1] == "IV"))
check("одностороннее правило: после части задержек восьмёрка переходит в другой, более медленный режим и сама не возвращается",
      all(any(x[0] > L for x in o) for k, (L, o) in after.items() if k[1] != "IV"))

# =============================================================================
head("7. Постоянное изменение серии одного звена (интервал K4 длиннее на 1/2), 60,14°, w=3")
ev, _, _ = run("II", F(3), state(F(3), F(3), F(8)), 1500, slow=(3, F(1, 2)))
mpII = [mean_period(ev, i, 80) for i in range(N)]
say("  II  : интервалы K1…K8: " + " ".join(f"{float(x):.3f}" for x in mpII))
sl = {}
for mode in ("IIIг", "IIIх", "IV"):
    sl[mode] = settle(mode, F(3), regular(mode, F(3), 3)[1], slow=(3, F(1, 2)))
    say(f"  {mode:4s}: общий средний интервал {float(sl[mode][0]):.4f}, w={sl[mode][1]}, непарных прохождений {float(sl[mode][2]):.2f}")
check("II: изменился только K4, остальные семь прежние", [x != 8 for x in mpII] == [i == 3 for i in range(N)])
check("IV: все восемь переходят к интервалу самого медленного звена (8,5) при прежнем w=3", sl["IV"][0] == F(17, 2) and sl["IV"][1] == 3)
say(f"\n  пройдено {sum(done)} из {len(done)}")
