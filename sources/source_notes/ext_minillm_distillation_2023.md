# MiniLLM: On-Policy Distillation of Large Language Models

| Field | Value |
|---|---|
| Source ID | `ext_minillm_distillation_2023` |
| Publication | Gu et al. (2023). [Primary source](https://arxiv.org/abs/2306.08543) |
| Passage reviewed | Objective and on-policy optimization |

## Thesis

MiniLLM evaluates teacher and student on student-generated trajectories and optimizes reverse KL in its generative distillation method.

## Mechanisms

Sampling from the student exposes the teacher to prefixes the deployed student may actually visit.

## Evidence

Objective and on-policy optimization. MiniLLM evaluates teacher and student on student-generated trajectories and optimizes reverse KL in its generative distillation method.

## Failure Modes

The method requires teacher probability access. Reported instruction-following results concern the tested families and do not predict a gain for tiny classifiers.

## Book Chapters Supported

- [Compact Generative Systems: Generate, Verify, Repair, and Residual Honesty](../../chapters/compact-generative-systems-and-residual-honesty.qmd)

## Claims To Add Or Update

Source-reported comparison under the chapter’s existing support state.

## Open Questions

Which baseline qualifies at the same error and deployment budget on the target workload?
