# Learned Prefix Caching for Efficient LLM Inference

| Field | Value |
|---|---|
| Source ID | `ext_learned_prefix_caching_2025` |
| Publication | [Primary source](https://papers.nips.cc/paper_files/paper/2025/file/414f642a1ea9350006669774cba9bcd4-Paper-Conference.pdf) |
| Passage checked on December 19, 2026 | [Original paper](https://papers.nips.cc/paper_files/paper/2025/file/414f642a1ea9350006669774cba9bcd4-Paper-Conference.pdf#page=2) |

## Thesis

Conversation content can inform predictions about future turns.

## Mechanisms

The eviction policy uses learned estimates of whether a conversation will continue.

## Evidence

Pages 2 and 3 motivate continuation prediction and introduce the design.

## Failure Modes

Anonymous block traces cannot recover this content signal.

## Book Chapters Supported

- [Fast Generation Architectures](../../chapters/fast-generation-architectures.qmd)

## Claims To Add Or Update

The eviction policy uses learned estimates of whether a conversation will continue. Anonymous block traces cannot recover this content signal.

## Open Questions

What is the incremental value of content over a baseline with access to past prefix lengths alone?
