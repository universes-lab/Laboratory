#!/usr/bin/env python3
"""DS-C21 · Claude_A · 28.12.2026 · три самостоятельных 1D (A, B — кольца Z; C — причал): повтор встреч или удержание.

Стандартная библиотека, детерминирован. Запуск: python3 -I DS-C21_CLAUDE_A_CHECK.py
Счёт t — запись внешнего наблюдателя, не общие часы. Период P — длина собственной очередности признака, не число
микроквантов. Собственный порядок каждого кольца неприкосновенен: позиции предъявляются подряд, без пропуска,
вставки и обращения. Единственное, что может отличаться, — сколько раз повторена позиция (N, дополнение 10.12 §3).
Пробное правило Д(w): отмеченная позиция C повторяется, пока в области нет отмеченной позиции B, но не более w
лишних раз. Это ПРОБНИК класса, не закон HONC.
"""
from itertools import product
from math import gcd

done = []


def say(*a):
    print(*a, flush=True)


def check(name, cond):
    done.append(bool(cond))
    say(("  [OK] " if cond else "  [FAIL] ") + name)


def head(t):
    say("\n" + "=" * 78 + "\n" + t + "\n" + "=" * 78)


INF = 10 ** 9
PER = {"A": 6, "B": 10, "C": 12}


def simulate(start, rules, T, per=PER, kick=None):
    """start: {кольцо: позиция при t=0}. rules: {(кольцо, своя позиция): (партнёр, его позиция, w)}.
    kick = (t, кольцо, d): в этот момент кольцо оказывается на d позиций дальше собственного хода (однократное изменение).
    Возвращает историю позиций и журнал повторов {кольцо: [(t, позиция)]}."""
    pos = dict(start)
    rep = {x: 0 for x in per}
    hist, reps = [], {x: [] for x in per}
    for t in range(T):
        if kick and t == kick[0]:
            pos[kick[1]] = (pos[kick[1]] + kick[2]) % per[kick[1]]
            rep[kick[1]] = 0
        hist.append(dict(pos))
        new = {}
        for x in per:
            r = rules.get((x, pos[x]))
            if r and pos[r[0]] != r[1] and rep[x] < r[2]:
                new[x] = pos[x]
                rep[x] += 1
                reps[x].append((t, pos[x]))
            else:
                new[x] = (pos[x] + 1) % per[x]
                rep[x] = 0
        pos = new
    return hist, reps


def meet(hist, **marks):
    return [t for t, h in enumerate(hist) if all(h[x] == p for x, p in marks.items())]


def intact(hist, x, per=PER, skip=()):
    return all((hist[t + 1][x] - hist[t][x]) % per[x] in (0, 1) for t in range(len(hist) - 1) if t + 1 not in skip)


# =============================================================================
head("O. Обязательный отрицательный контроль: свободный обход, признаки 6/10/12")
exp = {0: ([0, 30, 60, 90], [10, 70], []), 1: ([0, 30, 60, 90], [], []), 2: ([0, 30, 60, 90], [0, 60], [0, 60])}
ok = True
for d in (0, 1, 2):                         # C проходит отметку при t = 10 + d (mod 12)
    h, _ = simulate({"A": 0, "B": 0, "C": (-(10 + d)) % 12}, {}, 120)
    got = (meet(h, A=0, B=0), meet(h, B=0, C=0), meet(h, A=0, B=0, C=0))
    say(f"  d={d:+d}: AB={got[0]}  BC={got[1]}  ABC={got[2]}")
    ok &= got == exp[d]
check("три картины Chief + Dot воспроизведены при полностью свободном обходе", ok)

# =============================================================================
head("F. Свободный обход: что переживает пропуск встречи")
free_never = {d for d in range(12) if not meet(simulate({"A": 0, "B": 0, "C": d}, {}, 600)[0], B=0, C=0)}
check(f"BC теряется навсегда ровно при нечётном относительном сдвиге: {sorted(free_never)}", free_never == {1, 3, 5, 7, 9, 11})
h, _ = simulate({"A": 0, "B": 0, "C": 2}, {}, 600)
diff = {(h[t]["C"] - t) % 12 for t in range(600)} | {(h[t]["B"] - t) % 10 + 100 for t in range(600)}
check("между встречами сохраняется только относительный сдвиг собственных порядков; он сохраняется и у никак"
      " не связанных колец, поэтому сам удержанием не является", len(diff) == 2)

# =============================================================================
head("W. Пробник Д(w): ожидание партнёра в области, собственный порядок цел")


def first_meet(PB, PC, a, w, T=None):
    """C приходит на отметку при t=a и далее; B на отметке при t = 0 mod PB. Возвращает t первой встречи или None."""
    seen = set()
    while a % PB not in seen:
        seen.add(a % PB)
        for k in range(w + 1):
            if (a + k) % PB == 0:
                return a + k
        a += PC + w
    return None


say("  B=10, C=12. w — предел лишних повторов; доля начальных сдвигов, при которых BC наступает")
res = {}
for w in range(0, 11):
    n = sum(first_meet(10, 12, a, w) is not None for a in range(10))
    res[w] = n
    say(f"    w={w:2d}: {n}/10   gcd(12+w, 10)={gcd(12 + w, 10)}   w+1={w + 1}")
check("w=0 (свободный обход) — половина сдвигов теряет BC навсегда; одного лишнего повтора (w=1) достаточно"
      " для возврата BC при ЛЮБОМ сдвиге", res[0] == 5 and res[1] == 10)
check("более широкая область не всегда лучше: при w=3 и w=8 часть сдвигов снова теряет BC навсегда",
      res[3] == 8 and res[8] == 9)
crit = all((all(first_meet(PB, PC, a, w) is not None for a in range(PB))) == (w + 1 >= gcd(PC + w, PB))
           for PB in range(2, 21) for PC in range(2, 21) for w in range(0, 21))
check("точный критерий: BC восстанавливается из любого сдвига тогда и только тогда, когда w+1 >= gcd(P_C+w, P_B)"
      " (перебор P_B, P_C = 2…20, w = 0…20)", crit)

# =============================================================================
head("K. Решающий опыт: однократный сдвиг C. B встречает A позицией 0, а C — позицией 5")
T, tk = 1200, 300
base = {"A": 0, "B": 0, "C": 0}
SCH = {
    "V0 свободный обход": {},
    "V1 C ждёт B (w=1)": {("C", 0): ("B", 5, 1)},
    "V2 A ждёт B, C ждёт B": {("A", 0): ("B", 0, INF), ("C", 0): ("B", 5, INF)},
    "V3 ожидание взаимное": {("A", 0): ("B", 0, INF), ("B", 0): ("A", 0, INF), ("C", 0): ("B", 5, INF), ("B", 5): ("C", 0, INF)},
}
out = {}
for name, rules in SCH.items():
    row = []
    for d in range(1, 12):
        h0, r0 = simulate(base, rules, T)
        h1, r1 = simulate(base, rules, T, kick=(tk, "C", d))
        ab0, ab1 = [t for t in meet(h0, A=0, B=0) if t >= tk], [t for t in meet(h1, A=0, B=0) if t >= tk]
        bc1 = [t for t in meet(h1, B=5, C=0) if t >= tk]
        same_ab = ab0 == ab1
        same_b = [x["B"] for x in h0] == [x["B"] for x in h1]
        rep_changed = sum(t >= tk for t, _ in r1["C"]) != sum(t >= tk for t, _ in r0["C"]) or r1["C"] != r0["C"]
        order_ok = all(intact(h1, x, skip=(tk,) if x == "C" else ()) for x in PER)
        row.append(dict(d=d, bc=bool(bc1) and bc1[-1] > T - 200, ab=same_ab, abon=bool(ab1) and ab1[-1] > T - 200, b=same_b,
                        rep=rep_changed, order=order_ok, abc=bool(meet(h1, A=0, B=5, C=0))))
    out[name] = row
    f = lambda k: sum(x[k] for x in row)
    say(f"  {name:24s}: BC продолжается {f('bc'):2d}/11; AB продолжается {f('abon'):2d}/11; времена AB прежние {f('ab'):2d}/11;"
        f" ход B прежний {f('b'):2d}/11; повторы C изменились {f('rep'):2d}/11")
g = lambda n, k: [x[k] for x in out[n]]
v0, v1, v2, v3 = SCH
check("V0: AB не затронута, BC теряется навсегда при части сдвигов, повторов нет",
      all(g(v0, "ab")) and 0 < sum(g(v0, "bc")) < 11 and not any(g(v0, "rep")))
check("V1: одностороннее ожидание C возвращает BC при всех 11 сдвигах; времена AB и ход B не меняются вовсе",
      all(g(v1, "bc")) and all(g(v1, "ab")) and all(g(v1, "b")))
check("V2: B служит опорой обеим парам; сдвиг C не доходит ни до B, ни до A", all(g(v2, "bc")) and all(g(v2, "ab")) and all(g(v2, "b")))
check("V3: при взаимном ожидании обе пары сохраняются, но сдвиг C меняет ход B и времена AB",
      all(g(v3, "bc")) and all(g(v3, "abon")) and not any(g(v3, "ab")) and not any(g(v3, "b")))
check("во всех схемах собственный порядок A, B, C цел: ни пропуска, ни вставки, ни обращения",
      all(x["order"] for r in out.values() for x in r))
check("пара BC держится, тройного события нет ни в одной истории V1: A на 0 mod 6, отметка B — на 5 mod 10",
      not any(meet(simulate(base, SCH[v1], 6000, kick=(tk, "C", d))[0], A=0, B=5) for d in range(12)))

cnt = 0                                             # та же отметка A в противоположном каспе Z — через пол-оборота, t = 3 mod 6
for d in range(12):
    hh, _ = simulate(base, SCH[v1], 3000, kick=(tk, "C", d))
    cnt += any(t % 6 == 3 for t in meet(hh, B=5, C=0) if t > 600)
check(f"ограничение: если следить за той же фракцией A и в противоположном каспе, она совпадает с парой BC в {cnt} историях"
      " из 12 — разведение пар не гарантирует отсутствие тройного совпадения", cnt == 4)

# =============================================================================
head("I. Без вмешательства удержание не отличимо от свободного повтора")
rules = SCH[v1]
h, r = simulate(base, rules, 4000)
st = [(x["B"], x["C"]) for x in h]
m = [t for t in meet(h, B=5, C=0) if t > 1000]
cyc = m[1] - m[0]
turns = sum(1 for t in range(m[0], m[1]) if h[t]["C"] == 11 and h[t + 1]["C"] == 0)
check(f"установившийся режим V1 периодичен: встреча BC каждые {cyc} отсчётов = {cyc // 10} оборотов B и {turns} оборотов C;"
      f" лишних повторов C за цикл {cyc - 12 * turns}",
      all(st[t] == st[t + cyc] for t in range(m[0], 3000)) and cyc % 10 == 0 and cyc - 12 * turns >= 0)
seq = [h[t]["C"] for t in range(m[0], m[1])]        # свободное кольцо C' с теми же, но ВРОЖДЁННЫМИ повторами
mimic = lambda t, d=0: seq[(t - m[0] + d) % cyc]
check("свободное кольцо C' с врождёнными повторами даёт ту же запись BC отсчёт в отсчёт",
      all(mimic(t) == h[t]["C"] for t in range(m[0], 4000)))
orbit = {(x["B"], x["C"], h[t + 1]["C"]) for t, x in enumerate(h[:-1]) if m[0] <= t < m[0] + cyc}   # совместный ход B и C
still = back = 0
for d in range(1, cyc):
    rec = [((t - m[0] + 5) % 10, mimic(t, d), mimic(t + 1, d)) for t in range(m[0], m[0] + 2 * cyc)]
    still += any(x[0] == 5 and x[1] == 0 for x in rec)
    back += set(rec) == orbit
say(f"    C' после сдвига на d = 1…{cyc - 1}: встречи BC продолжаются при {still}; прежний совместный ход B и C — при {back}")
check("одно продолжение встреч BC удержания не доказывает: у C' оно сохраняется при всех сдвигах, а прежний совместный"
      " ход — лишь при сдвигах, кратных обороту B", still == cyc - 1 and back == cyc // 10 - 1)
ret = []
for d in range(1, 12):
    h1, _ = simulate(base, rules, T, kick=(tk, "C", d))
    ret.append(next(t for t in range(tk, T) if h1[t]["B"] == 5 and h1[t]["C"] == 0) - tk)
    tail = {(h1[t]["B"], h1[t]["C"], h1[t + 1]["C"]) for t in range(T - 2 * cyc, T - 1)}
    assert tail == orbit
check(f"C с ожиданием возвращается к прежнему совместному ходу при всех 11 сдвигах; первая встреча не позже чем через"
      f" {max(ret)} отсчётов", len(ret) == 11)
resp = set()
for d in range(1, 10):                              # сдвигаем ХОЗЯИНА: отвечает ли C?
    a0, x0 = simulate(base, rules, T)
    a1, x1 = simulate(base, rules, T, kick=(tk, "B", d))
    resp.add([z["C"] for z in a0] != [z["C"] for z in a1])
check("контроль сдвигом B: число повторов связанного C меняется; у свободного C ход не зависит от B по определению", resp == {True})

alone = {"C": 12}
hh, _ = simulate({"C": 0}, {}, 60, per=alone)
hB = simulate({"B": 0, "C": 0}, {("C", 0): ("B", 99, INF)}, 60, per={"B": 10, "C": 12})[0]   # отметка партнёра не приходит никогда
check("неограниченное ожидание без партнёра останавливает собственный ход C: предел повторов обязателен",
      {x["C"] for x in hB} == {0} and len({x["C"] for x in hh}) == 12)

# =============================================================================
head("P. Почему путь A–B–C, а не треугольник")
signs = [s for s in product((1, -1), repeat=3) if s[0] == -s[1]]
opp = {(s[0] != s[1], s[1] != s[2], s[0] != s[2]) for s in signs}
check("в каспе касательные всех колец параллельны одной оси; при встречных A и B кольцо C встречно РОВНО одному из них:"
      " встречных пар всегда две из трёх", all(sum(o) == 2 for o in opp) and len(opp) == 2)


def rendezvous(plan):
    """Каждое кольцо проходит встречи в своём порядке; встреча состоится, когда обе стороны стоят на ней."""
    idx = {x: 0 for x in plan}
    for _ in range(50):
        moved = False
        for pair in ("AB", "BC", "AC"):
            x, y = pair
            if pair in plan[x] and plan[x][idx[x] % len(plan[x])] == pair and plan[y][idx[y] % len(plan[y])] == pair:
                idx[x] += 1
                idx[y] += 1
                moved = True
        if not moved:
            return False
    return True


tri = [rendezvous({"A": a, "B": b, "C": c}) for a in (("AB", "AC"), ("AC", "AB")) for b in (("AB", "BC"), ("BC", "AB"))
       for c in (("AC", "BC"), ("BC", "AC"))]
path = [rendezvous({"A": ("AB",), "B": b, "C": ("BC",)}) for b in (("AB", "BC"), ("BC", "AB"))]
check(f"взаимное ожидание по пути AB–BC не застревает ни при каком порядке ({sum(path)}/{len(path)});"
      f" в треугольнике застревает {tri.count(False)} порядка из {len(tri)}", all(path) and tri.count(False) == 2)

say(f"\n  пройдено {sum(done)} из {len(done)}")
