# Stage 13 — Unified Studio and Code Testing Laboratory

## Design decisions

The root now redirects to `/studio/` on ordinary HTTP(S) visits without a query or hash. `index.html?legacy=1`, existing experiment links, and standalone tools remain accessible. Studio provides a stable task-grouped sidebar, bilingual breadcrumb, Ctrl+K command search, overview and recent-run summary. Existing first-party modules are lazily embedded in same-origin frames, with duplicate headers removed and a harmonized palette. This is a migration shell, not a complete single-page rewrite: module-specific state and styles still exist. Frames stay mounted during navigation; new code testing is native to Studio. Standalone links and shared language selection preserve compatibility. New visualizations use real verdicts and measured browser execution durations, not illustrative data.

## Tests performed locally

- 75 Python unittest tests, 51 Node tests (including 5 independent output-verifier tests and 8 new judge tests).
- Eight original Python experiments rebuilt, verified, schema checked; 17-entry experiment directory verified; 36 LaTeX MathJax-generated MathML formulas checked. All nine existing Chromium offline regression scripts completed with exit code 0.
- Actual Chromium offline page integration: JS and the real TypeScript 5.8.3 compiler, explicit expected output, differential generation, wrong answers, syntax/runtime errors, dead-loop timeout, cancellation, output cap, opaque worker origin and blocked external fetch, forged default worker message ignored, file uploads, report export, bilingual layout, and local storage *fixture* save/restore. Compiler fetched through an offline fixture serving the actual compiler source.
- The example deliberately ignores negative summands. Actual default verdicts: PASS, WRONG, PASS, WRONG; second case expected `2`, actual `5`; corrected candidate passes the two failing inputs. The independent Python verifier accepts the exported original report and rejects changed verdicts or inputs in tests.

## Not established locally

Real HTTP navigation is blocked by this environment, and jsDelivr DNS is unavailable. The new HTTP route/state/real storage check and the real Pyodide smoke check are wired into CI but are not reported as local passes. Python is preview; a CDN/initialization failure must not be labeled a code failure. Firefox/Safari, hardened security auditing and hard memory limits are not complete. JS/TS network block was tested for a fetch to an external origin, not claimed as a comprehensive security proof. No cloud execution or project-wide shared artifact repository yet.

See [code testing protocol](code-testing-protocol.md) for the evidence contract and limits.
