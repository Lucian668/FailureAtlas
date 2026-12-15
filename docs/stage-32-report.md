# Stage 32 — Publication figures and reproducible tables

In a project Notebook, add a scientific chart cell, select a saved CSV/TSV dataset and choose histogram, scatter, grouped box, correlation or paired difference. The new paired-difference chart uses complete numeric pairs from the same source row and distinct fields. For baseline x and candidate y, the horizontal coordinate is (x+y)/2 and the vertical coordinate is y-x. The mean difference and sample SD are calculated on all eligible pairs; mean ± 1.96 sample SD are descriptive agreement limits, not confidence intervals, hypothesis tests or a claim of normality. With one pair, SD and both limits are undefined. No resampling or independent sampling assumptions are introduced. The displayed marks use the existing deterministic stride above 1,500 points; exports preserve all eligible rows. The plot includes its line legend and descriptive limitation.

Every chart now uses the shared SVG renderer, including histograms. Expand **Publication figure & evidence** for a title, axis notes/units, color or grayscale palette, and 680/900/1200 px SVG width. Settings persist with Notebook snapshots. Axis notes supplement the original field labels, not change measured values. The preview and downloaded SVG are neutral copies, independent of a clicked/highlighted mark. Unicode labels depend on fonts installed in the viewing application; long labels may still need manual typographic adjustment for a journal. SVG is vector output, not a raster DPI guarantee.

## Outputs

- SVG with explicit width, height and viewBox, neutral selection state and no executable source.
- Original chart-result JSON (backwards compatible).
- CSV: full source-indexed points for scatter and paired difference; bin/group/correlation summary for other charts. Text cells beginning with formula markers are apostrophe-prefixed for spreadsheet safety; undefined values are blank.
- LaTeX booktabs table: descriptive summary, 7 significant digits for numeric formatting, escaped text, undefined values shown as --. Include the booktabs package in the manuscript. This is a table fragment rather than a compiled paper.
- Figure evidence JSON: schema fa-publication-figure-1, source asset ID/name and embedded exact dataset text/delimiter, chart config, appearance and recomputed statistics. Archive as a figure asset, reopen from My projects, and link it as evidence in Notebook or a research decision. Figure verification reconstructs statistics from the embedded source and rejects mismatches. Project evidence packages classify it as recomputed-report. This is a frozen self-contained snapshot, so it does not require the original dataset asset to remain in the project. The source ID identifies the original local asset but is not independently authenticated.

The figure JSON contains all rows of the source, including unused columns and any uploaded split labels. Check confidentiality and held-out policy before opening, saving or sharing. Existing archive capacity and single-file attachment limits still apply. Hashes in an evidence package detect modifications relative to a trusted copy, not authorship. No private data is included in the public regression.

## Tests

Six existing chart model tests plus three new tests passed against actual fetched branch modules in a JS isolate (paired orientation/missing pairs/sample SD, exact figure recomputation and appearance, CSV/TeX escaping). Figure project integration and dashboard classification were checked separately in the model. Additional real Node WebCrypto evidence-package test and Chromium regression cover preview, figure export, archive/restore and bilingual responsive layout; they require full CI before acceptance. No browser or journal typesetting result is claimed by the model tests.
