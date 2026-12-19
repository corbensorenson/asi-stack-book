# Selective Question Answering under Domain Shift

| Field | Value |
|---|---|
| Source ID | `ext_selective_qa_shift_2020` |
| Publication | [Primary paper](https://aclanthology.org/2020.acl-main.503/) |
| Passage checked on December 13, 2026 | [Abstract](https://aclanthology.org/2020.acl-main.503/) |

## Thesis

A model’s own confidence can be a poor guide to when it should abstain on unfamiliar questions.

## Mechanisms

Train a calibrator to predict whether an answer is wrong, using examples that include domain shift. Abstain when the predicted error risk is too high.

## Evidence

At 80% accuracy on answered questions, the authors report answering 56% with calibration and 48% with model probabilities. The eight-point difference is in coverage.

## Failure Modes

The SQuAD and cross-dataset results do not supply a production cutoff for citations or effects.

## Book Chapters Supported

- [Routing Heads and Specialist Cores](../../chapters/routing-heads-and-specialist-cores.qmd)

## Claims To Add Or Update

For a routing comparison, hold the error limit fixed and count the fraction of requests the system handles without escalation.

## Open Questions

Does the coverage advantage persist on a new domain absent from both calibration and threshold selection?
