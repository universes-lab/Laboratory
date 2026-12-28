#!/usr/bin/env python3
"""DS-C22-A2 · Claude_A · 28.12.2026 · полная история шести микрофракций в двух каспах; w; ролевой обмен; знаки.

Стандартная библиотека, целочисленный точный счёт. Запуск: python3 -I DS-C22-A2_CLAUDE_A_CHECK.py
Единица — 1/48 свободного оборота кольца. Кольцо K_i: 6 фракций с именами и неизменным порядком; путь фракции:
свой касп A_i -> a (длинная дуга) -> касп соседа A_(i+1) -> b = 48-a -> A_i. Касп A_i: хозяин K_i, гость K_(i-1).
Взаимное правило (IV, назначено): прохождение хозяина и прохождение гостя в каспе только совместны и происходят сразу, как готовы.
Два прочтения ожидания (оба назначены):
  Ц — ждёт всё кольцо: пока фракция ждёт в каспе, стоят все шесть;
  Ф — ждёт только сама фракция; остальные идут, порядок в очереди не нарушается. s — наименьший промежуток между
      прохождениями в одном каспе (0: только порядок; 8: не чаще свободного хода).
t — запись наблюдателя, причиной не служит. Угол и радиус фиксированы.
"""
from fractions import Fraction as F
from itertools import product
from math import gcd
import random

U = 65520 * 10 ** 10                              # целых делений в единице
N = 8
done = []
A = {"60,14°": 35 * U, "65°": 48 * U - 48 * 2590101457 * (U // 10 ** 10), "69,08°*": 36 * U}   # * — отдельный математический контроль


def say(*x):
    print(*x, flush=True)


def check(name, c):
    done.append(bool(c))
    say(("  [OK] " if c else "  [FAIL] ") + name)


def head(t):
    say("\n" + "=" * 100 + "\n" + t + "\n" + "=" * 100)


def num(x):
    return f"{x / U:.4f}".rstrip("0").rstrip(".")


class G8:
    """L[i], S[i] — очереди [готовность, имя] фракций K_i к каспу соседа и к своему каспу."""

    def __init__(self, mode, a, s=0):
        self.mode, self.a, self.b, self.s = mode, a, 48 * U - a, s
        self.L, self.S = [[] for _ in range(N)], [[] for _ in range(N)]
        self.last = [-10 ** 40] * N

    def copy(self):
        g = G8(self.mode, self.a, self.s)
        g.L, g.S, g.last = [[x[:] for x in q] for q in self.L], [[x[:] for x in q] for q in self.S], self.last[:]
        return g

    def uniform(self, w, Lam):
        """K_i проходит свой касп в i*w*Lam/8 + Z*Lam; фракция приходит к соседу через 4*Lam + w*Lam/8 (4 полных + сдвиг)."""
        psi = w * Lam // 8
        d = 4 * Lam + psi
        for i in range(N):
            for k in range(-14, 3):
                o = i * psi % Lam + k * Lam
                h = o + d
                if o < 0 <= h:
                    self.L[i].append([o + self.a, k % 6])
                elif h < 0 <= o + 6 * Lam:
                    self.S[i].append([h + self.b, k % 6])
            if self.mode == "Ц":                  # жёсткая расстановка: шаг 8 вдоль собственного хода, отсчёт от последнего события
                own = max(i * psi % Lam + k * Lam for k in range(-3, 1) if i * psi % Lam + k * Lam < 0)
                gst = max(i * psi % Lam + d + k * Lam for k in range(-9, 1) if i * psi % Lam + d + k * Lam < 0)
                self.rigid(i, "Ч" if own > gst else "С", max(own, gst))
        return self

    def rigid(self, i, st, t0):
        """Последнее событие K_i в t0: 'Ч' — только что прошёл свой касп (идёт к чужому), 'С' — наоборот. Остальное однозначно."""
        x = 0 if st == "Ч" else self.a % (8 * U)
        pos = sorted((x + 8 * U * k) % (48 * U) for k in range(6))
        self.L[i], self.S[i] = [], []
        for p in sorted(pos, reverse=True):
            nm = (x - p) // (8 * U) % 6
            if p < self.a:
                self.L[i].append([t0 + self.a - p, nm])
            else:
                self.S[i].append([t0 + 48 * U - p, nm])
        if st == "С":                             # фракция в x=a mod 8 … та, что ровно в каспе соседа, уже прошла его
            for q in list(self.L[i]):
                if q[0] == t0:
                    self.L[i].remove(q)
                    self.S[i].append([t0 + self.b, q[1]])
            self.S[i].sort()

    def nxt(self, i):
        l, s = self.L[i], self.S[i]
        return "Ч" if l and (not s or l[0][0] < s[0][0]) else "С"

    def ready(self, c):
        g = (c - 1) % N
        if not self.S[c] or not self.L[g]:
            return None
        if self.mode == "Ц" and (self.nxt(c) != "С" or self.nxt(g) != "Ч"):
            return None
        return max(self.S[c][0][0], self.L[g][0][0], self.last[c] + self.s)

    def peek(self):
        r = [self.ready(c) for c in range(N)]
        return min((x for x in r if x is not None), default=None), r

    def step(self):
        t, r = self.peek()
        if t is None:
            return None
        act, names = [c for c in range(N) if r[c] == t], []
        mv = [(c, self.S[c].pop(0), self.L[(c - 1) % N].pop(0)) for c in act]
        for c, h, q in mv:
            g = (c - 1) % N
            if self.mode == "Ц":
                for ring, x in ((c, h), (g, q)):  # всё кольцо стояло t - x[0]
                    for y in self.L[ring] + self.S[ring]:
                        y[0] += t - x[0]
            self.last[c] = t
            names.append((c, h[1], q[1]))
        for c, h, q in mv:
            self.L[c].append([t + self.a, h[1]])
            self.S[(c - 1) % N].append([t + self.b, q[1]])
        return t, act, names

    def W(self):
        return sum(map(len, self.L))

    def key(self, t):
        out = []
        for i in range(N):
            if self.mode == "Ц":
                k = self.nxt(i)
                x = (self.L if k == "Ч" else self.S)[i][0][0]
                out.append((k, max(x - t, 0)))
            else:
                out.append((tuple(max(x[0] - t, 0) for x in self.L[i]), tuple(max(x[0] - t, 0) for x in self.S[i])))
        if self.s:
            out.append(tuple(max(x + self.s - t, 0) for x in self.last))
        return tuple(out)

    def until(self, T, ev=None):
        while True:
            t, _ = self.peek()
            if t is None or t > T:
                return self
            e = self.step()
            if ev is not None:
                ev.append(e)

    def cycle(self, lim=60000):
        """(средний интервал, множество относительных состояний цикла) или None при остановке."""
        seen, ts, cnt, n = {}, [], [], 0
        for _ in range(lim):
            e = self.step()
            if e is None:
                return None
            n += 0 in e[1]
            if 0 not in e[1] or self.peek()[0] == e[0]:
                continue
            k = self.key(e[0])
            if k in seen:
                j = seen[k]
                return F(e[0] - ts[j], (n - cnt[j]) * U), frozenset(x for x, q in seen.items() if q >= j)
            seen[k] = len(ts)
            ts.append(e[0])
            cnt.append(n)
        raise RuntimeError("цикл не найден")

    def delay(self, i, t, d, kind):
        """'фракция' — ближайшая к событию фракция K_i; 'кольцо' — всё предъявление K_i; 'дуга' — последняя вошедшая на длинную дугу."""
        if self.mode == "Ц":
            x = (self.L if self.nxt(i) == "Ч" else self.S)[i][0][0]
            for y in self.L[i] + self.S[i]:
                y[0] += max(x, t) + d - x
        elif kind == "фракция":
            q = (self.L if self.nxt(i) == "Ч" else self.S)[i][0]
            q[0] = max(q[0], t) + d
        elif kind == "дуга":
            self.L[i][-1][0] += d
        else:
            for y in self.L[i] + self.S[i]:
                y[0] = max(y[0], t) + d
        return self


def lamC(a, w):
    l = a % (8 * U)
    return max(F(8), F(8 * l, w * U), F(8 * (8 * U - l), (8 - w) * U))


def lamF(a, w):
    W = 32 + w
    return max(F(8), F(8 * a, W * U), F(8 * (48 * U - a), (48 - W) * U))


def start(mode, a, w, s=0):
    L = (lamC if mode == "Ц" else lamF)(a, w)
    x = L * U
    assert x.denominator == 1
    return G8(mode, a, s).uniform(w, int(x))


# ====================================================================================================================
head("1. Полный свободный микрофильм одного кольца, 60,1413°: шесть именованных фракций, два каспа")
o = {k: 8 * k for k in range(-6, 13)}
h = {k: 8 * k + 35 for k in o}
say("  отсчёт | свой касп: фракция | касп соседа: фракция (когда она прошла свой) | на длинной дуге | на короткой")
rows = []
for t in range(0, 48):
    if t in o.values() or t in h.values():
        ow = [k for k in o if o[k] == t]
        gu = [k for k in h if h[k] == t]
        lg = [k % 6 for k in o if o[k] <= t < h[k]]
        sh = [k % 6 for k in o if h[k] <= t < o[k] + 48]
        rows.append((t, len(lg), len(sh)))
        say(f"   {t:3d}   |  {'m' + str(ow[0] % 6) if ow else '—':14s}    | {'m' + str(gu[0] % 6) + f' (t={o[gu[0]]})' if gu else '—':22s} | {' '.join('m' + str(x) for x in lg):16s} | {' '.join('m' + str(x) for x in sh)}")
check("каждая фракция: свой касп t, касп соседа t+35, снова свой t+48; событие t=3 принадлежит m2 из t=−32, а не m0",
      h[0] - o[0] == 35 and [k for k in h if h[k] == 3] == [-4] and -4 % 6 == 2)
check("после своего каспа на длинной дуге 5 фракций (Ч), после чужого — 4 (С); на короткой 1 и 2; всегда вместе 6",
      all((l, s) == ((5, 1) if t % 8 == 0 else (4, 2)) for t, l, s in rows))

# ====================================================================================================================
head("2. Прочтение Ц: сокращённая модель DS-C22 выводится, и подъём однозначен с точностью до имени фракции")


def reduced(st, l, T):
    ev = []
    while True:
        c = [(max(st[i][1], st[i - 1][1]), i) for i in range(N) if st[i][0] == "С" and st[i - 1][0] == "Ч"]
        if not c or min(c)[0] > T:
            return ev
        t = min(c)[0]
        act = [i for x, i in c if x == t]
        for i in act:
            st[i] = ("Ч", t + l)
            st[(i - 1) % N] = ("С", t + 8 * U - l)
        ev.append((t, act))


rng = random.Random(222)
same = cons = ident = True
for name, a in A.items():
    for _ in range(60):
        g = G8("Ц", a)
        red = []
        for i in range(N):
            st, t0 = rng.choice("ЧС"), -rng.randrange(0, 300) * U // 100
            g.rigid(i, st, t0)
            red.append((st, t0 + (a % (8 * U) if st == "Ч" else 8 * U - a % (8 * U))))
        w0, ev = g.W(), []
        cons &= w0 == 32 + sum(x[0] == "Ч" for x in red)
        g.until(300 * U, ev)
        cons &= g.W() == w0
        same &= [(t, c) for t, c, _ in ev] == reduced(red, a % (8 * U), 300 * U)
        for r in range(N):                        # тождество: имя в своём каспе идёт по кругу 0…5; у соседа тот же порядок
            on = [x[1] for _, _, n in ev for x in n if x[0] == r]
            gn = [x[2] for _, _, n in ev for x in n if x[0] == (r + 1) % N]
            ident &= all((y - x) % 6 == 1 for q in (on, gn) for x, y in zip(q, q[1:]))
check("Ц: журнал полного микрофильма совпал с сокращённой моделью во всех 180 случайных историях, все отсчёты и каспы", same)
check("Ц: число W фракций на длинных дугах сохраняется, W = 32 + w: w сокращённой модели — это W без постоянных 4 на кольцо", cons)
check("порядок и имена шести фракций сохранены в обоих каспах каждого кольца", ident)

# ====================================================================================================================
head("3. Одно свободное кольцо, задержка 1,5 у m0 в своём каспе: фракция или всё предъявление")


def ring(mode, d, where, T=60):
    """Свободное кольцо: d получает m0 в своём каспе (where='касп', t=0) или на длинной дуге (where='дуга')."""
    ev = []
    for k in range(-6, 14):
        ow = F(8 * k)
        gu = ow + 35
        if mode == "Ц" and where == "касп":
            ow, gu = (x + d if x >= 0 else x for x in (ow, gu))
        elif mode == "Ф":
            if k >= 0 and k % 6 == 0 and (k > 0 or where == "касп"):
                ow += d
            if k >= 0 and k % 6 == 0:
                gu = 8 * k + 35 + d
        ev += [(ow, "свой", k % 6), (gu, "сосед", k % 6)]
    return sorted(e for e in ev if -8 <= e[0] <= T)


hist = {"0: без задержки": ring("Ц", F(0), "касп"), "Ц: стоит всё кольцо": ring("Ц", F(3, 2), "касп"),
        "Ф: стоит только m0": ring("Ф", F(3, 2), "касп"), "Ф′: m0 отстала на дуге": ring("Ф", F(3, 2), "дуга")}
for nm, ev in hist.items():
    say(f"  {nm:24s} " + "  ".join(f"{float(t):g}{'с' if k == 'свой' else 'ч'}m{m}" for t, k, m in ev if t >= 0 and t <= 52))
say("  (с — свой касп, ч — касп соседа)")
J = {k: [(t, c) for t, c, _ in v] for k, v in hist.items()}
c1, f1, z, f2 = J["Ц: стоит всё кольцо"], J["Ф: стоит только m0"], J["0: без задержки"], J["Ф′: m0 отстала на дуге"]
cut = lambda j, T: [e for e in j if e[0] <= T]
aft = lambda j, T: next(e for e in j if e[0] > T)
check("пара 1: до t=1,5 журналы Ц и Ф одинаковы, следующее событие разное: сосед в 4,5 (Ц) и в 3 (Ф)",
      cut(c1, F(3, 2)) == cut(f1, F(3, 2)) and aft(c1, F(3, 2)) == (F(9, 2), "сосед") and aft(f1, F(3, 2)) == (F(3), "сосед"))
check("пара 2 (одно прочтение Ф): журналы 0 и Ф′ одинаковы на всём прошлом до t=32, затем сосед в 35 и в 36,5",
      cut(z, 32) == cut(f2, 32) and aft(z, 32) == (F(35), "сосед") and aft(f2, 32) == (F(73, 2), "сосед"))

# ====================================================================================================================
head("4. Взаимная восьмёрка G8: что от сокращённой модели остаётся при прочтении Ф")
okF = okW = True
nalt = nboth = ntrial = 0
for name, a in A.items():
    row = []
    for w in range(0, 9):
        vals = set()
        for s in (0, 8 * U):
            for tr in range(4):
                g = G8("Ф", a, s)
                ks = ["Ч"] * w + ["С"] * (8 - w)
                rng.shuffle(ks)
                for i in range(N):
                    g.rigid(i, ks[i], -rng.randrange(0, 300) * U // 100)
                    for y in g.L[i] + g.S[i]:     # неравномерность в пределах порядка
                        y[0] += rng.randrange(0, 200) * U // 100
                W0, ev = g.W(), []
                g.until(200 * U, ev)
                ntrial += 1
                last = {}
                alt = both = False
                for t, act, _ in ev:
                    for c in act:
                        for r, k in ((c, "o"), ((c - 1) % N, "g")):
                            alt |= last.get(r) == k
                            last[r] = k
                    both |= any((c + 1) % N in act for c in act)
                nalt += alt
                nboth += both
                r = g.cycle()
                okW &= g.W() == W0 == 32 + w
                vals.add(r[0] if r else None)
        okF &= vals == {lamF(a, w)}
        row.append(f"{float(lamF(a, w)):.4f}")
    say(f"  {name:8s} Ф, w=0…8: " + "  ".join(row))
    say(f"  {'':8s} Ц, w=0…8: стоп    " + "  ".join(f"{float(lamC(a, w)):.4f}" for w in range(1, 8)) + "  стоп")
check("Ф: W сохраняется во всех 216 историях", okW and ntrial == 216)
check("Ф: средний интервал = max(8, 8a/W, 8b/(48−W)), W=32+w; при s=0 и s=8 одинаково", okF)
check("w=0 и w=8 при Ф не останавливаются: остановка DS-C22 — следствие прочтения Ц", okF)
say(f"  Ф: кольцо дважды подряд проходит один и тот же касп (чередования Ч/С нет) — в {nalt} из {ntrial} историй;"
    f" одно кольцо одновременно предъявлено двумя разными фракциями в двух каспах — в {nboth} из {ntrial}")
check("Ф: чередование Ч→С→Ч не обязательно, одновременные предъявления двух фракций бывают: двоичное состояние Ч/С кольца не определено", nalt > 0 and nboth > 0)
b65 = {m: min(range(1, 8), key=lambda w: f(A["65°"], w)) for m, f in (("Ц", lamC), ("Ф", lamF))}
check(f"65°: самый быстрый режим зависит от прочтения: Ц — w={b65['Ц']}, Ф — w={b65['Ф']}", b65 == {"Ц": 4, "Ф": 3})
say("  удлинение интервала к свободному: " + "; ".join(f"{n} w={w}: Ц {float(lamC(A[n], w) / 8 - 1) * 100:.2f}%, Ф {float(lamF(A[n], w) / 8 - 1) * 100:.2f}%"
                                                       for n in ("60,14°", "65°") for w in (3, 4)))
for m in ("Ц", "Ф"):
    for w in (3, 4):
        g = start(m, A["65°"], w)
        ev = []
        g.until(40 * U, ev)
        say(f"  65° {m} w={w}, журнал: " + " → ".join("+".join(str(c + 1) for c in e[1]) for e in ev[:8 if w == 3 else 2]))

# ====================================================================================================================
head("5. Возмущение: 8 звеньев × 15 задержек (0,5…7,5) из равномерного режима")
D = [q * U // 2 for q in range(1, 16)]


def trial(mode, a, w, s, kind, moment):
    """moment: 'после' — сразу после событий ближайшего момента t>=400; 'до' — перед следующим событием, за 5% промежутка."""
    g = start(mode, a, w, s)
    g.until(400 * U)
    t1 = max(g.last)
    t2 = g.peek()[0]
    t = t1 if moment == "после" else t2 - (t2 - t1) // 20
    base = g.copy().cycle()
    mean = full = resp = noeff = 0
    ref = []
    g.copy().until(t + 700 * U, ref)
    tr = [[x for x, act, _ in ref if c in act or (c + 1) % N in act] for c in range(N)]
    for i in range(N):
        for d in D:
            q = g.copy().delay(i, t, d, kind)
            ev = []
            q.copy().until(t + 700 * U, ev)
            r = [[x for x, act, _ in ev if c in act or (c + 1) % N in act] for c in range(N)]
            ch = sum(x[:60] != y[:60] for x, y in zip(r, tr))
            resp += ch == 8
            noeff += ch == 0
            e = q.cycle()
            mean += e is not None and e[0] == base[0]
            full += e is not None and e[1] == base[1]
    return mean, full, resp, noeff


say("  вид    поза     w | что задержано     | момент | средний вернулся | полный цикл вернулся | изменились все 8 | без последствий")
R = {}
for name, w in (("60,14°", 3), ("60,14°", 4), ("65°", 3), ("65°", 4), ("69,08°*", 4)):
    for mode, s, kind in (("Ц", 0, "кольцо"), ("Ф", 0, "фракция"), ("Ф", 0, "кольцо"), ("Ф", 8 * U, "фракция"), ("Ф", 8 * U, "кольцо")):
        for mom in ("после", "до"):
            R[name, w, mode, s // U, kind, mom] = x = trial(mode, A[name], w, s, kind, mom)
            say(f"  {mode}{' s=' + str(s // U) if mode == 'Ф' else '    '}  {name:8s} {w} | {kind:16s} | {mom:5s} | {x[0]:7d}/120      | {x[1]:9d}/120        | {x[2]:7d}/120     | {x[3]:5d}/120")
check("Ц, w=4 — сверка с Dot: t≈400 → 16, 4, 120 полных возвратов; перед событием → 0, 0, 120",
      [R[n, 4, "Ц", 0, "кольцо", m][1] for m in ("после", "до") for n in A] == [16, 4, 120, 0, 0, 120])
check("все 16 и 4 «возврата» — опыты без последствий: задержка меньше запаса ожидания, ни одно событие не сдвинулось",
      all(R[n, 4, "Ц", 0, "кольцо", "после"][3] == R[n, 4, "Ц", 0, "кольцо", "после"][1] for n in ("60,14°", "65°")))
check("в каждой строке таблицы: либо 120 полных возвратов из 120, либо полный цикл сохранён только там, где не сдвинулось ни одно событие",
      all(x[1] in (120, x[3]) for x in R.values()))
check("отклик: если сдвинулось хоть одно событие, изменились все восемь звеньев (во всех вариантах)", all(x[2] + x[3] == 120 for x in R.values()))
check("60,14°, w=3: полный цикл вернулся 120 из 120 во всех десяти вариантах", all(x[1] == 120 for k, x in R.items() if k[:2] == ("60,14°", 3)))
check("69,08°: при Ф и s=0 задержка одной фракции полного цикла не возвращает (0 из 120)", all(R["69,08°*", 4, "Ф", 0, "фракция", m][1] == 0 for m in ("после", "до")))
check("средний интервал возвращается всегда, во всех вариантах", all(x[0] == 120 for x in R.values()))


def mine(a, w):
    """Протокол предыдущего ответа Claude_A: t=0, непосредственно перед групповым событием; max(готовность,0)+задержка."""
    g = start("Ц", a, w)
    base = g.copy().cycle()[1]
    return sum(g.copy().delay(i, 0, d, "кольцо").cycle()[1] == base for i in range(N) for d in D)


m0 = [mine(A[n], 4) for n in A]
say(f"  протокол Claude_A от 22:11 (t=0, прямо перед групповым событием), w=4: {m0}")
check("прежние 0/0/120 воспроизведены: расхождение с Dot — только момент задержки", m0 == [0, 0, 120])
for n in ("60,14°", "65°"):
    l = A[n] % (8 * U)
    L = lamC(A[n], 4) * U
    say(f"  запас ожидания в Ц, w=4, {n}: Ч ждёт {float((L / 2 - l) / U):.4f}, С ждёт {float((L / 2 - (8 * U - l)) / U):.4f}")

say("\n  Скрытая нижняя разность внутри G8 (Ф, 60,14°, w=3, фракция K4 на длинной дуге отстала на 1,5):")
g = start("Ф", A["60,14°"], 3)
g.until(400 * U)
t0 = max(g.last)
e0, e1 = [], []
g.copy().until(t0 + 400 * U, e0)
g.copy().delay(3, t0, 3 * U // 2, "дуга").until(t0 + 400 * U, e1)
k = next(i for i, (x, y) in enumerate(zip(e0, e1)) if x[:2] != y[:2])
say(f"    одинаковых верхних событий подряд: {k}; первое расхождение: {num(e0[k][0] - t0)} (касп A{e0[k][1][0] + 1}) против {num(e1[k][0] - t0)} (касп A{e1[k][1][0] + 1})")
check("две нижние истории G8 дают один верхний журнал, затем расходятся", k > 0)

# ====================================================================================================================
head("6. Ролевой обмен и неизменные знаки")
X = [1, -1] * 4
YZ = [(1, 1), (-1, 1), (-1, -1), (1, -1)] * 2
both_states = True
for name, a in A.items():
    for w in range(1, 8):
        g = start("Ц", a, w)
        st = [set() for _ in range(N)]
        for _ in range(200):
            g.step()
            for i in range(N):
                st[i].add(g.nxt(i))
        both_states &= all(x == {"Ч", "С"} for x in st)
check("Ц: в каждом работающем режиме каждое звено бывает и Ч, и С при неизменных знаках: никакая функция постоянных знаков"
      " не равна текущему состоянию", both_states)
rel = {(X[i] * X[(i + 1) % N], X[i] * YZ[i][0] * YZ[i][1], X[(i + 1) % N] * YZ[i][0] * YZ[i][1]) for i in range(N)}
say(f"  отношения в каспе (X_1·X_2, XYZ своего места, XYZ соседнего) по всем восьми каспам: {sorted(rel)}")
check("все восемь каспов одинаковы по знаковым отношениям: (−1, +1, −1); допуск, читающий только их, разрешает либо все смены, либо ни одной", rel == {(-1, 1, -1)})
half = {}
for v in product("ЧС", repeat=4):
    w = 2 * v.count("Ч")
    if 0 < w < 8:
        g = G8("Ц", A["60,14°"])
        for i in range(N):
            g.rigid(i, v[i % 4], 0)
        r = g.cycle()
        half.setdefault(w, set()).add(r[0] if r else None)
say("  одна знаковая таблица, Ч/С с полуповоротной симметрией, 60,14°, Ц: " + "; ".join(f"w={w}: интервал {sorted(float(x) for x in v)}" for w, v in sorted(half.items())))
check("одна и та же таблица знаков совместима с работающими w=2, 4, 6", sorted(half) == [2, 4, 6] and all(None not in v for v in half.values()))
tabs = []
for ys in product((1, -1), repeat=8):
    for x0 in (1, -1):
        x = [x0 * (-1) ** i for i in range(8)]
        t = tuple((x[i], ys[i], x[i] * ys[i]) for i in range(8))
        tabs.append(t)
au = tuple((X[i],) + YZ[i] for i in range(8))
rot = {au[k:] + au[:k] for k in range(8)}
g4 = start("Ц", A["60,14°"], 4)
ev = []
g4.until(100 * U, ev)
grp = [tuple(e[1]) for e in ev[:2]]
al = {tuple(sorted({t[c][0] for c in grp[0]})) for t in rot}
say(f"  таблица «Кода», сдвинутая вдоль кольца: различных записей {len(rot)}; знак X группы, сменившейся первой: {sorted(al)}")
check("один журнал w=4 совместим с обоими знаками X у первой группы; сдвиг таблицы на звено неотличим от сдвига записи на полцикла", al == {(-1,), (1,)} and au in tabs)

say(f"\n  пройдено {sum(done)} из {len(done)}")
