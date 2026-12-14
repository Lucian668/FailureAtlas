# Failure mechanism graph / 失效机制图谱协议

Schema version `1.0.0`; canonical data `website/graph/graph.json`.

## Semantics / 语义

Nodes have stable unique IDs, bilingual titles and descriptions, and one of three kinds: `experiment`, `mechanism`, `scope`. An experiment has a domain, evidence classification, relative executable link and source path. `exact` denotes an exact analytic criterion for the particular model, not that every displayed sample is exact arithmetic. `sampled` denotes finite numerical evidence. `bounded` denotes exact bounded enumeration; a first witness proves minimality within the ordered search, while bounded absence is not global absence.

节点分为实验、数学机理、证据局限。实验的证据标签描述证据性质及适用条件，不能作为统一可靠性排名。精确判据不意味着所有浮点绘图数据都是精确计算。

Each directed edge originates at an experiment and targets a mechanism (`illustrates`) or evidence limitation (`limited_by`). Every edge includes bilingual rationale and an evidence source. The dataset-level `source_revision` pins the existing implementations to an immutable Git commit. The graph describes curated conceptual connections, not a causal discovery algorithm or formal ontology. Edges of the two types must never be conflated.

关系边从实验指向机理或证据局限。每条边都应有独立、具体的中英文解释，并指向已有实现；`source_revision` 固定证据版本。图谱表达人工整理的概念联系，并非因果推断或形式化证明。

The browser searches both language variants independently of interface language. Breadth-first traversal treats permitted edges as undirected for discovery, with one unit of distance per edge; by default only `illustrates` is allowed. This path has minimum edge count, not minimum semantic distance. A path through an evidence limitation does not imply the same cause.

## Contribution / 贡献

1. Establish a reproducible experiment or a precise conceptual connection to an existing experiment.
2. Use an unused ID; keep historical IDs stable. Add both languages, the evidence type and a direct experiment link.
3. Include a mechanism-specific rationale. Use `limited_by` when the relation concerns only evidence scope. Do not add speculative cause edges to improve connectivity.
4. Pin the graph's source revision to a commit containing every referenced implementation. Verify source paths, executable links and all experiment IDs; if experiment code changes, reassess related edges. Multiple source revisions per edge are a future schema extension.
5. Run `node --test tests/test_graph.cjs`, plus all reference checks. An optional Chromium smoke script tests search, language state, path filtering and JSON export.

The first graph intentionally has disconnected components. Structural validation catches missing data, unsafe links, dangling endpoints, duplicates and relationship type errors; human mathematical review remains necessary for claims.
