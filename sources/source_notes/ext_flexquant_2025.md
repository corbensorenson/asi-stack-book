# FlexQuant: A Flexible and Efficient Dynamic Precision Switching Framework for LLM Quantization

| Field | Value |
|---|---|
| Source ID | `ext_flexquant_2025` |
| Publication | [Primary source](https://arxiv.org/abs/2506.12024v3) |
| Passage checked on December 19, 2026 | [Original paper](https://arxiv.org/pdf/2506.12024v3#page=6) |

## Thesis

An entropy signal can control precision changes during generation.

## Mechanisms

The token policy compares a moving window of transformed uncertainty scores against a threshold.

## Evidence

Section 4.4 describes a 20-token moving window during decoding.

## Failure Modes

A sequential trigger does not give an exact allocation over a known batch of character contexts.

## Book Chapters Supported

- [Fast Generation Architectures](../../chapters/fast-generation-architectures.qmd)

## Claims To Add Or Update

The token policy compares a moving window of transformed uncertainty scores against a threshold. A sequential trigger does not give an exact allocation over a known batch of character contexts.

## Open Questions

What happens to both error types when a sudden topic change reaches the middle of the window?
