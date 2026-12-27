#!/usr/bin/env python3
"""DS-C13 · Claude_A · 27.12.2026 · проверочный расчёт к DS-C13 / RESULT.

Временная организация прямолинейной «гусеницы» из полных сцепленных Q2: P (хвост), S (внутреннее), H (голова).
Модель только адресная (кадровая):
  * ячейки вдоль нити — целые номера: A=0, B=1, C=2, D=3, E=4, ...;
  * у каждого Q2 тор занимает ровно один адрес;
  * кольцо головы: F — каноническое, на своём и следующем адресе по смещению; B — каноническое
    на своём и предыдущем адресе; K — смятое, только на адресе своего тора, без предъявления в соседних;
  * кольцо внутреннего звена проходит свой касп и касп тора спереди (именованная сцепка).
Формы колец и оболочки не пересчитываются. Нет сил, скоростей, массы, упругости, памяти/часов/направления Q3.
В правилах нет флага направления: цель события тора берётся из текущего предъявления своего кольца.
Единственная внутренняя переменная гипотезы Г-ЧЕР — собственная фаза каждого Q2 (объявленная посылка [Г]);
у альтернативных моделей их переменные объявлены там, где они введены.
Запуск: python3 -I DS-C13_CLAUDE_A_CHECK.py   (только стандартная библиотека). Детерминирован.
"""
import itertools
from math import pi

ok_all = []


def say(*a):
    print(*a, flush=True)


def head(s):
    say("\n" + "=" * 78 + "\n" + s + "\n" + "=" * 78)


def check(name, cond):
    ok_all.append(bool(cond))
    say(("  [OK] " if cond else "  [FAIL] ") + name)


LET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def nm(a):
    return LET[a] if 0 <= a < len(LET) else f"#{a}"


def names(m):
    if m == 1:
        return ["Qf"]
    if m == 3:
        return ["H", "S", "P"]
    return ["H"] + [f"S{j}" for j in range(1, m - 1)] + ["P"]


# ---------------------------------------------------------------- кадр и допустимость
def span(t, h, j):
    """Адреса предъявления кольца звена j (0 — голова)."""
    if j == 0:
        x = t[0]
        return {"F": frozenset({x, x + 1}), "B": frozenset({x - 1, x}), "K": frozenset({x})}[h]
    return frozenset({t[j], t[j - 1]})


def presented(t, h, j):
    return frozenset({t[j]}) | span(t, h, j)


def addresses(t, h):
    s = set()
    for j in range(len(t)):
        s |= presented(t, h, j)
    return s


def admissible(t, h, obstacles=frozenset()):
    m = len(t)
    if len(set(t)) != m:
        return False, "два тора в одной ячейке"
    if any(a in obstacles for a in t):
        return False, "тор в ячейке препятствия"
    for j in range(1, m):
        if abs(t[j - 1] - t[j]) != 1:
            return False, f"кольцо {names(m)[j]} не проходит касп тора {names(m)[j-1]} (каспы не на соседних адресах)"
    if h in "FB":
        hs = span(t, h, 0)
        for j in range(1, m):
            if hs == span(t, h, j):
                return False, f"кольцо {names(m)[0]} совпадает с кольцом {names(m)[j]}"
    return True, ""


def cusp_names(t, h, obstacles=frozenset()):
    """Имена колец в каспе каждого тора (и препятствия): своё и чужие."""
    m = len(t)
    out = {}
    for j in range(m):
        rs = [names(m)[j]]
        if j + 1 < m and t[j] in span(t, h, j + 1):
            rs.append(names(m)[j + 1])
        out[names(m)[j]] = rs
    for o in sorted(obstacles):
        if h in "FB" and o in span(t, h, 0) and o != t[0]:
            out[f"X@{nm(o)}"] = [names(m)[0]]
    return out


def show(t, h):
    m = len(t)
    nmv = names(m)
    tors = "/".join(nm(a) for a in t)
    rings = []
    for j in range(m):
        s = sorted(span(t, h, j))
        tag = ("смято " if (j == 0 and h == "K") else "") + "–".join(nm(a) for a in s)
        rings.append(f"K_{nmv[j]}:{tag}")
    return f"торы {tors}; " + ", ".join(rings) + "; адреса " + ",".join(nm(a) for a in sorted(addresses(t, h)))


F0, F1, F2 = ((2, 1, 0), "F"), ((3, 2, 1), "K"), ((3, 2, 1), "F")

# =========================================================================
head("C0. Кадры DS-C13 §2 в адресной модели (m = 3: H, S, P)")
for tag, (t, h) in (("F0", F0), ("F1", F1), ("F2", F2)):
    ok, why = admissible(t, h)
    say(f"  {tag}: {show(t, h)}; допустим: {ok} {why}; каспы: {cusp_names(t, h)}")
check("F0/F1/F2 допустимы; адреса A–D / B–D / B–E; в каспе T_S — K_P, в каспе T_H — K_S во всех трёх",
      all(admissible(*f)[0] for f in (F0, F1, F2))
      and [sorted(addresses(*f)) for f in (F0, F1, F2)] == [[0, 1, 2, 3], [1, 2, 3], [1, 2, 3, 4]]
      and all(cusp_names(*f)["S"] == ["S", "P"] and cusp_names(*f)["H"] == ["H", "S"] for f in (F0, F1, F2)))
say(f"  уникальные продольные адреса: {[len(addresses(*f)) for f in (F0, F1, F2)]} (4→3→4); A освобождается в F1, E присоединяется в F2")

# =========================================================================
head("C1. Почему головное кольцо в F1 смято (при условиях F1) и почему у одиночного Qf — нет")
t = F1[0]
for hh in "FBK":
    ok, why = admissible(t, hh)
    extra = " — предъявление в E (в F1 по условию его нет)" if hh == "F" else ""
    say(f"  голова на D, кольцо {hh}: допустимо {ok} {why}{extra}")
opts = [hh for hh in "FBK" if admissible(t, hh)[0] and not (hh == "F")]
check("в F1 единственная допустимая форма головного кольца — смятая K (B совпадает с K_S, F занимает E)", opts == ["K"])
ok_single = [hh for hh in "FBK" if admissible((3,), hh)[0]]
say(f"  одиночный Qf на D: допустимы {ok_single}; B — та же окружность, что в F0 (адреса C–D), смятие не нужно")
check("у одиночного Qf обратная каноническая форма допустима (чужого кольца в каспе нет)", "B" in ok_single)

# =========================================================================
head("C2. Адресная жёсткость сцепленной нити: торы меняют адреса только все вместе")
L_ring, d_min = 2 * pi, 2 * 4.0
say(f"  кольцо длины 2πR = {L_ring:.4f}R не проходит две точки на расстоянии 4R: замкнутой кривой нужно ≥ 2·4R = {d_min:.1f}R")
rig = {}
for m in range(2, 9):
    t0 = tuple(m + 1 - j for j in range(m))
    for hs in ("F", "K"):                     # кадр типа F0 (кольцо головы прямое) и типа F1 (смятое)
        for pc in (False, True):
            adm = set()
            for d in itertools.product((-1, 0, 1), repeat=m):
                tn = tuple(a + b for a, b in zip(t0, d))
                if pc and any(tn[j] not in presented(t0, hs, j) for j in range(m)):
                    continue
                if any(admissible(tn, hn)[0] for hn in "FBK"):
                    adm.add(d)
            rig[(m, hs, pc)] = sorted(adm)
    nonuni = [d for d in rig[(m, "F", False)] if len(set(d)) > 1]
    say(f"  m={m}: из {3**m} векторов шагов торов допустимы без доп. посылок: однородные "
        f"{[d[0] for d in rig[(m, 'F', False)] if len(set(d)) == 1]}, неоднородные {nonuni if nonuni else 'нет'}; "
        f"с непрерывностью предъявления: от кадра типа F0 {[d[0] for d in rig[(m, 'F', True)]]}, "
        f"от кадра типа F1 {[d[0] for d in rig[(m, 'K', True)]]}")
check("для m = 3…8 любой допустимый следующий кадр сдвигает все торы на один и тот же шаг",
      all(all(len(set(d)) == 1 for d in rig[(m, hs, False)]) for m in range(3, 9) for hs in "FK"))
check("для m = 2 единственное неоднородное — обмен торов местами (−1,+1); его исключает непрерывность предъявления",
      [d for d in rig[(2, "F", False)] if len(set(d)) > 1] == [(-1, 1)]
      and all(len(set(d)) == 1 for d in rig[(2, "F", True)]))
check("с непрерывностью предъявления от кадра типа F0 торы стоят или идут на +1; от кадра типа F1 — только стоят",
      all([d[0] for d in rig[(m, "F", True)]] == [0, 1] and [d[0] for d in rig[(m, "K", True)]] == [0]
          for m in range(2, 9)))

# =========================================================================
head("C3. Три продолжения F1 по Келли: что допускают одни конечные кадры и что — непрерывность предъявления")
t1, h1 = F1


def next_frames(t, h, pcont=False, obstacles=frozenset()):
    out = []
    m = len(t)
    for d in itertools.product((-1, 0, 1), repeat=m):
        tn = tuple(a + b for a, b in zip(t, d))
        if pcont and any(tn[j] not in presented(t, h, j) for j in range(m)):
            continue
        for hn in "FBK":
            if admissible(tn, hn, obstacles)[0]:
                out.append((tn, hn))
    return out


def label(f):
    return {F2: "A (вперёд с E)", F0: "B (возврат к F0)", F1: "C (остаётся F1)"}.get(f, "прочее")


nf = next_frames(t1, h1)
nfp = next_frames(t1, h1, pcont=True)
say("  все допустимые конечные кадры после F1 (шаг тора ≤ 1 адреса, сцепки по именам):")
for f in nf:
    say(f"    {label(f):18s} {show(*f)}")
say("  с непрерывностью предъявления тора (новый адрес тора ∈ адресам своего Q2 в предыдущем кадре):")
for f in nfp:
    say(f"    {label(f):18s} {show(*f)}")
check("без дополнительной посылки A, B и C все допустимы как конечные кадры (занятость позади не используется)",
      {F0, F1, F2} <= set(nf))
check("непрерывность предъявления тора исключает B (тор H не предъявлен в C), оставляет A и C", set(nfp) == {F1, F2})
feat = {
    "A": dict(change=True, tori=False, E=True, Aocc=False, canon=True),
    "B": dict(change=True, tori=True, E=False, Aocc=True, canon=True),
    "C": dict(change=False, tori=False, E=False, Aocc=False, canon=False),
}
desc = dict(change="кадр меняется", tori="торы перепроявлены", E="E предъявлена", Aocc="A снова занята",
            canon="головное кольцо каноническое")
for x, y, z in (("A", "B", "C"), ("A", "C", "B"), ("B", "C", "A")):
    same = [desc[k] for k in desc if feat[x][k] == feat[y][k] != feat[z][k]]
    say(f"  Келли: {x} и {y} сходны и тем отличны от {z}: {same}")

# =========================================================================
head("C4. Запирание направления: что достижимо при непрерывности предъявления тора")


def reach(t0, h0, steps=8, pcont=True):
    seen = {(t0, h0)}
    frontier = [(t0, h0)]
    for _ in range(steps):
        nxt = []
        for (t, h) in frontier:
            for f in next_frames(t, h, pcont=pcont):
                if f not in seen:
                    seen.add(f)
                    nxt.append(f)
        frontier = nxt
    return seen


thread_locked, single_back = True, False
for m in (1, 2, 3, 5):
    t0 = tuple(10 - j for j in range(m))
    R = reach(t0, "F")
    lo, hi = min(f[0][0] for f in R), max(f[0][0] for f in R)
    say(f"  m={m}: за 8 кадров тор головы достижим от {lo - t0[0]:+d} до {hi - t0[0]:+d} адресов относительно старта; "
        f"различных достижимых кадров {len(R)}")
    if m == 1:
        single_back = lo < t0[0]
    else:
        thread_locked = thread_locked and lo == t0[0]
check("сцепленная нить (m ≥ 2) не может уйти назад относительно смещения колец; одиночный Qf — может",
      thread_locked and single_back)

# =========================================================================
head("C5. Локальность: чьи предъявленные окрестности одинаковы в F0 и F1")


def nbhd(t, h, j, r):
    m = len(t)
    out = []
    for k in range(j - r, j + r + 1):
        if 0 <= k < m:
            ring = ("свободное", h) if k == 0 else ("зажато", t[k - 1] - t[k])
            out.append((k - j, t[k] - t[j], ring))
        else:
            out.append((k - j, None))
    return tuple(out)


blocked = {}
for m in (3, 4, 5, 6):
    tF0 = tuple(m + 1 - j for j in range(m))
    tF1 = tuple(a + 1 for a in tF0)
    for r in (1, 2):
        same = [names(m)[j] for j in range(m) if nbhd(tF0, "F", j, r) == nbhd(tF1, "K", j, r)]
        blocked[(m, r)] = same
        say(f"  m={m}, радиус {r}: окрестность одинакова в F0 и F1 у {same if same else 'никого'}")
check("при радиусе 1 у хвоста P трёхзвенной нити окрестность в F0 и F1 одинакова, а действие должно различаться",
      blocked[(3, 1)] == ["P"])
check("при любом радиусе r звенья дальше r от головы различить F0 и F1 по предъявлению не могут (m = 3…6, r = 1, 2)",
      all(blocked[(m, r)] == names(m)[r + 1:] for m in (3, 4, 5, 6) for r in (1, 2)))

# =========================================================================
head("C6. Гипотеза Г-ЧЕР: чередование собственных событий 2D и 1D при общей фазе")
say("  Событие 2D звена: тор перепроявляется на дальнем адресе своего кольца в текущем кадре; кольца,")
say("  проходящие его касп, переносятся без захвата нового адреса (каноническая форма, если допустима, иначе K).")
say("  Событие 1D: своё кольцо принимает каноническую смещённую форму, если она одна допустимая (у зажатых — пусто).")
say("  Расписание: 2D при (n − φ) mod P = 0, 1D при (n − φ) mod P = P/2; P — собственный период в общих кадрах.")


def recarry(tn, h_old, old_pres, obstacles):
    cand = []
    for hh in ("B", "F"):
        sp = span(tn, hh, 0)
        if sp <= (old_pres | {tn[0]}) and admissible(tn, hh, obstacles)[0]:
            cand.append(hh)
    return cand[0] if cand else "K"


def event_1d(tn, h, mode, sense=+1, obstacles=frozenset()):
    if mode == "restore":
        if h != "K":
            return h, ""
        ok = [hh for hh in "FB" if admissible(tn, hh, obstacles)[0]]
        if len(ok) == 1:
            return ok[0], ""
        return "K", ("неоднозначно" if len(ok) == 2 else "нет допустимой формы")
    if mode == "orient":                      # альтернатива M_or: кольцо на сторону собственного знака σ
        want = "F" if sense > 0 else "B"
        if h == want:
            return h, ""
        return (want, "") if admissible(tn, want, obstacles)[0] else (h, "событие не состоялось")
    raise ValueError(mode)


def far_end(t, h, j):
    if j == 0:
        return {"F": t[0] + 1, "B": t[0] - 1, "K": None}[h]
    return t[j - 1]


def run(t, h, nframes, phase=None, period=None, pause=None, mode1d="restore", sense=None,
        model="A", obstacles=frozenset(), verbose=False):
    """Возвращает список кадров и описание первого недопустимого перехода (если был)."""
    m = len(t)
    phase = phase or [0] * m
    period = period or [2] * m
    pause = pause or [None] * m          # кадр, начиная с которого собственные события звена прекращаются
    sense = sense or [+1] * m
    hist = [(t, h)]
    prev = [None] * m
    for n in range(nframes):
        ev = []
        for j in range(m):
            e = set()
            if pause[j] is None or n < pause[j]:
                if model == "B":
                    e.add("2D")
                elif period[j] is not None:
                    k = (n - phase[j]) % period[j]
                    if k == 0:
                        e.add("2D")
                    if k == period[j] // 2:
                        e.add("1D")
            ev.append(e)
        old_pres = [presented(t, h, j) for j in range(m)]
        tn = list(t)
        note = []
        for j in range(m):
            if "2D" in ev[j]:
                if model == "B" and prev[j] is not None:
                    tgt = prev[j]                    # M_B: собственная история 2D (возврат в прежнюю ячейку)
                else:
                    tgt = far_end(t, h, j)
                if tgt is None or tgt in obstacles:
                    note.append(f"{names(m)[j]}: цели нет")
                    continue
                tn[j] = tgt
        tn = tuple(tn)
        moved = [tn[j] != t[j] for j in range(m)]
        hn = recarry(tn, h, old_pres[0], obstacles) if moved[0] else h
        if "1D" in ev[0]:
            hn, w = event_1d(tn, hn, mode1d, sense[0], obstacles)
            if w:
                note.append(f"1D головы: {w}")
        ok, why = admissible(tn, hn, obstacles)
        pc = all(tn[j] in old_pres[j] for j in range(m))
        if verbose:
            evs = " ".join(f"{names(m)[j]}:{'+'.join(sorted(ev[j])) or '—'}" for j in range(m))
            say(f"   n={n}→{n+1} [{evs}] {show(tn, hn) if ok else ''} {'' if ok else 'НЕДОПУСТИМО: ' + why}"
                f"{'' if pc else ' (нарушена непрерывность предъявления тора)'}{' · ' + '; '.join(note) if note else ''}")
        if not ok:
            return hist, (n, why)
        for j in range(m):
            prev[j] = t[j] if moved[j] else prev[j]
        t, h = tn, hn
        hist.append((t, h))
    return hist, None


say("\n  (а) нить H, S, P, общая фаза φ = (0,0,0), P = 2, 8 кадров:")
hA, failA = run(*F0, 8, verbose=True)
check("Г-ЧЕР воспроизводит F0 → F1 → F2 из DS-C13 §2", hA[:3] == [F0, F1, F2])
shift_ok = all(hA[n + 2] == (tuple(a + 1 for a in hA[n][0]), hA[n][1]) for n in range(len(hA) - 2))
check("следующий цикл повторяет предыдущий со сдвигом на один адрес (F_{n+2} = сдвиг F_n), без разрывов", shift_ok and failA is None)
names_ok = all(cusp_names(*f)["S"] == ["S", "P"] and cusp_names(*f)["H"] == ["H", "S"] for f in hA)
check("в каждом кадре в каспе T_S — то же K_P, в каспе T_H — то же K_S (проверка по именам)", names_ok)

say("\n  (б) длина нити и период: общая фаза, P = 2")
per_ok = True
for m in range(1, 11):
    t0 = tuple(20 - j for j in range(m))
    hh, fail = run(t0, "F", 40)
    adv = hh[-1][0][0] - t0[0]
    say(f"   m={m:2d}: за 40 кадров голова сдвинулась на {adv} адресов; разрыв: {fail}")
    if m >= 2:
        per_ok = per_ok and adv == 20 and fail is None
check("для m = 2…10 цикл тот же: один адрес за два кадра, без зависимости от длины", per_ok)

say("\n  (в) контрпримеры фазы (m = 3):")
for ph in ((0, 1, 0), (1, 0, 0), (0, 0, 1)):
    _, fail = run(*F0, 8, phase=list(ph))
    say(f"   φ = {ph}: первый недопустимый переход {fail}")
surv = {}
for m in range(2, 8):
    t0 = tuple(20 - j for j in range(m))
    cnt = 0
    for ph in itertools.product((0, 1), repeat=m):
        _, fail = run(t0, "F", 60, phase=list(ph))
        cnt += fail is None
    surv[m] = cnt
say(f"   переживают 60 кадров (из 2^m начальных фаз): {surv}")
check("переживают только две согласованные фазы (все 0 или все 1) при m = 2…7", all(v == 2 for v in surv.values()))
_, fail = run(*F0, 40, period=[2, 2, 4])
say(f"   разные собственные периоды P = (2,2,4): первый недопустимый переход {fail}")
check("неравные собственные периоды разрывают нить", fail is not None)

say("\n  (г) остановки и покой (m = 3):")
hr, fr = run(*F0, 6, period=[None] * 3)
say(f"   нет собственных событий: кадры {'все = F0' if all(f == F0 for f in hr) else hr}; разрыв {fr}")
hc, fc = run(*F0, 6, pause=[1, 1, 1])
say(f"   все собственные события прекращаются после первого акта: {'F0, затем F1 навсегда' if hc[1:] == [F1]*6 else hc}; разрыв {fc}")
_, fh = run(*F0, 6, pause=[1, None, None])
say(f"   прекращаются только события головы: первый недопустимый переход {fh}")
_, ft = run(*F0, 6, pause=[None, None, 1])
say(f"   прекращаются только события хвоста: первый недопустимый переход {ft}")
check("покой — отсутствие событий у всех; C — согласованная пауза; одиночная пауза головы или хвоста рвёт нить",
      all(f == F0 for f in hr) and fr is None and hc[1:] == [F1] * 6 and fc is None and fh is not None and ft is not None)

say("\n  (д) одиночный Qf по тем же правилам Г-ЧЕР (кольцо восстанавливает каноническую форму):")
hq, fq = run((2,), "F", 8, verbose=True)
xs = [f[0][0] for f in hq]
say(f"   адреса тора по кадрам: {[nm(x) for x in xs]}; сторона кольца: {[f[1] for f in hq]}")
check("одиночный Qf по Г-ЧЕР качается на месте (сдвиг за 8 кадров 0), кольцо меняет сторону F/B", xs[-1] == xs[0] and max(xs) == xs[0] + 1)
say("   тот же Qf, альтернатива M_or (событие 1D ставит кольцо на сторону собственного знака σ = +1):")
ho, fo = run((2,), "F", 8, mode1d="orient", verbose=True)
check("M_or: одиночный Qf идёт вперёд на адрес за два кадра", ho[-1][0][0] - 2 == 4 and fo is None)
hot, fot = run(*F0, 8, mode1d="orient")
_, fos = run(*F0, 8, mode1d="orient", sense=[-1, +1, +1])
say(f"   нить по M_or, все σ = +1: совпадает с Г-ЧЕР: {hot == hA}; знак головы σ = −1: разрыв {fos}")
check("в нити M_or и Г-ЧЕР неразличимы при σ = +1; противоположный знак головы рвёт нить", hot == hA and fos is not None)

# =========================================================================
head("C7. Две (три) модели собственного порядка с одинаковыми F0, F1 и разными продолжениями")
mods = {}
mods["M_A = Г-ЧЕР"] = run(*F0, 3)[0]
mods["M_B: только 2D, возврат по собственной истории"] = run(*F0, 3, model="B", verbose=False)[0]
mods["M_C: Г-ЧЕР с паузой после первого акта"] = run(*F0, 3, pause=[1, 1, 1])[0]
FN = {F0: "F0", F1: "F1", F2: "F2"}
for k, hh in mods.items():
    say(f"  {k}: кадры 0,1,2,3 = " + ", ".join(FN.get(f, show(*f)) for f in hh[:4]) + " → третий кадр: " + label(hh[2]))
same01 = all(hh[0] == F0 and hh[1] == F1 for hh in mods.values())
cont = [label(hh[2])[0] for hh in mods.values()]
check("все три модели дают одинаковые F0 и F1, а третий кадр — A, B и C соответственно", same01 and cont == ["A", "B", "C"])
say("  M_B подробно (видно, где нарушена непрерывность предъявления тора):")
run(*F0, 3, model="B", verbose=True)

# =========================================================================
head("C8. Различающая проверка: зависимость продолжения от передней ячейки E")
obs = frozenset({4})
say("  E занята посторонним тором X (не звено нити, неподвижен).")
for k, kw in (("M_A = Г-ЧЕР", {}), ("M_B", dict(model="B")), ("M_C", dict(pause=[1, 1, 1]))):
    hh, fail = run(*F0, 6, obstacles=obs, **kw)
    say(f"  {k}: " + (f"6 кадров без разрыва, предъявление в E: {any(4 in addresses(*f) for f in hh)}" if fail is None
                      else f"недопустимый переход n={fail[0]}→{fail[0]+1}: {fail[1]}"))
    if k.startswith("M_A"):
        fa = fail
    if k == "M_B":
        fb = fail
    if k == "M_C":
        fc2 = fail
check("Г-ЧЕР чувствительна к состоянию E (столкновение на следующем акте без нелокального вето); M_B и M_C — нет",
      fa is not None and fb is None and fc2 is None)
say("  Г-ЧЕР с препятствием подробно:")
run(*F0, 4, obstacles=obs, verbose=True)

# =========================================================================
head("C9. Согласование без мгновенной команды: фаза против распространяемого сигнала")
say("  Голова «решает» прекратить ход в кадре n0. Сигнал идёт по сцепкам на одно звено за кадр: звено j узнаёт")
say("  в n0 + j и с этого кадра прекращает собственные события (немедленная эстафета). Расписание: голова в n0")
say("  объявляет общий кадр остановки n0 + L; хвост узнаёт его в n0 + m − 1, поэтому L ≥ m − 1.")


def relay_stop(m, n0):
    t0 = tuple(20 - j for j in range(m))
    return run(t0, "F", 20, pause=[n0 + j for j in range(m)])[1]


def scheduled_stop(m, n0, L):
    t0 = tuple(20 - j for j in range(m))
    return run(t0, "F", 20, pause=[n0 + L] * m)[1]


relay_bad, sched_ok = True, True
for m in range(2, 9):
    r4, r5 = relay_stop(m, 4), relay_stop(m, 5)
    s4, s5 = scheduled_stop(m, 4, m - 1), scheduled_stop(m, 5, m - 1)
    say(f"   m={m}: эстафета от кадра 2D → {r4}; от кадра 1D → {r5}; расписание с упреждением {m-1}: "
        f"{'без разрыва' if s4 is None and s5 is None else (s4, s5)}")
    if m >= 3:
        relay_bad = relay_bad and r4 is not None and r5 is not None
    else:
        relay_bad = relay_bad and r4 is not None
    sched_ok = sched_ok and s4 is None and s5 is None
check("немедленная эстафета остановки рвёт нить (m ≥ 3 при любой чётности кадра; m = 2 — от кадра 2D)", relay_bad)
check("без разрыва — только общий кадр остановки, известный всем заранее: упреждение не меньше m − 1 кадров", sched_ok)

# =========================================================================
head("C10. Счёт кадров, собственные события и адресный шаг (Г-ЧЕР, m = 3, 40 кадров)")
hh, _ = run(*F0, 40)
N = len(hh) - 1


def changes(seq):
    return sum(1 for a, b in zip(seq, seq[1:]) if a != b)


rows = []
for j, nmj in enumerate(names(3)):
    tor = [f[0][j] for f in hh]
    rng = [(span(f[0], f[1], j), f[1] if j == 0 else "") for f in hh]
    rows.append((f"тор T_{nmj}", changes(tor), tor[-1] - tor[0]))
    rows.append((f"кольцо K_{nmj}", changes(rng), max(rng[-1][0]) - max(rng[0][0])))
thread = [f for f in hh]
rows.append(("кадр нити целиком", changes(thread), hh[-1][0][0] - hh[0][0][0]))
rear = [f[0][-1] for f in hh]
front = [max(addresses(*f)) for f in hh]
for name_, c, adv in rows:
    say(f"  {name_:18s}: смен предъявления {c:2d} за {N} кадров (N = {N/c if c else float('inf'):.0f}); сдвиг {adv:2d} адресов; "
        f"кадров на адрес {N/adv if adv else float('inf'):.0f}")
say(f"  хвостовой край нити (адрес T_P) сдвигается на переходах: {[n for n in range(6) if rear[n+1] != rear[n]]}; "
    f"передний край (дальний адрес K_H): {[n for n in range(6) if front[n+1] != front[n]]}")
say(f"  база c прежней условной нормировки (Q10): один адрес за один общий кадр; у гусеницы — {N//(hh[-1][0][0]-hh[0][0][0])} кадра на адрес")
check("каждый носитель и нить в среднем — 2 кадра на адрес; кадр нити меняется каждый кадр (N = 1), торы — через кадр (N = 2)",
      all((adv == 0 or N / adv == 2) for _, c, adv in rows) and changes(thread) == N
      and all(c == N // 2 for name_, c, adv in rows if name_.startswith("тор")))

say("\n  Замкнутая цепочка из 8 звеньев (аналог G; адреса на цикле длины 8, все кольца зажаты), Г-ЧЕР:")
L8 = 8
tl = tuple((8 - j) % L8 for j in range(L8))
frames = [tl]
for n in range(16):
    if n % 2 == 0:
        tl = tuple(tl[(j - 1) % L8] for j in range(L8))
    frames.append(tl)
lab = changes(frames)
shade = [tuple(sorted(((a, (-1) ** j) for j, a in enumerate(f)))) for f in frames]
unl = [frozenset(f) for f in frames]
say(f"  именованный кадр меняется {lab} раз за 16 кадров (N = {16/lab:.0f}); с чередующимися оттенками +−+− — {changes(shade)} раз; "
    f"без имён и оттенков — {changes(unl)} раз")
check("у замкнутой цепочки нет свободного кольца: кадр меняется через кадр (N = 2), у открытой нити — каждый кадр (N = 1)",
      lab == 8 and changes(shade) == 8 and changes(unl) == 0)

# =========================================================================
head("C11. Период конфигурации в смысле гл. 02 §2.6")
sides = []
for f in hh[:5]:
    t, h = f
    row = []
    for j in range(3):
        if j == 0:
            row.append({"F": "вперёд", "B": "назад", "K": "смято"}[h])
        else:
            row.append("вперёд" if t[j - 1] > t[j] else "назад")
    sides.append(row)
say(f"  сторона своего кольца относительно тора (H, S, P) в кадрах 0…4: {sides}")
rel = [(tuple(a - f[0][0] for a in f[0]), f[1]) for f in hh]
P_step = next(k for k in range(1, 10) if rel[k] == rel[0])
say(f"  конфигурация с точностью до сдвига повторяется через {P_step} кадра = один адресный шаг")
check("внутренние кольца гусеницы не переходят на другую сторону тора; геометрическая конфигурация повторяется через шаг",
      all(s[1] == s[2] == "вперёд" for s in sides) and P_step == 2)

head("Итог проверок")
say(f"  пройдено {sum(ok_all)} из {len(ok_all)}")
