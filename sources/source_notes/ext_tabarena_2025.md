# TabArena: A Living Benchmark for Machine Learning on Tabular Data

| Field | Value |
|---|---|
| Source ID | `ext_tabarena_2025` |
| Publication | Erickson et al. (2025). [Primary source](https://arxiv.org/abs/2506.16791) |
| Passage checked on December 13, 2026 | [Abstract (v4)](https://arxiv.org/abs/2506.16791v4) |

## Thesis

TabArena compares tree, neural and foundation models with explicit tuning and ensembling budgets.

## Mechanisms

Vary the budget for tuning and combining models on the same tabular tasks. A comparison of default settings asks a different question from a contest among tuned ensembles.

## Evidence

The authors report differences by dataset size and time budget and discuss validation overfitting in ensemble selection. A changing leaderboard needs a dated comparison.

## Failure Modes

A leaderboard average does not establish performance on a project-held-out escalation decision.

## Book Chapters Supported

- [Routing Heads and Specialist Cores](../../chapters/routing-heads-and-specialist-cores.qmd)

## Claims To Add Or Update

For route selection, compare a tuned tree model with a tabular foundation model. Give each the same search budget and keep whole projects out of tuning.

## Open Questions

How much of the apparent gain remains when every row from a held-out project is excluded from model selection?
