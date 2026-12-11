# Evaluating and Benchmarking the System One Model Jev

| Field | Value |
|---|---|
| Source ID | `ext_jev_benchmark_2026` |
| Publication | Deußer et al. (2026). [Primary source](https://arxiv.org/abs/2609.37647v2) |
| Passage reviewed | Table 3 and section 6 |

## Thesis

Table 3 gives UNFAIR-ToS micro-F1 of 0.499 at threshold 0.5 and 0.748 after per-question tuning for Jev 1.13.0.

## Mechanisms

The evaluators hold templates fixed and score identical requests with Jev and two comparison models.

## Evidence

Table 3 and section 6. Table 3 gives UNFAIR-ToS micro-F1 of 0.499 at threshold 0.5 and 0.748 after per-question tuning for Jev 1.13.0.

## Failure Modes

Thresholds use a separate 1,000-example training/validation sample. Qwen also improves with tuning. A threshold gain alone cannot establish probability calibration.

## Book Chapters Supported

- [Routing Heads and Specialist Cores](../../chapters/routing-heads-and-specialist-cores.qmd)

## Claims To Add Or Update

Source-reported comparison under the chapter’s existing support state.

## Open Questions

Which baseline qualifies at the same error and deployment budget on the target workload?
