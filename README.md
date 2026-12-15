# FailureAtlas

**Find where models fail. Understand why. Preserve the evidence.**

An open-source research workbench for mathematical counterexamples, algorithmic reliability and empirical model failure analysis. Run experiments, inspect individual errors, compare versions and archive reproducible evidence in a single bilingual workspace.

**[Launch FailureAtlas Studio](https://lucian668.github.io/FailureAtlas/studio/)** · [简体中文](README_CN.md) · [Documentation](docs/README.md) · [Changelog](CHANGELOG.md)

[![CI](https://github.com/Lucian668/FailureAtlas/actions/workflows/ci.yml/badge.svg)](https://github.com/Lucian668/FailureAtlas/actions/workflows/ci.yml)
[![Pages](https://github.com/Lucian668/FailureAtlas/actions/workflows/deploy.yml/badge.svg)](https://github.com/Lucian668/FailureAtlas/actions/workflows/deploy.yml)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)

## What you can do

| Workspace | Research task |
| --- | --- |
| [Research Notebook](https://lucian668.github.io/FailureAtlas/studio/#notebook) | Share datasets across text, LaTeX, code and scientific charts. Archive runs, compare metrics and export reproducible figures, SVG and LaTeX tables. |
| [Data Studio](https://lucian668.github.io/FailureAtlas/studio/#data) | Discover high-error subgroups, inspect repaired/new/persistent failures, and decompose cross-domain error gaps on common support and check omission sensitivity. |
| [Prediction correction](https://lucian668.github.io/FailureAtlas/studio/#correction) | Freeze discovery rules, fit bounded corrections and evaluate a final holdout with paired/group bootstrap. |
| [Code testing](https://lucian668.github.io/FailureAtlas/studio/#code) | Execute trusted JS, TS or Python; compare expected/reference outputs, generate stress cases and minimize supported failure witnesses. |
| [Certification & repair](https://lucian668.github.io/FailureAtlas/studio/#repair) | Explore exact bounds for supported quadratic models, reliable regions and minimum-cost feasible interventions. |
| [My projects](https://lucian668.github.io/FailureAtlas/studio/#projects) | Review research questions, criteria, execution history and evidence gaps in a project cockpit; trace archived evidence relationships, reopen experiments and export verifiable evidence packages. |

The [experiment library](https://lucian668.github.io/FailureAtlas/index.html#directory) also includes numerical analysis, optimization, statistics, finite counterexamples, dynamics, ML robustness and a curated mechanism graph.

## Research workflow

```mermaid
flowchart LR
    A[Define cohort and criterion] --> B[Run or import predictions]
    B --> C[Locate failure samples]
    C --> D[Compare competing explanations]
    D --> E[Validate or retain negative result]
    E --> F[Archive evidence]
```

For a quick first experience, create a project, open Data Studio and load a **synthetic example**. Then archive the report and reopen it from My projects. To use your own data, follow the [input formats and research protocols](docs/README.md).

## Run locally

Python 3.10+ and Node.js 22 recommended. Core Python reference experiments use the standard library.

```bash
git clone https://github.com/Lucian668/FailureAtlas.git
cd FailureAtlas
npm install --ignore-scripts
npm run runtime:build
python -m failureatlas build
python -m http.server --directory website 8000
```

Open <http://localhost:8000/studio/>. Switch English / 简体中文 in the header. Python browser execution requires the pinned Pyodide runtime on first use.

Reference CLI and checks:

```bash
python -m failureatlas list
python -m failureatlas run FA-NUM-0001 --value 1.2
python -m unittest discover -s tests -v
node --test tests/*.cjs
python -m failureatlas verify
```

## Evidence, privacy and limitations

- Projects are browser-local; export backups before clearing site data. Reports include inputs and may contain sensitive research data.
- Importing a report never executes its code. Only run trusted source; browser isolation is not a production security sandbox.
- Recomputed report consistency, historical output, finite search certificates and independent empirical replication are different evidence grades.
- Freeze cohorts, support thresholds and evaluation criteria before viewing outcomes. Descriptive decomposition and weight sensitivity are not causal identification or significance tests.
- Synthetic demos illustrate algorithms and UI; they are not real-world performance benchmarks. Some mathematical tools are limited to curated model families.

## Development

[Documentation index](docs/README.md) · [Roadmap](ROADMAP.md) · [Contributing](CONTRIBUTING.md) · [Releases](https://github.com/Lucian668/FailureAtlas/releases)

Python reference engines and CLI: `failureatlas/`; browser application: `website/`; versioned schemas: `schemas/`; regression tests: `tests/`; CI and hosted verification: `.github/workflows/`.

Apache-2.0 — see [LICENSE](LICENSE). External datasets retain their own licenses.
