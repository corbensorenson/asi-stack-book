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

For local KV heads use `text_config.num_key_value_heads` in the [12B config](https://huggingface.co/google/gemma-4-12B-it/blob/43c9d014b231474fa7212dbb48a762566c2b255d/config.json) and [31B config](https://huggingface.co/google/gemma-4-31B-it/blob/842da3794eaa0b77d5f08bae87a17459d91ff475/config.json). They give eight and sixteen respectively. The global override and head width are separate. Physical cache allocation requires runtime evidence.

## Failure Modes

Effective memory and activated matrix weights use different conventions.

## Book Chapters Supported

- [Replaceable Cognitive Substrates](../../chapters/replaceable-cognitive-substrates-beyond-transformer-monoculture.qmd#parameter-history)

## Claims To Add Or Update

Use this as an external comparator. Effective memory and activated matrix weights use different conventions.

## Open Questions

Does the proposed implementation preserve the relevant state and satisfy the same workload under measured cost?
