# FailureAtlas documentation / 文档索引

[English README](../README.md) · [中文 README](../README_CN.md) · [Studio](https://lucian668.github.io/FailureAtlas/studio/)

## Start here / 快速使用

| Task / 任务 | Input / 输入 | Method and verification / 方法与验收 |
|---|---|---|
| Notebook / 科研笔记 | CSV/TSV dataset, text, trusted code, math | [Notebook](stage-19-report.md), [charts](stage-20-report.md), [Python session](stage-21-report.md) |
| Experiment history / 实验历史 | Executed or imported run JSON | [Evidence readiness](stage-22-report.md), [pipeline](stage-23-report.md), [history and comparison](stage-24-report.md) |
| Paired errors / 配对错例 | One row per ID, shared truth, baseline and candidate predictions | [Paired audit](stage-25-report.md) |
| Cross-domain error gaps / 跨域误差 | Predefined disjoint stratum ID, sample and error counts in A and B | [Common support and decomposition](stage-26-report.md), [omission sensitivity](stage-27-report.md) |
| Research decisions / 科研裁决 | Frozen criteria, explicit assessments and linked evidence | [Research ledger](stage-28-report.md) |
| Portable evidence / 可移植证据 | One project, SHA-256 manifest, offline verification, Markdown index | [Evidence package](stage-29-report.md) |
| Historical acceptance / 历史证据验收 | Two run exports, retrospective review, portable package and checks | [Acceptance](stage-30-report.md) |
| Project cockpit / 科研项目驾驶舱 | Project-scoped criteria, decisions, run records and reference gaps | [Cockpit](stage-31-report.md) |
| Publication figures / 论文图表 | Paired difference, editable appearance, SVG/CSV/LaTeX, frozen figure evidence | [Publication figures](stage-32-report.md) |
| Evidence graph / 证据图谱 | Recorded references, historical assessments, source gaps and node tracing | [Evidence graph](stage-33-report.md) |
| Failure subgroup search / 失效子群 | Truth, prediction, features, discovery/validation | [Data Studio](stage-15-report.md) |
| Correction / 预测修复 | Truth, prediction, discovery/fit/test | [Frozen correction](stage-17-report.md), [statistical audit](stage-18-report.md) |
| Code testing / 代码测试 | Trusted source, expected outputs or reference | [Code protocol](code-testing-protocol.md), [project workflow](stage-14-report.md) |
| Certification & repair / 认证与修复 | Supported quadratic margin and constraints | [Certification](stage-12-report.md), [repair](stage-16-report.md) |

## Minimal data contracts / 最小输入样例

Paired prediction table (synthetic):
```csv
id,truth,baseline,candidate,group
s1,A,B,A,north
s2,B,B,A,south
```

Cross-domain count table (synthetic):
```csv
stratum,n_a,errors_a,n_b,errors_b
low,80,8,20,4
high,20,10,80,48
A-only,10,3,0,0
B-only,0,0,10,8
```

Column mapping is editable. IDs must be unique. Counts must be nonnegative integers with errors no greater than samples. Choose common-support thresholds before inspecting outcome differences. A row of zero count in one domain does not estimate its error rate.

## Methods and architecture / 方法与架构

- [Experiment evidence protocol](experiment-protocol.md)
- [Counterexample protocol](counterexample-protocol.md)
- [Mechanism graph protocol](graph-protocol.md)
- [Research proposal protocol](research-protocol.md)
- [Trusted plugin SDK](plugin-sdk.md)
- [Roadmap](../ROADMAP.md), [contributing](../CONTRIBUTING.md), [changelog](../CHANGELOG.md)

## Development archive / 历史阶段

| Foundations | Research tools | Integrated workspaces |
|---|---|---|
| [02](stage-02-report.md) Search | [10](stage-10-report.md) Research | [19](stage-19-report.md) Notebook |
| [03](stage-03-report.md) Labs | [11](stage-11-report.md) Directory | [20](stage-20-report.md) Visualization |
| [04](stage-04-report.md) Boundary | [12](stage-12-report.md) Certification | [21](stage-21-report.md) Python |
| [05](stage-05-report.md) Graph | [13](stage-13-report.md) Code testing | [22](stage-22-report.md) Readiness |
| [06](stage-06-report.md) Design/SDK | [14](stage-14-report.md) Projects | [23](stage-23-report.md) Pipeline |
| [07](stage-07-report.md) ML | [15](stage-15-report.md) Data | [24](stage-24-report.md) History |
| [08](stage-08-report.md) Counterexamples | [16](stage-16-report.md) Repair | [25](stage-25-report.md) Paired |
| [09](stage-09-report.md) Comparison | [17](stage-17-report.md) Correction · [18](stage-18-report.md) Inference | [26](stage-26-report.md) Shift · [27](stage-27-report.md) Robustness · [28](stage-28-report.md) Decisions · [29](stage-29-report.md) Packages · [30](stage-30-report.md) Acceptance · [31](stage-31-report.md) Cockpit · [32](stage-32-report.md) Figures · [33](stage-33-report.md) Graph |

[Previous full English README](https://github.com/Lucian668/FailureAtlas/blob/03d3fb7ea1640f6dc84c2d776384a176efd35a5e/README.md) · [Previous Chinese README](https://github.com/Lucian668/FailureAtlas/blob/03d3fb7ea1640f6dc84c2d776384a176efd35a5e/README_CN.md) · [Previous roadmap](https://github.com/Lucian668/FailureAtlas/blob/03d3fb7ea1640f6dc84c2d776384a176efd35a5e/ROADMAP.md). Historical reports retain their original limits and test status; consult current CI and Pages runs for the latest deployment.
