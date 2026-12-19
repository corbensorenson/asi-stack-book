# Learning to Route LLMs from Bandit Feedback: One Policy, Many Trade-offs

| Field | Value |
|---|---|
| Source ID | `ext_barp_2025` |
| Publication | Wei et al. (2025). [Primary source](https://arxiv.org/abs/2510.07429) |
| Passage checked on December 13, 2026 | [Abstract (v1)](https://arxiv.org/abs/2510.07429v1) |

## Thesis

BaRP learns an LLM router using feedback on the selected model and an explicit preference over performance and cost.

## Mechanisms

Give the router a prompt and a preference over price and performance. During training, reveal the outcome of the chosen model. At use time, change the preference to select a different trade-off.

## Evidence

The study compares the learned policy with offline routers and a large-model route under simulated feedback. Those comparisons depend on the candidate pool and prices.

## Failure Modes

Online feedback was simulated during training. This cannot supply missing counterfactual outcomes in a deployment log.

## Book Chapters Supported

- [Routing Heads and Specialist Cores](../../chapters/routing-heads-and-specialist-cores.qmd)
- [Policy Optimization and Learning from Feedback](../../chapters/policy-optimization-and-learning-from-feedback.qmd)

## Claims To Add Or Update

Use BaRP as a comparator when only selected answers receive feedback. Charge both policies for exploration and for feedback collection.

## Open Questions

After a price change, which policy meets the same quality floor at lower total cost on projects held out of training?
