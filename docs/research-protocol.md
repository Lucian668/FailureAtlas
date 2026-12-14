# Research protocol v1 · 科研提案与证据协议

Stage 10 provides the executable foundation for AI-assisted research, not an autonomous scientist. A person or an external AI can propose a bounded experiment by producing JSON. No model API is bundled, no agent runs automatically, and no arbitrary generated program is loaded. Only existing, reviewed engines are dispatched.

## Proposal and scope

The exact top-level fields are `schema`, `template`, `settings` and `values`. Use `fa-research-proposal-1`. The JSON Schema in `schemas/research-proposal.schema.json` validates structure; the Python and JavaScript validators additionally require strictly increasing integer settings and enforce all domain and budget limits. Use JSON integers (not decimal/exponent spelling) for Python compatibility. Reject unknown fields, including scripts, source URLs, module names and expressions. A proposal is a controlled sweep, not a natural-language theorem parser.

| Template | Fixed settings | Swept values | Checks |
|---|---|---|---|
| boundary-budget | model: euler/disk; depth 0–10 | 2–5 increasing budgets, 1–4097 | evaluation count, partition total, nondecreasing certified areas |
| counterexample-budget | claim from Stage 08; max_n 1–6 (matrix 1–2); mode minimum/shrink | 2–5 increasing budgets, 1–10000 | budget, exact witness predicate, persistent discovery, identical minimum witness when found in minimum mode |
| comparison-tolerance | distinct methods a,b; solve_cost 1–16 | 2–5 increasing integer ppm, 1–1000000 | partition total, nondecreasing reliable counts, unchanged stability and assumed cost |
| highdim-budget | model: sphere/plane; dimension 2–8; depth 1–6 | 2–5 increasing budgets, 1–4097 | budget, partition total, nondecreasing certified volumes |

`minimum-consistency` is a conditional check (vacuous when no witness or when shrink mode is used), not evidence of global minimality. `persistent-discovery` is also vacuous when no run finds a witness. A negative result is preserved, not removed or reclassified as a successful discovery. Checks are pre-specified internal invariants; they are not statistical hypothesis tests.

## AI handoff example

An external AI may receive this instruction: “Select one of the registered templates in this protocol. Return exactly one JSON object conforming to the schema. Change only approved settings and choose 2–5 increasing sweep values within the stated bounds. Do not return code, invented results, a proof, or approval.” A reviewer should inspect the resulting proposal before execution. The following commands generate valid defaults, which may be edited and pasted into the bilingual browser workbench.

```sh
python -m failureatlas.research --template boundary-budget --proposal-only > proposal.json
python -m failureatlas.research --proposal proposal.json > research-report.json
python -m failureatlas.research --verify research-report.json
```

## Evidence and approval

`fa-research-report-1` contains the normalized proposal, scope, complete sweep summaries, check records and `awaiting-human-review` or `check-failed`. Counterexample reports also retain witnesses and the full shrink trace. The boundary and comparison summaries do not contain all raw leaves/grid cells; rerun the underlying registered engine to inspect those. All expected values and evidence fields can be independently recomputed in Python from the proposal. Verification checks equality of the canonical report, including status, not authorship or scientific validity. This is not a signed or tamper-proof record; an entirely new valid proposal and result can be constructed.

For reproducibility, retain the Git commit or matching source archive alongside exported evidence. Future engine changes must maintain replay compatibility or explicitly revise the protocol and retain a versioned runner. No report authorizes a repository write. Human review checks assumptions, scope, mathematical interpretation, missing tests, and reproducibility, then a maintainer may open a manual PR. No automatic merge, no arbitrary code execution, no external APIs.

The workbench stores up to five proposals in local browser storage, not server-side data or scientific approval. Export reports for durable evidence. Charts support equally spaced categories or a logarithmic numeric horizontal axis. Stage 11 adds a form editor, proposal/report import (only the proposal is loaded; evidence is regenerated), CSV summaries and comparison by replay of saved proposals using the same template and sweep. The highdim-budget extension uses the existing schema identifier; older Stage 10 runners cannot execute the new template, while old proposals retain their semantics.

## 中文审核说明

提案必须在已注册的模型和命题范围内选择；参数序列为 2–5 个严格递增的整数。第三类提案使用 ppm 单位，10000 对应 0.01。浏览器内部检查通过不等于独立验证，也不意味着结论具有普遍性。由独立 Python 实现复算后，人工检查假设、证据范围与负结果，再按贡献规范提交 PR。研究日志只保存在当前浏览器，不会自动上传；请将证据 JSON 与对应源代码版本一并保存。
