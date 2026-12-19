# Source Note: FlexGen

| Field | Value |
|---|---|
| Source ID | `ext_flexgen_2023` |
| Source title | FlexGen: High-Throughput Generative Inference of Large Language Models with a Single GPU |
| Ingestion date | 2026-07-23 |
| Source version / URL | arXiv:2303.06865v2, https://arxiv.org/abs/2303.06865v2 |
| Ingestion basis | July metadata and abstract review, followed by selected primary-paper passages on 2026-12-11. No local inference run. |

## Thesis

FlexGen schedules work across GPU, CPU and disk for offline batches.
Reusing a loaded weight across many prompts can raise throughput
while one person still waits too long for an answer.

## Mechanisms

- Aggregate memory and computation across GPU, CPU, and disk.
- Solve a linear program to select tensor storage and access patterns.
- Increase the batch-size search space under a limited GPU-memory budget.
- Optionally compress weights and attention cache to 4-bit representations.

## Evidence

The accelerator is one part of the system. [Table 1, p. 7](https://arxiv.org/pdf/2303.06865v2#page=7)
lists a 16 GB T4, 208 GB of host memory and a 1.5 TB SSD.
The **Workload** paragraph on the same page defines the rate as
generated tokens divided by combined prefill and decoding time.
The authors used padded synthetic inputs and dummy weights for
timing, with real weights in a separate accuracy evaluation. They
sometimes projected rates from shorter generations. The passage
does not identify every projected cell. Keep this distinction
when using a row to plan a service trial.

[Table 2, p. 8](https://arxiv.org/pdf/2303.06865v2#page=8)
separates compression settings and normalizes a multi-device
Petals result per GPU. Equal per-device rates would still leave the
time for one user unresolved.

In [Table 4, p. 9](https://arxiv.org/pdf/2303.06865v2#page=9)
with 512 input tokens, disabling disk leaves the displayed OPT 30B
rate at 7.32 tokens per second. The 175B case runs out of memory.
Inventory failed configurations alongside observed rates. Treat
the full system and each ablation as one study.

## Failure Modes

- Applying a latency-insensitive result to interactive batch-1 service.
- Crediting paging when batching or compression created the measured gain.
- Treating negligible reported accuracy loss as exactness.
- Optimizing a hardware cost model that omits thermal, endurance, recovery, or
  human wait cost.

## Book Chapters Supported

- `fast-generation-architectures`
- `personal-compute-hives-and-federated-edge-intelligence`
- `resource-economics-and-token-budgets`

## Claims To Add Or Update

- Add planned tensor placement as distinct from fixed layer streaming.
- Require workload-specific policy and separate batch throughput from latency.
- Require factorial accounting when placement, batching, and quantization are
  combined.

## Open Questions

- Can a current planner optimize first-token and inter-token latency without
  sacrificing stability?
- Which cost-model parameters must be measured rather than assumed?
- How does the result change under concurrent long-context KV pressure?
