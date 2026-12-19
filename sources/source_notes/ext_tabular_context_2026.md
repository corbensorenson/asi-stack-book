# Scaling Context Down for On-Device Tabular Foundation Models

| Field | Value |
|---|---|
| Source ID | `ext_tabular_context_2026` |
| Publication | Luo et al. (2026). [Primary source](https://arxiv.org/abs/2611.36830) |
| Passage checked on December 13, 2026 | [Abstract (v1)](https://arxiv.org/abs/2611.36830v1) |

## Thesis

A 128-row context preserved AUC within five percentage points for a majority of evaluated model-task pairs. Twelve full-context runs hit limits on the tested laptop.

## Mechanisms

Restrict the labelled rows a tabular model receives at prediction time. Compare that smaller context with the full set on the same task.

## Evidence

The authors tested three models on 32 classification tasks. All 128-row runs completed on the reported laptop. The speed comparison among completed pairs omits full-context failures.

## Failure Modes

The study used 32 classification tasks. An AUC tolerance does not set an escalation threshold.

## Book Chapters Supported

- [Routing Heads and Specialist Cores](../../chapters/routing-heads-and-specialist-cores.qmd)

## Claims To Add Or Update

Display completion counts next to timing ratios. Keep the allowed change in ranking quality distinct from the cost of missing a rare escalation.

## Open Questions

Which rare events vanish from a 128-row sample, and what happens to recall at the deployment threshold?
