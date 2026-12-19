# Off-policy Bandits with Deficient Support

| Field | Value |
|---|---|
| Source ID | `ext_deficient_support_2020` |
| Publication | Sachdeva et al. (2020). [Primary source](https://arxiv.org/abs/2006.09438) |
| Passage checked on December 13, 2026 | [Abstract (v1)](https://arxiv.org/abs/2006.09438v1) |

## Thesis

A target action with zero logging probability leaves its reward unidentified from logged actions alone.

## Mechanisms

An inverse-probability estimate needs a chance to observe each action the new policy might choose. When the old router always skipped a model on a class of prompts, the log contains no reward from that combination.

## Evidence

The authors compare restricting actions, restricting candidate policies and extrapolating rewards. Each response to missing coverage changes what can be inferred.

## Failure Modes

Reward extrapolation requires additional assumptions. A one-step reward does not represent future trajectories.

## Book Chapters Supported

- [Routing Heads and Specialist Cores](../../chapters/routing-heads-and-specialist-cores.qmd)
- [Policy Optimization and Learning from Feedback](../../chapters/policy-optimization-and-learning-from-feedback.qmd)

## Claims To Add Or Update

Show unsupported target probability mass next to the value estimate. Identify any extension beyond the logged actions as an assumption.

## Open Questions

If every unsupported action received the worst admissible reward, would the decision between routers reverse?
