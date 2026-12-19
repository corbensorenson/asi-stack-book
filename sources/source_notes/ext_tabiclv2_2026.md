# TabICLv2: A better, faster, scalable, and open tabular foundation model

| Field | Value |
|---|---|
| Source ID | `ext_tabiclv2_2026` |
| Publication | Qu et al. (2026). [Primary source](https://arxiv.org/abs/2602.11139) |
| Passage checked on December 13, 2026 | [Abstract (v2)](https://arxiv.org/abs/2602.11139v2) |

## Thesis

TabICLv2 uses pretrained in-context prediction for tabular regression and classification.

## Mechanisms

A pretrained model can infer a prediction rule from labelled rows supplied alongside a new row. The choice and size of that context become part of the evaluation.

## Evidence

The paper studies classification and regression and describes changes to synthetic data generation, attention and training. The reported model comparison combines those changes.

## Failure Modes

Reported benchmark rankings depend on the comparison systems, memory and compute budgets.

## Book Chapters Supported

- [Routing Heads and Specialist Cores](../../chapters/routing-heads-and-specialist-cores.qmd)

## Claims To Add Or Update

Specify exactly which labelled examples were available at prediction time. Compare with a tuned tree and a simple threshold using the same information.

## Open Questions

When only past decisions are available, does removing future and same-project examples reverse the ranking?
