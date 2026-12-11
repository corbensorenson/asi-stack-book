# What Can't Jev Decide? Probing the Limits of One-Pass Decision Models

| Field | Value |
|---|---|
| Source ID | `ext_jev_one_pass_2026` |
| Publication | Yang et al. (2026). [Primary source](https://arxiv.org/abs/2610.24929v1) |
| Passage reviewed | Sections 3 and 5 |

## Thesis

Controlled record-selection and repeated-update tasks separate finding a record from computing the final state. Jev could confidently follow a stale summary.

## Mechanisms

The probes change record updates or summary freshness while preserving the decision interface.

## Evidence

Sections 3 and 5. Controlled record-selection and repeated-update tasks separate finding a record from computing the final state. Jev could confidently follow a stale summary.

## Failure Modes

Authored streams and evaluated snapshots bound the result. Independent current evidence is needed when the input itself is stale.

## Book Chapters Supported

- [Routing Heads and Specialist Cores](../../chapters/routing-heads-and-specialist-cores.qmd)

## Claims To Add Or Update

Source-reported comparison under the chapter’s existing support state.

## Open Questions

Which baseline qualifies at the same error and deployment budget on the target workload?
