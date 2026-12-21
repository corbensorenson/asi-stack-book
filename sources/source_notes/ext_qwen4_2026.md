# Qwen4 35B-A3B model card

| Field | Value |
|---|---|
| Source ID | `ext_qwen4_2026` |
| Publication | [Primary source](https://huggingface.co/Qwen/Qwen4-35B-A3B/blob/c93e56b88723044caa5fb44d752795e41f7a0cc8/README.md) |
| Passage checked on December 21, 2026 | [Model overview and hidden layout](https://huggingface.co/Qwen/Qwen4-35B-A3B/blob/c93e56b88723044caa5fb44d752795e41f7a0cc8/README.md) |

## Thesis

Every fourth sequence operation uses sparse attention.

## Mechanisms

A config label of full_attention alone conceals the index.

## Evidence

Model overview and hidden layout. See the [pinned source ledger](../../assets/architecture/sources.json) and [checkpoint profiles](../../assets/architecture/layers.json) for the corresponding config and interpretation.

## Failure Modes

Card and engineering account use different active and embedding totals.

## Book Chapters Supported

- [Replaceable Cognitive Substrates](../../chapters/replaceable-cognitive-substrates-beyond-transformer-monoculture.qmd#parameter-history)

## Claims To Add Or Update

Use this as an external comparator. Card and engineering account use different active and embedding totals.

## Open Questions

Does the proposed implementation preserve the relevant state and satisfy the same workload under measured cost?
