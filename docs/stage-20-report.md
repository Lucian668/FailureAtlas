# Stage 20 — Scientific charts and dataset inspection

Version: 0.2.0-alpha.10. Extends the existing project-owned Notebook; no new top-level route.

## Methods

- Scatter: finite numeric pairs only; original parsed data-row index retained. Pearson r uses centered sums, with null for fewer than two pairs or a constant variable. Statistics and export use all valid pairs; the SVG displays at most 1,500 deterministic stride-sampled points, with displayed/total counts.
- Grouped box plots: linear-interpolated sample quartiles (index `(n-1)p`), Tukey fences at 1.5 IQR and whiskers to the most extreme observations inside the fences. Outliers retain data-row indices. Maximum 12 groups; up to 150 outliers per group drawn, with counts disclosed. Missing groups and nonnumeric measurements are excluded.
- Correlation: 2–8 distinct fields, pairwise complete observations, each cell reports r and the actual pair count. Constant fields or insufficient pairs are undefined, not zero. Pairwise deletion can produce a non-positive-semidefinite matrix; no causal or significance claims.
- Read-only asset preview: substring search across fields, ascending numeric-first/text sorting, 20-row pagination, filtered CSV with spreadsheet-formula precautions. Does not change source data or create a new asset automatically.
- Chart settings are optional additions to `fa-notebook-1`. Old histogram snapshots remain valid. SVG is vector export; JSON includes full numerical summaries and source row identifiers where appropriate. Markdown export includes the calculated chart data. A chart cannot access a missing or wrong-kind project asset.

## Validation

93 Python tests and 108 Node tests passed (6 new chart tests). Original Notebook Chromium test and new scientific-chart Chromium test passed: upload, 90 plotted points, point selection by mouse/keyboard, 3 box groups, outlier display, 4x4 correlation cells, SVG XML parsing, JSON export, snapshot restoration, bilingual and mobile checks. The preview filtered 30 of 90 rows and exported them. The deterministic synthetic benchmark has Pearson r = 0.9262154135142255 (independent Python statistics.correlation: 0.9262154135142254); residual medians North 0, Central 2.5, South 5.0. These are test data, not a real-model assessment.

Public CI/deployment tests include the new chart test and deployed-site scatter/correlation/preview checks. Local tests run on an offline-inlined Chromium fixture; public deployment and full browser matrix are separate. Existing code cells remain isolated fresh workers. Arbitrary LaTeX, persistent Python, cross-chart brushing and derived data editing are not part of this release.
