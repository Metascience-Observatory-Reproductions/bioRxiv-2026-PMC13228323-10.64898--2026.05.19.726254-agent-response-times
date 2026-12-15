# Reproducing data in "NanoCortex: A Unified Agentic System for Nanopore Sequencing Analysis" with a random number generator

**Summary**

- In Supplementary Data 2, sheet "Gemini 2.5 pro", all 20 response times of the task "Gene Fusion Analysis" (Run1–Run20) equal `103 + 8 * z`, rounded to 2 decimals. Here `z` is the first 20 standard-normal draws of NumPy's `RandomState(12)`.
- The same 20 draws also give the row "RNA Secondary Structure" in the same sheet as `145 + 7 * z`. Ten of its 20 cells equal those values exactly. The other ten differ from them by 0.006 to 0.026 s, while the row's values spread with an SD of 8.01 s.
- The paper presents these values as "Raw time response measurements with different Gemini models": 20 independent trials per model and task, run on a computing cluster. We found no statement that any of them were simulated.
- Supplementary Fig. S1b plots this sheet. 167 of its 180 values have a plotted dot within 4 px, and every bar ends within 6 px of the recomputed mean.

## Paper

Qini Xia, Ziyuan Wang, Mina Shokoufandeh, Sara H. Rouhanifard, Meni Wanunu. "NanoCortex: A Unified Agentic System for Nanopore Sequencing Analysis". bioRxiv (preprint), 2026, 2026.05.19.726254 (version 1). DOI: [10.64898/2026.05.19.726254](https://doi.org/10.64898/2026.05.19.726254). Europe PMC: [PMC13228323](https://europepmc.org/article/PMC/PMC13228323).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Supplementary Data 2 is inside the archive `media-2.zip`, which is the article's second supplementary file on PMC ([article page](https://pmc.ncbi.nlm.nih.gov/articles/PMC13228323/); direct copy in the PMC Open Access bucket: <https://pmc-oa-opendata.s3.amazonaws.com/PMC13228323.1/media-2.zip>). Unzip it and open `Sup/Supplementary_Data_2.xlsx`, sheet `Gemini 2.5 pro`:
   - row 10, "Gene Fusion Analysis", cells D10:W10 (Run1–Run20);
   - row 6, "RNA Secondary Structure", cells D6:W6 (Run1–Run20).

   `supplementary_data_2.csv` in this repository transcribes every row of all three sheets of that workbook, so you can check it against the original.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/bioRxiv-2026-PMC13228323-10.64898--2026.05.19.726254-agent-response-times.git
   cd bioRxiv-2026-PMC13228323-10.64898--2026.05.19.726254-agent-response-times
   ```
3. **Install.** You need Python 3. Then run:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState`, whose stream has not changed between NumPy versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Gene Fusion Analysis (sheet row 10) = 103 + 8 * z: 20 of 20 listed cells reproduced at 2 decimals
   RNA Secondary Structure (sheet row 6) = 145 + 7 * z: 10 of 10 listed cells reproduced at 2 decimals
   Not reproduced: 10 RNA Secondary Structure cells; |published - (145 + 7 z)| = 0.006 to 0.026

   30 of 30 listed cells reproduced by NumPy RandomState(12).standard_normal(20).
   ```
   Success means the last line reads `30 of 30 ...` and the exit status is 0. The script also writes `compare.csv`, which gives the published value, the generated value and their difference for all 40 cells of the two rows.
5. **Check it by hand, without this repository's code.** Paste this into a Python session:
   ```python
   import numpy as np
   z = np.random.RandomState(12).standard_normal(20)
   print(np.round(103 + 8 * z[:5], 2))   # Gene Fusion Analysis, Run1-Run5
   print(np.round(145 + 7 * z[:1], 2))   # RNA Secondary Structure, Run1
   ```
   It prints:
   ```
   [106.78  97.55 104.94  89.39 109.03]
   [148.31]
   ```
   | printed | published cell (sheet `Gemini 2.5 pro`) |
   |---|---|
   | 106.78 | D10, Gene Fusion Analysis, Run1 = 106.78 |
   | 97.55 | E10, Run2 = 97.55 |
   | 104.94 | F10, Run3 = 104.94 |
   | 89.39 | G10, Run4 = 89.39 |
   | 109.03 | H10, Run5 = 109.03 |
   | 148.31 | D6, RNA Secondary Structure, Run1 = 148.31 |

## Dataset

Supplementary Data 2 is an Excel workbook with three sheets, "Gemini 3 pro", "Gemini 2.5 Flash" and "Gemini 2.5 pro". Each sheet has 9 tasks (rows) × 20 runs (columns `Run1`–`Run20`) of response times in seconds. The Supplementary Information lists it as "Supplementary Data 2: Raw time response measurements with different Gemini models".

What the paper says about these values:

- Methods, "Benchmarking and performance evaluation": "RT was measured across nine representative biological tasks spanning three complexity tiers (simple, complex, and interactive), reflecting increasing levels of reasoning and execution requirements. For each model–task combination, 20 independent trials (n = 20) were conducted to ensure statistical robustness."
- Results: "mean response times (RT) scaling from approximately 5s in simple tasks to over 800s in interactive workflows ( Fig. 1d ; Supplementary Fig. 1 ; Supplementary Data 2 )".
- Supplementary Information, "Response Time Measurement" (`media-1.docx`): "To evaluate the performance of the autonomous agent, we wrote a Python benchmarking suite to automate the submission of 20 identical queries using the Agent Development Kit (ADK) “runner.run_async” on a Slurm-managed high-performance computing (HPC) cluster. This programmatic approach ensured systematic data collection and precise timing, capturing the variance in response latency under typical cluster workloads."
- Supplementary Information, Figure S1 legend: "(b) Task-specific response time profiling using Gemini 2.5 Pro."

The words "simulat", "synthetic" and "seed" do not occur in the article XML. "Random" occurs twice, both times in figure legends about other panels: genes "randomly selected" for an expression plot, and "a randomly sampled 0.1% subset of sites" in a volcano plot. The authors' code repository linked under Code availability (`github.com/wanunulab/NanoCortex`, main branch, checked 2026-12-15) contains no response-time benchmarking script. It has no NumPy random-number calls either; its only seeds are `random_state` arguments for t-SNE and train/test splits.

## Finding

```python
import numpy as np

# One seed, 20 standard-normal draws (stream positions 0-19), one per run
rs = np.random.RandomState(12)
z = rs.standard_normal(20)

# Sheet "Gemini 2.5 pro", row "Gene Fusion Analysis", Run1-Run20 (cells D10:W10)
gene_fusion = []
for i in range(20):
    gene_fusion.append(float(round(103 + 8 * z[i], 2)))

# Sheet "Gemini 2.5 pro", row "RNA Secondary Structure", Run1-Run20 (cells D6:W6):
# the same 20 draws; 10 of the 20 published cells equal these values
rna_structure = []
for i in range(20):
    rna_structure.append(float(round(145 + 7 * z[i], 2)))

print("Gene Fusion Analysis:   ", gene_fusion)
print("RNA Secondary Structure:", rna_structure)
```

- **Distribution.** Both rows are normal draws: mean 103 s and SD 8 s for Gene Fusion Analysis, mean 145 s and SD 7 s for RNA Secondary Structure. The values are rounded to 2 decimals.
- **Stream positions.** Both rows use draws 0–19 of the same seed, in run order: Run1 is draw 0 and Run20 is draw 19. They are the same 20 draws, scaled differently.
- **Reproduced cells.** Gene Fusion Analysis reproduces in 20 of 20 cells. RNA Secondary Structure reproduces in 10 of 20 cells (Run1, 8, 9, 11, 12, 13, 16, 17, 18, 19). In the other ten cells the published value differs from `145 + 7 z` by 0.006 to 0.026 (see "Not explained").
- **Derived values.** No other cell in the workbook is derived from these rows.
- **Disclosure.** The paper does not say that any response time was simulated or generated.
- The screen flagged only the Gene Fusion row, and set aside Run10 (125.97) in its fit. That value reproduces too (generated 125.9746). We found the RNA row by testing the seed-12 stream against every other row of the workbook. Rescreening every row (`screen/`) also flags it, as two blocks of the same draws (6–12 and 14–19, about 145 + 7 z).

To run the replay and check it by hand, see "How to reproduce".

## Published vs generated values

Built from `compare.csv`. "generated" is the generator's value rounded to the 2 decimals printed in the file.

<table>
<tr><th rowspan="2">Run</th><th rowspan="2">draw</th><th colspan="3">Gene Fusion Analysis (row 10)</th><th colspan="3">RNA Secondary Structure (row 6)</th></tr>
<tr><th>published</th><th>103 + 8 z</th><th>diff</th><th>published</th><th>145 + 7 z</th><th>diff</th></tr>
<tr><td>Run1</td><td>0</td><td>106.78</td><td>106.78</td><td>-3.89e-03</td><td>148.31</td><td>148.31</td><td>-9.01e-04</td></tr>
<tr><td>Run2</td><td>1</td><td>97.55</td><td>97.55</td><td>1.41e-03</td><td>140.22</td><td>140.23</td><td>-1.00e-02</td></tr>
<tr><td>Run3</td><td>2</td><td>104.94</td><td>104.94</td><td>4.84e-04</td><td>146.72</td><td>146.70</td><td>2.29e-02</td></tr>
<tr><td>Run4</td><td>3</td><td>89.39</td><td>89.39</td><td>-4.11e-03</td><td>133.11</td><td>133.09</td><td>1.51e-02</td></tr>
<tr><td>Run5</td><td>4</td><td>109.03</td><td>109.03</td><td>4.86e-03</td><td>150.28</td><td>150.27</td><td>8.00e-03</td></tr>
<tr><td>Run6</td><td>5</td><td>90.72</td><td>90.72</td><td>-2.23e-03</td><td>134.28</td><td>134.26</td><td>2.30e-02</td></tr>
<tr><td>Run7</td><td>6</td><td>103.04</td><td>103.04</td><td>-1.02e-03</td><td>145.03</td><td>145.04</td><td>-5.89e-03</td></tr>
<tr><td>Run8</td><td>7</td><td>102.04</td><td>102.04</td><td>1.82e-03</td><td>144.16</td><td>144.16</td><td>1.59e-03</td></tr>
<tr><td>Run9</td><td>8</td><td>96.54</td><td>96.54</td><td>-4.14e-03</td><td>139.35</td><td>139.35</td><td>-1.13e-03</td></tr>
<tr><td>Run10</td><td>9</td><td>125.97</td><td>125.97</td><td>-4.56e-03</td><td>165.11</td><td>165.10</td><td>7.26e-03</td></tr>
<tr><td>Run11</td><td>10</td><td>98.22</td><td>98.22</td><td>2.58e-03</td><td>140.82</td><td>140.82</td><td>4.76e-03</td></tr>
<tr><td>Run12</td><td>11</td><td>106.78</td><td>106.78</td><td>3.44e-04</td><td>148.31</td><td>148.31</td><td>2.80e-03</td></tr>
<tr><td>Run13</td><td>12</td><td>111.77</td><td>111.77</td><td>2.35e-03</td><td>152.67</td><td>152.67</td><td>-1.69e-03</td></tr>
<tr><td>Run14</td><td>13</td><td>93.28</td><td>93.28</td><td>1.35e-03</td><td>136.52</td><td>136.49</td><td>2.62e-02</td></tr>
<tr><td>Run15</td><td>14</td><td>113.74</td><td>113.74</td><td>1.15e-03</td><td>154.39</td><td>154.40</td><td>-6.49e-03</td></tr>
<tr><td>Run16</td><td>15</td><td>102.02</td><td>102.02</td><td>-2.80e-03</td><td>144.14</td><td>144.14</td><td>-4.95e-03</td></tr>
<tr><td>Run17</td><td>16</td><td>111.10</td><td>111.10</td><td>-1.24e-04</td><td>152.09</td><td>152.09</td><td>2.39e-03</td></tr>
<tr><td>Run18</td><td>17</td><td>95.69</td><td>95.69</td><td>9.53e-04</td><td>138.60</td><td>138.60</td><td>-2.92e-03</td></tr>
<tr><td>Run19</td><td>18</td><td>94.76</td><td>94.76</td><td>-3.76e-03</td><td>137.79</td><td>137.79</td><td>-3.29e-03</td></tr>
<tr><td>Run20</td><td>19</td><td>112.68</td><td>112.68</td><td>1.63e-03</td><td>153.46</td><td>153.47</td><td>-8.58e-03</td></tr>
</table>

## Figure S1b compared with Supplementary Data 2

Supplementary Fig. S1b, "Task-specific response time profiling (Gemini 2.5 pro)", is a raster image in the Supplementary Information. It has one horizontal bar per task, each on its own time axis. The bar and error bar show the mean ± s.e.m., and the 20 runs appear as jittered dots. `make_overlays.py` calibrates each axis on its own tick labels. It then detects the dots and compares them with the sheet's values, and compares each bar's end with the mean recomputed from the sheet (`figure_comparison.csv`). The pairing tolerance is 4 px, which is 0.02 s on the 0–5 s axes and 1.6 s on the 0–300 s axis.

| task | file values | reproduced cells | file values with a dot | bar − file mean |
|---|---|---|---|---|
| Gene Function Search | 20 | 0 | 15 | +0.00 s (+0.0 px) |
| Gene Information Search | 20 | 0 | 20 | +0.01 s (+1.4 px) |
| Sequence BLAST | 20 | 0 | 20 | −0.01 s (−0.2 px) |
| Disease Gene Expression | 20 | 0 | 20 | −0.03 s (−0.4 px) |
| RNA Secondary Structure | 20 | 10 | 17 | −0.40 s (−2.2 px) |
| Differential Modification Ratio | 20 | 0 | 19 | −0.01 s (−0.1 px) |
| Pathological Analysis | 20 | 0 | 20 | −0.22 s (−2.4 px) |
| Gene Fusion Analysis | 20 | 20 | 20 | −0.42 s (−3.1 px) |
| Knockout Mechanistic Discovery | 20 | 0 | 16 | +2.23 s (+5.7 px) |
| **total** | **180** | **30** | **167** | |

- **The panel plots the file's values.** Every detected dot lies within 4 px of a value in the file. The 13 file values with no detected dot are in rows where dots overlap one another (Gene Function Search has 3.58 four times and 3.84 four times), touch the error bar, or sit on the two dark bars (RNA Secondary Structure, Knockout Mechanistic Discovery). In those places the detector finds fewer dots; the overlay shows them by eye.
- **Gene Fusion Analysis.** All 20 reproduced values have a plotted dot, and the bar ends 3.1 px (0.42 s) short of the file mean of 103.30 s.
- **The bars agree with the file means** to within 3.1 px for eight tasks. Knockout Mechanistic Discovery ends 5.7 px (2.23 s) to the right of its file mean of 329.94 s.

## Figure overlays

On the right-hand copy, each file value is a short vertical line at its time on the task's axis: red for cells `replay.py` reproduces and blue for the sheet's other values. The green diamond with caps is the mean ± s.e.m. recomputed from the file.

![Fig. S1b: published, and with the Supplementary Data 2 values drawn on top](overlays/figure_S1b_overlay.png)

Fig. S1b of Xia et al. 2026 (CC BY-NC 4.0), with the Supplementary Data 2 values drawn on top.

## Supporting observations (`python checks.py`)

1. **The two rows share the same draws.** Gene Fusion Analysis and RNA Secondary Structure correlate with the 20 draws at r = 1.000000 and 0.999999. RNA − (145 + 7 z) has SD 0.0107 s and ranges from −0.0100 to +0.0262 s. The row's own SD is 8.01 s.
2. **Run1 and Run12 repeat in both rows.** In both rows, Run1 and Run12 are the same printed value: 106.78 and 148.31. Draws 0 and 11 are 0.47299 and 0.47246, close enough to round to the same two decimals under both scalings.
3. **Three other Gemini 2.5 pro rows share one rank order.** Differential Modification Ratio and Knockout Mechanistic Discovery have Spearman ρ = 0.9955. Pathological Analysis has the same rank order as Differential Modification Ratio in all runs except Run7 (ρ = 1.0000 without Run7). In those 19 runs, Differential Modification Ratio − Pathological Analysis lies between 4.11 and 6.71 s. In Run7 the two values are 26.47 and 72.05 s.
4. **Constant steps between runs.** Some runs of consecutive values change by a constant step: Gemini 2.5 Flash RNA Secondary Structure Run13–Run20 (+2.70 s each, 8 values), Run3–Run6 (+1.94) and Run9–Run12 (−1.06); Gemini 2.5 Flash Disease Gene Expression Run13–Run16 (−1.44); Gemini 2.5 pro Gene Function Search Run5–Run11 (−0.26, 7 values).
5. **Gemini 3 pro values are multiples of 0.06 s.** All 180 values in sheet "Gemini 3 pro" are multiples of 0.06 s. The other two sheets have no such granularity.
6. **Row means.** `checks.py` prints the mean ± s.e.m. of all 27 rows.
7. **The "over 800s" sentence.** The Results say mean RT runs "from approximately 5s in simple tasks to over 800s in interactive workflows" (Fig. 1d, Gemini 3 pro). In sheet "Gemini 3 pro" the smallest row mean is 5.19 s (Gene Function Search) and the largest is 758.58 s (Knockout Mechanistic Discovery); 8 of that row's 20 runs exceed 800 s.
8. **Figure S1b.** `checks.py` prints the figure comparison summarised above.

## Not explained

- **Ten RNA Secondary Structure cells** (Run2, 3, 4, 5, 6, 7, 10, 14, 15, 20) do not equal `145 + 7 z` at 2 decimals. They differ by 0.006 to 0.026 s, in both directions, and track the same draws (observation 1). We found no second random component that explains the differences: no seed from 0 to 20,000 (NumPy legacy normal or uniform, starting at draw 0, 20 or 40) and none of the next 480 draws of seed 12 reproduces them. They could, for example, come from a small extra perturbation, a different rounding path, or edits to individual cells.
- **The rest of the workbook** (25 other rows) is not reproduced by any generator we tested. We screened every row of the workbook with `rngdetect screen --deep` (47 sequences, 34,246 streams over 1,105 seeds of the main index; output in `screen/`). It finds only the two rows above, and nothing in the other 25.
- **Observations 3 to 5** (shared rank order, constant steps, 0.06 s granularity) describe structure in the other rows. We have no explanation for it.
- **The Knockout Mechanistic Discovery bar in Fig. S1b** ends 2.23 s to the right of the file mean.

## Open checks

- Fig. 1d (Gemini 3 pro) and Fig. S1a (Gemini 2.5 Flash) plot the other two sheets. They hold no reproduced cells and were not compared with the file. The article's Fig. 1 image is too small (642 × 694 px) to read Fig. 1d's dots.
- The Results report "a strong correlation (R = 0.952, Pearson) between task complexity and computational latency". The paper does not give the complexity scores, so we have not recomputed it.
- No earlier version (thesis, conference paper or other preprint version) of this work was found. This is bioRxiv version 1.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match. It does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | media-2.zip: Sup/Supplementary_Data_2.xlsx [Gemini 2.5 pro] D10:W10 | `np.random.seed(12)`, then `np.random.normal(103, 8, 20)` | — | 0–19 | 19 of 19 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `supplementary_data_2.csv` | all three sheets of Supplementary Data 2, transcribed (sheet, sheet row, the paper's column names) |
| `replay.py` | regenerates both rows from `RandomState(12)` and compares all 40 cells; writes `compare.csv` |
| `compare.csv` | sheet, task, cell, run, stream position, recipe, published, generated (exact), diff |
| `checks.py` | supporting observations (correlations, repeats, steps, granularity, row means, figure comparison) |
| `make_overlays.py` | reads Fig. S1 from the Supplementary Information, compares panel b with the file; writes the overlay and `figure_comparison.csv` |
| `figure_comparison.csv` | per task: detected dots, file values with a dot, bar end vs recomputed mean |
| `overlays/figure_S1b_overlay.png` | Fig. S1b as published, and with the file's values drawn on top |
| `screen/` | the `rngdetect screen` input (every workbook row as a column) and its output |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py   # needs sources/media-1.docx (Supplementary Information from PMC)
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Acknowledgements). "We acknowledge support by the National Institutes of Health (R01HG013304, M.W., and 5R01HG012856, S.R.)."
