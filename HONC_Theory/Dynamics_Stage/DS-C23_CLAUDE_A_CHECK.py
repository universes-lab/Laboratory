#!/usr/bin/env python3
"""DS-C23 · Claude_A · 29.12.2026 · цельность 1D: собственный порядок и локальное предъявление.

Стандартная библиотека, целые числа и дроби, детерминирован. Запуск: python3 -I DS-C23_CLAUDE_A_CHECK.py
Поза 60,14129759°, исходное w=3. Кольцо K_i: шесть меток m0…m5 через 8 единиц собственного порядка (1 единица = 1/48 контура).
Место 0 — свой касп A_i, место 35 — касп соседа A_(i+1), место 48 — снова свой. Метки — аналитические, не тела.
Смена в каспе только совместная (взаимная ветвь IV, назначена). t — запись наблюдателя, причиной не служит.
Прочтения ожидания (все назначены):
  Ц — повторяется весь собственный кадр кольца: места неизменны, меняется время;
  Ф — стоит одна метка, остальные идут; g — наименьший допустимый промежуток мест; s — наименьшее время между показами в каспе;
  М — собственный кадр идёт без остановки, а касп удерживает показ метки, которой на этом месте уже нет.
Опыт: предъявление m4 кольца K1 задержано на d, начиная с t=400 (в каспе A2 она была бы в 403).
"""
from fractions import Fraction as F
from itertools import permutations, product
import random

H = 2                                             # счёт в половинах единицы
P, G, STEP, N = 48 * H, 35 * H, 8 * H, 8
done = []


def say(*x):
    print(*x, flush=True)


def check(name, c):
    done.append(bool(c))
    say(("  [OK] " if c else "  [FAIL] ") + name)


def head(t):
    say("\n" + "=" * 100 + "\n" + t + "\n" + "=" * 100)


def u(x):
    return f"{x / H:g}"


class Film:
    """x[i][n] — место n-й метки кольца i (0 — передняя); имя nm[i][n] не меняется. Время и места — в половинах единицы."""

    def __init__(self, mode, g=0, s=0, theta=None):
        self.mode, self.g, self.s, self.t = mode, g, s, 400 * H
        self.x, self.nm = [], []
        for i in range(N):
            th = self.t - (3 * i % 8) * H if theta is None else theta[i]
            js = [j for j in range(-80, 81) if 0 <= th - STEP * j < P]
            self.x.append([th - STEP * j for j in js])
            self.nm.append([j % 6 for j in js])
        self.pend = [[False] * 6 for _ in range(N)]    # метка стоит в каспе и ещё не предъявлена
        self.hold = [[0] * 6 for _ in range(N)]
        self.last = [-10 ** 9] * N
        self.q = [([], []) for _ in range(N)]     # только М: очереди показов каспа (хозяин, гость)
        self.late = {}                            # только М: (кольцо, имя) -> разовое опоздание показа у соседа
        self.ev, self.dual, self.mingap = [], [], STEP

    def delay(self, i, name, d):
        self.hold[i][self.nm[i].index(name)] = d
        self.late[i, name] = d
        return self

    def gap(self, i, n):
        return (self.x[i][n - 1] if n else self.x[i][5] + P) - self.x[i][n]

    def front(self, i, place):
        a = [n for n in range(6) if self.pend[i][n] and self.x[i][n] % P == place]
        return next((n for n in a if (n - 1) % 6 not in a), a[0]) if a else None

    def events(self):
        for c in range(N):
            r = (c - 1) % N
            while True:
                if self.mode == "М":
                    a, b = self.q[c]
                    if not (a and b and a[0][0] <= self.t and b[0][0] <= self.t):
                        break
                    self.ev.append((self.t, c, a.pop(0)[1], b.pop(0)[1]))
                    continue
                a, b = self.front(c, 0), self.front(r, G)
                if a is None or b is None or self.t - self.last[c] < self.s:
                    break
                self.dual.append(self.front(r, 0) is not None or self.front(c, G) is not None)
                self.pend[c][a] = self.pend[r][b] = False
                self.last[c] = self.t
                self.ev.append((self.t, c, self.nm[c][a], self.nm[r][b]))

    def move(self):
        for i in range(N):
            mv = [True] * 6
            if self.mode != "М":
                mv = [not self.pend[i][n] and self.hold[i][n] == 0 for n in range(6)]
                if self.mode == "Ц":
                    mv = [all(mv)] * 6
                again = self.mode == "Ф"
                while again:                      # ближе g к стоящей впереди метке подойти нельзя
                    again = False
                    for n in range(6):
                        if mv[n] and not mv[n - 1] and self.gap(i, n) <= self.g:
                            mv[n], again = False, True
            for n in range(6):
                self.hold[i][n] -= self.hold[i][n] > 0
                if mv[n]:
                    self.x[i][n] += 1
                    own = self.x[i][n] % P == 0
                    if self.mode == "М" and (own or self.x[i][n] % P == G):
                        d = 0 if own else self.late.pop((i, self.nm[i][n]), 0)
                        self.q[i if own else (i + 1) % N][0 if own else 1].append((self.t + 1 + d, self.nm[i][n]))
                    elif own or self.x[i][n] % P == G:
                        self.pend[i][n] = True
            self.mingap = min(self.mingap, min(self.gap(i, n) for n in range(6)))
        self.t += 1

    def until(self, T):
        """До момента T включительно, события в T выполнены."""
        while self.t < T * H:
            self.move()
            self.events()
        return self

    def places(self, i):
        return {self.nm[i][n]: self.x[i][n] % P for n in range(6)}

    def gaps(self, i):
        return [self.gap(i, n) for n in range(6)]


def film(mode, d=3 * H, T=460, g=0, s=0):
    return Film(mode, g, s).delay(0, 4, d).until(T)


def cusp(f, c):
    return [t for t, k, _, _ in f.ev if k == c]


# ====================================================================================================================
head("1. Опыт t=400…406: все 48 имён, Ц и Ф рядом (места в собственном порядке; ≠ — кольцо, где записи различны)")
say("   t   кольцо |  Ц: m0   m1   m2   m3   m4   m5 |  Ф: m0   m1   m2   m3   m4   m5")
a, b, c6 = (Film(m).delay(0, 4, 3 * H) for m in "ЦФМ")
ok48 = True
for t in range(400, 407):
    a.until(t), b.until(t), c6.until(t)
    for i in range(N):
        pa, pb = a.places(i), b.places(i)
        ok48 &= sorted(pa) == sorted(pb) == list(range(6)) and min(a.gaps(i) + b.gaps(i)) > 0 and sum(a.gaps(i)) == sum(b.gaps(i)) == P
        say(f"  {t}    K{i + 1}   | " + "".join(f"{u(pa[m]):>5s}" for m in range(6)) + "  | " + "".join(f"{u(pb[m]):>5s}" for m in range(6)) + ("   ≠" if pa != pb else ""))
check("все 48 имён на месте в каждом кадре обеих историй, круговой порядок строгий, сумма промежутков кольца 48", ok48)
fl = {m: film(m) for m in "ЦФМ"}
say("\n  журнал с именами: касп (метка хозяина, метка гостя)")
for t in range(401, 420):
    row = [" ".join(f"A{c + 1}(m{h},m{q})" for tt, c, h, q in fl[m].ev if tt == t * H) or "—" for m in fl]
    say(f"  {t} | " + " | ".join(f"{m}: {r:17s}" for m, r in zip(fl, row)))
e406 = {m: sorted((c + 1, h, q) for t, c, h, q in fl[m].ev if t == 406 * H) for m in fl}
check("t=406: Ф — A2 (m2,m4) и A3 (m2,m4), то есть K2 предъявляет m2 в A2 и m4 в A3; Ц — только A2; свидетель Dot воспроизведён",
      e406["Ф"] == [(2, 2, 4), (3, 2, 4)] and e406["Ц"] == [(2, 2, 4)])
seq = {m: [[(h, q) for _, k, h, q in fl[m].ev if k == c][:6] for c in range(N)] for m in fl}
check("пары имён и их очередь в каждом отдельном каспе одинаковы во всех трёх историях: различие не в именах, а в моментах и порядке между каспами",
      seq["Ц"] == seq["Ф"] == seq["М"])
check("Ф, t=406: у K1 и K2 промежутки мест 11, 5 и четыре по 8 (не 8,75 и 6,5); у остальных шести колец все по 8",
      all(sorted(b.gaps(i)) == ([5 * H] + [8 * H] * 4 + [11 * H] if i < 2 else [8 * H] * 6) for i in range(N)))

# ====================================================================================================================
head("2. Неизменные места: ритм любой, порядок один")
both = [th for th in range(P) if any((th - STEP * k) % P == 0 for k in range(6)) and any((th - STEP * k) % P == G for k in range(6))]
check("ни при одной собственной фазе кольца метки не стоят сразу в местах 0 и 35 (35 = 4·8 + 3)", not both)
rng, alt = random.Random(23), True
for _ in range(300):
    th, log, pr = 0, [], rng.random()
    for _ in range(600):
        if rng.random() < pr:                     # произвольный ритм: собственный кадр повторён или сменён на шаг
            th += 1
            log += ["свой"] * (th % STEP == 0) + ["сосед"] * (th % STEP == G % STEP)
    alt &= all(x != y for x, y in zip(log, log[1:]))
check("300 случайных ритмов: проходы своего каспа и каспа соседа всегда строго чередуются", alt)


def alternates(f):
    """У каждого кольца K_i события A_i и A_(i+1) чередуются."""
    out = True
    for i in range(N):
        z = [c for _, c, _, _ in f.ev if c in (i, (i + 1) % N)]
        same_t = any(t1 == t2 and {c1, c2} == {i, (i + 1) % N} for t1, c1, *_ in f.ev for t2, c2, *_ in f.ev if c1 != c2 and t1 == t2)
        out &= not same_t and all(x != y for x, y in zip(z, z[1:]))
    return out


check("в журнале всей восьмёрки соседние каспы чередуются: Ц — при всех задержках 0,5…12; Ф и М — только при задержке меньше 3",
      all(alternates(film("Ц", d)) for d in range(1, 25)) and all(alternates(film(m, d)) == (d < 3 * H) for m in "ФМ" for d in range(1, 16)))
say("\n  K2, показы и интервалы между ними:")
ref = {c: [t for t in range(382, 451) if (t - 3 * c) % 8 == 0] for c in (1, 2)}
for nm, m in (("A  ровный ход", None), ("B  = Ц", "Ц"), ("C  = Ф", "Ф"), ("   М", "М")):
    for c in (1, 2):
        x = ref[c] if m is None else [t for t in ref[c] if t < 400] + [t / H for t in cusp(fl[m], c) if t <= 450 * H]
        say(f"    {nm:14s} A{c + 1}: " + " ".join(f"{t:g}" for t in x) + "   интервалы: " + " ".join(f"{q - p:g}" for p, q in zip(x, x[1:])))
gB = {tuple(Film("Ц").delay(0, 4, 3 * H).until(t).gaps(i)) for t in range(400, 430) for i in range(N)}
check("B (Ц): промежутки мест у всех колец всегда 8, а интервалы показов 8 и 11 — равные места не обязывают к равным интервалам", gB == {(STEP,) * 6})


def lateness(f, i=1):
    """Опоздание первого и второго показа каждой метки K_i после t=403 против свободного хода."""
    out = []
    for m in range(6):
        free = sorted([t for t in range(403, 500) if (t - 3 * i) % 48 == 8 * m] + [t for t in range(403, 500) if (t - 3 * i - 35) % 48 == 8 * m])
        real = sorted(t for t, c, h, q in f.ev if t >= 403 * H and (c == i and h == m or c == i + 1 and q == m))
        out.append([u(real[k] - free[k] * H) for k in (0, 1)])
    return [" ".join(x[k] for x in out) for k in (0, 1)]


say("\n  K2: опоздание первого и второго показа меток m0 m1 m2 m3 m4 m5")
lt = {m: lateness(film(m, T=520)) for m in "ЦФМ"}
for m in lt:
    say(f"    {m}: первый  {lt[m][0]}   второй  {lt[m][1]}")
check("опоздание 3 принадлежит: в Ц — всем шести меткам кольца, в Ф — одной m2 и остаётся при ней, в М — только показу в A2 и дальше не идёт",
      lt == {"Ц": ["3 3 3 3 3 3"] * 2, "Ф": ["0 0 3 0 0 0"] * 2, "М": ["0 0 3 0 0 0", "0 0 0 0 0 0"]})

# ====================================================================================================================
head("3. Две нижние истории с одним и тем же t406: Ф (места сдвинуты) и М (места прежние, касп удерживает показ)")


def line(pl):
    return "".join(str(next((k for k in pl if pl[k] == q * H), "·")) for q in range(48))


say("  K2 при t=406, место 0 … 47; ^ — свой касп A2 (место 0) и касп соседа A3 (место 35)")
for nm, f in (("Ц", a), ("Ф", b), ("М", c6)):
    say(f"    {nm}  {line(f.places(1))}" + ("   A2 ещё показывает m2, её место уже 3" if nm == "М" else ""))
say("       ^" + " " * 34 + "^")
say("  K1 и K2 при t=406, места m0…m5: " + "; ".join(f"{nm} K{i + 1}: " + " ".join(u(f.places(i)[m]) for m in range(6)) for nm, f in (("Ц", a), ("Ф", b), ("М", c6)) for i in (0, 1)))
diff = [k for k in range(6) if b.places(1)[k] != c6.places(1)[k]]
check("Ф и М при t=406 отличаются у K2 одной меткой m2: в Ф она в каспе (место 0), в М её место 3", diff == [2] and c6.places(1)[2] == 3 * H)
jf, jm = ([(t, k) for t, k, _, _ in fl[x].ev] for x in "ФМ")
n = next(i for i, (p, q) in enumerate(zip(jf, jm)) if p != q)
say(f"  одинаковых верхних событий подряд после t=400: {n}; A1 со сроком 416 срабатывает: М — {u(cusp(fl['М'], 0)[1])}, Ф — {u(cusp(fl['Ф'], 0)[1])}")
check("журналы Ф и М одинаковы до t=415 включительно, включая t406; первое различие — касп A1: 416 (М) против 419 (Ф)",
      n == 15 and jm[n] == (416 * H, 0) and cusp(fl["Ф"], 0)[1] == 419 * H and all(t <= 415 * H for t, _ in jf[:n]))
check("М: восьмёрка не откликается — сдвинут один показ A2, все остальные события по прежнему расписанию",
      [e for e in jm if (e[0] // H - 3 * e[1]) % 8 or e[0] % H] == [(406 * H, 1)])

# ====================================================================================================================
head("4. Порог 6,5: где он точен и к чему относится")
rows = {}
for g in range(0, STEP + 1):
    f = film("Ф", T=440, g=g)
    rows[g] = (cusp(f, 1)[0], cusp(f, 2)[0], cusp(f, 1)[1], cusp(f, 0)[1], f.mingap)
say("  наименьший промежуток мест g | A2, срок 403 | A3, срок 406 | A2, срок 411 | A1, срок 416 | фактический минимум")
for g in (0, 10, 12, 13, 14, 15, 16):
    say(f"    {u(g):>4s} | " + " | ".join(f"{u(v):>6s}" for v in rows[g]))
check("t406 (A2 и A3 вместе) возможен ровно при g ≤ 6,5", [g for g in rows if rows[g][0] == rows[g][1]] == list(range(14)))
check("в Ф, как она записана в DS-C22-A2 (g=0), наименьший промежуток мест равен 8 − d: в опыте 5, при задержке 7,5 — 0,5",
      all(film("Ф", d, 440).mingap == STEP - d for d in range(1, STEP)))
check("g = 8 (места заняты сплошь) воспроизводит Ц: журналы с именами совпали до t=700 для задержек 0,5…12",
      all(film("Ф", d, 700, g=STEP).ev == film("Ц", d, 700).ev for d in range(1, 25)))
check("если минимум задан во времени одного каспа, t406 не запрещён ни при каком минимуме до 8 включительно",
      all({1, 2} <= {c for t, c, _, _ in film("Ф", s=s, T=410).ev if t == 406 * H} for s in range(STEP + 1)))
f8 = {m: film(m, 8 * H, 412) for m in "ФМ"}
say("  задержка 8, касп A2: " + "; ".join(f"{m}: " + ", ".join(f"{u(t)} (m{h},m{q})" for t, c, h, q in f.ev if c == 1) for m, f in f8.items()))
check("очередь сохраняет порядок, но не различимость: при d = 8 в A2 в один момент 411 показаны две пары; в Ф промежуток мест стал 0",
      all(cusp(f, 1) == [411 * H] * 2 for f in f8.values()) and f8["Ф"].mingap == 0)

# ====================================================================================================================
head("5. Полная цепочка: общий шаг выводится")
two = all(sum(len({(p + z) % M for p, z in enumerate(v)}) == M for v in product((0, 1), repeat=M)) == 2 for M in range(3, 14))
check("M = 3…13 мест, каждое занято: из 2^M вариантов «стоять / на место вперёд» без потерь и слияний допустимы ровно 2 — все стоят или все шагают", two)
rot = all(sum(all((p[(i + 1) % M] - p[i]) % M == 1 for i in range(M)) for p in permutations(range(M))) == M for M in range(3, 8))
check("M = 3…7: любая взаимно-однозначная смена с прежним круговым порядком — общий сдвиг", rot)
vac = {M: sum(len({(p + z) % M for p, z in enumerate(v)}) == M - 1 for v in product((0, 1), repeat=M - 1)) for M in (4, 8, 12)}
check(f"одного свободного места достаточно, чтобы часть кольца стояла, а часть шла: допустимых продолжений {vac} вместо 2", all(v > 2 for v in vac.values()))
say(f"  доля свободных мест при равном числе элементов между метками: для t406 не меньше {1 - F(13, 16)}; для Ф с задержкой 3 — {F(3, 8)};"
    f" с задержкой 7,5 (крайний опыт DS-C22-A2) — {F(15, 16)}")

# ====================================================================================================================
head("6. Камера: одна задержка, три отметки")


def lag(kind, d, v=None, T=900):
    """Независимый счёт: опоздание события = наибольшее из опозданий, которые успевают до него дойти. kind: Ц, Ф, бег (скорость v)."""
    L = {}
    for t in range(400, T):
        for c in range(N):
            if (t - 3 * c) % 8:
                continue
            best = d if (t, c) == (403, 1) else 0
            for cc in ((c - 1) % N, c, (c + 1) % N):  # общий носитель двух событий — K_(c-1) или K_c
                for dt in range(1, 49 if kind != "Ц" else 9):
                    x = L.get((t - dt, cc), 0)
                    same = dt == (48 if cc == c else 35 if cc == (c - 1) % N else 13)
                    if x > best and (kind == "Ц" or same or kind == "бег" and (cc == c or 13 <= v * dt)):
                        best = x
            L[t, c] = best
    return L


same = True
for m in "ЦФ":
    for d in range(1, 16):
        L, f = lag(m, d, T=800), film(m, d, 800)
        for c in range(N):
            t0 = next(x for x in range(401, 410) if (x - 3 * c) % 8 == 0)
            same &= all(t == (t0 + 8 * k) * H + L[t0 + 8 * k, c] for k, t in enumerate(cusp(f, c)))
check("два независимых счёта (места 48 имён и опоздания событий) совпали для Ц и Ф, задержки 0,5…7,5, до t=800", same)
LC, LF = lag("Ц", 3 * H, T=1300), lag("Ф", 3 * H, T=1300)
tab = {"у кольца (Ц)": LC, "бежит по кольцу (скорость 4)": lag("бег", 3 * H, F(4), 1300), "у метки (Ф)": LF,
       "у каспа (A2 сдвинут навсегда)": {k: 3 * H * (k[1] == 1 and k[0] >= 403) for k in LC}, "ни у кого (М)": {k: 3 * H * (k == (403, 1)) for k in LC}}
marks = ((406, 2), (411, 1), (416, 0))
say("  у кого остаётся опоздание 3 после A2 | A3, срок 406 | A2, срок 411 | A1, срок 416 | задето каспов из 8")
sig = set()
for nm, L in tab.items():
    sig.add(tuple(L[k] > 0 for k in marks))
    say(f"    {nm:33s}| " + " | ".join(f"{u(k[0] * H + L[k])} {'поздно' if L[k] else 'в срок'}" for k in marks) + f" | {len({c for (t, c), x in L.items() if x})}")
check("пять ответов дают пять разных троек отметок", len(sig) == 5)
end = {nm: max(t for (t, c), x in L.items() if not x and t >= 403) for nm, L in list(tab.items())[:3]}
say("  последнее событие, прошедшее в срок: " + "; ".join(f"{k}: {v}" for k, v in end.items()))
first = {m: {d: (cusp(film(m, d, 430), 1)[0], cusp(film(m, d, 430), 2)[0]) for d in range(1, 16)} for m in "ЦФМ"}
say("  K2, первые срабатывания A2; A3 при задержке 5: " + "  ".join(f"{m}: {u(first[m][10][0])}; {u(first[m][10][1])}" for m in first))
check("задержка больше 3: в Ф и М касп соседа A3 срабатывает раньше своего A2, в Ц — никогда; имена и точные моменты не нужны",
      all((first[m][d][1] < first[m][d][0]) == (m != "Ц" and d > 3 * H) for m in first for d in range(1, 16)))
gi = [g for g in range(STEP + 1) if (lambda f: cusp(f, 2)[0] < cusp(f, 1)[0])(film("Ф", 5 * H, 430, g=g))]
check("при ограничении на промежуток мест порядок перевёрнут ровно при g ≤ 6,5 (задержка 5)", gi == list(range(14)))
vC = all(lag("бег", 3 * H, v)[k] == LC[k] for v in (F(13, 3), F(5), F(20)) for k in LC if k[0] < 900)
vN = all(lag("бег", 3 * H, v)[406, 2] == 0 for v in (F(1), F(3), F(13, 3) - F(1, 100)))
check("если остановка передаётся вдоль кольца со скоростью v (собственный обход = 1), журнал Ц получается точно при v ≥ 13/3, при меньшей есть t406", vC and vN)

# ====================================================================================================================
head("7. t406 и прежняя остановка w = 0 / w = 8")
start = {0: [H * 40 + 7 + i for i in range(8)], 8: [H * 40 + 1 + i % 5 for i in range(8)]}


def runs(mode, w, g=0):
    f = Film(mode, g, theta=start[w]).until(1400)
    x = [t for t in cusp(f, 0) if t > 900 * H]
    return f, (x[-1] - x[0]) / (len(x) - 1) / H if len(x) > 1 else None


R = {(m, w): runs(m, w) for m in "ЦФ" for w in (0, 8)}
say("  средний интервал: " + "; ".join(f"{m}, w={w}: {'стоит' if v is None else f'{v:.2f}'}" for (m, w), (_, v) in R.items()))
check("Ц стоит при w=0 и w=8; Ф идёт (8,75 и 13, как в DS-C22-A2), и её первое событие — вида t406: одна метка кольца стоит в одном каспе, другая предъявлена во втором",
      R["Ц", 0][1] is R["Ц", 8][1] is None and abs(R["Ф", 0][1] - 8.75) < .1 and abs(R["Ф", 8][1] - 13) < .1 and R["Ф", 0][0].dual[0] and R["Ф", 8][0].dual[0])
thr = {w: [g for g in range(STEP + 1) if runs("Ф", w, g)[1] is not None] for w in (0, 8)}
check("w=0 и t406 — один порог g ≤ 6,5 (4 промежутка на длинной дуге, 2 на короткой); у w=8 порог g ≤ 7 (5 и 1)", thr == {0: list(range(14)), 8: list(range(15))})
say(f"\n  пройдено {sum(done)} из {len(done)}")
