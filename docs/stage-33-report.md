# Stage 33 — Research evidence graph

The project cockpit opens a collapsible evidence lineage graph, with no new primary navigation. The default review scope shows the selected protocol, its competing explanations, criteria, chosen archived decision, cited assets and upstream recorded references. Select a historical decision to view its own assessments; all-assets mode also displays uncited assets and other decisions' protocol links. Select a node or use the keyboard-operable locator to highlight upstream and downstream reachability; the inspector lists exact adjacent references and jumps to saved assets. The graph uses a bounded scrollable four-lane canvas and bilingual labels. JSON export contains the graph projection and assessment reasons, not embedded raw datasets or executable code. Review sensitive labels before sharing.

## Semantics

Nodes and edges derive from stored fields only. Protocol-to-explanation links are declarations; protocol-to-criterion links define requirements; cited-evidence edges preserve the IDs and recorded assessment status; criterion-to-decision edges preserve pass/fail/unknown. No edge attributes evidence directly to a hypothesis, no causal or empirical support is inferred, and no automated scientific verdict is produced. Before a decision, criteria are unassessed. Other historical decisions in all-assets mode expose their protocol link; select a decision to expand its criteria. Archive order, not timestamp order, controls the default.

Notebook-cell references validate asset type using the existing Notebook validator. Historical run input references check local dataset type and exact frozen input text. Figure source references check dataset type, text and delimiter against embedded source. A missing or mismatched reference is shown separately from recorded research assessment outcomes. A historical run or figure may remain self-contained even when the original local asset is absent. Matching bytes do not prove historical execution or authorship. The graph is derived, does not change archive schemas, execute source, or create decisions.

Graph traversal follows stored directed edges in both directions separately, includes unresolved references, and uses visited sets to terminate on cycles. It reports graph reachability, not inferred support. Large all-assets graphs may require scrolling; the node locator and adjacent-reference inspector provide access without relying on visual edge routing.

## Verification

Three new model tests passed on the actual fetched branch modules: review scope and explicit links, historical decision selection and unassessed status, and matching/mismatched/absent historical sources plus Notebook type mismatch. The private historical project from Stage 30 was also projected using the actual model. Its two absent local source IDs were surfaced without invalidating the embedded run records; assessment statuses were retained. No private records, hashes or findings are published here.

The Chromium regression exercises graph navigation, node selection, reference inspection, JSON export, scope changes, project isolation and existing mobile-width checks. Full CI and hosted deployment remain acceptance gates; model tests do not establish visual quality or browser usability.
