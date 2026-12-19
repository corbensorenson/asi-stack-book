# To Keep or Not to Keep: Learning KV Cache Retention in Disaggregated LLM Serving Systems

| Field | Value |
|---|---|
| Source ID | `ext_kvlearn_2026` |
| Publication | [Primary source](https://arxiv.org/abs/2610.28637v1) |
| Passage checked on December 19, 2026 | [Original paper](https://arxiv.org/pdf/2610.28637v1#page=7) |

## Thesis

Retention can depend on both a reuse estimate and a cost model.

## Mechanisms

An admission threshold converts a predicted benefit into a placement decision.

## Evidence

Algorithm 1 and the accompanying text distinguish reuse prediction from threshold control.

## Failure Modes

An unpriced metadata directory in a trace simulation supplies no measurement of real network cost.

## Book Chapters Supported

- [Fast Generation Architectures](../../chapters/fast-generation-architectures.qmd)

## Claims To Add Or Update

An admission threshold converts a predicted benefit into a placement decision. An unpriced metadata directory in a trace simulation supplies no measurement of real network cost.

## Open Questions

How robust is admission to a change in link bandwidth after calibration?
