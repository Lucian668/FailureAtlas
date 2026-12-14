# Stage 08 — finite mathematical discovery

## Independent analytic checks

1. Minimum degree at least two does not imply connectivity. Each connected component must have at least three vertices, so a disconnected witness has at least six. At n=6 both components are triangles, requiring six edges. The ordered search reaches a witness at evaluation 7,408.
2. A connected simple graph with all degrees even and at least three vertices need not contain a Hamilton cycle. Two triangles sharing one vertex give five vertices and six edges. The shared vertex is a cut vertex; a Hamiltonian graph with at least three vertices cannot have a cut vertex. Ordered enumeration independently excludes all smaller graphs and all earlier candidates, finding a minimum at evaluation 727. The dense-first mode can stop at seven edges with no permitted single deletion preserving the premise; this illustrates local versus global minimality.
3. AB=0 does not imply BA=0. For scalar pairs multiplication commutes; in order two, A=diag(1,0), B with only B21=1 gives AB=0, BA=B. Both matrices need at least one nonzero element for BA≠0. The ordered search finds a minimum at evaluation 53, with two total nonzero entries. Dense-first search finds a witness after 15 evaluations, followed by 36 local trials; accepted nonzero counts are 8→6→4→2. All intermediate products are exact.

## Verification and implementation scope

The independent Python and JS implementations are compared on 24 parameter cases (three claims, two strategies, four budgets). Tests cover exact witnesses, finite negative results, invalid inputs, budget accounting, trace monotonicity, local reduction completeness, deterministic replay and parity. Offline Chromium smoke tests exercise formula rendering, graph and matrix rendering, finite exhaustion versus budget exhaustion, trace export, language switching, deep links and mobile width. Existing experiments and formulas are preserved. Runtime requires neither GPU nor external data. The browser calculates locally and does not execute user-supplied predicates. See the protocol for the search ordering and proof limitations.
