#!/usr/bin/env python3
"""DS-C14 · Claude_A · 27.12.2026 · проверочный адресный расчёт к DS-C14 / RESULT.

Возникновение общей фазы двухтактного порядка («принцип виброхода») при образовании сцепки.
Та же адресная модель, что в DS-C13: ячейки — целые адреса A=0, B=1, C=2, …; у каждого Qf тор на одном
адресе; своё кольцо каноническое на {t, t+s} (s = ±1 — сторона) или смятое (s = 0, только {t}).
Сцепка g→h: кольцо гостя g проходит касп хозяина h (дальний конец кольца g на адресе тора h);
у хозяина в каспе не больше одного чужого кольца, у гостя не больше одного хозяина (прямая нить).

Собственный порядок Qf — циклическая последовательность тактов (по одному слоту на общий кадр):
  P=2: (2D, 1D) — двухтактный порядок DS-C13; P=4: (2D, —, 1D, —); P=3: (2D, 1D, —).
Фаза — номер текущего слота. «Очередной такт» — событие текущего слота.
Событие 2D: тор перепроявляется на дальнем адресе своего кольца; свободное кольцо остаётся на своей
окружности, если она не совпадает с чужой, иначе сминается; кольцо гостя всегда проходит оба каспа.
Событие 1D: смятое свободное кольцо принимает единственную допустимую каноническую форму; у зажатого — пусто.
Q3 не участвует. Сил, скоростей, упругости, памяти места нет. Сближение не моделируется: момент
возможного контакта задан условно.

Камеры (способ образования сцепки и реакции на несовместимый такт) — все условные [Г]:
  A    — отбор: сцепка образуется, только если очередные такты гостя и хозяина совпадают;
  Bg   — сцепка образуется всегда; такт гостя, который нельзя предъявить вместе с тактом хозяина, ждёт;
  Bg+  — как Bg, и только что образованная сцепка не возникает, если первый же такт хозяина её не держит;
  Bh   — сцепка образуется всегда; ждёт такт хозяина;
  Bgh  — ждёт любой из двух (совместная допустимость пары);
  C    — сцепка образуется всегда, никто не ждёт: несовместимый следующий кадр формально недопустим.
«Ожидание» — такт не исполняется в этом кадре, собственный порядок не продвигается (пауза, не сброс).
«Каскад» — ожидание, вызванное ожиданием другого звена в том же кадре (передача внутри одного кадра).
Запуск: python3 -I DS-C14_CLAUDE_A_CHECK.py   (только стандартная библиотека). Детерминирован.
"""
import itertools

ok_all = []
LET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
ORD = {2: ("2D", "1D"), 3: ("2D", "1D", None), 4: ("2D", None, "1D", None)}
CAMS = ("A", "Bg", "Bg+", "Bh", "Bgh", "C")
DEF_G = {"Bg", "Bg+", "Bgh"}
DEF_H = {"Bh", "Bgh"}


def say(*a):
    print(*a, flush=True)


def head(s):
    say("\n" + "=" * 78 + "\n" + s + "\n" + "=" * 78)


def check(name, cond):
    ok_all.append(bool(cond))
    say(("  [OK] " if cond else "  [FAIL] ") + name)


def nm(a):
    if a < 0:
        return f"A−{-a}"                 # адреса левее A: A−1, A−2, …
    return LET[a] if a < len(LET) else f"#{a}"


# ---------------------------------------------------------------- состояние
def qf(t, s, P=2, ptr=0):
    return dict(t=t, s=s, order=ORD[P], ptr=ptr, host=None)


def span(q):
    return frozenset({q["t"]}) if q["s"] == 0 else frozenset({q["t"], q["t"] + q["s"]})


def nextev(q):
    return q["order"][q["ptr"]]


def guests(Q, h):
    return [g for g in Q if Q[g]["host"] == h]


def ring_free_of_coincidence(Q, k):
    if Q[k]["s"] == 0:
        return True
    sk = span(Q[k])
    return all(span(Q[j]) != sk for j in Q if j != k and Q[j]["s"] != 0)


def admissible(Q):
    ts = [Q[k]["t"] for k in Q]
    if len(set(ts)) != len(ts):
        return False, "два тора в одной ячейке"
    for g in Q:
        h = Q[g]["host"]
        if h is not None:
            d = Q[h]["t"] - Q[g]["t"]
            if abs(d) != 1 or Q[g]["s"] != d:
                return False, f"кольцо {g} не проходит касп тора {h}"
    for k in Q:
        if len(guests(Q, k)) > 1:
            return False, f"в каспе {k} два чужих кольца"
    for a, b in itertools.combinations([k for k in Q if Q[k]["s"] != 0], 2):
        if span(Q[a]) == span(Q[b]):
            return False, f"кольцо {a} совпадает с кольцом {b}"
    return True, ""


def contacts(Q):
    """Касание: дальний конец канонического кольца свободного g на адресе тора h."""
    out = []
    for g in Q:
        q = Q[g]
        if q["host"] is not None or q["s"] == 0:
            continue
        for h in Q:
            if h != g and Q[h]["t"] == q["t"] + q["s"] and not guests(Q, h) and Q[h]["host"] != g:
                out.append((g, h))
    return out


def show(Q):
    parts = []
    for k in Q:
        q = Q[k]
        sp = "смято " + nm(q["t"]) if q["s"] == 0 else "–".join(nm(a) for a in sorted(span(q)))
        rel = f"→{q['host']}" if q["host"] else ""
        parts.append(f"{k}{rel}:{nm(q['t'])}({sp})[{nextev(q) or '—'}]")
    return " ".join(parts)


def step(W, cam, allow_contact=True):
    """Один общий кадр. Возвращает (запись, допустим, причина)."""
    Q, age = W["Q"], W["age"]
    rec = dict(formed=[], refused=[], dissolved=[], waited=[], cascade=0)
    if allow_contact:
        for g, h in contacts(Q):
            if cam == "A" and nextev(Q[g]) != nextev(Q[h]):
                rec["refused"].append((g, h))
                continue
            Q[g]["host"] = h
            age[(g, h)] = 0
            rec["formed"].append((g, h))
    ev = {k: nextev(Q[k]) for k in Q}
    mov, wait, cause = {}, set(), {}
    for k in Q:
        if ev[k] == "2D":
            q = Q[k]
            if q["s"] == 0:
                if cam in DEF_G | DEF_H:
                    wait.add(k)
                continue
            mov[k] = q["t"] + q["s"]
    changed = True
    while changed and cam in DEF_G | DEF_H:
        changed = False
        for g in list(Q):
            h = Q[g]["host"]
            if h is None:
                continue
            gm, hm = g in mov, h in mov
            if gm and not hm and cam in DEF_G:
                del mov[g]; wait.add(g); cause[g] = h; changed = True
            elif hm and not gm:
                if cam in DEF_H:
                    del mov[h]; wait.add(h); cause[h] = g; changed = True
                elif cam == "Bg+" and age.get((g, h)) == 0:
                    Q[g]["host"] = None; age.pop((g, h)); rec["dissolved"].append((g, h)); changed = True
    rec["cascade"] = sum(1 for k, c in cause.items() if c in wait)
    old = {k: dict(Q[k]) for k in Q}
    for k, tg in mov.items():
        Q[k]["t"] = tg
    for g in Q:
        h = Q[g]["host"]
        if h is not None:
            Q[g]["s"] = Q[h]["t"] - Q[g]["t"]
    for k in Q:
        if Q[k]["host"] is None and k in mov:
            o = old[k]
            Q[k]["s"] = -o["s"]                       # та же окружность
            if not ring_free_of_coincidence(Q, k):
                Q[k]["s"] = 0                         # смято
    for k in Q:
        if ev[k] == "1D" and Q[k]["host"] is None and Q[k]["s"] == 0:
            opts = []
            for sg in (+1, -1):
                Q[k]["s"] = sg
                if ring_free_of_coincidence(Q, k):
                    opts.append(sg)
            Q[k]["s"] = opts[0] if len(opts) == 1 else 0
            if not opts and cam in DEF_G | DEF_H:
                wait.add(k)
    for k in Q:
        if k not in wait:
            Q[k]["ptr"] = (Q[k]["ptr"] + 1) % len(Q[k]["order"])
    for key in list(age):
        age[key] += 1
    rec["waited"] = sorted(wait)
    ok, why = admissible(Q)
    return rec, ok, why


def run(Q, cam, nframes, n0=0, allow_from=0, add=None, verbose=False):
    """add: {кадр: (имя, состояние)} — появление нового Qf в этом кадре (до проверки касаний)."""
    W = dict(Q={k: dict(v) for k, v in Q.items()}, age={})
    for g in W["Q"]:
        if W["Q"][g]["host"] is not None:
            W["age"][(g, W["Q"][g]["host"])] = 99
    frames, log = [(n0, {k: dict(v) for k, v in W["Q"].items()})], []
    for n in range(n0, n0 + nframes):
        if add and n in add:
            name, st = add[n]
            W["Q"][name] = dict(st)
            frames[-1] = (n, {k: dict(v) for k, v in W["Q"].items()})
        before = show(W["Q"])
        rec, ok, why = step(W, cam, allow_contact=(n >= allow_from))
        log.append((n, rec, ok, why))
        if verbose:
            extra = []
            if rec["formed"]:
                extra.append("сцепка " + ",".join(f"{g}→{h}" for g, h in rec["formed"]))
            if rec["refused"]:
                extra.append("не образована (такты разные) " + ",".join(f"{g}→{h}" for g, h in rec["refused"]))
            if rec["dissolved"]:
                extra.append("не состоялась " + ",".join(f"{g}→{h}" for g, h in rec["dissolved"]))
            if rec["waited"]:
                extra.append("ждёт " + ",".join(rec["waited"]) + (f" (каскад {rec['cascade']})" if rec["cascade"] else ""))
            say(f"     n={n}: {before}" + (f"  · {'; '.join(extra)}" if extra else ""))
            if not ok:
                say(f"     n={n}→{n+1}: следующий кадр формально недопустим: {why}")
        if not ok:
            return frames, log, (n, why)
        frames.append((n + 1, {k: dict(v) for k, v in W["Q"].items()}))
    if verbose:
        say(f"     n={n0 + nframes}: {show(W['Q'])}")
    return frames, log, None


def summary(frames, log, fail):
    Q = frames[-1][1]
    edges = sorted((g, Q[g]["host"]) for g in Q if Q[g]["host"])
    waits = [(n, k) for n, r, _, _ in log for k in r["waited"]]
    casc = max([r["cascade"] for _, r, _, _ in log] or [0])
    dis = [(n, e) for n, r, _, _ in log for e in r["dissolved"]]
    connected = set(x for e in edges for x in e)
    coh = len({(Q[k]["order"], Q[k]["ptr"]) for k in connected}) <= 1 if connected else None
    heads = [k for k in connected if Q[k]["host"] is None]
    direction = None
    if heads:
        hq = Q[heads[0]]
        g0 = guests(Q, heads[0])
        direction = (hq["t"] - Q[g0[0]]["t"]) if g0 else None
    shift = {k: frames[-1][1][k]["t"] - frames[0][1][k]["t"] for k in frames[0][1] if k in Q}
    return dict(fail=fail, edges=edges, waits=waits, cascade=casc, dissolved=dis, coherent=coh,
                head=heads[0] if heads else None, direction=direction, shift=shift)


def fmt(sm):
    if sm["fail"]:
        return f"следующий кадр n={sm['fail'][0]}→{sm['fail'][0]+1} формально недопустим: {sm['fail'][1]}"
    s = []
    if sm["edges"]:
        s.append("сцепки " + ",".join(f"{g}→{h}" for g, h in sm["edges"]))
        s.append(f"фаза общая: {'да' if sm['coherent'] else 'нет'}")
        s.append(f"голова {sm['head']}, ход {'+x' if sm['direction'] == 1 else '−x' if sm['direction'] == -1 else '?'}")
    else:
        s.append("сцепки нет")
    s.append("сдвиги " + ",".join(f"{k}{v:+d}" for k, v in sm["shift"].items()))
    s.append("ожидания " + (",".join(f"{k}@{n}" for n, k in sm["waits"]) if sm["waits"] else "нет"))
    if sm["cascade"]:
        s.append(f"КАСКАД {sm['cascade']}")
    if sm["dissolved"]:
        s.append("не состоялись " + ",".join(f"{g}→{h}@{n}" for n, (g, h) in sm["dissolved"]))
    return "; ".join(s)


def ptr_for(ev, P=2):
    return ORD[P].index(ev)


# =========================================================================
head("D0. Кадр контакта двух ещё не сцепленных Qf: предъявление вынуждено")
say("  S (будущий гость) — тор на B, кольцо вперёд B–C, дальний конец кольца в C; H — тор на C.")
opts = []
for sH in (+1, -1):
    Q = {"S": qf(1, +1), "H": qf(2, sH)}
    ok, why = admissible(Q)
    opts.append((sH, ok, why))
    say(f"  кольцо H {'вперёд C–D' if sH > 0 else 'назад B–C'}: допустимо {ok} {why}")
check("в кадре контакта предъявление единственно: S на B с кольцом B–C, H на C с кольцом C–D",
      [o[0] for o in opts if o[1]] == [+1])
say("  Значит, все четыре сочетания тактов имеют одно и то же внешнее предъявление кадра контакта.")

# =========================================================================
head("D1. Кадры до контакта: собственное качание каждого Qf (Г-ЧЕР DS-C13), сочетания 00, 01, 10, 11")
say("  Код сочетания: первая цифра — S, вторая — H; 0 — очередной такт 2D, 1 — очередной такт 1D.")
say("  Позиция одиночки: «низ» — тор на левом адресе своей пары, кольцо вперёд; «верх» — тор справа, кольцо назад.")


def own_history(home, ev0, back=4):
    """Состояния одиночки в кадрах −back…0 при заданном положении «низ» и очередном такте в кадре 0."""
    for p0 in (0, 1):
        for t0, s0 in ((home, +1), (home + 1, -1)):
            W = dict(Q={"x": qf(t0, s0, ptr=p0)}, age={})
            hist = [dict(W["Q"]["x"])]
            for _ in range(back):
                step(W, "C", allow_contact=False)
                hist.append(dict(W["Q"]["x"]))
            fin = hist[-1]
            if fin["t"] == home and fin["s"] == +1 and nextev(fin) == ev0:
                return hist
    raise RuntimeError


COMBOS = {"00": ("2D", "2D"), "01": ("2D", "1D"), "10": ("1D", "2D"), "11": ("1D", "1D")}
before = {}
for code, (eS, eH) in COMBOS.items():
    hS, hH = own_history(1, eS), own_history(2, eH)
    rows = []
    for i in range(5):
        Q = {"S": dict(hS[i]), "H": dict(hH[i])}
        ok, why = admissible(Q)
        inc = contacts(Q)
        st = "недопустимо (" + why + ")" if not ok else ("касание " + ",".join(f"{g}→{h}" for g, h in inc) if inc else "раздельно")
        rows.append((i - 4, show(Q), st))
    before[code] = rows
    say(f"\n  {code}:")
    for n, s, st in rows:
        say(f"     n={n:+d}: {s}  · {st}")
co = {}
for code in COMBOS:
    sts = [r[2] for r in before[code]]
    co[code] = sts
check("00 и 11: одиночки качаются в такт и в каждом кадре касаются (попеременно S→H и H→S), без недопустимых кадров",
      all(not s.startswith("недоп") and s.startswith("касание") for s in co["00"] + co["11"]))
check("01: за кадр до контакта раздельно, а тремя кадрами раньше два тора в C; 10: уже за кадр до контакта два тора в C",
      co["01"][3] == "раздельно" and co["01"][1].startswith("недоп") and co["10"][3].startswith("недоп"))

say("\n  Соседство без сцепки: две одиночки с парами адресов {B,C} и {C,D} (общая ячейка C), все начальные")
say("  положения и фазы, 8 кадров, сцепки не образуются:")
surv = []
for pS, pH in itertools.product((0, 1), repeat=2):
    for (tS, sS), (tH, sH) in itertools.product(((1, +1), (2, -1)), ((2, +1), (3, -1))):
        W = dict(Q={"S": qf(tS, sS, ptr=pS), "H": qf(tH, sH, ptr=pH)}, age={})
        ok0, _ = admissible(W["Q"])
        good = ok0
        for _ in range(8):
            if not good:
                break
            _, good, _ = step(W, "C", allow_contact=False)
        ph = lambda t, s, p, home: (0 if t == home else 2) + (1 if p == 0 else 0)  # место в 4-кадровом цикле качания
        if good:
            surv.append((ph(tS, sS, pS, 1), ph(tH, sH, pH, 2)))
say(f"  выживают {len(surv)} из 16 начальных условий; их фазы качания (S, H) в цикле 4 кадров: {sorted(set(surv))}")
check("без сцепки соседи с общей ячейкой выживают только при одинаковой фазе качания", all(a == b for a, b in surv) and surv)

# =========================================================================
head("D2. После контакта: шесть камер × четыре сочетания тактов (кадры 0…10)")
pair_res = {}
for code, (eS, eH) in COMBOS.items():
    for cam in CAMS:
        Q = {"S": qf(1, +1, ptr=ptr_for(eS)), "H": qf(2, +1, ptr=ptr_for(eH))}
        fr, lg, fail = run(Q, cam, 10)
        sm = summary(fr, lg, fail)
        pair_res[(code, cam)] = (sm, fr, lg)
    say(f"\n  {code}:")
    for cam in CAMS:
        say(f"    {cam:4s}: {fmt(pair_res[(code, cam)][0])}")


def R(code, cam):
    return pair_res[(code, cam)][0]


check("00 и 11: во всех камерах сцепка S→H, общая фаза, ход +x на 5 адресов за 10 кадров, без ожиданий",
      all(R(c, k)["fail"] is None and R(c, k)["edges"] == [("S", "H")] and R(c, k)["coherent"] and R(c, k)["direction"] == 1
          and not R(c, k)["waits"] for c in ("00", "11") for k in CAMS)
      and R("00", "A")["shift"]["H"] == 5)
check("01 (гость S опережает): Bg, Bg+, Bgh — S ждёт один такт, затем общая фаза и ход +x; A, Bh, C — недопустимо на 0→1",
      all(R("01", k)["fail"] is None and R("01", k)["waits"] == [(0, "S")] and R("01", k)["coherent"]
          and R("01", k)["direction"] == 1 and R("01", k)["cascade"] == 0 for k in ("Bg", "Bg+", "Bgh"))
      and all(R("01", k)["fail"] is not None and R("01", k)["fail"][0] == 0 for k in ("A", "Bh", "C")))
check("10 (хозяин H опережает): Bh, Bgh — ждёт H, ход +x; Bg+ — сцепка S→H не состоялась, затем сцепка H→S и ход −x "
      "с головой S; A — недопустимо на 2→3; Bg, C — недопустимо на 0→1",
      all(R("10", k)["fail"] is None and R("10", k)["waits"] == [(0, "H")] and R("10", k)["direction"] == 1
          for k in ("Bh", "Bgh"))
      and R("10", "Bg+")["fail"] is None and R("10", "Bg+")["edges"] == [("H", "S")] and R("10", "Bg+")["head"] == "S"
      and R("10", "Bg+")["direction"] == -1 and R("10", "Bg+")["coherent"]
      and R("10", "A")["fail"][0] == 2 and R("10", "Bg")["fail"][0] == 0 and R("10", "C")["fail"][0] == 0)

say("\n  Подробно: 01 в камере Bg и 10 в камере Bg+")
for code, cam in (("01", "Bg"), ("10", "Bg+")):
    eS, eH = COMBOS[code]
    say(f"   {code}, {cam}:")
    run({"S": qf(1, +1, ptr=ptr_for(eS)), "H": qf(2, +1, ptr=ptr_for(eH))}, cam, 8, verbose=True)

# =========================================================================
head("D3. Запись до/после, отличающая отбор (A) от согласования (B): длительности стоянки торов")
say("  Для каждого звена — кадры, в которые его тор перепроявился, и число кадров подряд на одном адресе")
say("  (N — повторы предъявления тора). До контакта — собственное качание, после — камера.")


def stays(code, cam):
    eS, eH = COMBOS[code]
    hS, hH = own_history(1, eS), own_history(2, eH)
    sm, fr, lg = pair_res[(code, cam)]
    out = {}
    for k, hist in (("S", hS), ("H", hH)):
        seq = [h["t"] for h in hist[:-1]] + [f[1][k]["t"] for f in fr]
        moves = [i - 4 for i in range(1, len(seq)) if seq[i] != seq[i - 1]]
        runs, cur = [], 1
        for i in range(1, len(seq)):
            if seq[i] == seq[i - 1]:
                cur += 1
            else:
                runs.append(cur); cur = 1
        out[k] = (moves, runs[1:])                 # первую неполную стоянку не считаем
    return out


rec_rows = {}
for code, cam in (("00", "A"), ("11", "A"), ("01", "Bg"), ("01", "Bgh"), ("10", "Bh"), ("10", "Bgh"), ("10", "Bg+")):
    st = stays(code, cam)
    rec_rows[(code, cam)] = st
    say(f"  {code}, {cam}: " + "; ".join(f"{k}: переходы {m}, стоянки {r}" for k, (m, r) in st.items()))
check("при отборе (00, 11) все полные стоянки обоих торов равны 2 кадрам и до, и после контакта",
      all(all(x == 2 for x in rec_rows[(c, "A")][k][1]) for c in ("00", "11") for k in "SH"))
check("при согласовании ожидающее звено показывает одну стоянку в 3 кадра: S в 01 (Bg, Bgh), H в 10 (Bh, Bgh)",
      all(rec_rows[("01", c)]["S"][1].count(3) == 1 and 3 not in rec_rows[("01", c)]["H"][1] for c in ("Bg", "Bgh"))
      and all(rec_rows[("10", c)]["H"][1].count(3) == 1 and 3 not in rec_rows[("10", c)]["S"][1] for c in ("Bh", "Bgh")))

# =========================================================================
head("D4. Третье звено N к уже согласованной паре (S→H, ход +x), независимая фаза N")
say("  Пара в общей фазе с кадра 0. N появляется в кадре 2 (у пары очередной такт 2D) или 3 (такт 1D):")
say("  с хвоста — тор N на адрес позади S, кольцо вперёд в касп S; с головы — тор N на адрес впереди H.")


def pair0():
    Q = {"S": qf(1, +1), "H": qf(2, +1)}
    Q["S"]["host"] = "H"
    return Q


third = {}
for where in ("хвост", "голова"):
    for napp in (2, 3):
        for eN in ("2D", "1D"):
            for cam in CAMS:
                fr, lg, fail = run(pair0(), "C", napp)            # согласованная пара до появления N
                Qa = fr[-1][1]
                if where == "хвост":
                    st = qf(Qa["S"]["t"] - 1, +1, ptr=ptr_for(eN))
                else:
                    st = qf(Qa["H"]["t"] + 1, +1, ptr=ptr_for(eN))
                fr2, lg2, fail2 = run(Qa, cam, 10, n0=napp, add={napp: ("N", st)})
                third[(where, napp, eN, cam)] = summary(fr2, lg2, fail2)
            pe = "2D" if napp == 2 else "1D"
            rel = "в такт" if eN == pe else ("N опережает" if eN == "2D" else "N запаздывает")
            say(f"\n  {where}, кадр {napp} (у пары {pe}), у N {eN} — {rel}:")
            for cam in CAMS:
                say(f"    {cam:4s}: {fmt(third[(where, napp, eN, cam)])}")


def T(w, n, e, c):
    return third[(w, n, e, c)]


inphase = [("хвост", 2, "2D"), ("хвост", 3, "1D"), ("голова", 2, "2D"), ("голова", 3, "1D")]
check("N в такт с парой: во всех камерах нить из трёх с общей фазой, без ожиданий",
      all(T(w, n, e, c)["fail"] is None and len(T(w, n, e, c)["edges"]) == 2 and T(w, n, e, c)["coherent"]
          and not T(w, n, e, c)["waits"] for (w, n, e) in inphase for c in CAMS))
check("хвост, N опережает (кадр 3, такт N 2D): Bg, Bg+, Bgh — N ждёт один такт без каскада, затем общая фаза; A, Bh, C — недопустимо",
      all(T("хвост", 3, "2D", c)["fail"] is None and T("хвост", 3, "2D", c)["coherent"] and T("хвост", 3, "2D", c)["cascade"] == 0
          and [k for _, k in T("хвост", 3, "2D", c)["waits"]] == ["N"] for c in ("Bg", "Bg+", "Bgh"))
      and all(T("хвост", 3, "2D", c)["fail"] is not None for c in ("A", "Bh", "C")))
check("хвост, N запаздывает (кадр 2, такт N 1D): A и Bg+ — N остаётся одиночкой без нарушений; Bh, Bgh — согласование "
      "только каскадом; Bg, C — недопустимо",
      all(T("хвост", 2, "1D", c)["fail"] is None and ("N", "S") not in T("хвост", 2, "1D", c)["edges"] for c in ("A", "Bg+"))
      and all(T("хвост", 2, "1D", c)["fail"] is None and T("хвост", 2, "1D", c)["cascade"] >= 1 for c in ("Bh", "Bgh"))
      and all(T("хвост", 2, "1D", c)["fail"] is not None for c in ("Bg", "C")))
check("голова, N запаздывает (кадр 2, такт N 1D): Bg, Bg+, Bgh — согласование только каскадом; A, Bh, C — недопустимо",
      all(T("голова", 2, "1D", c)["fail"] is None and T("голова", 2, "1D", c)["cascade"] >= 1 for c in ("Bg", "Bg+", "Bgh"))
      and all(T("голова", 2, "1D", c)["fail"] is not None for c in ("A", "Bh", "C")))
check("голова, N опережает (кадр 3, такт N 2D): во всех камерах следующий кадр рано или поздно формально недопустим",
      all(T("голова", 3, "2D", c)["fail"] is not None for c in CAMS))

say("\n  Подробно: хвост, N опережает, камера Bg; голова, N запаздывает, камера Bg")
fr, lg, fail = run(pair0(), "C", 3)
run(fr[-1][1], "Bg", 6, n0=3, add={3: ("N", qf(fr[-1][1]["S"]["t"] - 1, +1, ptr=0))}, verbose=True)
fr, lg, fail = run(pair0(), "C", 2)
run(fr[-1][1], "Bg", 6, n0=2, add={2: ("N", qf(fr[-1][1]["H"]["t"] + 1, +1, ptr=1))}, verbose=True)

# =========================================================================
head("D5. Длительность двухтактного порядка не задаётся числом тактов: P = 2 и P = 4 (оба двухтактные)")
cases = [("пара P=2, N с хвоста P=4 (медленнее)", 2, 4), ("пара P=4, N с хвоста P=2 (быстрее)", 4, 2)]
dur = {}
for label, Pp, Pn in cases:
    for cam in ("A", "Bg", "Bg+", "Bgh", "C"):
        Q = {"S": qf(1, +1, P=Pp), "H": qf(2, +1, P=Pp)}
        Q["S"]["host"] = "H"
        napp = 4 if Pp == 4 else 2
        fr, lg, fail = run(Q, "C", napp)
        Qa = fr[-1][1]
        st = qf(Qa["S"]["t"] - 1, +1, P=Pn, ptr=0)
        fr2, lg2, fail2 = run(Qa, cam, 16, n0=napp, add={napp: ("N", st)})
        dur[(label, cam)] = summary(fr2, lg2, fail2)
    say(f"\n  {label}, N появляется, когда у пары и у N очередной такт 2D:")
    for cam in ("A", "Bg", "Bg+", "Bgh", "C"):
        say(f"    {cam:4s}: {fmt(dur[(label, cam)])}")
slow, fast = cases[0][0], cases[1][0]
check("медленное звено (P=4) за быстрой парой (P=2) не удерживается ни в одной камере без каскада",
      all(dur[(slow, c)]["fail"] is not None or dur[(slow, c)]["cascade"] >= 1
          or ("N", "S") not in dur[(slow, c)]["edges"] for c in ("A", "Bg", "Bg+", "Bgh", "C")))
check("быстрое звено (P=2) за медленной парой (P=4) в Bg и Bg+ удерживается: N ждёт каждый цикл, каскада нет, сцепка цела",
      all(dur[(fast, c)]["fail"] is None and ("N", "S") in dur[(fast, c)]["edges"] and dur[(fast, c)]["cascade"] == 0
          and len(dur[(fast, c)]["waits"]) >= 4 for c in ("Bg", "Bg+")))

# =========================================================================
head("D6. Совместное рождение трёх сцепленных звеньев H, S, P с независимыми фазами")
born = {}
for ph in itertools.product(("2D", "1D"), repeat=3):
    for cam in CAMS:
        Q = {"H": qf(3, +1, ptr=ptr_for(ph[0])), "S": qf(2, +1, ptr=ptr_for(ph[1])), "P": qf(1, +1, ptr=ptr_for(ph[2]))}
        Q["S"]["host"], Q["P"]["host"] = "H", "S"
        fr, lg, fail = run(Q, cam, 10)
        born[(ph, cam)] = summary(fr, lg, fail)
say("  такты (H,S,P) → исход по камерам (ok — общая фаза и ход; к — нужен каскад; × — формально недопустимо):")
for ph in itertools.product(("2D", "1D"), repeat=3):
    cells = []
    for cam in CAMS:
        sm = born[(ph, cam)]
        if sm["fail"]:
            c = "×"
        elif len(sm["edges"]) == 2 and sm["coherent"]:
            c = "к" if sm["cascade"] else "ok"
        else:
            c = "распад"
        cells.append(f"{cam}:{c}")
    say(f"   {''.join('0' if x == '2D' else '1' for x in ph)}: " + "  ".join(cells))
same = [("2D",) * 3, ("1D",) * 3]
check("совместное рождение с одной фазой (000, 111) даёт общую фазу во всех камерах без ожиданий",
      all(born[(p, c)]["fail"] is None and born[(p, c)]["coherent"] and not born[(p, c)]["waits"] for p in same for c in CAMS))
loc = [p for p in itertools.product(("2D", "1D"), repeat=3) if p not in same
       and born[(p, "Bg")]["fail"] is None and born[(p, "Bg")]["coherent"] and born[(p, "Bg")]["cascade"] == 0]
codes = [''.join('0' if x == '2D' else '1' for x in p) for p in loc]
say(f"  при независимых фазах Bg согласует без каскада только: {codes}")
check("при независимых фазах Bg согласует без каскада только 101 и 110: ни один гость не отстаёт, и у ждущего гостя "
      "собственный гость в этот кадр стоит", codes == ["101", "110"])

head("Итог проверок")
say(f"  пройдено {sum(ok_all)} из {len(ok_all)}")
