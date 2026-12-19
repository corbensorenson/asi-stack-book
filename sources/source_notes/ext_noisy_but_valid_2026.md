# Noisy but Valid: Robust Statistical Evaluation of LLMs with Imperfect Judges

| Field | Value |
|---|---|
| Source ID | `ext_noisy_but_valid_2026` |
| Publication | Feng et al. (2026). [Primary source](https://arxiv.org/abs/2601.20913) |
| Passage checked on December 13, 2026 | [Abstract (v1)](https://arxiv.org/abs/2601.20913v1) |

## Thesis

The authors use a human calibration sample to estimate judge error rates in a test of a failure threshold.

## Mechanisms

Estimate how often the judge flags real failures and how often it flags successes. Use the uncertainty in those estimates when deciding whether the measured rate clears a threshold.

## Evidence

The authors derive a test using a smaller human-labelled calibration set and a larger judge-labelled set. The error guarantee depends on the assumptions of that test.

## Failure Modes

Certification power depends on judge quality and calibration uncertainty. The chapter’s normal interval is a separate teaching calculation.

## Book Chapters Supported

- [Benchmark Ratchets and Anti-Goodhart Evidence](../../chapters/benchmark-ratchets-and-anti-goodhart-evidence.qmd)

## Claims To Add Or Update

Specify which verdict counts as positive and how the calibration sample was drawn. Keep the chapter’s illustrative interval separate from the paper’s test.

## Open Questions

Would additional human labels change a borderline decision more than another thousand automated judgments?
