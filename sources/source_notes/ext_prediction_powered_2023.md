# Prediction-Powered Inference

| Field | Value |
|---|---|
| Source ID | `ext_prediction_powered_2023` |
| Publication | Angelopoulos et al. (2023). [Primary source](https://arxiv.org/abs/2301.09633) |
| Passage checked on December 13, 2026 | [Abstract (v4)](https://arxiv.org/abs/2301.09633v4) |

## Thesis

Paired reference labels can correct an estimate derived from predictions on a larger sample.

## Mechanisms

For a mean, average the predictions on the large sample and add the average reference label minus prediction on a representative paired sample. A judge that scores too generously then receives a downward correction.

## Evidence

The paper develops inference for several targets, including means. The correction uses observed errors on labelled examples. Extra predictions alone cannot estimate those errors.

## Failure Modes

Precision depends on prediction errors and the design of the labeled sample.

## Book Chapters Supported

- [Benchmark Ratchets and Anti-Goodhart Evidence](../../chapters/benchmark-ratchets-and-anti-goodhart-evidence.qmd)

## Claims To Add Or Update

Keep both labels on each calibration item. A signed average correction and the fraction of times two labels disagree answer different questions.

## Open Questions

Could equal numbers of false positives and false negatives hide large, opposite biases across task families?
