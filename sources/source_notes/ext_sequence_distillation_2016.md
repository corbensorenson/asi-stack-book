# Sequence-Level Knowledge Distillation

| Field | Value |
|---|---|
| Source ID | `ext_sequence_distillation_2016` |
| Publication | Kim and Rush (2016). [Primary source](https://aclanthology.org/D16-1139/) |
| Passage reviewed | Sections 3–4 of the conference paper |

## Thesis

A translation student can train on a sequence decoded by its teacher. This works with saved outputs even when the full token distribution is unavailable.

## Mechanisms

Sequence training substitutes a decoded teacher translation for the reference target.

## Evidence

Sections 3–4 of the conference paper. A translation student can train on a sequence decoded by its teacher. This works with saved outputs even when the full token distribution is unavailable.

## Failure Modes

The sequence reflects the decoding procedure and omits competing continuations. Translation results do not establish calibration or action safety.

## Book Chapters Supported

- [Compact Generative Systems: Generate, Verify, Repair, and Residual Honesty](../../chapters/compact-generative-systems-and-residual-honesty.qmd)

## Claims To Add Or Update

Source-reported comparison under the chapter’s existing support state.

## Open Questions

Which baseline qualifies at the same error and deployment budget on the target workload?
