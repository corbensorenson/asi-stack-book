# DoReMi: Optimizing Data Mixtures Speeds Up Language Model Pretraining

| Field | Value |
|---|---|
| Source ID | `ext_doremi_2023` |
| Publication | Xie et al. (2023). [Primary source](https://arxiv.org/abs/2305.10429) |
| Passage checked on December 13, 2026 | [Abstract (v4)](https://arxiv.org/abs/2305.10429v4) |

## Thesis

DoReMi learns domain weights with a proxy and uses them to sample data for a larger model.

## Mechanisms

Train a proxy to adjust domain weights according to excess loss relative to a reference. Use those weights to resample data for the larger model.

## Evidence

The reported experiment transfers weights from a 280 million parameter proxy to an 8 billion parameter model. The comparison changes domain proportions.

## Failure Modes

Benefits depend on the reference losses, domains and scales used in the experiment.

## Book Chapters Supported

- [Governed Model Training, Distributed Optimization, and Scaling](../../chapters/governed-model-training-distributed-optimization-and-scaling.qmd)

## Claims To Add Or Update

Compare a learned mixture with a fixed mixture under a total compute budget that includes reference and proxy training.

## Open Questions

Would a cheaper fixed mixture win if it could spend the selection budget on additional training?
