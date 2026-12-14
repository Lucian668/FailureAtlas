# Stage 06 — interface and trusted plugin foundation / 验收报告

## Design and structure

The old pages had independent dark headers and large vertically stacked panels. A shared paper-style design system (`website/shared/design.css`) introduces a common five-destination navigation, task-based homepage cards, a real analytic Euler boundary preview, responsive side-by-side computation/result areas, and lab jump links. Existing IDs, reference experiment URL query handling, language preferences, graph source references, and result exports remain intact. The reference count explicitly refers to Python catalog experiments rather than the total scientific graph. No previous numerical results were recalibrated.

## Math

18 LaTeX expressions are curated in `website/shared/formulas.json` and compiled by MathJax 3.2.2 to native MathML in `website/shared/formulas.js`. The output is checked into source, so no runtime CDN or font fetch is required. Formula sources, not pre-rendered screenshots, are editable. The browser renders semantic fractions, matrices, sums, powers and subscripts using an installed math font. Dynamic model selection and reference experiment selection swap the compiled markup; language selection leaves mathematical notation intact. Formula containers scroll independently if necessary. Compact inline chart labels and existing result prose remain text. A visual inspection caught and corrected an initial CSS display override that stacked MathML tokens vertically. MathML typography can vary by browser and platform; older unsupported browsers have not been tested.

## Plugin

Trusted local registry and manifest, result validation, and same-environment deterministic replay are implemented. The demonstration covers seven scalar amplification values. It does not automatically modify the atlas or graph. No untrusted code isolation, auto discovery, or plugin marketplace is claimed.

## Validation

Run `python -m unittest discover -s tests -v`, `node --test tests/test_labs.cjs tests/test_boundary2d.cjs tests/test_graph.cjs`, `python -m failureatlas build`, `python -m failureatlas verify`, `python scripts/check_schema.py`, `npm run math:check`, and the four `scripts/*browser_smoke.py` scripts. The latter inline real page assets with local JSON fixtures, check mathematical display geometry, bilingual controls, data downloads, graph paths and mobile overflow; they do not verify public HTTP hosting. New CI browser and math jobs are defined; their remote results are separate from local test evidence. Stage 04 remote CI passed, Pages setup failed. Actual hosted deployment still requires enabling GitHub Pages using GitHub Actions in repository settings.
