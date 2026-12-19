# To Code, or Not To Code? Exploring Impact of Code in Pre-training

| Field | Value |
|---|---|
| Source ID | `ext_code_in_pretraining_2025` |
| Publication | Aryabumi et al. (2025). [Primary source](https://proceedings.iclr.cc/paper_files/paper/2025/file/c513d1786f85531fac7050947736265f-Paper-Conference.pdf) |
| Earlier review | Abstract, experimental design and final recipes. |
| Passage checked on December 13, 2026 | [Conference paper, p. 1](https://proceedings.iclr.cc/paper_files/paper/2025/file/c513d1786f85531fac7050947736265f-Paper-Conference.pdf) |

## Thesis

Experiments varied code quality, proportion and timing, including code during cooldown, and evaluated code and natural-language outcomes.

## Mechanisms

Changing how much code a model sees, which repositories supply it and when it arrives creates three distinct interventions.

## Evidence

The paper’s ablations span models from 470 million to 2.8 billion parameters. The authors evaluated both programming and non-programming outcomes.

## Failure Modes

Results at 470M–2.8B parameters depend on the data and target metric. The best recipe changes several variables.

## Book Chapters Supported

- [Curriculum comparison in Governed Model Training](../../chapters/governed-model-training-distributed-optimization-and-scaling.qmd#training-curriculum-order)

## Claims To Add Or Update

Use the code study to motivate a timing control. Compare late code with interleaved code using the exact same examples, optimizer schedule and total tokens.

## Open Questions

If the code score rises but the ability to follow prose instructions falls, which mixture still meets both acceptance criteria?
