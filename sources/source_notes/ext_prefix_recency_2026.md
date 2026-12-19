# When Fancy Eviction Fails: Rethinking Cache Replacement For LLM Prefix Reuse

| Field | Value |
|---|---|
| Source ID | `ext_prefix_recency_2026` |
| Publication | [Primary source](https://arxiv.org/abs/2609.28870v3) |
| Passage checked on December 19, 2026 | [Original paper](https://arxiv.org/pdf/2609.28870v3#page=10) |

## Thesis

Recency is a strong baseline for prefix caching on the traces studied.

## Mechanisms

A probationary queue can protect a working set from state requested only once.

## Evidence

Section 5.1 discusses the dependence of quick demotion on one-hit traffic.

## Failure Modes

The objective can change once a separate pool charges for each placement.

## Book Chapters Supported

- [Fast Generation Architectures](../../chapters/fast-generation-architectures.qmd)

## Claims To Add Or Update

A probationary queue can protect a working set from state requested only once. The objective can change once a separate pool charges for each placement.

## Open Questions

At what transfer price do two policies with different hit counts exchange rank?
