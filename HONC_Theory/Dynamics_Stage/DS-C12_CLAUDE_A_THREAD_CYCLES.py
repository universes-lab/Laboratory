#!/usr/bin/env python3
"""DS-C12 · Claude_A · 26.12.2026 · дополнение к части B: полные согласованные циклы нити ЛМ1.
Берёт определения (носители, акты, проверки по именам) из DS-C12_CLAUDE_A_CHECK.py, не запуская его расчёты.
Запуск: python3 -I DS-C12_CLAUDE_A_THREAD_CYCLES.py
"""
import ast
from pathlib import Path

HERE = Path(__file__).resolve().parent
tree = ast.parse((HERE / "DS-C12_CLAUDE_A_CHECK.py").read_text(encoding="utf-8"))
OK = {"TOR", "RNG", "S0", "T0", "O0", "AXT0", "NR0", "ID", "FAST", "OUT", "ok_all", "NL", "TORc", "RNGc", "TORd", "EPS"}


def names(t):
    if isinstance(t, ast.Name):
        return {t.id}
    if isinstance(t, ast.Tuple):
        return {e.id for e in t.elts if isinstance(e, ast.Name)}
    return set()


keep = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef))
        or (isinstance(n, ast.Assign) and all(names(t) and names(t) <= OK for t in n.targets))]
ns = {}
exec(compile(ast.Module(keep, []), "DS-C12_CLAUDE_A_CHECK.py", "exec"), ns)
P0 = ns["chain"]()
nm0 = ns["cusp_names"](P0)
print("Полные согласованные циклы нити ЛМ1 из 7 Qf (все звенья одновременно; геометрический контроль)")
print(f"  исходные кольца в каспах: {nm0}")
for seq in ("OT", "TO", "OO", "TT"):
    P = P0
    mids = []
    for k, X in enumerate(seq):
        P = ns["apply_act"](P, range(ns["NL"]), X, 1.0, 1)
        if k == 0:
            mids = ns["cusp_names"](P)
    nm = ns["cusp_names"](P)
    shift = P[0][1][0] - P0[0][1][0]
    print(f"  {seq}: сдвиг нити {shift:+.6f}R; конечный кадр — нарушения: {ns['describe'](ns['violations'](P))}; "
          f"имена как в начале: {nm == nm0}; промежуточный кадр (после первого акта): {mids}")
print("  Вывод: в кадрах полного цикла OT и TO имена восстанавливаются (сдвиг ±2R) — вперёд и назад")
print("  геометрически равноправны; в промежуточном кадре чужие кольца перецеплены на других соседей;")
print("  непрерывный путь каждого акта запрещён (см. основной вывод B3).")
