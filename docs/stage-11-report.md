# Stage 11 / v0.2.0-alpha.1 — interactive research and high-dimensional certification

## Purpose

Stage 11 prioritizes interaction and discoverability rather than accumulating separate pages. The home directory is generated from the existing 17 reviewed experiment nodes and their mechanism edges; the previous eight Python reference experiments and the original graph are unchanged apart from the package version in the generated atlas. The new high-dimensional research template is not counted as a new graph experiment until reviewed separately.

## Product changes

- Home: one bilingual directory for all 17 experiment entries, title/description/ID/domain/mechanism search, domain and evidence filters, empty results, six-item progressive display, direct deep links, `/` keyboard search, and a direct research workspace entry. The reference experiment counter is explicitly labelled as such.
- Research: visual settings editor and quick/standard presets, range validation, advanced JSON editor, local file import, study reset, graph point/table-row and keyboard selection, selected-point metrics, legend toggles, category/logarithmic horizontal axes, CSV and canonical evidence export. The local journal supports opening, deleting and comparing up to five proposals. Comparisons recompute both reports; same template and identical sweep values are required. Saved settings are displayed in the comparison note. Imported reports only contribute their proposal; regenerate evidence rather than trusting imported results.
- High-dimensional template: select sphere or hyperplane, dimension 2–8, maximum per-axis depth 1–6 and up to 4097 box evaluations. A separate interactive exact 32×32 section fixes all coordinates after the first two to the same t/32, t∈{0,…,32}. Changing the section does not alter the volume report. Each colored cell represents the interval sign bound over a complete cell, rather than a point sample. MathJax compiles two additional reviewed LaTeX formulas offline to native MathML.

## Mathematics and exactness

On the unit cube [0,1]^d, the registered scores are g_s(x)=4∑x_i²−d and g_p(x)=2∑x_i−d. Both are coordinate-wise nondecreasing on this domain. For any dyadic box Q=[l,u], its exact extrema are g(l),g(u). With n=2^depth, integer endpoints represent coordinates divided by n; the scores can be compared via integer numerators with positive denominators n² and n. A cell is reliable iff g(u)<0, failing iff g(l)>0, and unknown otherwise (including equality). The algorithm bisects the longest axis, with a deterministic first-axis tie-break. It only splits an unknown box if two child evaluations fit in the budget. No black-box or empirical Lipschitz constant is inferred. Integer volume units are 1/n^d; the maximum denominator is 2^48 and all arithmetic remains exactly representable in both Python and JavaScript. The partition has R+F+U=n^d. The actual reliable volume lies in [R/n^d,(R+U)/n^d]. The deterministic queue yields nondecreasing certified volumes under larger budgets at fixed depth. This does not establish the convergence rate of a general high-dimensional boundary algorithm.

The hyperplane reliable volume is exactly 1/2 by x↦1−x symmetry; its boundary has measure zero. For the sphere model in d=2, the reliable volume is π/8; for d=4, the radius-one 4-ball in the positive orthant has volume π²/32. Tests check that these exact values lie in the certified intervals.

Actual sphere model results (depth 5, budget 4097):

| d | Evaluations | Reliable % | Failure % | Unknown % |
|---:|---:|---:|---:|---:|
|2|233|37.0117|58.4961|4.4922|
|3|4097|30.4321|62.3871|7.1808|
|4|4097|20.0317|55.0171|24.9512|
|6|4097|5.3955|26.4648|68.1396|
|8|4097|0.5127|6.8359|92.6514|

The high unknown fraction in high dimensions is a negative result, not hidden or reclassified. These are comparisons across different dimension-dependent models, not estimates of an invariant target volume. Exact certification is limited to the two registered polynomials. A generic interval/Lipschitz bound interface and adaptive priority strategies remain future work. The 2D section is neither a projection nor a high-dimensional volume estimator.

## Validation and limitations

- 63 Python and 39 Node tests passed, including high-dimensional parity for both models at d=2,4,8 and varying budgets, analytical volume enclosures, input rejection, replay tampering, and section properties.
- All eight offline Chromium browser suites passed (one aggregate run timed out on the final home suite; an independent rerun passed). New UI tests exercise directory search/filter, keyboard controls, form edits, JSON import, comparison, series toggles, CSV, exact section slider, independent Python replay of browser export and mobile layout. Local journal behavior is tested using a storage fixture; true reload/persistence could not be verified because local HTTP navigation was blocked by the environment (`ERR_BLOCKED_BY_ADMINISTRATOR`). Hosted deployment and Firefox/Safari remain unverified for this version at time of local validation.
- 33 LaTeX formulas compile consistently; all four proposal templates pass schema checks; all eight reference experiments regenerate and verify; directory generation matches committed metadata. The schema extension keeps the previous report fields and semantics; Stage 10 runners cannot execute the new template.
- Journal saves proposals (not immutable historical reports); users should export JSON plus source revision for durable evidence. CSV is a localized summary, not replayable evidence. No account, synchronization server, real LLM agent, arbitrary code execution or auto-publication is introduced.
