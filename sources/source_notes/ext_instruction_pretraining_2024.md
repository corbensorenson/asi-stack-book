# Instruction Pre-Training: Language Models are Supervised Multitask Learners

| Field | Value |
|---|---|
| Source ID | `ext_instruction_pretraining_2024` |
| Publication | Cheng et al. (2024). [Primary source](https://aclanthology.org/2024.emnlp-main.148/) |
| Earlier review | Abstract and training framework. |
| Passage checked on December 13, 2026 | [Abstract](https://aclanthology.org/2024.emnlp-main.148/) |

## Thesis

Instruction–answer examples generated from documents participated in base training and improved the tested models.

## Mechanisms

Generate instruction and response pairs from documents, then use the pairs in pretraining. The intervention changes which examples the learner encounters.

## Evidence

The authors report gains on their tested models after augmenting the corpus with synthesized supervision. The new pairs can convey information absent from the original token stream.

## Failure Modes

Adding synthesized examples changes the data. The comparison does not isolate the order of an identical set of examples.

## Book Chapters Supported

- [Curriculum comparison in Governed Model Training](../../chapters/governed-model-training-distributed-optimization-and-scaling.qmd#training-curriculum-order)

## Claims To Add Or Update

Compare the same augmented corpus in different orders to test order. Use a separate raw-text control to test the value of augmentation.

## Open Questions

Do the gains persist when source documents and closely related evaluation questions are kept in disjoint groups?
