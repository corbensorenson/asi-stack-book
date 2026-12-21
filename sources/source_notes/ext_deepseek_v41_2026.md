# DeepSeek-V4.1-Flash technical report

| Field | Value |
|---|---|
| Source ID | `ext_deepseek_v41_2026` |
| Publication | [Primary source](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash/blob/main/DeepSeek_V41_Tech_Report.pdf) |
| Passage checked on December 21, 2026 | [Abstract and sections 2.1–2.4](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash/blob/main/DeepSeek_V41_Tech_Report.pdf) |

## Thesis

Prompt reading and generation have different activation budgets.

## Mechanisms

The causal encoder feeds the decoder. DSpark has a separate three-block drafter.

## Evidence

Abstract and sections 2.1–2.4. See the [pinned source ledger](../../assets/architecture/sources.json) and [checkpoint profiles](../../assets/architecture/layers.json) for the corresponding config and interpretation.

## Failure Modes

A short tail still needs replay. Activation counts do not give elapsed time.

## Book Chapters Supported

- [Replaceable Cognitive Substrates](../../chapters/replaceable-cognitive-substrates-beyond-transformer-monoculture.qmd#parameter-history)

## Claims To Add Or Update

Use this as an external comparator. A short tail still needs replay. Activation counts do not give elapsed time.

## Open Questions

Does the proposed implementation preserve the relevant state and satisfy the same workload under measured cost?
