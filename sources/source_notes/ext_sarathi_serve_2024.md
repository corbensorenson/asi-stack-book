# Taming Throughput-Latency Tradeoff in LLM Inference with Sarathi-Serve

| Field | Value |
|---|---|
| Source ID | `ext_sarathi_serve_2024` |
| Publication | [Primary source](https://www.usenix.org/system/files/osdi24-agrawal.pdf) |
| Passage checked on December 18, 2026 | [Original paper](https://www.usenix.org/system/files/osdi24-agrawal.pdf#page=3) |

## Thesis

Dividing long prompt passes can protect ongoing generation from stalls.

## Mechanisms

Admit bounded chunks of a new prompt alongside decode iterations. Vary the token budget to balance interference and utilization.

## Evidence

Page 3 describes chunked prefill and stall-free scheduling. The evaluation varies models, parallel configurations and latency constraints.

## Failure Modes

A smaller chunk can increase prompt completion time. The tradeoff depends on traffic and hardware.

## Book Chapters Supported

- [Fast Generation Architectures](../../chapters/fast-generation-architectures.qmd)

## Claims To Add Or Update

Admit bounded chunks of a new prompt alongside decode iterations. A smaller chunk can increase prompt completion time.

## Open Questions

Which chunk size meets both first-token and inter-token targets on a burst?
