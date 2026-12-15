# Stage 25 — Paired failure audit

Stage 24 was merged at 20f14d7c1ef96c9d8a7f0faba48dbe17a1cae6e0; main CI and Pages deployment succeeded. The maintainer reported the separate browser acceptance of the two historical research records (refresh, reopen, compare and export). This acceptance verified software persistence and comparison, not retraining or independent scientific replication.

## Workflow

Open Data Studio, then Compare two prediction runs. Import a CSV/TSV with one row per stable sample identifier, a shared ground truth, baseline prediction, candidate prediction and optional group. Select exact classification mismatch or absolute regression error greater than a user-chosen tolerance. Use only a previously frozen evaluation cohort. No training, external requests, automatic joins, inferred IDs, or automatic access to other datasets occurs.

The four mutually exclusive transitions are stable-correct (0,0), introduced (0,1), repaired (1,0), persistent (1,1). Net failures equal introduced minus repaired. Regression also records paired mean absolute loss difference. The same categories and denominators are computed for each selected group. Missing group labels remain a separate null group; classification labels are exact strings, with empty/whitespace-only values excluded (other missing markers must be normalized explicitly). Missing or duplicate sample IDs reject the whole analysis, even if the affected predictions are missing. Invalid outcomes are excluded from both rates, with IDs and reasons preserved. This complete-case result need not represent the original cohort.

The report contains source text, explicit field mapping, every valid sample, excluded IDs, and group/overall summaries. The project archive recomputes the report on import/restore and rejects inconsistent results. It can be referenced as a Notebook evidence asset; source text is data, not executable. CSV exports all eligible rows; JSON includes excluded rows. Browser-local project storage retains existing capacity limits.

## Acceptance
- Added four Node tests: transition identities; missing/duplicate IDs; inclusive tolerance boundary with separate loss change; project storage round-trip and report integrity.
- Executed the actual branch data-model and project modules in a JavaScript isolate against the same synthetic fixtures: classification, identity rejection, regression, archive round trip, tamper rejection and CSV checks passed.
- Added Chromium regression to the existing Data Studio smoke suite: run synthetic example, select introduced failures, check denominator/rates, export, archive/reopen and invalidate stale report.
- Stage 25 CI and real browser acceptance remain required before merge.

## Scientific limits

A single paired table is required; independent prediction tables must be joined by a stable ID before import, checking truth and cohort definitions. No causal attribution, hypothesis testing, automatic subgroup discovery, or uncertainty claim is made here. The prior gas-sensor aggregate records contain rates and counts, not per-sample paired predictions; they cannot identify repaired or newly introduced sample IDs. Do not invent sample witnesses or reopen held-out batches. Public tests use synthetic fixtures only.
