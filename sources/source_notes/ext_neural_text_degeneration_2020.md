# The Curious Case of Neural Text Degeneration

| Field | Value |
|---|---|
| Source ID | `ext_neural_text_degeneration_2020` |
| Publication | [Primary paper](https://arxiv.org/abs/1904.09751) |
| Passage checked on December 13, 2026 | [Abstract (v2)](https://arxiv.org/abs/1904.09751v2) |

## Thesis

The decoding rule can change the quality of open-ended text while the model weights stay fixed.

## Mechanisms

At each step nucleus sampling keeps the smallest high-probability set whose cumulative probability reaches a chosen threshold. Its size varies with the model’s uncertainty.

## Evidence

The authors compare generation strategies and document repetition under likelihood-oriented decoding. The comparison concerns generated text at fixed weights.

## Failure Modes

Open-ended text quality and repetition do not measure exact quotation and tool semantics.

## Book Chapters Supported

- [Fast Generation Architectures](../../chapters/fast-generation-architectures.qmd)

## Claims To Add Or Update

Measure repetition and literal fidelity separately. A decoder that produces more varied prose may alter a string the user needs copied exactly.

## Open Questions

At the same output budget, which sampling threshold preserves quoted identifiers while reducing repeated passages?
