# Stage 26 — Cross-domain shift decomposition

Stage 25 PR #4 was merged at c8aafe2aecf0b75bf109724453990eb12a9491de; main CI and Pages deployment succeeded.

Data Studio now accepts a CSV/TSV of predefined mutually exclusive strata, sample counts and error counts for two domains. Set per-domain minimum count per stratum and minimum retained coverage before looking at errors. The engine rejects invalid integer counts, duplicate IDs and empty domains. Zero support has no estimated error rate.

On common support let p and q be domain-normalized sample proportions, a and b the conditional error rates. The symmetric decomposition is C = sum((q-p)(a+b)/2), E = sum((p+q)(b-a)/2). C+E equals the common-support error gap. The full gap also includes the difference between full and common-support gaps, labelled support remainder; this is not a causal effect. A-weight, B-weight, equal-stratum and symmetric standardizations are reported for sensitivity. Insufficient coverage is flagged even when descriptive estimates exist; no common support gives null estimates. The overlap gate is not a statistical test.

Reports preserve original counts, field mappings, thresholds, all strata, per-stratum contributions and full/support denominators. Project import verifies by recomputation; Notebook evidence references are supported. Browser UI has signed bars, coverage gate, weight comparisons, support filters, pagination and export.

Acceptance: five new model tests were executed against fetched actual branch modules in a JavaScript isolate, covering closure, reversal, overlap, invalid counts and storage/tamper checks. Synthetic example: full gap 35.4545 pp, common gap 34 pp, composition 24 pp, conditional 10 pp, support remainder 1.4545 pp; floating residual about -1.39e-17 in proportions. Both domains retain 100/110 observations. Browser regression added, pending CI. No real gas-sensor stratum table was recovered or recomputed this turn. Existing aggregate summaries cannot reconstruct that table. No training, held-out access, or causal inference.

The first implementation accepts aggregate counts rather than joining raw observations or learning strata. No confidence intervals or independent replication verdicts. Researcher must verify strata are disjoint, sampling units and error definitions comparable, and thresholds frozen. Weight sensitivity is descriptive, not an uncertainty interval.
