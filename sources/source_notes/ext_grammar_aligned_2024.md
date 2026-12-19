# Grammar-Aligned Decoding

| Field | Value |
|---|---|
| Source ID | `ext_grammar_aligned_2024` |
| Publication | Park et al. (2024). [Primary source](https://arxiv.org/abs/2405.21047) |
| Passage checked on December 13, 2026 | [Abstract (v4)](https://arxiv.org/abs/2405.21047v4) |

## Thesis

Local token masks can distort the model distribution conditioned on grammatical completion.

## Mechanisms

Two legal next tokens can lead to very different probabilities of eventually completing a valid string. Removing illegal tokens and renormalizing locally ignores that difference.

## Evidence

The paper describes how local constraints distort sampling and proposes estimating future completion probabilities to better approximate the conditional distribution.

## Failure Modes

Sampling valid strings provides no assurance about the correctness of the selected action.

## Book Chapters Supported

- [Fast Generation Architectures](../../chapters/fast-generation-architectures.qmd)

## Claims To Add Or Update

For a small grammar, enumerate the valid strings and compare their normalized model probabilities with observed frequencies. Check meaning separately.

## Open Questions

When every output parses, which decoder most often preserves an infrequent but necessary option?
