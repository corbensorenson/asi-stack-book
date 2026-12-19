# Skill-it! A data-driven skills framework for understanding and training language models

| Field | Value |
|---|---|
| Source ID | `ext_skill_it_2023` |
| Publication | Chen et al. (2023). [Primary source](https://papers.nips.cc/paper_files/paper/2023/hash/70b8505ac79e3e131756f793cd80eb8d-Abstract-Conference.html) |
| Earlier review | Abstract and online data selection algorithm. |
| Passage checked on December 13, 2026 | [Abstract](https://papers.nips.cc/paper_files/paper/2023/hash/70b8505ac79e3e131756f793cd80eb8d-Abstract-Conference.html) |

## Thesis

Estimated skill dependencies informed sampling on synthetic and language tasks under a token budget.

## Mechanisms

Estimate which skills help others and update the sampling distribution over skills during training. Prerequisite practice can displace examples of the target task.

## Evidence

The authors test a dependency-guided sampler in settings including instruction tuning and continued pretraining. Both exposure count and sequence can change.

## Failure Modes

Adaptive sampling can change how many examples each skill receives, confounding a claim specifically about order.

## Book Chapters Supported

- [Curriculum comparison in Governed Model Training](../../chapters/governed-model-training-distributed-optimization-and-scaling.qmd#training-curriculum-order)

## Claims To Add Or Update

Log how often each example was drawn. Shuffle the realized draws to separate the benefit of the selected mixture from its order.

## Open Questions

Does adaptive sampling still help when a fixed schedule replays the same number of examples from every skill?
