# Orca: A Distributed Serving System for Transformer-Based Generative Models

| Field | Value |
|---|---|
| Source ID | `ext_orca_serving_2022` |
| Publication | [Primary source](https://www.usenix.org/system/files/osdi22-yu.pdf) |
| Passage checked on December 18, 2026 | [Original paper](https://www.usenix.org/system/files/osdi22-yu.pdf#page=2) |

## Thesis

Serving decisions can be revisited between generation iterations.

## Mechanisms

Schedule one iteration at a time and batch compatible operations selectively when requests differ in history length.

## Evidence

The paper introduces iteration-level scheduling and selective batching on page 2 and compares with FasterTransformer on a GPT-3 configuration.

## Failure Modes

The historical baseline cannot stand in for an optimized contemporary engine.

## Book Chapters Supported

- [Fast Generation Architectures](../../chapters/fast-generation-architectures.qmd)

## Claims To Add Or Update

Schedule one iteration at a time and batch compatible operations selectively when requests differ in history length. The historical baseline cannot stand in for an optimized contemporary engine.

## Open Questions

Which requests wait behind a completed sequence under a static batch?
