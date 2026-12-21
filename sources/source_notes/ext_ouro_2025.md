# Scaling Latent Reasoning via Looped Language Models

| Field | Value |
|---|---|
| Source ID | `ext_ouro_2025` |
| Publication | [Primary source](https://arxiv.org/pdf/2510.25741) |
| Passage checked on December 21, 2026 | [Table 2 and model construction](https://arxiv.org/pdf/2510.25741) |

## Thesis

The 2.6B design has 48 blocks in its repeated stack.

## Mechanisms

Four complete applications of the stack give 192 block applications.

## Evidence

Table 2 and model construction. See the [pinned source ledger](../../assets/architecture/sources.json) and [checkpoint profiles](../../assets/architecture/layers.json) for the corresponding config and interpretation.

## Failure Modes

The card lists 24. Stopping early changes execution depth.

## Book Chapters Supported

- [Replaceable Cognitive Substrates](../../chapters/replaceable-cognitive-substrates-beyond-transformer-monoculture.qmd#parameter-history)

## Claims To Add Or Update

Use this as an external comparator. The card lists 24. Stopping early changes execution depth.

## Open Questions

Does the proposed implementation preserve the relevant state and satisfy the same workload under measured cost?
