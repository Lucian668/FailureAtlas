# Contributing

Open an experiment proposal Issue with claim, assumptions, expected failure, metric, threshold, evidence, license and computational cost. Discuss the criterion before running tests. Add a pure deterministic runner and registry entry in `failureatlas/experiments.py`, matching `schemas/experiment.schema.json` and `schemas/result.schema.json`. Preserve identifiers. Add independent mathematical or algorithmic checks to `tests/`, run the test suite and regenerate the website data. Submit a PR with rationale and any limitations. Keep dependencies minimal; never submit sensitive data, credentials, or unlicensed material. New scientific claims require source attribution and reviewer verification. Alpha maintainers should review every contribution before merging.

## Graph contributions

Use [the graph protocol](docs/graph-protocol.md) for mechanism and evidence-scope relations. Run `node --test tests/test_graph.cjs`; every new relation needs bilingual rationale and a pinned implementation source.

For mathematical formulas edit `website/shared/formulas.json`, regenerate with `npm run math:build` and check the generated output. Keep English/Chinese navigation and content aligned and run the four browser smoke tests after UI changes. Trusted local plugin contributions must follow [SDK v1](docs/plugin-sdk.md); registration does not imply automatic publication or certification.
