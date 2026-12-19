# Source Note: MLPerf Training v6.0

| Field | Value |
|---|---|
| Source ID | `ext_mlperf_training_v6_2026` |
| Source title | MLPerf Training v6.0 |
| Ingestion date | 2026-07-19 |
| Source version / URL | v6.0 benchmark page and official rules/results links, https://mlcommons.org/benchmarks/training/ |
| Citation label | MLCommons (2026), MLPerf Training v6.0 |
| Published / updated | 2026-06-16 / 2026-07-19 retrieval date |
| Ingestion basis | Official MLCommons benchmark page reviewed for targets, divisions, repetitions, variance, system metadata, and result governance; no submission or benchmark reproduction performed. |

## Thesis

Training-system performance requires a fixed workload and quality target,
declared system/software metadata, multiple measured runs, and rules about what
may change. Time-to-quality is different from peak throughput, single-step
speed, eventual convergence, or model merit.

## Mechanisms

- Dataset-plus-quality-target benchmark definitions.
- Closed and Open divisions with different change allowances.
- Repeated runs and aggregation rules intended to expose runtime variance.
- System, processor, accelerator, software, code, availability, and optional
  power metadata.
- Public result correction and invalidation through a change log.

## Evidence

The [June 16 release](https://mlcommons.org/2026/06/mlperf-training-v6-0-results/)
describes the addition of DeepSeek V3 and GPT-OSS 20B. The latter
tests a chosen portion of training. The [November 16 release](https://mlcommons.org/2026/11/mlperf-training-v6-1-results/)
adds a recommender and a post-training task. The July intake
refers to v6.0. Keep that date and edition with any historical
comparison.

On December 12, 2026, the [rolling overview](https://mlcommons.org/benchmarks/training/)
listed v6.1 as well as earlier workloads. Under Scenarios & Metrics,
the overview describes dropping the two extremes before averaging
repetitions. Under Divisions, it permits model changes in Open
and requires the reference model in Closed. Results links to
a change log. Check the applicable rules for a particular workload
and round. This general description gives no observation of the
cost of every attempt or an individual submission's status.

This repository has not run or submitted MLPerf Training. The
release notes and overview come from the same organization.

## Failure Modes

- Reporting throughput without reaching a fixed quality target.
- Selecting the best run while hiding repeats, failures, and tuning cost.
- Comparing Open and Closed submissions as if their allowed changes matched.
- Treating one benchmark suite as complete model, safety, or transfer evidence.

## Book Chapters Supported

- `governed-model-training-distributed-optimization-and-scaling`
- Boundary context: `benchmark-ratchets-and-anti-goodhart-evidence` and
  `resource-economics-and-token-budgets`

## Claims To Add Or Update

- Measure time-to-declared-quality, variance, failures, tuning opportunity,
  system identity, energy where available, and complete run denominators.
- Keep qualification quality, training integrity, and systems efficiency as
  separate claim axes.

## Open Questions

- Which natural training workloads are tractable enough for independent
  replay while still exposing topology and recovery defects?
- How should governance and operator burden join time-to-quality accounting?
