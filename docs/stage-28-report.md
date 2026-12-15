# Stage 28 — Research decisions and evidence ledger

## Workflow

Open **My projects → Research decisions & frozen criteria**. Create a project, save a protocol specifying the question, frozen cohort/exclusions, two distinct competing explanations, 1–8 required criteria, and a self-declared prospective or retrospective timing. The protocol is an immutable project artifact. Changing criteria requires a new protocol snapshot.

Select a protocol and assess every criterion as pass, fail or unknown, with a reason. Pass/fail requires one or more links to existing research evidence in the same project (up to eight links per criterion); unknown can explicitly record missing evidence. Choose continue, revise/collect evidence, or archive/stop, with rationale. Continue is gated on all required criteria passing, a deliberately conservative application policy, not an automatic scientific judgment.

The archive validates the protocol and criterion count, evidence types and same-project links on save and restore. Deleting referenced evidence or protocol is blocked while a decision depends on it. The same evidence may support several criteria; the system checks references, not the scientific validity of the human assessment. Decision artifacts can be linked as Notebook evidence and opened from the project ledger. To preserve IDs when moving the research, export and restore the entire project archive; standalone decision JSON cannot be attached as a new item. Existing local archives remain compatible.

Local storage, self-declared timing and dates are not trusted preregistration, blind custody, independent replication, or proof of authorship. No external publication of research data, no automated hypothesis verdict and no rerunning held-out experiments.

## Acceptance

Three additional model tests were executed against the fetched branch project module: archive/restore and reference-preserving deletion; rejection of continue with incomplete evidence or criteria; malformed protocol and cross-project reference rejection. New Chromium smoke regression exercises the protocol form, rejected continue, archive decision and backup restore. CI and hosted deployment remain required before claiming complete acceptance.

The public fixture uses a synthetic code-reduction example. No original sensor predictions, held-out batches or private research records were accessed or published. Alpha.13 release metadata covers Stages 27–28, gated on CI and Pages verification.
