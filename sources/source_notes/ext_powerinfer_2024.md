# Source Note: PowerInfer

| Field | Value |
|---|---|
| Source ID | `ext_powerinfer_2024` |
| Source title | PowerInfer: Fast Large Language Model Serving with a Consumer-Grade GPU |
| Ingestion date | 2026-07-23 |
| Source version / URL | arXiv:2312.12456v2 / SOSP 2024, https://arxiv.org/abs/2312.12456v2 |
| Ingestion basis | July metadata and abstract review, followed by selected primary-paper passages on 2026-12-11. No local inference run. |

## Thesis

PowerInfer uses source-reported power-law activation locality to split work
between GPU-resident hot neurons and CPU-executed cold neurons on a consumer
machine.

## Mechanisms

- Identify consistently hot and input-dependent cold neurons.
- Preload hot neurons on the GPU.
- Execute cold activated neurons on the CPU.
- Use adaptive predictors and neuron-aware sparse operators.
- Reduce GPU residency and CPU-GPU transfer through activation locality.

## Evidence

[Sections 8.1–8.2, pp. 9–10](https://arxiv.org/pdf/2312.12456v2#page=9)
describe two PCs, an adapted llama.cpp comparator for OPT and the
request mix. The high-end PC uses a 24 GB RTX 4090. The authors
discuss a switch from dense computation for long prompts to
sparse generation after [Table 4, p. 11](https://arxiv.org/pdf/2312.12456v2#page=11).

For Falcon 40B on that PC, Figure 14 reports throughput relative
to llama.cpp. The text gives 6.08× averaged over batch sizes below
32 and 4.38× at 32. The mean cannot recover a single user’s
latency. A change in joint activation sparsity is the proposed
explanation. Scheduling and device traffic need separate checks.
The INT4 comparison in Figure 13 omits SpecInfer because it could
not run that configuration. Leave that comparison unanswered.

## Failure Modes

- Assuming activation locality transfers to all architectures, fine-tunes,
  prompts, or distributions.
- Silent quality loss on predictor misses or cold-neuron undercoverage.
- Comparing a specialized sparse runtime to an under-tuned dense baseline.
- Describing predicted sparse execution as exact paging.

## Book Chapters Supported

- `fast-generation-architectures`
- `personal-compute-hives-and-federated-edge-intelligence`
- `resource-economics-and-token-budgets`
- `replaceable-cognitive-substrates-beyond-transformer-monoculture`

## Claims To Add Or Update

- Add neuron-level hot/cold placement as an architecture-specific method.
- Require locality-shift and predictor-miss evaluation.
- Keep sparse execution, transfer reduction, and model quality as separate
  evidence lanes.

## Open Questions

- What is the correct exact fallback on a prediction miss?
- How stable is hot-neuron identity after fine-tuning or adapter changes?
- Which non-Transformer substrates admit analogous hot/cold object placement?
