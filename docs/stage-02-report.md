# Stage 02 — Bilingual UI and search foundation

Version `0.1.0a2`, local release candidate. The original experiment registry and JSON evidence schema remain compatible. No experiments have been removed or retuned.

## Language

English / Simplified Chinese in the header; title, narrative, domains, catalog, chart axes, legends, status, selected parameter descriptions, and phase-map labels update together. Experiment IDs, numeric values, and canonical exported JSON remain unchanged. Browser localStorage is used on supported origins; storage failures are handled without breaking the interface. The opposite-language experiment title remains visible as a bilingual reference.

## Search

Given a scalar score g(x), positive indicates failure. Start with a uniform grid and refine the widest observed opposite-sign bracket by bisection until its width meets tolerance, budget is exhausted, or floating-point resolution prevents further refinement. The intermediate value theorem establishes existence only when g is continuous. The method does not certify absence of roots on equal-sign intervals, nor uniqueness within brackets. Exact sampled zeros are recorded separately.

For the coin problem, define D(0)=0 and D(n)=1+min(D(n-c)) over eligible denominations c. Induction on n proves D is the minimum coin count. Enumerate n in ascending order and compare greedy counts with D(n). The first strict gap is a minimal counterexample in amount; when no gap is found, report the finite checked bound. Requires positive integer denominations including 1.

Example: Euler lambda=2, interval [0.1,1.8], initial grid 13, tolerance 1e-6. 31 evaluations give bracket [0.9999992370605468,1.000000234750601], containing analytic boundary 1. For coins {1,3,4}, the first counterexample is amount 6: greedy [4,1,1], optimal [3,3].

## Verification and scope

20 unit tests and schema validation passed. Chromium fixture integration verifies language switching, preserved parameter/filter, chart labels, mobile width, keyboard focus and JSON export. It uses the real local scripts and generated data, not a hosted HTTP deployment. A complete cross-browser and accessibility audit, versioned per-experiment evidence records, cross-platform tolerance checks, graph counterexamples and new experiments remain future work. The search engines are CLI/Python modules, not yet interactive web modules.

Remote repository Lucian668/FailureAtlas was found, but initialization via GitHub connector returned HTTP 403 Resource not accessible by integration. No remote commit or deployment is claimed.
