# Curriculum Learning for LLM Pretraining: An Analysis of Learning Dynamics

| Field | Value |
|---|---|
| Source ID | `ext_pretraining_learning_dynamics_2026` |
| Publication | Elgaar and Amiri (2026). [Primary source](https://arxiv.org/abs/2601.21698v2) |
| Earlier review | Revised abstract and reverse-order comparison. |
| Passage checked on December 13, 2026 | [Abstract (v2)](https://arxiv.org/abs/2601.21698v2) |

## Thesis

The authors compared linguistically defined curricula with random order across model sizes and found that direction mattered in the verb-variation control.

## Mechanisms

Order a corpus by linguistic features and compare training trajectories with random order. Reversing the same ordering tests whether direction matters.

## Evidence

The authors report similar phases of learning but differences in time spent in each phase. The reversed verb-variation condition gives a check on direction.

## Failure Modes

The 300B-token pretraining regime and linguistic criteria differ from a small assistant continuation.

## Book Chapters Supported

- [Curriculum comparison in Governed Model Training](../../chapters/governed-model-training-distributed-optimization-and-scaling.qmd#training-curriculum-order)

## Claims To Add Or Update

A lower loss early in training can reflect a change in timing. Compare checkpoints at matched token counts and include a final retention test.

## Open Questions

If an apparent head start has vanished by the last checkpoint, does it still reduce the compute required to meet a prespecified target?
