# Actor, Judge, or Teacher? Understanding Decision Models in Long-Horizon Agents

| Field | Value |
|---|---|
| Source ID | `ext_decision_model_teacher_2026` |
| Publication | Liu et al. (2026). [Primary source](https://arxiv.org/abs/2611.17167v1) |
| Passage reviewed | Section 3 and Tables 2–3 |

## Thesis

Table 3 reports 71.4% WebShop success for the 1.5B policy trained with hindsight progress scores versus 56.8% for the reported GRPO comparator.

## Mechanisms

A judge scores progress with access to the completed trajectory. Reinforcement learning uses its feedback.

## Evidence

Section 3 and Tables 2–3. Table 3 reports 71.4% WebShop success for the 1.5B policy trained with hindsight progress scores versus 56.8% for the reported GRPO comparator.

## Failure Modes

The outcome-only baseline is taken from prior work. Full-trajectory feedback sees later outcomes at training time. It supplies a reward signal rather than a target action distribution.

## Book Chapters Supported

- [Routing Heads and Specialist Cores](../../chapters/routing-heads-and-specialist-cores.qmd)

## Claims To Add Or Update

Source-reported comparison under the chapter’s existing support state.

## Open Questions

Which baseline qualifies at the same error and deployment budget on the target workload?
