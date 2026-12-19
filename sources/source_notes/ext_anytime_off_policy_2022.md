# Anytime-valid off-policy inference for contextual bandits

| Field | Value |
|---|---|
| Source ID | `ext_anytime_off_policy_2022` |
| Publication | Waudby-Smith et al. (2022). [Primary source](https://arxiv.org/abs/2210.10768) |
| Passage checked on December 13, 2026 | [Abstract (v3)](https://arxiv.org/abs/2210.10768v3) |

## Thesis

Confidence sequences support repeated inference about a target policy with adaptively collected bandit feedback.

## Mechanisms

For each interaction, compare the probability of the chosen action under the target policy with its probability under the logging policy. A confidence sequence lets the analyst inspect uncertainty as observations arrive.

## Evidence

The authors derive bounds for evaluating another policy while the data collection policy adapts. The result concerns an estimator and its assumptions. It supplies no estimate for the book’s router.

## Failure Modes

Inference depends on the sampling process, overlap and assumptions of the chosen estimator.

## Book Chapters Supported

- [Readiness Gates, Residual Escrow, and Quarantine](../../chapters/readiness-gates-residual-escrow-and-quarantine.qmd)
- [Policy Optimization and Learning from Feedback](../../chapters/policy-optimization-and-learning-from-feedback.qmd)

## Claims To Add Or Update

Before releasing a route from quarantine, name the target policy, the reward window and the rule for stopping. Record the probability that actually generated each choice.

## Open Questions

If the least frequent route accounts for most of the weighted reward, does the lower bound still clear the release threshold?
