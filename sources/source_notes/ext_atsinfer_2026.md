# Source Note: ATSInfer

| Field | Value |
|---|---|
| Source ID | `ext_atsinfer_2026` |
| Source title | Automated Tensor Scheduling for Hybrid CPU-GPU LLM Inference on Consumer Devices |
| Ingestion date | 2026-07-23 |
| Source version / URL | arXiv:2607.10183v2, https://arxiv.org/abs/2607.10183v2 |
| Ingestion basis | July metadata and abstract review, followed by selected primary-paper passages on 2026-12-11. No local inference run. |

## Thesis

ATSInfer is a current comparator for moving beyond coarse layer or expert
placement. It proposes tensor-granular static placement plus load-aware dynamic
transfer and asynchronous CPU-GPU coordination on consumer devices.

## Mechanisms

- Place tensors, rather than only whole layers or experts, across CPU and GPU.
- Combine static placement with dynamic transfer under changing load.
- Coordinate CPU and GPU work asynchronously.
- Treat dense and MoE models as separate evaluated cases.
- Optimize prefill and decode behavior separately.

## Evidence

[Table 1 and §5.1, p. 9](https://arxiv.org/pdf/2607.10183v2#page=9)
distinguish a laptop with a 6 GB RTX 3060 from a desktop with
a 24 GB RTX 4090. The sustained test varies output length.
The discussion of Figure 12 attributes increasing time per token
on the laptop to throttling. Model compatibility also limits which
baselines enter each comparison.

[Figure 13 and §5.3, p. 11](https://arxiv.org/pdf/2607.10183v2#page=11)
compare dynamic and manually tuned static policies. At the stated
60% external load, the reported reductions in the increase in time
per token are 13% for CPU contention and 38% for GPU and interconnect
contention. Keep the unloaded values for both policies. The paper
does not turn these ratios into a guarantee of lower absolute time
on a new user's machine. Check the code and repeat the comparison
independently before relying on the preprint for deployment.

## Failure Modes

- Treating a just-released abstract as settled systems evidence.
- Hidden tensor-level scheduling overhead or instability.
- Dynamic placement decisions that are not replayable.
- Failing to distinguish prefill, decode, dense, MoE, and hardware effects.

## Book Chapters Supported

- `fast-generation-architectures`
- `personal-compute-hives-and-federated-edge-intelligence`
- `resource-economics-and-token-budgets`
- `replaceable-cognitive-substrates-beyond-transformer-monoculture`

## Claims To Add Or Update

- Add tensor granularity to the placement taxonomy.
- Require load-aware policies to emit replayable decisions and exact inputs.
- Keep ATSInfer source-reported and provisional until full review.

## Open Questions

- Is code available and sufficiently complete for reproduction?
- How does the scheduler behave under memory pressure and load shift?
- Does tensor granularity outperform competent layer/expert baselines at batch
  size one and under long-context KV pressure?
