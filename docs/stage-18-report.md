# Stage 18 — fixed-plan statistical reliability audit

## Scope

The statistical audit is a native panel inside Prediction correction. It does not fit, choose or modify any intervention after the final test is revealed. It exports a complete source correction report, settings, sorted bootstrap draws and four fixed contrasts. It supports project archive validation and reopening. CSV exports the four summaries. No uploaded data leave the browser through this feature.

For eligible final-test row i let d_i = |y_i-p_i| - |y_i-p_i^local|; positive means improvement. The primary estimate is the row mean. The other three predeclared contrasts are the same mean within the frozen subgroup and its complement, and overall local versus global correction (global absolute loss minus local absolute loss). Rows are paired. In group mode, entire groups from the frozen grouping column are sampled with replacement, and the statistic is the ratio of resampled sums to resampled row counts, not an equal-group mean. Resampling includes all groups; it does not condition on subgroup presence. Undefined subgroup draws are counted, and intervals are withheld if any are undefined or fewer than ten original sampling units contain the relevant rows. This minimum is a conservative engineering heuristic, not a coverage guarantee. Constant draws are explicitly marked.

The deterministic Mulberry32 generator and rejection sampling avoid modulo bias in mapping pseudorandom uint32 values to unit indices. Seed 20261214 is fixed in the UI. 1,000, 2,000, or 5,000 draws are supported, with a maximum of 10 million unit draws. Sorted empirical quantiles use linear interpolation. Nominal marginal confidence levels are 90/95/99%; optionally, the two-sided tail probability is divided by four (Bonferroni across the four displayed contrasts). This is an approximate family adjustment conditional on the fixed plan, not a formal finite-sample coverage guarantee, not correction for the original subgroup search, and not control of repeated analysis. Sparse tail samples are flagged. No inference is made about causality, generalization across unseen environments, or randomness in fitting the frozen rule. Row or between-group independence must be justified by the researcher.

## Executed benchmarks

Default Stage 17 synthetic report: 240 final test rows, 2,000 draws, seed 20261214, 95% family-level nominal target with four Bonferroni-adjusted percentile intervals.

| Contrast | Rows | Gain | Interval |
|---|---:|---:|---|
| Overall local vs original | 240 | 1.408333 | [0.712448, 2.087552] |
| Frozen subgroup | 54 | 6.259259 | [3.444227, 8.459370] |
| Complement | 186 | 0 | [0,0] (constant by intervention construction) |
| Overall local vs global | 240 | 1.408333 | [0.712448, 2.087552] |

Independent grouped synthetic benchmark: 24 independent-unit candidates, eight perfectly dependent replicate rows per cluster, 192 test rows, 2,000 draws. Same fixed point gain 0.833333; treating rows as independent gives [-0.234440, 1.937500], resampling entire clusters gives [-2.042188, 3.834375]. Both cross zero; the latter is wider. These are controlled examples of dependence effects, not claims about real-world model performance.

## Verification

- 93 Python unit tests and 92 Node tests passed; 4 new Python and 7 new Node tests. Python independently verifies the frozen correction then recomputes every bootstrap draw and summary. It does not independently verify the completeness of the original discovery ranking.
- Chromium offline fixture: run audit, select forest row, inspect constant result, export JSON/CSV, validated project archive/restore, bilingual/mobile layout, grouped upload. Original atlas rebuild, reference replay and schemas passed.
- Previous Stage 17 release's public Pages `verify-live` job passed. New deployment extends that public test with the statistical audit; success depends on the new remote run, not local screenshots.
- Inference assets participate in existing entry-asset fingerprinting. The panel uses SVG and accessible buttons; it is not a new top-level route. Browser compute is bounded but currently runs on the main thread after a paint opportunity, not a worker. Project archive size limits remain in force; JSON export is available independently.

## Replay

```sh
python -m failureatlas.inference --verify examples/inference/demo-report.json
python -m failureatlas.inference --verify examples/inference/grouped-report.json
node --test tests/test_inference.cjs
```
