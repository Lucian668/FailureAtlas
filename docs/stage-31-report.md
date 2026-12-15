# Stage 31 — Project research cockpit

The existing My projects workspace now begins with a project-specific cockpit, replacing the code-only metric strip. The overview also offers direct entry to projects; no new primary navigation route was added.

The read model derives four mutually exclusive asset counts, the selected frozen research question, cohort and competing explanations, criterion-by-criterion assessments and evidence links, recorded decision and suggested navigation, up to five execution records, and unresolved saved Notebook asset references. Switch the protocol without mixing assessments from different versions. The newest decision means the first matching snapshot in archive order, not a trusted timestamp. Before a decision is recorded, criteria are unassessed, distinct from a recorded unknown. The cockpit is not a scientific validity score or a new persisted state. It neither executes code nor writes a new decision. Evidence links jump to the exact archived asset; decision and export actions reuse existing workspaces.

The layout reflows for tablet and mobile, with English and Chinese labels. All existing archive/import schemas remain unchanged.

## Verification

Three new model checks passed against the actual fetched branch model: protocol isolation and unknown versus unassessed; archive ordering and project isolation; dangling Notebook links and archived run outcomes. A private six-asset historical package was also read and validated with the branch model, with recorded decision and missing-evidence counts retained. No private contents or hashes are included in the public repository. This verifies the model projection, not an interactive private browser session. Chromium regression for the public synthetic fixture covers project switching, evidence links, decision navigation and mobile width; full CI and hosted deployment are required before claiming browser acceptance.

The four asset groups classify artifact types, not evidence strength. Generic model assets may include provenance or recorded comparisons; the count does not imply a raw dataset or independently verified result. The reference-integrity panel checks saved Notebook references only; it does not verify external files, provenance or scientific validity.
