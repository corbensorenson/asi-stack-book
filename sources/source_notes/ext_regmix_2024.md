# RegMix: Data Mixture as Regression for Language Model Pre-training

| Field | Value |
|---|---|
| Source ID | `ext_regmix_2024` |
| Publication | Liu et al. (2024). [Primary source](https://arxiv.org/abs/2407.01492) |
| Passage checked on December 13, 2026 | [Abstract (v2)](https://arxiv.org/abs/2407.01492v2) |

## Thesis

RegMix trains small models on different data mixtures and predicts the mixture ranking at larger scales.

## Mechanisms

Fit a regression from mixture proportions to proxy performance. Choose a promising untried mixture and train a larger model to check the prediction.

## Evidence

The authors trained 512 one-million-parameter models with one billion tokens apiece for the regression study. The large-model result is a separate test of the selected mixture.

## Failure Modes

Search has its own compute cost. The study does not test transfer to controllers with hundreds of parameters.

## Book Chapters Supported

- [Governed Model Training, Distributed Optimization, and Scaling](../../chapters/governed-model-training-distributed-optimization-and-scaling.qmd)

## Claims To Add Or Update

Report the selection budget and the final run budget separately. Hold out mixtures when assessing how reliably the proxy ranks them.

## Open Questions

How often does the predicted winner beat a uniform mixture across fresh seeds once both searches pay for selection?
