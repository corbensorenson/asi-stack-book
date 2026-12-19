# When Does Confidence-Based Cascade Deferral Suffice?

| Field | Value |
|---|---|
| Source ID | `ext_cascade_deferral_2023` |
| Publication | [Primary source](https://proceedings.neurips.cc/paper_files/paper/2023/file/1f09e1ee5035a4c3fe38a5681cae5815-Paper-Conference.pdf) |
| Passage checked on December 19, 2026 | [Original paper](https://proceedings.neurips.cc/paper_files/paper/2023/file/1f09e1ee5035a4c3fe38a5681cae5815-Paper-Conference.pdf#page=5) |

## Thesis

Confidence in the initial prediction can miss the comparative value of deferral.

## Mechanisms

Compare the conditional losses of both routes after charging for the additional call.

## Evidence

Sections 3 and 4 compare the optimal decision with a confidence threshold.

## Failure Modes

Classifier comparisons do not directly measure the value of correcting rounding in one fitted head.

## Book Chapters Supported

- [Fast Generation Architectures](../../chapters/fast-generation-architectures.qmd)

## Claims To Add Or Update

Compare the conditional losses of both routes after charging for the additional call. Classifier comparisons do not directly measure the value of correcting rounding in one fitted head.

## Open Questions

Can agreement increase while accuracy falls at a fixed deferral rate?
