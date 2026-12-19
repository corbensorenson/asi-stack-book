# FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness

| Field | Value |
|---|---|
| Source ID | `ext_flashattention_2022` |
| Publication | [Primary source](https://arxiv.org/abs/2205.14135) |
| Passage checked on December 18, 2026 | [Original paper](https://arxiv.org/pdf/2205.14135#page=6) |

## Thesis

Tiling exact attention can remove intermediate transfers to high-bandwidth memory.

## Mechanisms

Maintain softmax statistics over tiles and rescale partial results as the maximum changes. The full score matrix need not live in device memory.

## Evidence

Algorithm 1 and Theorem 1 establish the computation. Figure 2 examines GPT-2 medium forward and backward traffic on an A100.

## Failure Modes

Training kernel measurements cannot price an entire single-token serving request.

## Book Chapters Supported

- [Fast Generation Architectures](../../chapters/fast-generation-architectures.qmd)

## Claims To Add Or Update

Maintain softmax statistics over tiles and rescale partial results as the maximum changes. Training kernel measurements cannot price an entire single-token serving request.

## Open Questions

Which shapes save enough traffic to offset synchronization and launch overhead?
