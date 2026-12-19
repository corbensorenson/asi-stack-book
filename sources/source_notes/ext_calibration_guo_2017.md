# On Calibration of Modern Neural Networks

| Field | Value |
|---|---|
| Source ID | `ext_calibration_guo_2017` |
| Publication | [Primary source](https://proceedings.mlr.press/v70/guo17a/guo17a.pdf) |
| Passage checked on December 19, 2026 | [Original paper](https://proceedings.mlr.press/v70/guo17a/guo17a.pdf#page=1) |

## Thesis

Predictive confidence can disagree with observed accuracy.

## Mechanisms

Fit a temperature to adjust logits on a separate calibration set.

## Evidence

The abstract reports post-processing comparisons for image and document classifiers.

## Failure Modes

Temperature scaling on one population gives no guarantee after a sensor fails.

## Book Chapters Supported

- [Evidence States and Claim Discipline](../../chapters/evidence-states-and-claim-discipline.qmd)

## Claims To Add Or Update

Fit a temperature to adjust logits on a separate calibration set. Temperature scaling on one population gives no guarantee after a sensor fails.

## Open Questions

How often does the preferred calibration rule change between sites?
