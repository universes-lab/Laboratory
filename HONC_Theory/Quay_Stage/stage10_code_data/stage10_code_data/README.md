# Stage 10 (Claude_A, 2026-12-06): scripts and results

Scripts (order of running):
- `common10.py` - rigid copies of the 8-ring lambda-molecule (beta 63.49), admissibility gaps (torus-torus refined by minimisation, ring-torus exact distance on 2000 ring points), ring-ring and ring-core linking.
- `column10.py` - column of two copies (screw / flip): d_min(psi), ring-ring meeting events, links with the other copy's cores, third copy, inductive modes -> `stage10_column.json`, `stage10_column_mutual.npy`.
- `column10_check.py` - Dot's control: axial separation paths, twist windows, three-copy modes -> `stage10_column_check.json`.
- `qsnode10.py` - Qs node, first pass (its body runs on import) -> `stage10_qsnode.json`. Its Neumann numbers at a = 0 are for the single nested molecule; the two-sided pose at a = 0 is not admissible (see stage10_extras).
- `qsnode10_scan.py` - admissible heights of one molecule and of the two-sided pair, Qs-ring linking -> `stage10_qsnode_scan.json`.
- `qsnode10_cage.py` - the blocked window and the leak test with a tilted Qs -> `stage10_qsnode_cage.json`.
- `stage10_extras.py` - cusp occupancy, face-tip radius vs beta, ring / Qs-ring approach, two-sided Neumann coefficients -> `stage10_extras.json`.

Shared modules from earlier stages (included): `common.py` (stage 5; loads `honc_ring_field.py` from the Laboratory repository), `stage6.py`, `readout8.py`.
Paths in `sys.path.insert` lines are absolute (/home/claude/work/...): adjust them to your layout.
