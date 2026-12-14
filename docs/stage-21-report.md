# Stage 21 — optional shared Python session

## Design

A notebook can explicitly opt into a shared Python session. Python cells are run in user-selected order; the worker is reused until reset. JavaScript, TypeScript and ordinary independent Python execution remain unchanged. Each cell receives the selected CSV/TSV as stdin and `fa_asset_text` (empty if no asset is selected). Variables assigned by earlier cells can be reused by later cells. The state is in memory only and does not survive page reload, notebook replacement, project change, cancellation, timeout or an execution error. Edits do not implicitly rerun cells; saved observations are not independently verified and cannot restore interpreter state.

The transport uses a sandboxed iframe, a dedicated Worker and a private MessageChannel. Only explicit run actions initialize it. Requests are serialized, stale responses are ignored, output is bounded to 65,536 characters per stream, and execution has a 200–5,000 ms limit (runtime initialization separately limited to 45 seconds). Reset removes the iframe and closes the channel. This is not a production-grade sandbox; run only trusted code. The pinned Pyodide runtime is downloaded from a CDN; no strict memory quota or scientific-package manager has been added.

## Reproduction

Enable shared Python and attach a dataset with `truth,prediction` columns to the first cell:

```python
import csv, io
rows = list(csv.DictReader(io.StringIO(fa_asset_text)))
errors = [abs(float(r['prediction']) - float(r['truth'])) for r in rows]
```

In a second cell (no dataset required):

```python
print(sum(errors) / len(errors))
```

The CI test uses two rows (1,4 and 2,3) with expected MAE 2.0. This is an expected result, not a locally observed Python/WASM execution.

## Verification

- 93 Python tests and 114 Node tests passed locally, including six new session controller tests.
- Chromium test passed using the actual iframe/Worker/MessageChannel with an explicitly simulated Pyodide API: shared transport, reset, cancellation, project switch and bilingual mobile checks.
- Existing Notebook Chromium regression passed, including real JavaScript execution, shared dataset and export.
- Local CDN DNS resolution failed; actual Pyodide/WASM session execution is not locally verified. `scripts/python_session_runtime_smoke.py` exercises real CSV parsing, globals, stdin/stderr, reset and timeout recovery in CI. The public Pages smoke test checks the kernel controls. Prior Stage 20 CI and Pages deployment completed successfully.
- No new scientific algorithm or real-data benchmark is claimed in this release. NumPy/Pandas/SciPy integration, cell dependency tracking, run-all and persistent package state across reloads remain future work.
