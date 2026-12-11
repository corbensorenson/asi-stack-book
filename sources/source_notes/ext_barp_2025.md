# Learning to Route LLMs from Bandit Feedback: One Policy, Many Trade-offs

| Field | Value |
|---|---|
| Source ID | `ext_barp_2025` |
| Publication | Wei et al. (2025). [Primary source](https://arxiv.org/abs/2510.07429) |
| Passage reviewed | Authors’ abstract |

## Thesis

BaRP learns an LLM router using feedback on the selected model and an explicit preference over performance and cost.

## Failure Modes

Online feedback was simulated during training. This cannot supply missing counterfactual outcomes in a deployment log.

## Book Chapters Supported

- [Routing Heads and Specialist Cores](../../chapters/routing-heads-and-specialist-cores.qmd)
- [Policy Optimization and Learning from Feedback](../../chapters/policy-optimization-and-learning-from-feedback.qmd)
