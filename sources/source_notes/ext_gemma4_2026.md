# Gemma 4 Technical Report

| Field | Value |
|---|---|
| Source ID | `ext_gemma4_2026` |
| Publication | [Primary source](https://arxiv.org/pdf/2607.02770) |
| Passage checked on December 21, 2026 | [Table 1](https://arxiv.org/pdf/2607.02770) |

## Thesis

Embedding, language and modality budgets require separate accounting.

## Mechanisms

The 26B design combines a shared path and eight selected experts.

## Evidence

Table 1. See the [pinned source ledger](../../assets/architecture/sources.json) and [checkpoint profiles](../../assets/architecture/layers.json) for the corresponding config and interpretation.

## Failure Modes

Effective memory and activated matrix weights use different conventions.

## Book Chapters Supported

- [Replaceable Cognitive Substrates](../../chapters/replaceable-cognitive-substrates-beyond-transformer-monoculture.qmd#parameter-history)

## Claims To Add Or Update

Use this as an external comparator. Effective memory and activated matrix weights use different conventions.

## Open Questions

Does the proposed implementation preserve the relevant state and satisfy the same workload under measured cost?
