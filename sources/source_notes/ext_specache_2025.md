# Source Note: SpeCache

| Field | Value |
|---|---|
| Source ID | `ext_specache_2025` |
| Source title | SpeCache: Speculative Key-Value Caching for Efficient Generation of LLMs |
| Ingestion date | 2026-07-23 |
| Source version / URL | arXiv:2503.16163v1, https://arxiv.org/abs/2503.16163v1 |
| Ingestion basis | July abstract review. Selected primary passages checked on 2026-12-12. No local run. |

## Thesis

SpeCache keeps the complete KV cache in expandable CPU memory, preserves a
low-bit importance representation in VRAM, and predicts next-step KV pairs so
their transfer can overlap computation.

## Mechanisms

- Offload the complete KV cache to CPU memory.
- Keep a low-bit KV copy in VRAM for importance estimation.
- Dynamically fetch important KV pairs each decode step.
- Predict the next step's needed KV pairs and prefetch them early.
- Overlap host-to-device transfer with computation.

## Evidence

[Table 4, p. 8](https://arxiv.org/pdf/2503.16163v1#page=8)
compares fetching with advance speculation and fetching after the
previous output is known. For two-bit storage, speculative fetching
reduces time per step from 877 to 643 ms. The displayed average
score falls from 42.6 to 42.5. For one-bit storage the corresponding
times are 1,144 and 775 ms. The reported comparison uses the largest
batch that fits on a 48 GB A6000 at 2K context.

Fitting more sequences can change the meaning of a step. Report
both batch sizes and compare the same number of active sequences.
An average rounded to a tenth cannot certify a threshold at the
second decimal. Treat the [ICML record](https://proceedings.mlr.press/v267/jie25a.html)
and this preprint as one study. These numbers come from v1.

## Failure Modes

- Calling a low-bit proxy and selected fetch “no information loss” without
  checking output equivalence.
- Hidden host-memory requirements.
- Predictor drift, unused prefetch, cache pollution, and late-fetch stalls.
- Benchmark success that does not transfer to natural long-context workloads.

## Book Chapters Supported

- `fast-generation-architectures`
- `resource-economics-and-token-budgets`

## Claims To Add Or Update

- Add full-host-KV plus low-bit selection as a distinct speculative-paging arm.
- Require exact versus approximate output comparison and natural workload
  transfer.
- Charge host-memory capacity and low-bit proxy computation.

## Open Questions

- What is the actual fallback when an unselected KV pair becomes important?
- Does the low-bit proxy create distribution-specific blind spots?
- How should complete-host-cache custody and request isolation be checked?
