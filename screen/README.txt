rows_as_columns.csv: every row of Supplementary Data 2 (3 sheets x 9 tasks) as a column of 20 runs.
Screened with: python -m rngdetect.cli screen rows_as_columns.csv --deep --jobs 1 (rngdetect 0.6.1, CPU; ordered, sorted and trend matchers).
screen_result.json: the output. 47 sequences tested against the main index; 3 hits, all in sheet 'Gemini 2.5 pro':
- Gemini 2.5 pro|Gene Fusion Analysis: numpy_legacy:normal:even seed 12, draws 0-19 (19 values fitted), a = 103.000, b = 8.001, excess bits 141.4
- Gemini 2.5 pro|RNA Secondary Structure: numpy_legacy:normal:even seed 12, draws 6-12 (6 values fitted), a = 145.000, b = 6.999, excess bits 14.9
- Gemini 2.5 pro|RNA Secondary Structure: numpy_legacy:normal:even seed 12, draws 14-19 (6 values fitted), a = 144.996, b = 6.999, excess bits 17.4
No hit in any other row.
