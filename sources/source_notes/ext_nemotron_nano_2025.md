# NVIDIA Nemotron Nano 9B v2 model card

| Field | Value |
|---|---|
| Source ID | `ext_nemotron_nano_2025` |
| Publication | [Primary source](https://huggingface.co/nvidia/NVIDIA-Nemotron-Nano-9B-v2/blob/6533e8de2c68e4536bf7c411d7a3ce5734111476/README.md) |
| Passage checked on December 21, 2026 | [Model architecture and hybrid_override_pattern in config](https://huggingface.co/nvidia/NVIDIA-Nemotron-Nano-9B-v2/blob/6533e8de2c68e4536bf7c411d7a3ce5734111476/README.md) |

## Thesis

The stack combines Mamba-2 and MLP slots with four attention operations.

## Mechanisms

Compare operator schedules before comparing depths.

## Evidence

Model architecture and hybrid_override_pattern in config. See the [pinned source ledger](../../assets/architecture/sources.json) and [checkpoint profiles](../../assets/architecture/layers.json) for the corresponding config and interpretation.

## Failure Modes

These slots are unlike complete attention plus feed-forward blocks.

## Book Chapters Supported

- [Replaceable Cognitive Substrates](../../chapters/replaceable-cognitive-substrates-beyond-transformer-monoculture.qmd#parameter-history)

## Claims To Add Or Update

Use this as an external comparator. These slots are unlike complete attention plus feed-forward blocks.

## Open Questions

Does the proposed implementation preserve the relevant state and satisfy the same workload under measured cost?
