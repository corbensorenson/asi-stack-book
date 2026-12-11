# Policy Distillation

| Field | Value |
|---|---|
| Source ID | `ext_policy_distillation_2015` |
| Publication | Rusu et al. (2015). [Primary source](https://arxiv.org/abs/1511.06295) |
| Passage reviewed | Sections 3–4 and Table 1 |

## Thesis

Students learn action preferences from DQN teachers. The study compares teacher targets and also tests consolidation across Atari games.

## Mechanisms

The teacher supplies Q-values on saved states. Student training can use a softened action distribution.

## Evidence

Sections 3–4 and Table 1. Students learn action preferences from DQN teachers. The study compares teacher targets and also tests consolidation across Atari games.

## Failure Modes

Teacher scores depend on states, action spaces and games. Agreement on sampled states leaves closed-loop control performance open.

## Book Chapters Supported

- [Compact Generative Systems: Generate, Verify, Repair, and Residual Honesty](../../chapters/compact-generative-systems-and-residual-honesty.qmd)

## Claims To Add Or Update

Source-reported comparison under the chapter’s existing support state.

## Open Questions

Which baseline qualifies at the same error and deployment budget on the target workload?
