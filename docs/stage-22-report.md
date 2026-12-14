# Stage 22 — Notebook evidence readiness

The Notebook now has a five-state readiness summary: ready (non-code configuration), not run, recorded successful execution, failed execution, and blocked configuration. Missing/wrong project assets, incomplete chart settings, empty code, and oversized code input are reported per cell. JSON audit export describes the current document and observations; it is not a reproduction certificate and does not include the full dataset or interpreter memory.

Editing an already executed shared Python cell resets the kernel and removes all recorded shared Python outputs. Changing an unexecuted new cell preserves the kernel, enabling ordinary incremental notebook use. Moving/removing code, explicit reset, and toggling shared mode conservatively invalidate shared observations. Independent results are retained unless their own cell changes. Outputs are historical observations, including those restored from project snapshots. Rerunning an arbitrary cell is not a dependency-aware replay.

Markdown export preserves the other cells when a chart is incomplete or its dataset is missing. Chart unavailability is explicitly reported.

Verification added: four Node regression cases and an extension of the simulated-runtime Chromium smoke test. This branch has not been locally executed: this editing environment cannot resolve github.com. GitHub CI is the acceptance gate, and no new scientific algorithm, benchmark, or independent verification claim is made.
