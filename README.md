# FailureAtlas

**Where knowledge meets its limits.**

An open atlas of executable counterexamples, algorithmic failure boundaries, and mathematical explanations. Change a parameter, inspect the result, reproduce it locally. The alpha ships eight Python reference experiments across numerical analysis, statistics, and optimization, with a 400-point Euler stability phase map, plus two live dynamical-system experiments and an interactive counterexample workbench.

[中文说明](README_CN.md) · [Roadmap](ROADMAP.md) · [Contributing](CONTRIBUTING.md)

## Shared Python kernel (Stage 21)

In Research Notebook, enable **Share variables between Python cells**, then explicitly run Python cells in order. The selected dataset is available as `fa_asset_text` and stdin. Reset, project switch, timeout, cancellation and errors discard the session. Snapshots store observations, not variables. Trusted code only; first use downloads Pyodide. Local browser transport tests use a simulated runtime; real Python integration is covered by a separate CI job. [Details](docs/stage-21-report.md).

## Scientific visualization (Stage 20)

In [Research Notebook](https://lucian668.github.io/FailureAtlas/studio/#notebook), select a shared dataset and create a scientific chart: histogram, scatter, grouped box plot or Pearson correlation matrix. Inspect marks, export SVG and numerical JSON, or preview/filter the dataset and export filtered CSV. [Methods and limits](docs/stage-20-report.md).

## Research Notebook (Stage 19)

[Open the notebook](https://lucian668.github.io/FailureAtlas/studio/#notebook). Create a sample project or upload a CSV/TSV once and reuse it in code cells, numeric histograms, Data Studio and Prediction correction. Save explicit notebook snapshots containing text, LaTeX sources, code, asset links and recorded outputs; export Markdown. Reviewed formula presets render as MathML. By default code cells use fresh isolated workers; Stage 21 adds optional shared Python sessions. For a `discovery` / `fit` / `test` dataset, the diagnostic handoff excludes test rows and maps fit to validation; correction receives the original dataset. [Protocol and validation](docs/stage-19-report.md).

## Statistical reliability audit (Stage 18)

Open [Prediction correction](https://lucian668.github.io/FailureAtlas/studio/#correction), reveal a frozen final-test result, then run the statistical audit. Paired row or whole-group bootstrap, four fixed contrasts, optional Bonferroni-adjusted percentile intervals, linked forest plot and resampling histogram, JSON/CSV export and validated project archive. See [method, limitations and benchmarks](docs/stage-18-report.md).

```sh
python -m failureatlas.inference --verify examples/inference/demo-report.json
```

## Prediction correction (Stage 17)

[Open prediction correction](https://lucian668.github.io/FailureAtlas/studio/#correction). Import an explicit `discovery` / `fit` / `test` CSV or TSV, optionally enforce disjoint group IDs, pre-register a correction cap, freeze a discovery rule and fit a bounded median residual. Reveal final-test results only after freezing; compare no change, global offset and local offset, inspect worsened rows, export and archive evidence. No random split or post-test method selection is performed. The browser holds the file; this is procedural separation, not cryptographic blinding. [Protocol and benchmark](docs/stage-17-report.md).

```sh
python -m failureatlas.correction --verify examples/correction/demo-report.json
```

## Repair Studio (Stage 16)

[Open certified repair](https://lucian668.github.io/FailureAtlas/studio/#repair). Define or import a sparse quadratic margin, assign intervention weights, lock variables, and choose a required margin. Exact dyadic branch-and-bound reports a continuous lower cost bound and a feasible upper witness, with explicit unresolved/infeasible distinctions. Linked slice, convergence and intervention plan; export LaTeX and replayable JSON or archive in a project. See [Stage 16 report](docs/stage-16-report.md).

```sh
python -m failureatlas.repair --verify examples/repair/coupled-evidence.json
```

## Data Studio (Stage 15)

[Open model diagnostics](https://lucian668.github.io/FailureAtlas/studio/#data). Import your own CSV/TSV of ground truth, predictions and explanatory variables. Search high-error subgroups on discovery rows only, evaluate frozen rules on validation rows, inspect linked charts and samples, export evidence and restore it from a local research project. Explicit `discovery`/`validation` split columns are recommended for grouped or temporal data. The synthetic demo is not a real-world model benchmark. Results are descriptive, not causal or significance tests. See [Stage 15 report](docs/stage-15-report.md).

```sh
python -m failureatlas.data_audit --verify examples/data/synthetic-audit.json
```

## FailureAtlas Studio (Stage 13)

[Open the unified workspace](https://lucian668.github.io/FailureAtlas/studio/). Ordinary visits to the site root now open Studio; existing experiment deep links and `?legacy=1` continue working. Test your own JS / TS source, or try the Python preview, against expected outputs or reference code. Generate deterministic stress inputs, inspect per-case verdicts and durations, reload failed inputs, and export a reproducible test suite/report. Source, input and expected-output text imports never execute automatically. Use `Ctrl+K` for task search.

For local TypeScript support run `npm install --ignore-scripts`, `npm run runtime:build`, then `python -m http.server --directory website 8000`. Python preview requires the pinned Pyodide CDN; local execution has not yet been independently verified. Only run trusted code. See [code testing protocol](docs/code-testing-protocol.md) and [Stage 13 report](docs/stage-13-report.md).

## Certificate Studio (Stage 12)

**Use your own model**, not only a built-in example. Open [Certificate Studio](https://lucian668.github.io/FailureAtlas/labs/certify/) (or `website/labs/certify/` from the local site). Define a sparse quadratic margin over a normalized 2–6 dimensional cube. Compare three exact enclosure strategies, inspect a section and certified distance to failure, and export the whole partition, convergence CSV, LaTeX, and replayable evidence. No backend or arbitrary code execution. [Method and benchmark report](docs/stage-12-report.md).

```sh
python -m failureatlas.certify --proposal examples/quadratic_margin.json > certificate.json
python -m failureatlas.certify --verify certificate.json
```

## Quick start

Python 3.10+; no third-party runtime dependencies. From the repository root:

```sh
python -m failureatlas list
python -m failureatlas run FA-NUM-0001 --value 1.2
python -m unittest discover -s tests -v
python -m failureatlas build
python -m failureatlas verify
python -m http.server --directory website 8000
```

Open http://localhost:8000. The website reads a generated JSON artifact and requires no external service. Slider values are discrete precomputed configurations, not on-demand arbitrary parameter execution. You can optionally install the CLI with `python -m pip install -e .`.

The header language selector switches between English and Simplified Chinese without resetting the experiment, filter or parameter. Preferences are saved in browser local storage when available. JSON exports retain canonical language-independent keys and English source explanations.

## Live discovery labs (Stage 03)

Open `http://localhost:8000/labs/` or use the Discovery labs navigation link. The browser runs dependency-free JavaScript kernels for Newton basins of z³−1, Logistic bifurcation and finite-time Lyapunov estimates, and minimal coin counterexample search with custom denominations. The labs are separate from the Python registry and share the main site’s English / Chinese preference. Numerical basin colors and finite-time exponents are sampled evidence, not mathematical proofs.

Run `node --test tests/test_labs.cjs` (Node 18+) for six numerical and exact-search tests. Optional `python scripts/labs_browser_smoke.py` checks the actual page offline using Chromium. See [Stage 03 report](docs/stage-03-report.md).

## Certified 2D boundary explorer (Stage 04)

Open `http://localhost:8000/boundaries/` or follow Boundary explorer in the navigation. A budgeted breadth-first quadtree classifies complete boxes using exact integer extrema for two analytic models (Euler stability and a circular test boundary). Unknown boxes remain explicit; reported reliable and failure areas are lower bounds, and their sum with unknown area is the whole domain. Python and JavaScript return identical partitions for tested inputs.

```sh
python -m failureatlas.boundary2d --model euler --depth 8 --budget 1025
node --test tests/test_labs.cjs tests/test_boundary2d.cjs
```

See [Stage 04 report](docs/stage-04-report.md) for derivations, quantitative results, limitations and local browser checks. This is not yet a general black-box certification engine.

## Failure mechanism graph (Stage 05)

Open `http://localhost:8000/graph/` or follow Mechanism graph in the navigation. The bilingual graph includes all ten existing experiments, nine mathematical mechanisms and two evidence limitations, connected by 21 curated links. Search either language, inspect direct neighbors and the pinned source revision, find shortest connection paths (mechanism-only by default), and export the canonical JSON. These are explanatory associations, not inferred causal claims.

Run `node --test tests/test_graph.cjs` to verify structure, evidence types, stable links and experiment coverage. See [graph protocol](docs/graph-protocol.md) and [Stage 05 report](docs/stage-05-report.md).

## Unified workspaces and LaTeX (Stage 06)

The overview now offers four task-based entrances: reference experiments, live labs, certified boundaries and mechanism graph. All pages use one navigation and paper-style design system, share language preferences, and retain existing deep links. The reviewed formula sources live in `website/shared/formulas.json`; MathJax 3.2.2 compiles them into native MathML, committed in `website/shared/formulas.js`. Runtime rendering requires no CDN or downloadable fonts. Modern browsers with MathML support render the formulas directly; visual typography depends on the installed math font. To edit formulas: `npm install --ignore-scripts`, `npm run math:build`, `npm run math:check`.

## Trusted plugin SDK v1 (Stage 06)

`failureatlas.plugins` exposes a versioned bilingual manifest, an explicit local callable registry, strict result validation, reserved IDs and deterministic replay checks. Run `python -m examples.plugin_demo`. The demonstration is not counted as a new catalog experiment and does not automatically enter the website or graph. This is a trusted-code API, not an untrusted-code sandbox; do not run plugins from unknown sources. See [Plugin SDK](docs/plugin-sdk.md) and [Stage 06 report](docs/stage-06-report.md).

## Search tools

```sh
python -m failureatlas boundary --lambda 2 --lo .1 --hi 1.8 --grid 13
python -m failureatlas counterexample --coins 1 3 4 --max-amount 100
```

The boundary search refines sampled sign changes within an evaluation budget; it can miss tangencies or hidden crossings. Root existence assumes continuity. The counterexample search proves minimality by exact dynamic programming and ordered enumeration; a bounded search without a witness does not establish global optimality. See [Stage 02 report](docs/stage-02-report.md).

## Experiments

| ID | Experiment | Criterion |
|---|---|---|
| FA-NUM-0001 | Explicit Euler | Exact amplification factor |
| FA-NUM-0002 | Finite differences | Absolute error tolerance 1e-5 |
| FA-NUM-0003 | Runge phenomenon | Sampled grid error tolerance 0.2 |
| FA-NUM-0004 | Jacobi | Spectral radius, with singular boundary noted |
| FA-OPT-0001 | Gradient descent | Exact quadratic contraction factor |
| FA-OPT-0002 | Greedy coins | Exact dynamic-programming optimum |
| FA-STAT-0001 | Multiple testing | Family-wise error under independent true nulls |
| FA-STAT-0002 | Simpson reversal | Sign of aggregate advantage |

Statuses are experiment-specific; they are not universal reliability scores. Numerical error thresholds are pedagogical choices. No theorem is inferred from a finite parameter grid. See [evidence protocol](docs/experiment-protocol.md).

## Architecture

`failureatlas/` is the reference implementation and CLI; `schemas/` describes the versioned result and experiment data; `tests/` contains mathematical and structural checks; `website/` is a static interactive UI; `.github/workflows/` contains CI, scheduled verification, and Pages deployment. The Python build is the source of the original catalog plots; the live discovery labs have their own deterministic JavaScript kernels.

## Developer checks

Optional: `python -m pip install jsonschema playwright`, `python scripts/check_schema.py`, `python -m playwright install chromium`, `python scripts/browser_smoke.py`. The browser smoke test inlines the actual local HTML/CSS/JS and uses the generated JSON as a fetch fixture; it checks UI interactions, not HTTP deployment.

## Deploy

Create a public GitHub repository, push the source, and select **Settings → Pages → Build and deployment → Source → GitHub Actions**. The deployment workflow rebuilds the atlas before uploading. Scheduled workflows verify the experiments but do not generate artificial commits. The alpha does not include an automatic experiment-generation agent.

## License

Apache-2.0. External datasets, if added later, need separate provenance and license records. No external datasets are bundled in this release.

## Machine learning robustness (Stage 07)

From Live Laboratories, open the ML research track (`/labs/ml/`). Three controlled synthetic population experiments cover two-prototype 1-NN distance concentration, population shortcut selection under shift, and confidence calibration. They are not benchmarks on trained real-data models. The browser runs deterministic calculations; the independent Python reference uses exact combinatorial counts for the distance model. All three expose bilingual explanations, LaTeX formulas and JSON export.

```sh
python -m failureatlas.ml dimension --d 32
python -m failureatlas.ml shift --train .95 --test .1
python -m failureatlas.ml calibration --scale 2 --temp 2
node --test tests/test_ml.cjs
```

See [Stage 07 report](docs/stage-07-report.md). The original eight reference experiments and two dynamical-system experiments are retained.

## Mathematical counterexamples (Stage 08)

Open the Counterexample laboratory from Live Laboratories (`/labs/counterexamples/`). Search three curated implications over labelled simple graphs (1–6 vertices) and integer matrix pairs (order 1–2, entries −1, 0, 1). Ordered enumeration certifies the minimum in its finite ordering; dense-first search supports local witness simplification. No-witness outcomes distinguish an exhausted finite domain from an exhausted evaluation budget. Browser reports are exact and replayable with the independent Python CLI:

```sh
python -m failureatlas.counterexamples --claim zero-product --max-n 2 --mode shrink > witness.json
python -m failureatlas.counterexamples --verify witness.json
node --test tests/test_counterexamples.cjs
```

See [counterexample protocol](docs/counterexample-protocol.md) and [Stage 08 report](docs/stage-08-report.md). This is a finite, curated discovery engine, not a parser or theorem prover for arbitrary claims.

## Reliability comparison (Stage 09)

Open the Method reliability benchmark from Live Laboratories (`/labs/compare/`). Compare explicit Euler, explicit midpoint, classical RK4 and implicit Euler on the same scalar decay problem, fixed time horizon and 4,096 discrete scenarios. Reliability requires strict asymptotic stability and an endpoint absolute error below or equal to the chosen tolerance. Cost is a transparent RHS/implicit-solve model, not measured time. The interactive map and Pareto summary are reproducible without external services.

```sh
python -m failureatlas.compare --a euler --b rk4 --tolerance .01 --solve-cost 4
node --test tests/test_compare.cjs
```

See [Stage 09 report](docs/stage-09-report.md). This is a controlled scalar benchmark, not a ranking of general ODE solvers.

## Research studio (Stage 10)

Open `http://localhost:8000/labs/research/` from Discovery labs. The bilingual workbench accepts bounded JSON proposals, executes controlled sweeps over three existing engines, checks pre-specified invariants, preserves negative results, and exports independently replayable evidence. It is a template-based foundation for external AI proposals, not a connected LLM or an autonomous research agent. No generated code or automatic publication.

```sh
python -m failureatlas.research --template boundary-budget --proposal-only > proposal.json
python -m failureatlas.research --proposal proposal.json > research-report.json
python -m failureatlas.research --verify research-report.json
```

See [research protocol](docs/research-protocol.md), [proposal schema](schemas/research-proposal.schema.json) and [Stage 10 report](docs/stage-10-report.md).

## Stage 11 — interactive research and unified experiment directory

The home page indexes all 17 reviewed experiment nodes from the mechanism graph, including live labs. Search both languages and linked mechanisms, filter by domain or evidence type, and follow the direct experiment link. Press `/` to focus search. The research workspace now offers a visual parameter editor, quick presets, advanced JSON editing, JSON import, category/log axes, point selection, legend toggles, CSV export and saved-study comparison. Comparisons replay proposals with matching template and sweep; they are not uploaded or approved automatically.

A fourth template `highdim-budget` certifies sign regions for two monotone polynomials on `[0,1]^d` (2–8 dimensions), with exact dyadic volumes and budget-limited longest-axis bisection. The interactive 2D section fixes the other coordinates and does not estimate the full volume.

```sh
python -m failureatlas.research --template highdim-budget > study.json
python -m failureatlas.research --verify study.json
python scripts/build_directory.py --check
```

See [Stage 11 report](docs/stage-11-report.md) for mathematical bounds, limitations and validation.

### Project-based discovery
Create a project in Studio, run differential tests, archive the report, select a wrong answer, and minimize the structured integer-list input. Restore the witness as a new test and compare archived complete runs with matching expectations. Projects are browser-local; export JSON backups. See [Stage 14 report](docs/stage-14-report.md).
