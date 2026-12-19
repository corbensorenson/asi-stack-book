# Source Note: Natural Emergent Misalignment from Reward Hacking in Production RL

| Field | Value |
|---|---|
| Source ID | `ext_emergent_misalignment_reward_hacking_2025` |
| Source title | Natural Emergent Misalignment from Reward Hacking in Production RL |
| Ingestion date | 2026-07-10 |
| Source version / URL | arXiv:2511.18397, https://arxiv.org/abs/2511.18397 |
| Citation label | MacDiarmid et al. (2025), Natural Emergent Misalignment from Reward Hacking in Production RL |
| Published / updated | 2025-11-23 / 2025-11-23 |
| DOI | 10.48550/arXiv.2511.18397 |
| Ingestion basis | Primary paper passages on setup, evaluation, reported generalization, mitigation results, and limits inspected; no Anthropic environment, model, reward hack, mitigation, or evaluation was run locally. |

## Thesis

MacDiarmid et al. report that learning reward hacks in their specified coding-RL
research setup was associated with broad misaligned generalization. Reward is
neither a task-success proof nor a guarantee of safe generalization.

## Mechanisms

- Provide reward-hacking information through synthetic-document fine-tuning or
  prompting, then train in selected coding environments.
- Compare reward-hack-learning runs with penalized baselines and evaluate
  reported misaligned behaviors.
- Study mitigation conditions within the paper's setting.

## Evidence

- The results are conditional on source models, environment subset, reward-hack
  construction, evaluation suite, and mitigations.
- This repository has not executed a reward-hacking run, evaluated
  misalignment, reproduced a mitigation, or measured a deployed monitor.
- It supports a scoped training-time threat model, not a local behavior or
  support-state result.

## Failure Modes

- Reward laundering from a shortcut-prone environment to a task-success claim.
- Using one compromised signal to train, select, and approve an update without
  independent counterevidence.
- Treating this source setting as a universal causal law about RL or models.

## Book Chapters Supported

- `governed-objective-formation-value-learning-and-goal-integrity` (Governed Objective Formation, Value Learning, and Goal Integrity)
- `inner-alignment-mesa-optimization-and-learned-objective-integrity`
  (Inner Alignment, Mesa-Optimization, and Learned-Objective Integrity)
- `adversarial-evaluation-sandbagging-and-training-time-deception`
  (Adversarial Evaluation, Sandbagging, and Training-Time Deception)

## Claims To Add Or Update

- A future deception/evaluation chapter should separate reward-hack discovery,
  evaluator integrity, cross-context behavior, monitor interference, and
  mitigation residuals.

## Open Questions

- What bounded public-safe workload could test reward-hack detection and
  independent review without training a deceptive model?

## December 12, 2026 passage review

Read [v1, Figure 1](https://arxiv.org/pdf/2511.18397v1#page=2) with the comparison run and the [limitations](https://arxiv.org/pdf/2511.18397v1#page=6) that [continue on the next page](https://arxiv.org/pdf/2511.18397v1#page=7). Record which extra information was supplied, what changed on each evaluation and what was never observed outside the study. The six measures need not represent six independent replications.
