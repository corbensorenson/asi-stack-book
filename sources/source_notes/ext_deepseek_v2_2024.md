# DeepSeek-V2: A Strong, Economical, and Efficient Mixture-of-Experts Language Model

| Field | Value |
|---|---|
| Source ID | `ext_deepseek_v2_2024` |
| Publication | [Primary source](https://arxiv.org/abs/2405.04434) |
| Passage checked on December 18, 2026 | [Original paper](https://arxiv.org/pdf/2405.04434#page=8) |

## Thesis

Multi-head latent attention can store a compressed joint representation of keys and values.

## Mechanisms

Use a low-rank projection and separate position-sensitive key information from the latent content.

## Evidence

Pages 7–8 derive the compression and explain how rotary position dependence interferes with absorbing a projection into the query path.

## Failure Modes

The report changes several aspects of the model. End-to-end throughput cannot be attributed to latent attention alone.

## Book Chapters Supported

- [Fast Generation Architectures](../../chapters/fast-generation-architectures.qmd)

## Claims To Add Or Update

Use a low-rank projection and separate position-sensitive key information from the latent content. The report changes several aspects of the model.

## Open Questions

What separate positional state and temporary materialization does the runtime actually allocate?
