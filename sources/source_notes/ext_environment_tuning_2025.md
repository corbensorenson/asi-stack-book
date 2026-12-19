# Don’t Just Fine-tune the Agent, Tune the Environment

| Field | Value |
|---|---|
| Source ID | `ext_environment_tuning_2025` |
| Publication | Lu et al. (2025). [Primary source](https://arxiv.org/html/2510.10197v2) |
| Earlier review | Sections 3.2 and 4.3. |
| Passage checked on December 13, 2026 | [Abstract](https://arxiv.org/html/2510.10197v2) |

## Thesis

Tool-agent training staged schema practice, feedback, complex scenarios and deployment-like conditions, with ablations against direct training.

## Mechanisms

Adjust the feedback and complexity available in a tool environment as the agent learns. A staged task can give the agent informative feedback before it faces a longer interaction.

## Evidence

The study compares staged training with direct exposure. The intervention changes what the agent can learn from at each stage.

## Failure Modes

The tested reinforcement-learning setup also changes rewards and available feedback. Transfer to a supervised tiny writer requires its own control.

## Book Chapters Supported

- [Curriculum comparison in Governed Model Training](../../chapters/governed-model-training-distributed-optimization-and-scaling.qmd#training-curriculum-order)

## Claims To Add Or Update

Treat practice order and feedback availability as separate experimental factors before attributing a gain to a curriculum.

## Open Questions

If both orders get the same feedback events and the same tool-call budget, which succeeds more often after training feedback is removed?
