# GQA: Training Generalized Multi-Query Transformer Models from Multi-Head Checkpoints

| Field | Value |
|---|---|
| Source ID | `ext_gqa_2023` |
| Publication | [Primary source](https://arxiv.org/abs/2305.13245) |
| Passage checked on December 18, 2026 | [Original paper](https://arxiv.org/pdf/2305.13245#page=2) |

## Thesis

Grouping query heads reduces the number of distinct key and value heads stored at inference.

## Mechanisms

Each group shares a key head and a value head. The authors initialize from grouped averages of a multi-head checkpoint and continue training.

## Evidence

Page 2 defines the two endpoints and describes the T5.1.1 uptraining experiments.

## Failure Modes

A cache-size ratio cannot predict realized throughput or quality after changing a checkpoint.

## Book Chapters Supported

- [Fast Generation Architectures](../../chapters/fast-generation-architectures.qmd)

## Claims To Add Or Update

Each group shares a key head and a value head. A cache-size ratio cannot predict realized throughput or quality after changing a checkpoint.

## Open Questions

At fixed prompt length how do allocation, bandwidth and task performance change with group count?
