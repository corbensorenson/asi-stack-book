# Efficiently Scaling Transformer Inference

| Field | Value |
|---|---|
| Source ID | `ext_scaling_transformer_inference_2022` |
| Publication | [Primary source](https://arxiv.org/abs/2211.05102) |
| Passage checked on December 18, 2026 | [Original paper](https://arxiv.org/pdf/2211.05102#page=8) |

## Thesis

Sequence length, batch size and partitioning change the latency and cost tradeoff.

## Mechanisms

Account separately for reading weights, reading cached state and moving activations between chips. Compare latency with work per chip.

## Evidence

The PaLM experiments use TPU v4 systems. Page 8 describes the interconnect and attention-head padding needed for some partitions.

## Failure Modes

A placement tuned on a TPU topology supplies no latency measurement for a laptop or a GPU server.

## Book Chapters Supported

- [Fast Generation Architectures](../../chapters/fast-generation-architectures.qmd)

## Claims To Add Or Update

Account separately for reading weights, reading cached state and moving activations between chips. A placement tuned on a TPU topology supplies no latency measurement for a laptop or a GPU server.

## Open Questions

At which batch size does additional communication cancel weight reuse?
