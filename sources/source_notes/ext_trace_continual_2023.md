# TRACE: A Comprehensive Benchmark for Continual Learning in Large Language Models

| Field | Value |
|---|---|
| Source ID | `ext_trace_continual_2023` |
| Publication | [Primary paper](https://arxiv.org/abs/2310.06762) |
| Passage checked on December 13, 2026 | [Abstract (v1)](https://arxiv.org/abs/2310.06762v1) |

## Thesis

Success on the newest task can coexist with losses on earlier tasks.

## Mechanisms

Evaluate earlier tasks after each new training stage. Compare a later task before training on it with a matched model that never saw the earlier sequence.

## Evidence

The benchmark spans eight datasets and considers both learning new tasks and preserving existing capabilities. A final average can hide when a particular ability was lost.

## Failure Modes

Retention and forward-transfer results depend on task order, model and prior exposure.

## Book Chapters Supported

- [Data Engines, Continual Learning, and Unlearning](../../chapters/data-engines-continual-learning-and-unlearning.qmd)

## Claims To Add Or Update

Keep a task-by-checkpoint score table. Distinguish forgetting a previously mastered task from starting a new one with a disadvantage.

## Open Questions

If the same tasks are presented in reverse order, which capabilities still deteriorate and which recover?
