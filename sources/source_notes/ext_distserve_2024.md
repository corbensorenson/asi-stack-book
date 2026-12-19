# DistServe: Disaggregating Prefill and Decoding for Goodput-optimized Large Language Model Serving

| Field | Value |
|---|---|
| Source ID | `ext_distserve_2024` |
| Publication | [Primary source](https://www.usenix.org/system/files/osdi24-zhong-yinmin.pdf) |
| Passage checked on December 18, 2026 | [Original paper](https://www.usenix.org/system/files/osdi24-zhong-yinmin.pdf#page=3) |

## Thesis

Separate prompt and generation workers can be provisioned against different latency constraints.

## Mechanisms

Move KV state between workers and choose placement and parallelism subject to link costs.

## Evidence

Page 3 defines per-GPU goodput through the sustainable arrival rate under first-token and per-output-token limits at a specified attainment.

## Failure Modes

The published service objective does not score semantic correctness. Handoff cost depends on placement.

## Book Chapters Supported

- [Fast Generation Architectures](../../chapters/fast-generation-architectures.qmd)

## Claims To Add Or Update

Move KV state between workers and choose placement and parallelism subject to link costs. The published service objective does not score semantic correctness.

## Open Questions

How much spare bandwidth is needed before separation beats colocated scheduling?
