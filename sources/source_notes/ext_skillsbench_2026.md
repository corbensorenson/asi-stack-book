# SkillsBench: Benchmarking How Well Agent Skills Work Across Diverse Tasks

| Field | Value |
|---|---|
| Source ID | `ext_skillsbench_2026` |
| Publication | [Primary paper](https://arxiv.org/abs/2602.12670v4) |
| Passage checked on December 13, 2026 | [Abstract (v4)](https://arxiv.org/abs/2602.12670v4) |

## Thesis

A supplied procedure can change task success even when the underlying model stays the same.

## Mechanisms

Hold the task, model and agent harness fixed. Supply a curated procedure in one condition and withhold it in the other. Apply the same task verifier to both.

## Evidence

Version 4 reports 87 tasks across 18 model and harness configurations. The average pass rates were 33.9% without skills and 50.5% with them, a gain of 16.6 percentage points.

## Failure Modes

Curated tasks and deterministic verifiers define the comparison. Evaluate newly installed schemas under the product harness separately.

## Book Chapters Supported

- [Procedural Memory and Cognitive Loop Closure](../../chapters/procedural-memory-and-cognitive-loop-closure.qmd)

## Claims To Add Or Update

For a proposed memory entry, also compare against a concise checklist and report tasks that regress. Charge for reading and maintaining the procedure.

## Open Questions

After a tool changes, does the agent notice a stale procedure before following it, and does a short checklist fare better?
