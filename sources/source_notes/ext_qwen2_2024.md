# Qwen2 Technical Report

| Field | Value |
|---|---|
| Source ID | `ext_qwen2_2024` |
| Publication | [Primary source](https://arxiv.org/pdf/2407.10671) |
| Passage checked on December 21, 2026 | [Table 1 and section 2](https://arxiv.org/pdf/2407.10671) |

## Thesis

The two 28-block siblings change the feed-forward capacity at fixed residual width.

## Mechanisms

The shared intermediate width already includes eight expert equivalents.

## Evidence

Table 1 and section 2. See the [pinned source ledger](../../assets/architecture/sources.json) and [checkpoint profiles](../../assets/architecture/layers.json) for the corresponding config and interpretation.

## Failure Modes

Matrix arithmetic excludes the router, embeddings and runtime.

## Book Chapters Supported

- [Replaceable Cognitive Substrates](../../chapters/replaceable-cognitive-substrates-beyond-transformer-monoculture.qmd#parameter-history)

## Claims To Add Or Update

Use this as an external comparator. Matrix arithmetic excludes the router, embeddings and runtime.

## Open Questions

Does the proposed implementation preserve the relevant state and satisfy the same workload under measured cost?
