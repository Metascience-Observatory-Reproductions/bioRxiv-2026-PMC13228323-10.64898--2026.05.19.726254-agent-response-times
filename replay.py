"""Regenerate two rows of Supplementary Data 2 (sheet "Gemini 2.5 pro") with NumPy.

One program: seed NumPy's legacy RandomState with 12, draw 20 standard normals z, then
  Gene Fusion Analysis    (sheet row 10, cells D10:W10) = 103 + 8 * z, rounded to 2 decimals
  RNA Secondary Structure (sheet row 6,  cells D6:W6)   = 145 + 7 * z, rounded to 2 decimals
Both rows use the same 20 draws (stream positions 0-19).

All 20 Gene Fusion cells equal the generated values at the printed precision. In the RNA row,
10 cells do; the other 10 differ from 145 + 7 z by 0.006 to 0.026 (listed as not reproduced).

Writes compare.csv (published, generated, diff for all 40 cells) and exits non-zero unless every
cell listed as reproduced equals the generated value rounded to 2 decimals.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SHEET = "Gemini 2.5 pro"
COLS = [chr(ord("D") + i) for i in range(20)]          # Run1..Run20 are columns D..W

# --- the generator ------------------------------------------------------------------
rs = np.random.RandomState(12)
z = rs.standard_normal(20)                               # stream positions 0-19
ROWS = {
    # task: (sheet row, a, b, runs expected to reproduce)
    "Gene Fusion Analysis": (10, 103, 8, list(range(1, 21))),
    "RNA Secondary Structure": (6, 145, 7, [1, 8, 9, 11, 12, 13, 16, 17, 18, 19]),
}

# --- the published values -----------------------------------------------------------
published = {}
with open(HERE / "supplementary_data_2.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r["Sheet"] == SHEET and r["Task / Example"] in ROWS:
            published[r["Task / Example"]] = [float(r[f"Run{i}"]) for i in range(1, 21)]

out = []
n_claimed = n_ok = 0
not_reproduced = []
for task, (sheet_row, a, b, claimed_runs) in ROWS.items():
    gen = a + b * z
    pub = published[task]
    ok_row = 0
    for i in range(20):
        run = i + 1
        g = float(gen[i])
        p = pub[i]
        d = p - g
        equal = round(g, 2) == p
        out.append({"sheet": SHEET, "task": task, "cell": f"{COLS[i]}{sheet_row}", "run": run,
                    "stream_position": i, "recipe": f"{a} + {b} * z",
                    "published": f"{p:.2f}", "generated": repr(g),
                    "diff": "0" if d == 0 else f"{d:.2e}"})
        if run in claimed_runs:
            n_claimed += 1
            n_ok += equal
            ok_row += equal
            if not equal:
                print(f"MISMATCH {task} Run{run}: published {p:.2f}, generated {g:.6f}")
        else:
            not_reproduced.append((task, run, p, g))
            if equal:
                print(f"note: {task} Run{run} now equals the generated value; update the claim list")
    print(f"{task} (sheet row {sheet_row}) = {a} + {b} * z: "
          f"{ok_row} of {len(claimed_runs)} listed cells reproduced at 2 decimals")

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

if not_reproduced:
    worst = max(abs(p - g) for _, _, p, g in not_reproduced)
    print(f"Not reproduced: {len(not_reproduced)} RNA Secondary Structure cells; "
          f"|published - (145 + 7 z)| = {min(abs(p - g) for _, _, p, g in not_reproduced):.3f} "
          f"to {worst:.3f}")
print(f"\n{n_ok} of {n_claimed} listed cells reproduced by NumPy RandomState(12).standard_normal(20).")
sys.exit(0 if n_ok == n_claimed else 1)
