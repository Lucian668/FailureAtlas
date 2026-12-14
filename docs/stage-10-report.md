# Stage 10 — bounded research proposals and evidence replay

## Goal and boundaries

The three approved proposal templates combine existing engines without adding a new independent scientific experiment. Each sweep has 2–5 strictly increasing values and fixed settings. The workbench accepts structured JSON (including externally AI-authored proposals), rejects unknown fields, caps computation, checks internal invariants and exports evidence for independent Python replay. No AI model API, arbitrary code evaluation, automatic publication, external review service or autonomous research agent is included. The human review gate is a manual contribution policy, not a cryptographic or identity-verified approval system.

## Default experiments

Boundary model Euler, depth 8. Total lattice area 65536. Budgets 65,257,1025,4097 yield evaluations 65,257,1025,1893 and unknown area units 15872,3728,902,466. Unknown proportions are 24.21875%, 5.6884765625%, 1.3763427734375%, 0.7110595703125%. Certified reliable and failure areas are nondecreasing in these sweeps; every partition sums exactly to total lattice area.

Counterexample template degree-connected, max_n=6, minimum mode. Budgets 100,1000,4000,10000 give statuses budget,budget,budget,found. The final run finds the known two disjoint triangles at evaluation 7408. A negative budget-limited run is not a proof, and the conditional witness-consistency check is vacuous if no witness has been found. Domain exhaustion is distinguished from budget exhaustion. Alternative tests exercise bounded matrix shrink mode and its evidence.

Comparison template Euler vs RK4, implicit cost weight 4. Tolerances in ppm: 1000,10000,50000,100000 (0.001,0.01,0.05,0.1). Common reliable counts: 2735,3353,3515,3540. RK4-only counts: 902,331,195,181. No Euler-only cells in this sweep. Neither reliable: 459,412,386,375. All counts refer to the existing 64×64 uniform grid, not an assertion about continuous parameter space. Modelled costs and exact stability counts remain fixed; endpoint error remains floating-point.

## Verification

- 59 Python and 37 Node tests passed locally; 7 new Python and 4 new Node tests include strict validation, tampered evidence rejection, default and alternative full-report Python/JS parity (6 proposals), and negative result preservation.
- The three default reports were generated and replayed with `python -m failureatlas.research --verify` successfully. Browser exports from counterexample and comparison templates also matched independent Python replay.
- All eight offline Chromium page checks passed, including existing workspaces, language switching, MathML, invalid input, mobile width, and local journal logic with a storage fixture. Real HTTP navigation is blocked in the local environment; real storage persistence across sessions, hosted Stage 10 and other browsers are not validated here.
- Eight original registry experiments regenerated and verified; schemas validated including all three default proposals. All 31 existing LaTeX formulas passed compilation consistency checks.
- CI, Pages deployment and weekly verification include the new test suite. Stage 09 remote CI and deployment passed. Stage 10 remote results must be checked separately after publication.

The research protocol and manual GitHub Issue template explicitly require independent replay, scope review, negative-result retention and human approval before contribution. The project retains 17 independent experiment nodes, 34 total graph nodes and 37 edges; the research studio orchestrates existing experiments and is not counted as a new scientific experiment.
