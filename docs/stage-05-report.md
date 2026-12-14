# Stage 05 — mechanism graph / 失效机制图谱

Version: 0.1.0-alpha.5. Base: remote Stage 04 commit `216434a989fccb9784883de3ee6f7cc739b6b0bf`.

## Deliverables

- 21 nodes: 10 existing experiments across four domains, 9 mathematical mechanisms, 2 evidence limitations; 21 curated edges (12 mechanism, 9 limitation).
- Bilingual search, node selection, direct adjacency visualization, source revision links, path discovery with opt-in evidence-scope relations, JSON export, responsive layout.
- Stable query links for the Python-reference catalog and fragment links for live experiments. Shared language preference.
- Dependency-free graph validator and six Node test cases; integration into CI, deployment preflight and scheduled checks.

## Evidence example

For the scalar Euler recurrence, perturbations obey e_(k+1)=(1−2h)e_k; for gradient descent on x²/2, e_(k+1)=(1−η)e_k; for the symmetric Jacobi test family, e_(k+1)=B e_k with spectral radius |c|. These share a multiplication/propagation mechanism under their specified models. Logistic finite-time Lyapunov estimates use products of local derivatives, a related but not identical condition. No general equivalence is asserted.

Runge and Newton share an evidence limitation only: a finite sampled error maximum is not a proven supremum, and unresolved finite-iteration pixels do not prove divergence. The default mechanism-only path is absent; enabling evidence-limit edges exposes the conceptual connection.

## Verification

Commands: `python -m unittest discover -s tests -v`, `python -m failureatlas build`, `python -m failureatlas verify`, `python scripts/check_schema.py`, `node --test tests/test_labs.cjs tests/test_boundary2d.cjs tests/test_graph.cjs`, `python scripts/graph_browser_smoke.py`. All 26 Python and 15 Node tests passed; atlas recomputation and schema validation passed. All four offline Chromium smoke scripts (catalog, live labs, boundary explorer, graph) passed with system Chromium. Graph validation covers IDs, bilingual entries, relation types, source paths, executable targets, all 10 existing experiments and invalid inputs. Offline Chromium uses real files with a JSON fetch fixture, not a hosted network test.

## Limitations

Curated graph, not automated knowledge extraction, theorem proving or causal inference. No new scientific experiments or third-party dependencies. Source revisions are pinned at dataset level. Graph edges require manual mathematical review; structural tests do not prove their mathematical explanations. Full cross-browser and hosted verification are outstanding. Stage 04 remote CI passed; Pages configuration failed. Enable GitHub Actions-backed Pages in repository settings.
