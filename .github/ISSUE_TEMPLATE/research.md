---
name: Research proposal / 科研提案
about: Submit a bounded, reviewable experiment proposal or reproducible result.
title: '[Research] '
labels: ''
assignees: ''
---

## Question / 研究问题
Describe the mathematical question and limitations.

## Proposal JSON / 结构化提案
Use `schemas/research-proposal.schema.json` and the approved templates in `docs/research-protocol.md`.

## Evidence / 计算证据
Attach the exported JSON report (not arbitrary executable code), source commit, and independent Python replay output.

## Human review / 人工审核
- [ ] Assumptions and parameter bounds are appropriate.
- [ ] Negative results and budget exhaustion are reported.
- [ ] Independent replay matches; mathematical interpretation respects scope.
- [ ] Existing experiments remain intact; no untrusted execution or automatic publication.

A reviewer must explicitly assess the claim before any contribution is merged.
