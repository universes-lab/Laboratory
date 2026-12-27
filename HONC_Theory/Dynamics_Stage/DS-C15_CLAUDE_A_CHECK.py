#!/usr/bin/env python3
"""DS-C15 · Claude_A · 27.12.2026 · первый кадр рождения фотонной нити: контрольные истории.

Адресная модель DS-C13/C14, правила Г-ЧЕР без изменений, плюс родительский квантрон Q1 (Qc/Qt):
  * Q1 предъявлен в одной ячейке {t}; его собственный порядок не моделируется (не задан источниками);
  * преобразование Q1→Qf между кадрами G−1 и G0 своего кадра не имеет: тор остаётся на t, кольцо
    предъявлено на {t, t+σ}, σ = ±1 — сторона смещения кольца; первый собственный такт — 2D или 1D;
  * Qf: тор на t, кольцо {t, t+s} или смятое {t}; порядок (2D, 1D); одна ячейка — один тор (Q1 или Qf);
  * сцепка g→h: дальний конец свободного кольца g на адресе тора h, в каспе h не больше одного чужого кольца;
  * реакция на несовместимый такт: R0 — нет (следующий кадр формально недопустим);
    Rg — 2D-такт гостя ждёт, если его хозяин не движется (локальное ожидание DS-C14, [Г]); ожидание из-за
    ожидания хозяина считается каскадом.
Q3, силы, скорости, массы, упругость, спин не участвуют; механизм преобразования не моделируется.
Запуск: python3 -I DS-C15_CLAUDE_A_CHECK.py (стандартная библиотека, детерминирован).
"""
import itertools

ok_all = []
LET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
ORD = ("2D", "1D")


def say(*a):
    print(*a, flush=True)


def head(s):
    say("\n" + "=" * 78 + "\n" + s + "\n" + "=" * 78)


def check(name, cond):
    ok_all.append(bool(cond))
    say(("  [OK] " if cond else "  [FAIL] ") + name)


def nm(a):
    return f"A−{-a}" if a < 0 else LET[a]


def q1(t):
    return dict(kind="Q1", t=t)


def qf(t, s, first="2D"):
    return dict(kind="Qf", t=t, s=s, ptr=ORD.index(first), host=None, nt=0)


def span(q):
    return frozenset({q["t"]}) if q["kind"] == "Q1" or q["s"] == 0 else frozenset({q["t"], q["t"] + q["s"]})


def fs(Q):
    return [k for k in Q if Q[k]["kind"] == "Qf"]


def guests(Q, h):
    return [g for g in fs(Q) if Q[g]["host"] == h]


def nextev(q):
    return ORD[q["ptr"]]


def coincides(Q, k):
    return Q[k]["s"] != 0 and any(span(Q[j]) == span(Q[k]) for j in fs(Q) if j != k and Q[j]["s"] != 0)


def admissible(Q):
    ts = [Q[k]["t"] for k in Q]
    if len(set(ts)) != len(ts):
        return False, "два тора в одной ячейке"
    for k in fs(Q):
        h = Q[k]["host"]
        if h is not None and (abs(Q[h]["t"] - Q[k]["t"]) != 1 or Q[k]["s"] != Q[h]["t"] - Q[k]["t"]):
            return False, f"кольцо {k} не проходит касп тора {h}"
        if len(guests(Q, k)) > 1:
            return False, f"в каспе {k} два чужих кольца"
        if coincides(Q, k):
            return False, f"кольцо {k} совпадает с другим кольцом"
    return True, ""


def contacts(Q):
    out = []
    for g in fs(Q):
        q = Q[g]
        if q["host"] is None and q["s"] != 0:
            for h in fs(Q):
                if h != g and Q[h]["t"] == q["t"] + q["s"] and not guests(Q, h) and Q[h]["host"] != g:
                    out.append((g, h))
    return out


def step(Q, rule, allow_contact):
    rec = dict(formed=[], moved=[], ev1=[], waited=[], cascade=0)
    if allow_contact:
        for g, h in contacts(Q):
            Q[g]["host"] = h
            rec["formed"].append(f"{g}→{h}")
    ev = {k: nextev(Q[k]) for k in fs(Q)}
    mov = {k: Q[k]["t"] + Q[k]["s"] for k in fs(Q) if ev[k] == "2D" and Q[k]["s"] != 0}
    wait = set()
    changed = rule == "Rg"
    while changed:
        changed = False
        for g in fs(Q):
            h = Q[g]["host"]
            if h is not None and g in mov and h not in mov:
                del mov[g]
                wait.add(g)
                if h in wait:
                    rec["cascade"] += 1
                changed = True
    old_s = {k: Q[k].get("s") for k in Q}
    for k, tg in mov.items():
        Q[k]["t"] = tg
    for g in fs(Q):
        if Q[g]["host"] is not None:
            Q[g]["s"] = Q[Q[g]["host"]]["t"] - Q[g]["t"]
    free_movers = [k for k in mov if Q[k]["host"] is None]
    for k in free_movers:
        Q[k]["s"] = -old_s[k]
    crumple = [k for k in free_movers if coincides(Q, k)]
    for k in crumple:
        Q[k]["s"] = 0
    for k in fs(Q):
        if ev[k] == "1D":
            rec["ev1"].append(k)
            if Q[k]["host"] is None and Q[k]["s"] == 0:
                opts = []
                for sg in (+1, -1):
                    Q[k]["s"] = sg
                    if not coincides(Q, k):
                        opts.append(sg)
                Q[k]["s"] = opts[0] if len(opts) == 1 else 0
    for k in fs(Q):
        if k not in wait:
            Q[k]["ptr"] = 1 - Q[k]["ptr"]
            Q[k]["nt"] += 1
    rec["moved"], rec["waited"] = sorted(mov), sorted(wait)
    ok, why = admissible(Q)
    return rec, ok, why


def snap(Q):
    return {k: dict(v) for k, v in Q.items()}


def history(init, rule, n_from, n_to, births=None, allow_from=-99):
    """births = {n: [(имя, σ, первый такт, метка акта)]}: Q1 → Qf к кадру n (между G(n−1) и G(n))."""
    births = births or {}
    Q = snap(init)
    frames, acts, born = {n_from: snap(Q)}, {}, {}
    ok, why = admissible(Q)
    if not ok:
        return frames, acts, born, (n_from - 1, why)
    for n in range(n_from, n_to):
        rec, ok, why = step(Q, rule, n >= allow_from)
        acts[n] = rec
        b = births.get(n + 1, [])
        for name, sg, first, tag in b:
            assert Q[name]["kind"] == "Q1"
            Q[name] = qf(Q[name]["t"], sg, first)
        if b:
            born[n + 1] = [(x[0], x[3]) for x in b]
            if ok:
                ok, why = admissible(Q)
        if not ok:
            return frames, acts, born, (n, why)
        frames[n + 1] = snap(Q)
    return frames, acts, born, None


def ringtxt(q):
    if q["kind"] == "Q1":
        return f"квантрон@{nm(q['t'])}"
    r = "смято" if q["s"] == 0 else "–".join(nm(a) for a in sorted(span(q)))
    return f"тор@{nm(q['t'])} кольцо {r}"


def sig(Q):
    """Наблюдаемое предъявление: без имён, принадлежности и собственных тактов."""
    return tuple(sorted(ringtxt(q) for q in Q.values()))


def addrs(Q):
    s = set()
    for q in Q.values():
        s |= span(q)
    return "".join(nm(a) for a in sorted(s))


def table(title, H, n_from, n_to):
    fr, ac, born, fail = H
    say(f"\n  {title}")
    for n in range(n_from, n_to + 1):
        if n not in fr:
            break
        Q = fr[n]
        names = sorted(Q, key=lambda k: Q[k]["t"])
        places = "; ".join(f"{k}: {ringtxt(Q[k])}" for k in names)
        ends = {h: [k for k in fs(Q) if k != h and Q[k]["s"] != 0 and Q[k]["t"] + Q[k]["s"] == Q[h]["t"]] for h in fs(Q)}
        cusp = "; ".join(f"касп {h}@{nm(Q[h]['t'])}: конец кольца {','.join(v)}" for h, v in ends.items() if v) or "—"
        belong = ", ".join(f"{g}→{Q[g]['host']}" for g in fs(Q) if Q[g]["host"]) or "—"
        org = ", ".join(f"{k}[след. {nextev(Q[k])}, тактов {Q[k]['nt']}]" for k in names if Q[k]["kind"] == "Qf") or "—"
        say(f"    G{n:+d}  адреса {addrs(Q)} | места: {places}")
        say(f"          именованные каспы (геометрия): {cusp} | принадлежность-сцепка (не предъявлена): {belong}")
        say(f"          собств. организация (не предъявлена): {org}")
        say(f"          предъявление: {' + '.join(sig(Q))}")
        bits = []
        if n in born:
            tags = {t for _, t in born[n]}
            bits.append(f"рождено к этому кадру: {','.join(x for x, _ in born[n])} ({'; '.join(sorted(tags))})")
        a = ac.get(n)
        if a and n < n_to:
            sub = [f"сцепка образуется в G{n:+d}: {','.join(a['formed']) or '—'}", f"2D: {','.join(a['moved']) or '—'}",
                   f"1D: {','.join(a['ev1']) or '—'}", f"ожидание: {','.join(a['waited']) or '—'}",
                   f"каскад: {a['cascade']}"]
            bits.append(f"переход {n:+d}→{n + 1:+d}: " + "; ".join(sub))
        for b in bits:
            say("          акты: " + b)
    if fail:
        say(f"    переход {fail[0]:+d}→{fail[0] + 1:+d}: следующий кадр формально недопустим — {fail[1]}")


def seq(H, a, b):
    return [sig(H[0][n]) for n in range(a, b + 1) if n in H[0]]


def single_state(home, pos, ev):
    """Одиночка Qf на паре {home, home+1}: pos='low' — тор на home, 'high' — на home+1; ev — очередной такт."""
    t, s = (home, +1) if pos == "low" else (home + 1, -1)
    q = qf(t, s, ev)
    return q


def single_pre(home, ev0, back):
    """Состояние одиночки за back кадров, приводящее в G0 к тору на home, кольцу {home, home+1}, такту ev0."""
    for pos in ("low", "high"):
        for ev in ORD:
            Q = {"x": single_state(home, pos, ev)}
            for _ in range(back):
                step(Q, "R0", False)
            if Q["x"]["t"] == home and Q["x"]["s"] == 1 and nextev(Q["x"]) == ev0:
                return single_state(home, pos, ev)
    raise RuntimeError


def outcome(H):
    fr, ac, born, fail = H
    last = fr[max(fr)]
    edges = [f"{g}→{last[g]['host']}" for g in fs(last) if last[g]["host"]]
    if fail:
        return ("× G0" if fail[0] == -1 else f"× {fail[0]:+d}→{fail[0] + 1:+d}") + ": " + fail[1], "fail"
    if edges:
        hd = [k for k in fs(last) if not last[k]["host"] and guests(last, k)][0]
        d = last[hd]["t"] - fr[0][hd]["t"]
        waits = sum(len(a["waited"]) for a in ac.values())
        return f"нить {','.join(edges)}, голова {hd}, ход {'+x' if d > 0 else '−x'}" + (f", ожиданий {waits}" if waits else ""), "thread"
    return "две одиночки без сцепки", "apart"


# =========================================================================
head("E1. Одновременное рождение на соседних адресах B, C: сторона σ и первый такт (все 16 сочетаний)")
E1 = {}
for sS, sH, fS, fH in itertools.product((+1, -1), (+1, -1), ORD, ORD):
    for rule in ("R0", "Rg"):
        H = history({"S": q1(1), "H": q1(2)}, rule, -1, 6, births={0: [("S", sS, fS, "акт"), ("H", sH, fH, "акт")]})
        E1[(sS, sH, fS, fH, rule)] = outcome(H)
for sS, sH, fS, fH in itertools.product((+1, -1), (+1, -1), ORD, ORD):
    say(f"   σ=({sS:+d},{sH:+d}) такты ({fS},{fH}):  R0 — {E1[(sS, sH, fS, fH, 'R0')][0]:44s} Rg — {E1[(sS, sH, fS, fH, 'Rg')][0]}")
cnt = {r: {c: sum(1 for k, v in E1.items() if k[4] == r and v[1] == c) for c in ("thread", "apart", "fail")} for r in ("R0", "Rg")}
say(f"  итог R0: {cnt['R0']};  Rg: {cnt['Rg']}")
check("R0: нить только при общем σ и общем первом такте (4 из 16)",
      sorted(k[:4] for k, v in E1.items() if k[4] == "R0" and v[1] == "thread") == sorted((s, s, f, f) for s in (1, -1) for f in ORD))
check("σ «друг к другу» (+1,−1) недопустимо уже в G0 (кольца совпадают); σ «врозь» (−1,+1) — две одиночки",
      all(E1[(1, -1, a, b, r)][0].startswith("× G0") for a in ORD for b in ORD for r in ("R0", "Rg"))
      and all(E1[(-1, 1, a, b, r)][1] == "apart" for a in ORD for b in ORD for r in ("R0", "Rg")))
check("направление задано σ в G0: (+1,+1) — голова H, ход +x; (−1,−1) — голова S, ход −x",
      all("голова H, ход +x" in E1[(1, 1, f, f, "R0")][0] and "голова S, ход −x" in E1[(-1, -1, f, f, "R0")][0] for f in ORD))
check("Rg: при общем σ и гостевом такте на такт раньше нить тоже возникает (6 из 16) — одновременность ≠ общая фаза",
      cnt["Rg"]["thread"] == 6 and "ожиданий 1" in E1[(1, 1, "2D", "1D", "Rg")][0] and "ожиданий 1" in E1[(-1, -1, "1D", "2D", "Rg")][0])

# =========================================================================
head("E2. Общий порядок и одновременность, но адреса не соседние: B и D")
E2 = {}
for sS, sH in itertools.product((+1, -1), repeat=2):
    for f in ORD:
        E2[(sS, sH, f)] = outcome(history({"S": q1(1), "H": q1(3)}, "R0", -1, 8, births={0: [("S", sS, f, "акт"), ("H", sH, f, "акт")]}))
        say(f"   σ=({sS:+d},{sH:+d}), общий первый такт {f}: {E2[(sS, sH, f)][0]}")
check("общий порядок на адресах B и D не даёт нити ни при каком σ; σ=(+1,−1) — встреча торов в C, кадр формально недопустим",
      all(v[1] != "thread" for v in E2.values()) and all(E2[(1, -1, f)][1] == "fail" for f in ORD))

# =========================================================================
head("E3. Противоположные предыстории родителей при одном и том же зарегистрированном G0 (σ=+1,+1)")
say("  Родительское состояние π∈{0,1} в предъявлении Q1 не видно. Правила первого такта новорождённого:")
say("  Rfix — всегда 2D; Rinh — 2D при π=0, 1D при π=1; Revt — один общий такт e события преобразования.")
rules = {"Rfix": lambda p, e: "2D", "Rinh": lambda p, e: ("2D", "1D")[p], "Revt": lambda p, e: e}
E3 = {}
for rn, rf in rules.items():
    for pS, pH in itertools.product((0, 1), repeat=2):
        for e in (ORD if rn == "Revt" else ("—",)):
            for rule in ("R0", "Rg"):
                ff = (rf(pS, e), rf(pH, e))
                H = history({"S": q1(1), "H": q1(2)}, rule, -1, 5, births={0: [("S", 1, ff[0], "акт"), ("H", 1, ff[1], "акт")]})
                E3[(rn, pS, pH, e, rule)] = (H, ff)
                if rule == "R0" or ff[0] != ff[1]:
                    say(f"   {rn} π=({pS},{pH}) e={e} {rule}: такты {ff} → {outcome(H)[0]}")
g0 = {sig(v[0][0][0]) for v in E3.values()}
check("G−1 и G0 одинаковы при всех правилах и предысториях: зарегистрированный G0 фазы не показывает",
      len({sig(v[0][0][-1]) for v in E3.values()}) == 1 and len(g0) == 1)
check("Rinh, π=(0,1) и (1,0): без реакции следующий кадр формально недопустим (не разрыв)",
      all(E3[("Rinh", a, b, "—", "R0")][0][3] for a, b in ((0, 1), (1, 0))))
check("Rfix и Revt дают нить при любых π: общий первый такт задан общим правилом, а не одновременностью",
      all(outcome(E3[(rn, a, b, e, "R0")][0])[1] == "thread" for rn in ("Rfix", "Revt") for a in (0, 1) for b in (0, 1)
          for e in (ORD if rn == "Revt" else ("—",))))
check("Rinh, π=(1,0) (гость опаздывает): недопустим и при ожидании Rg", E3[("Rinh", 1, 0, "—", "Rg")][0][3] is not None)
check("Rinh, π=(0,1) с ожиданием Rg: G0…G5 совпадают с общим первым тактом 1D — ожидание не предъявлено",
      seq(E3[("Rinh", 0, 1, "—", "Rg")][0], 0, 5) == seq(E3[("Revt", 0, 0, "1D", "R0")][0], 0, 5))

# =========================================================================
head("E4. Две истории одной пары: A (общий акт), B∥ (два независимых акта), C (рождение к существующей одиночке)")
say("  B с предкадром из двух свободных одиночек: в-фазные одиночки на перекрывающихся парах (4 состояния)")
bpre = {}
for pos, ev in itertools.product(("low", "high"), ORD):
    H = history({"S": single_state(1, pos, ev), "H": single_state(2, pos, ev)}, "R0", -2, 2)
    bpre[(pos, ev)] = (H[1][-2]["formed"], outcome(H)[0])
    say(f"   положение {pos:4s}, очередной такт {ev}: сцепка в первом кадре совместного присутствия {H[1][-2]['formed']} → {outcome(H)[0]}")
check("две в-фазные одиночки не бывают свободными в одном кадре: сцепка в первом же кадре (нижнее положение S→H, +x; верхнее H→S, −x)",
      all(bpre[("low", e)][0] == ["S→H"] and "+x" in bpre[("low", e)][1] for e in ORD)
      and all(bpre[("high", e)][0] == ["H→S"] and "−x" in bpre[("high", e)][1] for e in ORD))
hist = {}
for f, tag in (("1D", "11"), ("2D", "00")):
    hist["A" + tag] = history({"S": q1(1), "H": q1(2)}, "R0", -1, 4, births={0: [("S", 1, f, "1 общий акт"), ("H", 1, f, "1 общий акт")]})
    hist["B∥" + tag] = history({"S": q1(1), "H": q1(2)}, "R0", -1, 4, births={0: [("S", 1, f, "акт S"), ("H", 1, f, "акт H")]})
for key, hev, sev in (("C", "1D", "2D"), ("C*", "1D", "1D"), ("Cin", "2D", "2D"), ("Cl", "2D", "1D")):
    hist[key] = history({"S": q1(1), "H": single_pre(2, hev, 2)}, "Rg", -2, 4, births={0: [("S", 1, sev, "акт S")]})
table("A11 — оба Q1 преобразуются одним актом, σ=+1, первый такт 1D", hist["A11"], -1, 2)
table("B∥11 — два независимых акта в одном кадре, совпавшие σ=+1 и такт 1D", hist["B∥11"], -1, 2)
table("C — одиночка H давно качается на C–D; S рождается в G0 с тактом 2D (на такт раньше) и ждёт", hist["C"], -1, 2)
table("C* — то же, но первый такт S — 1D", hist["C*"], -1, 2)
say("\n  Классы по наблюдаемому предъявлению G0…G4 (без имён, принадлежности и тактов):")
classes = {}
for k in ("A00", "B∥00", "Cin", "A11", "B∥11", "C", "C*"):
    classes.setdefault(tuple(seq(hist[k], 0, 4)), []).append(k)
for i, ks in enumerate(classes.values()):
    say(f"   класс {i + 1}: {ks}")
for k in ("A11", "B∥11", "C", "C*", "Cin", "Cl"):
    say(f"   {k:5s}: G−1 = {' + '.join(sig(hist[k][0][-1]))};  итог: {outcome(hist[k])[0]}")
check("G0…G4 совпадают у A00, B∥00, Cin и у A11, B∥11, C, C* (два класса — по первому такту)",
      sorted(map(sorted, classes.values())) == [["A00", "B∥00", "Cin"], ["A11", "B∥11", "C", "C*"]])
check("минимальная пара 1: A и B∥ совпадают во всех кадрах G−1…G4, различается только число актов (1 / 2)",
      seq(hist["A11"], -1, 4) == seq(hist["B∥11"], -1, 4) and seq(hist["A00"], -1, 4) == seq(hist["B∥00"], -1, 4))
check("различающий предкадр есть только у C: G−1 = квантрон + уже предъявленный Qf (у A/B∥ — два квантрона)",
      sig(hist["C"][0][-1]) != sig(hist["A11"][0][-1]) and sig(hist["Cin"][0][-1]) != sig(hist["A00"][0][-1]))
check("минимальная пара 2: C (ожидание новорождённого) и C* (первый такт 1D) совпадают во всех кадрах G−2…G4",
      seq(hist["C"], -2, 4) == seq(hist["C*"], -2, 4) and hist["C"][1][0]["waited"] == ["S"] and hist["C"][1][0]["cascade"] == 0)
check("Cl (новорождённый гость опаздывает): следующий кадр формально недопустим, нити нет", hist["Cl"][3] is not None)

# =========================================================================
head("E5. Третье звено — только контроль распространения")
T3 = {}
T3["A3"] = history({"P": q1(0), "S": q1(1), "H": q1(2)}, "R0", -1, 5, births={0: [(x, 1, "1D", "1 общий акт") for x in "PSH"]})
T3["C3"] = history({"P": q1(0), "S": q1(1), "H": q1(2)}, "Rg", -1, 5,
                   births={0: [("S", 1, "1D", "акт"), ("H", 1, "1D", "акт")], 1: [("P", 1, "2D", "акт P")]})
T3["C3e"] = history({"P": q1(0), "S": q1(1), "H": q1(2)}, "Rg", -1, 5,
                    births={0: [("S", 1, "1D", "акт"), ("H", 1, "1D", "акт"), ("P", 1, "2D", "акт P")]})
T3["C3c"] = history({"P": q1(0), "S": q1(1), "H": single_pre(2, "1D", 2)}, "Rg", -2, 5,
                    births={0: [("S", 1, "2D", "акт S"), ("P", 1, "2D", "акт P")]})
T3["C3l"] = history({"P": q1(0), "S": q1(1), "H": q1(2)}, "Rg", -1, 5,
                    births={0: [("S", 1, "2D", "акт"), ("H", 1, "2D", "акт")], 1: [("P", 1, "2D", "акт P")]})
desc = {"A3": "три Q1 одним актом, такт 1D", "C3": "пара в G0 (1D), P рождается в G1 в такт (2D)",
        "C3e": "пара в G0 (1D), P в G0 с 2D — на такт раньше", "C3c": "H давно качается; S и P рождаются в G0 с 2D раньше H",
        "C3l": "пара в G0 (2D), P рождается в G1 — S уже ушёл"}
for k, H in T3.items():
    fr, ac, born, fail = H
    lat = {n: len(a["formed"]) for n, a in ac.items() if a["formed"]}
    wt = {n: a["waited"] for n, a in ac.items() if a["waited"]}
    cas = sum(a["cascade"] for a in ac.values())
    rd = " → ".join(addrs(fr[n]) for n in range(0, 5) if n in fr)
    say(f"   {k:4s} ({desc[k]}): адреса G0…G4 {rd}; сцепки по кадрам {lat}; ожидания {wt}; каскад {cas}; {outcome(H)[0]}")
check("A3 и C3 совпадают с G1; в G0 у C3 предъявлен квантрон P — это снова предкадр третьего звена; сцепки 2 в G0 против 1+1",
      seq(T3["A3"], 1, 5) == seq(T3["C3"], 1, 5) and sig(T3["A3"][0][0]) != sig(T3["C3"][0][0])
      and {n: len(a["formed"]) for n, a in T3["A3"][1].items() if a["formed"]} == {0: 2}
      and {n: len(a["formed"]) for n, a in T3["C3"][1].items() if a["formed"]} == {0: 1, 1: 1})
check("распространение A3: адреса 4→3→4 (ABCD → BCD → BCDE → CDE), одно продвижение на два кадра",
      [addrs(T3["A3"][0][n]) for n in range(0, 5)] == ["ABCD", "ABCD", "BCD", "BCDE", "CDE"])
check("C3e: одно локальное ожидание без каскада, все кадры G−1…G5 как у A3 (ожидание не предъявлено)",
      sum(a["cascade"] for a in T3["C3e"][1].values()) == 0 and seq(T3["C3e"], -1, 5) == seq(T3["A3"], -1, 5))
check("C3c: два ранних новорождённых за одной головой — ожидание P вызвано ожиданием S (каскад 1): нелокально",
      sum(a["cascade"] for a in T3["C3c"][1].values()) == 1)
check("C3l: P рождается за ушедшим хвостом — третье звено не сцеплено", "P→" not in outcome(T3["C3l"])[0])

# =========================================================================
head("E6. Контрольные истории с удалённым соседом (то, что могло бы разделить минимальные пары)")
lone = {}
for f in ORD:
    H = history({"S": q1(1)}, "R0", -1, 4, births={0: [("S", 1, f, "акт S")]})
    first = min(n for n, a in H[1].items() if a["moved"])
    lone[f] = first
    say(f"   одиночное рождение, первый такт {f}: первое перепредъявление тора на переходе {first:+d}→{first + 1:+d} "
        f"(задержка {first} кадр.); G0 = {' + '.join(sig(H[0][0]))}")
check("одиночное рождение фиксирует первый такт задержкой первого перепредъявления: 0 (2D) или 1 кадр (1D)",
      lone == {"2D": 0, "1D": 1})
lives = []
for pos, ev in itertools.product(("low", "high"), ORD):
    H = history({"x": single_state(1, pos, ev), "Q": q1(2)}, "R0", 0, 6)
    lives.append(len(H[0]) if H[3] is None or H[3][0] >= 0 else 0)
say(f"   одиночка на паре B–C рядом с квантроном в C: допустимых кадров подряд по 4 состояниям: {lives}")
check("старая одиночка не может иметь кольцо через ячейку родителя (≤2 кадра): в C новорождённый — всегда хвост (гость)",
      max(lives) <= 2)

# =========================================================================
head("E7. Собственные такты против числа родительских кадров")
Along = history({"S": q1(1), "H": q1(2)}, "R0", -4, 4, births={0: [("S", 1, "1D", "акт"), ("H", 1, "1D", "акт")]})
say(f"   A11 с 1 и с 4 родительскими кадрами: G0…G4 одинаковы — {seq(Along, 0, 4) == seq(hist['A11'], 0, 4)}")
ntA = {k: hist["A11"][0][2][k]["nt"] for k in "SH"}
ntC = {k: hist["C"][0][2][k]["nt"] for k in "SH"}
say(f"   собственных тактов к G2: A11 {ntA}; C {ntC}; предъявление G0…G4 одинаково — {seq(hist['C'], 0, 4) == seq(hist['A11'], 0, 4)}")
check("число родительских кадров не входит в предъявление нити; счёт тактов звеньев (A: 2,2; C: 1 у S и 4 у H) не предъявлен — C из него не выводится",
      seq(Along, 0, 4) == seq(hist["A11"], 0, 4) and ntA == {"S": 2, "H": 2} and ntC == {"S": 1, "H": 4}
      and seq(hist["C"], 0, 4) == seq(hist["A11"], 0, 4))

head("Итог проверок")
say(f"  пройдено {sum(ok_all)} из {len(ok_all)}")
