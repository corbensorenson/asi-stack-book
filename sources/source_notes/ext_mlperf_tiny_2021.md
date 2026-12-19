# MLPerf Tiny Benchmark

| Field | Value |
|---|---|
| Source ID | `ext_mlperf_tiny_2021` |
| Publication | Banbury et al. (2021). [Primary source](https://arxiv.org/abs/2106.07597) |
| Passage checked on December 13, 2026 | [Abstract (v4)](https://arxiv.org/abs/2106.07597v4) |

## Thesis

MLPerf Tiny specifies embedded inference workloads with quality targets and comparable latency and energy measurements.

## Mechanisms

Specify a workload and quality target, then measure time and energy on the device under test. The quality target rules out a shortcut that merely degrades predictions.

## Evidence

The suite combines inference accuracy, latency and energy for small embedded workloads. Its measurements belong to those workload and device pairs.

## Failure Modes

The benchmark workloads do not provide measurements for an arithmetic controller or memory writer.

## Book Chapters Supported

- [Personal Compute Hives and Federated Edge Intelligence](../../chapters/personal-compute-hives-and-federated-edge-intelligence.qmd)

## Claims To Add Or Update

Borrow the reporting method for a local controller. Include the work needed to obtain inputs and persist an accepted output.

## Open Questions

Does a controller still save energy per correct decision when memory access and wake-up costs are included?
