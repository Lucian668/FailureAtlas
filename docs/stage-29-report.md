# Stage 29 — Portable research evidence

## Workflow

Open **My projects → Portable research evidence**. Export the current project only as a single versioned JSON file, or export its Markdown evidence index and research decision summary. The unchanged project snapshot reuses the same package digest for both exports in the current page session. Editing the project or reloading the page can produce a new export timestamp and digest; keep the matching JSON and summary together.

The package contains every saved asset in that project, including source, input, archived observations, protocols and decisions. It does not contain unsaved editor state, unrelated projects, live Python variables, external files not saved as assets, or automatically generated figures. Review confidentiality and license restrictions before sharing.

Select a package file to verify it before import. Valid packages can be imported as a new project; the new project ID is allocated locally and all internal asset IDs and their references are retained. No existing project is replaced. The original project ID, date and digest remain in the external package. A missing referenced notebook asset or invalid decision link rejects the package; older browser archive validation remains unchanged. Import is subject to existing local storage and project limits (12 projects, 20 artifacts per project, 3.5 million JSON characters in the archive). No source executes during validation/import.

## Format and integrity

Schema: `fa-evidence-package-1`. A project snapshot and ordered manifest of asset IDs, kinds, validation grades and SHA-256 hashes are included. The package hash covers the entire payload excluding the top-level sha256 field. Canonical JSON v1 sorts object keys by JavaScript UTF-16 ordering, preserves array order, uses JSON.stringify for strings and finite numbers, and encodes the result as UTF-8. This is a local versioned format, not a claim of RFC 8785 compatibility.

Verification recalculates the package hash, reconstructs the normalized project through its existing validators, checks all notebook/decision references, recomputes every manifest entry and compares the complete normalized package. An attacker able to change all data and recompute hashes can still manufacture a valid package. A digest from a separate trusted channel can detect changes relative to that copy; the package is not a signature or proof of historical execution.

Validation grades distinguish deterministic report recomputation, record consistency, historical observations, researcher assertions and structural-only assets. A grade does not establish scientific validity, authorship, or independent replication.

## Offline verification

From the repository root (Node 22 recommended):
```sh
node scripts/verify_evidence.cjs evidence.json
node scripts/verify_evidence.cjs evidence.json --summary > research-summary.md
node scripts/verify_evidence.cjs evidence.json --expected-sha256=HEX_DIGEST
```
Replace HEX_DIGEST with the 64-character digest obtained through a trusted separate channel. The CLI uses the same JavaScript model validators as Studio, running offline with Node WebCrypto. It is a separate execution path, not an independently developed mathematical implementation.

## Validation

Three Stage 29 model tests passed against the actual fetched branch code in an isolated JavaScript runtime using a SHA-256/UTF-8 adapter, including the known null SHA-256 vector. Covered additive import and ID preservation, digest and manifest tampering, and unresolved notebook references. Four Node tests (including actual WebCrypto and CLI subprocess) and an expanded Chromium regression have been committed; full CI and hosted deployment are separate acceptance gates.

No private sensor data or unpublished research assets were included. This stage does not provide ZIP/PDF paper export, automatic redaction, external dataset fetching, code execution verification, or digital signatures.
