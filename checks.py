"""Consistency checks on Supplementary Data 2 that need no generator code beyond the 20 draws.

Prints numbered observations. Reads supplementary_data_2.csv, compare.csv and, if present,
figure_comparison.csv (written by make_overlays.py).
"""

import csv
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
data, order = {}, []
with open(HERE / "supplementary_data_2.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        k = (r["Sheet"], r["Task / Example"])
        data[k] = np.array([float(r[f"Run{i}"]) for i in range(1, 21)])
        order.append(k)
P = "Gemini 2.5 pro"
n = 0


def obs(text):
    global n
    n += 1
    print(f"{n}. {text}")


# 1. the two matched rows share the same draws
z = np.random.RandomState(12).standard_normal(20)
fus = data[(P, "Gene Fusion Analysis")]
rna = data[(P, "RNA Secondary Structure")]
r_f = np.corrcoef(fus, z)[0, 1]
r_r = np.corrcoef(rna, z)[0, 1]
res = rna - (145 + 7 * z)
obs(f"Gene Fusion Analysis and RNA Secondary Structure (sheet '{P}') both track the same 20 draws: "
    f"correlation with z = {r_f:.6f} and {r_r:.6f}; with each other {np.corrcoef(fus, rna)[0, 1]:.6f}. "
    f"RNA - (145 + 7 z) has SD {res.std(ddof=1):.4f} (range {res.min():+.4f} to {res.max():+.4f}) "
    f"against a row SD of {rna.std(ddof=1):.2f}.")

# 2. repeated values at the same run in both rows
obs(f"Run1 and Run12 are equal in both matched rows: Gene Fusion {fus[0]:.2f} and {fus[11]:.2f} "
    f"(generated {103 + 8 * z[0]:.4f} and {103 + 8 * z[11]:.4f}); RNA {rna[0]:.2f} and {rna[11]:.2f} "
    f"(145 + 7 z: {145 + 7 * z[0]:.4f} and {145 + 7 * z[11]:.4f}). z[0] = {z[0]:.5f}, z[11] = {z[11]:.5f}.")

# 3. three other Gemini 2.5 pro rows share one rank order
D = data[(P, "Differential Modification Ratio")]
K = data[(P, "Knockout Mechanistic Discovery")]
Pa = data[(P, "Pathological Analysis")]
rho_dk = spearmanr(D, K).statistic
rho_dp = spearmanr(np.delete(D, 6), np.delete(Pa, 6)).statistic
diff = np.delete(D - Pa, 6)
obs(f"Sheet '{P}': Differential Modification Ratio and Knockout Mechanistic Discovery have Spearman "
    f"rho = {rho_dk:.4f} (Pearson {np.corrcoef(D, K)[0, 1]:.4f}). Pathological Analysis has the same rank "
    f"order as Differential Modification Ratio in 19 of 20 runs (rho = {rho_dp:.4f} without Run7); "
    f"Differential Modification Ratio - Pathological Analysis lies between {diff.min():.2f} and {diff.max():.2f} "
    f"in those 19 runs, and is {D[6] - Pa[6]:.2f} in Run7 ({D[6]:.2f} vs {Pa[6]:.2f}). "
    "No generator was found for these rows (see screen/).")

# 4. constant steps between consecutive runs
lines = []
for k in order:
    d = np.round(np.diff(data[k]), 2)
    i = 0
    while i < len(d):
        j = i
        while j + 1 < len(d) and d[j + 1] == d[i]:
            j += 1
        if j - i + 1 >= 3:
            lines.append(f"'{k[0]}' {k[1]} Run{i + 1}-Run{j + 2} (step {d[i]:+.2f})")
        i = j + 1
obs("Runs of 4 or more consecutive values with a constant step: " + "; ".join(lines) + ".")

# 5. Gemini 3 pro values are multiples of 0.06
g3 = [k for k in order if k[0] == "Gemini 3 pro"]
allm = all((np.round(data[k] * 100).astype(int) % 6 == 0).all() for k in g3)
obs(f"Every one of the {20 * len(g3)} values in sheet 'Gemini 3 pro' is a multiple of 0.06 s: {allm}. "
    "The other two sheets have no such granularity.")

# 6. row means and s.e.m. against the text
print(f"{n + 1}. Mean +- s.e.m. (n = 20) recomputed for every row:")
n += 1
for k in order:
    v = data[k]
    print(f"     {k[0]:16s} {k[1][:34]:34s} {v.mean():8.2f} +- {v.std(ddof=1) / np.sqrt(20):6.2f}")
g3means = {k[1]: data[k].mean() for k in g3}
lo = min(g3means, key=g3means.get)
hi = max(g3means, key=g3means.get)
obs(f"The Results say mean RT scales 'from approximately 5s in simple tasks to over 800s in interactive "
    f"workflows' (Fig. 1d, Gemini 3 pro). In sheet 'Gemini 3 pro' the smallest row mean is {g3means[lo]:.2f} s "
    f"({lo}) and the largest is {g3means[hi]:.2f} s ({hi}); {int((data[('Gemini 3 pro', hi)] > 800).sum())} "
    f"of its 20 runs exceed 800 s.")

# 7. figure comparison
fc = HERE / "figure_comparison.csv"
if fc.exists():
    rows = list(csv.DictReader(open(fc, encoding="utf-8")))
    tot = sum(int(r["file_values"]) for r in rows)
    hit = sum(int(r["file_values_with_dot"]) for r in rows)
    rep = sum(int(r["reproduced_cells"]) for r in rows)
    rep_hit = sum(int(r["reproduced_cells_with_dot"]) for r in rows)
    orph = sum(int(r["dot_blobs_without_file_value"]) for r in rows)
    obs(f"Supplementary Fig. S1b (Gemini 2.5 pro): {hit} of {tot} file values have a detected dot within 4 px "
        f"({rep_hit} of {rep} reproduced cells); {orph} detected dot blobs have no file value within 4 px. "
        "Bar end minus recomputed mean, per task: "
        + "; ".join(f"{r['task']} {r['bar_minus_mean_s']} s ({r['bar_minus_mean_px']} px)" for r in rows) + ".")
else:
    print("(run make_overlays.py for the figure comparison)")
