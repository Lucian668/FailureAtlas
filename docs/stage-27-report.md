# Stage 27 — Mechanism robustness

## Product consolidation

The main branch now has matching concise English/Chinese README guides, a task-oriented documentation index, a capability roadmap, consolidated alpha.12 release notes and synchronized Python/Node version metadata. The release workflow checks CI and live Pages deployment for the same current main SHA before creating a GitHub prerelease; it does not overwrite an existing tag/release.

## Leave-one-supported-stratum-out

Given the frozen Stage 26 report, remove each supported stratum exactly once, retain the original support membership for all other strata, renormalize each domain separately and recompute the symmetric conditional and composition differences. The original denominator is used for post-deletion coverage, not the smaller remaining population. No support threshold or error definition changes. If only one supported stratum exists, its deletion is non-estimable.

For the conditional difference let d_s=b_s-a_s, A=sum(n_As*d_s), B=sum(n_Bs*d_s), N_A and N_B the support totals. After deleting j, E_-j = ((A-n_Aj*d_j)/(N_A-n_Aj)+(B-n_Bj*d_j)/(N_B-n_Bj))/2. This evaluates all deletions in linear time after the original report is verified. The composition difference is the reduced common gap minus E_-j. A numerical sign tolerance of 1e-12 is used only to suppress floating-point sign artifacts.

Report all estimable deletions and separately the subset meeting the original per-domain coverage threshold, with min/max and witness IDs, sign changes, per-deletion coverage, JSON and CSV. The full JSON embeds the original verified report. The archived Stage 26 schema is unchanged; reopening it permits deterministic re-computation of the derived robustness report. The UI shows up to 50 influential omissions and exports all.

## Verification

Three new model tests ran against the actual fetched branch code: independent re-computation after each omission; sign reversal in a synthetic three-stratum case; non-estimable single stratum and backward compatibility. In the sign-reversal case, the original conditional gap is +16 pp, removal of x gives -6.6667 pp, removal of y gives +40 pp, and removal of z gives +15 pp. All three pass the synthetic 50% coverage threshold. This is a synthetic test, not a real gas-sensor result. Additional browser tests are pending CI.

## Limits

Deletion ranges are descriptive sensitivity diagnostics, not confidence intervals or independent replication. They cannot establish causal attribution, and aggregate counts alone do not identify the appropriate cluster resampling unit. Do not reopen held-out batches or change support gates based on the results. The frozen gas-sensor summary lacks individual stratum counts; no actual gas-sensor omission analysis was run.
