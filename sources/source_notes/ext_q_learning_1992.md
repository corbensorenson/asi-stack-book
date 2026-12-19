# Q-learning

| Field | Value |
|---|---|
| Source ID | `ext_q_learning_1992` |
| Publication | [Primary source](https://www.gatsby.ucl.ac.uk/~dayan/papers/cjch.pdf) |
| Passage checked on December 19, 2026 | [Original paper](https://www.gatsby.ucl.ac.uk/~dayan/papers/cjch.pdf#page=1) |

## Thesis

Action values can be updated from sampled transitions.

## Mechanisms

Improve action evaluations with an incremental dynamic programming update.

## Evidence

The abstract states discrete representation and repeated sampling conditions for convergence.

## Failure Modes

A single temporal-difference update has no convergence or operational safety guarantee.

## Book Chapters Supported

- [Planning as a Control Layer: DAGs and Intelligence Arbitrage](../../chapters/planning-as-a-control-layer.qmd)

## Claims To Add Or Update

Improve action evaluations with an incremental dynamic programming update. A single temporal-difference update has no convergence or operational safety guarantee.

## Open Questions

Which actions remain unobserved because of the permission constraint?
