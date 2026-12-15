# Stage 30 — Historical evidence acceptance

Stage 30 checks the actual research workflow rather than adding a new workspace. Two previously exported historical run records can be validated, compared, attached to a retrospective protocol and decision, packaged, verified, restored into a separate project, and checked for reference protection. No archived source is executed. The public regression uses synthetic records and deliberately inert source; private research files are not committed.

## Local acceptance

Use Node 22 or later, from the repository root:

```sh
node scripts/accept_historical_runs.cjs BASE.json CANDIDATE.json REVIEW.json NEW_OUTPUT_DIR
node scripts/verify_evidence.cjs NEW_OUTPUT_DIR/evidence.json
```

The review file uses schema `fa-historical-acceptance-review-1` with `projectName`, `exportedAt`, `expected` (array of objects containing cellId, key, delta, tolerance), `protocol` (fa-research-protocol-1, retrospective timing), and `decision` (fa-research-decision-1 with protocolId "protocol"). The reviewer supplies criteria, assessments and rationale. Available evidence IDs are baseline, candidate, comparison and source-manifest. The command does not infer a scientific verdict. A numeric expectation checks the recorded output difference, not the underlying empirical result.

The command generates an evidence JSON, exact recorded comparison, research summary and acceptance record in a new output directory only after checking run schemas, expected differences, evidence package integrity, non-destructive import, storage roundtrip, tamper rejection and reference protection. Original run file byte hashes are included. No existing output is overwritten. A file-system write failure can leave a partial new directory; inspect errors before sharing.

## Findings and limits

A private case acceptance used recovered historical aggregate exports. Actual repository notebook and project model modules validated the records, compared recorded numbers, generated and verified a six-asset package, imported it alongside an existing project, round-tripped storage and rejected a modified rationale. The package digest matched independent native Node SHA-256 construction. The repository model test used a SHA-256/UTF-8 adapter in a JavaScript isolate. No private file contents, hashes, or experimental findings are published here. No new model training, independent empirical replication, per-stratum recomputation, or private browser import is claimed. The public CLI regression and browser acceptance are separate CI gates.

Stage 29's original Chromium test timed out during download because the offline fixture was loaded by set_content on about:blank, without a secure context for WebCrypto. Its regression now serves the exact offline fixture through a routed HTTPS origin and asserts availability of native SubtleCrypto; it does not bypass hashing. Confirm the rerun before merging. Stage 30 must follow Stage 29 acceptance and deployment.
