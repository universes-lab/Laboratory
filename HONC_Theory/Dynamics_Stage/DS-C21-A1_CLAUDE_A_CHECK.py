#!/usr/bin/env python3
"""DS-C21-A1 · Claude_A · 28.12.2026 · физический смысл переключения: повтор и смена кадра B вместо счётчика.

Стандартная библиотека, детерминирован. Запуск: python3 -I DS-C21-A1_CLAUDE_A_CHECK.py
Состояние (a, b, c), периоды 6/10/12; отдельного счётчика нет. a, b, c — индексы записи наблюдателя.
Чтение W: b принадлежит W, если на переходе b -> b+1 кольцо B ПОВТОРЯЕТ предъявленный кадр (серия N, 10.12 §3).
Условное правило С («совместная смена»): в области сопряжения (c = 0) C сменяется только на том переходе, на котором
сменяется предъявление B. Правило назначено, не выведено.
"""
from itertools import combinations

PA, PB, PC = 6, 10, 12
done = []


def say(*x):
    print(*x, flush=True)


def check(name, cond):
    done.append(bool(cond))
    say(("  [OK] " if cond else "  [FAIL] ") + name)


def head(t):
    say("\n" + "=" * 78 + "\n" + t + "\n" + "=" * 78)


def step(s, W, gate=lambda c: c == 0):
    a, b, c = s
    return (a + 1) % PA, (b + 1) % PB, c if gate(c) and b in W else (c + 1) % PC


def cycle(s, W, **k):
    seen, seq = {}, []
    while s not in seen:
        seen[s] = len(seq)
        seq.append(s)
        s = step(s, W, **k)
    return seq[seen[s]:]


def at300(W, **k):
    s = (0, 0, 0)
    for _ in range(300):
        s = step(s, W, **k)
    return s


def recover(W, **k):
    a, b, c = at300(W, **k)
    base = set(cycle((a, b, c), W, **k))
    bc = {x[1:] for x in base}
    r = [set(cycle((a, b, (c + d) % PC), W, **k)) for d in range(1, PC)]
    return len(base), sum(x[2] == 0 and x[1] in W for x in base), sum({y[1:] for y in x} == bc for x in r), sum(x == base for x in r)


def frames(W):
    """Предъявление B: номер кадра для каждого b; кадр меняется на переходах вне W. None, если цикл не замыкается."""
    ch = [b for b in range(PB) if b not in W]
    if len(ch) == 1:
        return None                         # одна смена за оборот: кадр был бы и тем же, и другим
    f, cur = {}, 0
    start = (ch[0] + 1) % PB if ch else 0
    for k in range(PB):
        b = (start + k) % PB
        f[b] = cur
        if b not in W:
            cur += 1
    return f


def series(W):
    f = frames(W)
    return sorted((list(f.values()).count(v) for v in set(f.values())), reverse=True)


W1, W2, W3 = {0}, {1, 4}, {9, 0, 1, 2, 3, 4}
# =============================================================================
head("1. Три случая Интегратора и Dot, прочитанные как серии повторов самого B")
got = {}
for W in (W1, W2, W3):
    got[tuple(sorted(W))] = r = recover(W)
    say(f"  W={sorted(W)}: период ABC {r[0]}, повторов C за цикл {r[1]}, BC {r[2]}/11, ABC {r[3]}/11; серии N у B: {series(W)}")
check("таблица поручения воспроизведена: 60/0/11/3, 150/6/11/11, 30/6/11/6",
      list(got.values()) == [(60, 0, 11, 3), (150, 6, 11, 11), (30, 6, 11, 6)])
check("каждое W читается как распределение повторов B; W третьего случая — одна серия N=7 (b = 9,0,…,5) и три одиночных кадра",
      series(W3) == [7, 1, 1, 1] and len({frames(W3)[b] for b in (9, 0, 1, 2, 3, 4, 5)}) == 1)
check("ровно одна смена за замкнутый оборот B невозможна: кадр должен и измениться, и вернуться", frames(set(range(9))) is None)

# =============================================================================
head("2. Три кадра кандидата (W третьего случая)")
f = frames(W3)
k1 = (0, 4, 0)
k2 = step(k1, W3)
k3 = step(k2, W3)
for n, (a, b, c) in zip(("К1 до    ", "К2 повтор", "К3 смена "), (k1, k2, k3)):
    say(f"  {n}: собственные процессы b={b}, c={c} | предъявление: B — кадр {'F' if f[b] == f[4] else 'G'}, C — кадр {c}")
check("К1 и К2 на верхнем уровне одинаковы (B: F, C: 0), внутри различны (b = 4 и 5); в К3 B и C сменились совместно",
      f[k1[1]] == f[k2[1]] and k1[2] == k2[2] == 0 and k1[1] != k2[1] and f[k3[1]] != f[k2[1]] and k3[2] == 1)
fut = {}
for x in cycle((0, 0, 0), W3):
    y = step(x, W3)
    fut.setdefault((f[x[1]], x[2]), set()).add((f[y[1]], y[2]))
amb = [k for k, v in fut.items() if len(v) > 1]
check(f"одно и то же верхнее предъявление (B, C) имеет разные продолжения (случаев в установившемся цикле: {len(amb)}); пара (b, c)"
      " продолжается однозначно: счётчик r был проекцией собственного хода B", len(amb) >= 1)

# =============================================================================
head("3. Одинаковое C при разном B")
hold = [b for b in range(PB) if step((0, b, 0), W3)[2] == 0]
check(f"C в одной и той же позиции 0: повтор при b = {hold}, смена при остальных b", set(hold) == W3)
base = at300(W3)
ref, x = [], base
for _ in range(60):
    ref.append(x[2])
    x = step(x, W3)
resp = 0
for e in range(1, PB):
    x, h = (base[0], (base[1] + e) % PB, base[2]), []
    for _ in range(60):
        h.append(x[2])
        x = step(x, W3)
    resp += h != ref
check(f"сдвиг только B, исходное C то же: ход C изменился при {resp} сдвигах из 9", resp == 9)
check("нет повторов у B (N=1 всюду) — C идёт свободно; задерживает предъявленный неизменный кадр, а не отсутствие партнёра",
      recover(set())[1] == 0 and all(step((0, b, 0), set())[2] == 1 for b in range(PB)))

# =============================================================================
head("4. Граница: без внутреннего различия порядка переключателя нет")
allow = [set(w) for r in range(1, PB - 1) for w in combinations(range(PB), r)]
full = [w for w in allow if recover(w)[2] == 11]
say(f"  допустимых распределений повторов B (хотя бы один повтор, хотя бы две смены): {len(allow)};"
    f" из них BC восстанавливается при всех 11 сдвигах: {len(full)}")
one = {}
for n in range(1, 9):                       # одна серия: n повторяющих переходов, N = n + 1
    one[n + 1] = [recover({(s + k) % PB for k in range(n)})[2] for s in range(PB)]
say("  одна серия B длины N, минимум и максимум BC из 11 по 10 положениям серии: "
    + "; ".join(f"N={k}: {min(v)}–{max(v)}" for k, v in one.items()))
check("при периодах 10/12 восстановление BC не зависит от того, какие именно позиции B повторяются: годится любой повтор",
      len(full) == len(allow) == 1012)


def captures(pb, pc, W):
    """Все начальные сдвиги приводят к одному и тому же циклу (b, c)."""
    ends = set()
    for b0 in range(pb):
        s2, seen, seq = (b0, 0), {}, []
        while s2 not in seen:
            seen[s2] = len(seq)
            seq.append(s2)
            b, c = s2
            s2 = ((b + 1) % pb, c if c == 0 and b in W else (c + 1) % pc)
        ends.add(frozenset(seq[seen[s2]:]))
    return len(ends) == 1


from math import gcd
crit = all(captures(pb, pc, set(range(n))) == (n + 1 >= gcd(pb, pc))
           for pb in range(3, 17) for pc in range(2, 17) for n in range(0, pb - 1))
check("точный критерий для одной серии B: BC восстанавливается из любого сдвига тогда и только тогда, когда"
      " N >= НОД(P_B, P_C) (P_B = 3…16, P_C = 2…16, все N до P_B-1)", crit)
free0 = recover(set())
gall = recover(W3, gate=lambda c: True)
say(f"  B однородно, N=1: BC {free0[2]}/11;  C однородно (правило действует на любую позицию C): BC {gall[2]}/11")
check("однородный порядок B (N=1) не даёт восстановления; однородный порядок C — тоже: сдвиг C сохраняется", free0[2] == 5 and gall[2] < 11)
eq = all(step((a, b, (c + d) % PC), W3, gate=lambda c: True)[2] == (step((a, b, c), W3, gate=lambda c: True)[2] + d) % PC
         for a in range(PA) for b in range(PB) for c in range(PC) for d in range(PC))
check("причина точная: если правило не различает позиций C, сдвинутая история остаётся сдвинутой на каждом шаге", eq)

# =============================================================================
head("5. Разовое согласование, регулярное переключение, прекращение сопряжения")
check("W={0}: в установившемся цикле повторов нет — разовое исправление; W={1,4} и W={9..4}: повторы в каждом цикле — регулярное",
      got[(0,)][1] == 0 and got[(1, 4)][1] == 6 and got[(0, 1, 2, 3, 4, 9)][1] == 6)
cy = cycle(base, W3)
bc = len({x[1:] for x in cy})
turns = sum(x[2] == 11 for x in cy)
check(f"регулярный режим W3: {bc} отсчётов = {bc // PB} оборота B = {turns} оборота C; средний оборот C {bc / turns:g} вместо 12",
      bc == 30 and turns == 2)
off = [c for a, b, c in cycle(base, set())]
check("после снятия условия C сразу возвращается к собственному обороту 12: в самом C согласованный темп не сохраняется",
      [off[k] == off[(k + 12) % len(off)] for k in range(len(off))].count(False) == 0)
say(f"\n  пройдено {sum(done)} из {len(done)}")
