# τ²-Bench: Evaluating Conversational Agents in a Dual-Control Environment

| Field | Value |
|---|---|
| Source ID | `ext_tau2_bench_2025` |
| Publication | [Primary paper](https://arxiv.org/abs/2506.07982) |
| Passage checked on December 13, 2026 | [Abstract (v1)](https://arxiv.org/abs/2506.07982v1) |

## Thesis

User and assistant can both act through tools on a shared state.

## Mechanisms

Let both participants change the same simulated environment. A fact the agent observed can become stale when the user acts between turns.

## Evidence

The telecom setting gives the simulated user tools as well as dialogue. That makes it possible to distinguish a plan that assumes cooperation from a completed joint task.

## Failure Modes

The simulated telecom tasks test coordination as well as reasoning. Effects in other domains need their own execution traces.

## Book Chapters Supported

- [Human Intent as a Formal Input](../../chapters/human-intent-as-a-formal-input.qmd)

## Claims To Add Or Update

Log the actor, the last observation and the resulting state for each step. Check whether the final state matches the request even when the dialogue sounds successful.

## Open Questions

If the user already completed a step while the agent was waiting, does the agent observe the change before repeating it?
