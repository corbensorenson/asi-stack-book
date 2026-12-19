# Data Schedules and Learning Rate Schedules Should Be Designed Together

| Field | Value |
|---|---|
| Source ID | `ext_data_lr_schedules_2026` |
| Publication | Wen et al. (2026). [Primary source](https://arxiv.org/html/2610.29348v2) |
| Earlier review | Abstract and Appendix A model configurations. |
| Passage checked on December 13, 2026 | [Abstract](https://arxiv.org/html/2610.29348v2) |

## Thesis

At fixed compute and specialist-token budget, the ordering of early mixing and terminal specialization by final specialist loss reversed under a change in the learning-rate schedule.

## Mechanisms

A token presented early and the same token presented during cooldown can induce different updates. Compare both data orders under each learning-rate schedule.

## Evidence

The authors held total compute and specialist tokens fixed. Changing the learning-rate schedule could reverse which order minimized the final specialist loss.

## Failure Modes

The objective was specialist prediction loss. Conversation quality and skill retention require separate measurements.

## Book Chapters Supported

- [Curriculum comparison in Governed Model Training](../../chapters/governed-model-training-distributed-optimization-and-scaling.qmd#training-curriculum-order)

## Claims To Add Or Update

Report the four cells of the order-by-schedule comparison before recommending when to specialize.

## Open Questions

Does the preferred order survive a change in decay schedule when the decision requires retaining general skills as well?
