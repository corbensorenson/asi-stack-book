# AWQ: Activation-aware Weight Quantization for LLM Compression and Acceleration

| Field | Value |
|---|---|
| Source ID | `ext_awq_2023` |
| Publication | [Primary source](https://arxiv.org/abs/2306.00978) |
| Passage checked on December 18, 2026 | [Original abstract](https://arxiv.org/abs/2306.00978v6) |

## Thesis

Activation information can guide low-bit weight quantization.

## Mechanisms

Estimate important channels from activation magnitudes and search channel scalings to reduce distortion from grouping weights.

## Evidence

The authors describe protecting salient weights and compare low-bit weight-only methods on language and domain benchmarks in the paper abstract.

## Failure Modes

The calibration distribution and deployed kernels matter. Compression alone establishes neither a speed gain nor preservation of exact identifiers.

## Book Chapters Supported

- [Fast Generation Architectures](../../chapters/fast-generation-architectures.qmd)

## Claims To Add Or Update

Estimate important channels from activation magnitudes and search channel scalings to reduce distortion from grouping weights. The calibration distribution and deployed kernels matter.

## Open Questions

Would the chosen scales survive a shift from ordinary prose to rare numeric identifiers?
