# RegMix: Data Mixture as Regression for Language Model Pre-training

| Field | Value |
|---|---|
| Source ID | `ext_regmix_2024` |
| Publication | Liu et al. (2024). [Primary source](https://arxiv.org/abs/2407.01492) |
| Passage reviewed | Authors’ abstract |

## Thesis

RegMix trains small models on different data mixtures and predicts the mixture ranking at larger scales.

## Failure Modes

Search has its own compute cost. The study does not test transfer to controllers with hundreds of parameters.

## Book Chapters Supported

- [Governed Model Training, Distributed Optimization, and Scaling](../../chapters/governed-model-training-distributed-optimization-and-scaling.qmd)
