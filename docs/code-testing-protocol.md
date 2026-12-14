# Code testing protocol (Stage 13)

## Why this tool exists

Use Studio → Code testing to test code rather than only read prepared demonstrations. A suite stores a single-file candidate, optional reference, an ordered set of text inputs, an expected-output policy and an execution budget. Import `.js`, `.mjs`, `.ts`, `.py` source, text input/expected-output files, or a suite JSON. Imports never automatically execute. Use Ctrl+Enter to run and Ctrl+K to find another tool. The latest verdict summary is visible beside the run control. Result bars, case buttons and verdict rows select the same evidence. Load failed inputs to repair and rerun the implementation.

## Execution adapters

- **JavaScript:** browser ES2020+ asynchronous script; `stdin`, `readLine()`, `print(...)`, `console.log(...)`. `readLine()` returns `null` at EOF. No Node.js/npm runtime or DOM.
- **TypeScript:** pinned 5.8.3 compiler `transpileModule`; syntax/transpilation errors are reported. This is not full type checking and module dependencies are not supported. `npm run runtime:build` produces the browser compiler and its notices. Pages deployment builds the artifact; the repository does not commit vendor files.
- **Python preview:** pinned Pyodide 0.27.7 via jsDelivr; CPython/WebAssembly adapter, text `input()` / `print()`, no automatic package installs. First use needs the CDN. Local environment could not access the CDN, so the adapter is not claimed verified. A dedicated live-runtime CI job tests input, Unicode stdout and stderr. Network/initialization failure reports unavailable, not a wrong answer. Pyodide docs: https://pyodide.org/en/0.27.7/usage/streams.html

## Safety and limits

This is a trusted-user local tool, NOT a public multi-tenant arbitrary-code execution service. Each candidate or oracle run gets its own sandboxed iframe (`allow-scripts`, never `allow-same-origin`), dedicated blob Worker and private MessageChannel; source is structured-cloned data. A CSP denies network in JS/TS and allows only the pinned Pyodide runtime CDN path in Python. The latter can still intentionally make allowed CDN requests; do not test secrets or untrusted code. No source or test payload is intentionally uploaded to a backend. Native browser isolation and timeouts are not a hardened sandbox, memory quota or defense against browser bugs/resource exhaustion. Avoid untrusted code. Do not add `allow-same-origin` to the runner or execute source in the studio origin. Legacy trusted first-party pages are separately embedded, not used to execute user code.

Execution timer starts after the runtime loads; runtime initialization has a 45-second cap. Each case has 200–5000 ms of execution time, 65,536 UTF-16 code units per source/input/expected/stdout/stderr, max 24 JS/TS cases and 8 Python cases. Differential mode runs reference and candidate independently; durations report candidate execution (TS includes transpilation), not network/runtime setup. Stop removes the active frame and retains completed rows. Timing is browser-dependent; not a fair native language benchmark. No strict memory cap, process isolation, package manager or interactive multi-turn stdin; no C/C++/Java yet.

## Verdict semantics

Exact comparison normalizes CRLF/CR to LF but preserves all other text, including trailing newlines. Token mode splits on ECMAScript whitespace and compares sequences exactly. Numeric mode requires finite decimal/scientific notation tokens, same token count and the asymmetric reference-based tolerance

\[|a-b|\leq\varepsilon_a+\varepsilon_r|b|.\]

A completed run with checking disabled is **unjudged**, not passed. Runtime error, compile error, output limit, timeout, unavailable runtime, reference error and cancellation are separate outcomes. A finite passed suite is not a proof of correctness. A user-supplied reference is only an oracle and may itself be wrong. The deterministic LCG generator supplies integer-list inputs with extreme cases and a fixed seed, not statistically unbiased sampling.

## Evidence and privacy

`fa-code-suite-1` includes language, source, reference, comparison, mode, timeout, atol, rtol and ordered `cases` (`input`, `expected`, `check`). `fa-code-report-1` adds runtime identifier, timestamps, completed rows, output, errors, verdict, first mismatch and completion/cancellation markers. A run uses an immutable snapshot so later edits do not rewrite prior evidence. Reports include source/input: inspect them before sharing. Explicit Save/Restore uses browser-local storage; only the latest summary is stored automatically. No cloud sync. The offline UI test uses a storage fixture; actual reload persistence is checked by the HTTP test.

```bash
python -m failureatlas.codejudge --verify report.json
```

This independent verifier recomputes output comparisons and checks case order/completion, without running the uploaded source. It cannot establish that recorded outputs or runtimes are authentic or that the reference is correct. Re-run the saved suite in the browser for execution replay. CSV export contains case, verdict and duration only.
