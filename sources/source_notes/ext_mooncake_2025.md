# Source Note: Mooncake

| Field | Value |
|---|---|
| Source ID | `ext_mooncake_2025` |
| Source title | Mooncake: Trading More Storage for Less Computation — A KVCache-centric Architecture for Serving LLM Chatbot |
| Ingestion date | 2026-07-23 |
| Source version / URL | FAST 2025 paper page, https://www.usenix.org/conference/fast25/presentation/qin |
| Ingestion basis | FAST 2025 paper and conference record checked against selected passages on 2026-12-12. No local run. |

## Thesis

KV cache can be treated as a distributed storage object spanning accelerator,
host memory, network, and persistent tiers. Disaggregating prefill and decode
allows storage capacity and bandwidth to substitute for repeated computation
within a bounded operating region.

## Mechanisms

- Separate prefill and decode pools.
- Distributed KV-cache storage and transfer.
- Placement and scheduling around memory, network, and accelerator capacity.
- Reuse informed by production request characteristics.

## Evidence

[Figure 10 and §5.3.2, PDF p. 12](https://www.usenix.org/system/files/fast25-qin.pdf#page=12)
compare local and shared caches on ten prefill nodes, each with room
for three million tokens. Output length is restricted to one token.
The local scheduler already favors prefix matches. Sharing adds
cross-node access and proactive migration. The reported reduction
in prefill GPU computation time reaches 48% in the best case.

Keep that maximum separate from mean request cost. The comparison
does not time a typical long answer. Account for migration, lookup,
validation, misses and queueing before using the saved GPU time to
pay for another job. No local deployment or trace replay is implied.

## Failure Modes

- Network or storage transfer dominates saved prefill.
- Persistent KV state outlives its authority, tenant, model, or source epoch.
- Disaggregation moves a bottleneck rather than removing it.
- Warm trace distributions conceal cold misses and burst behavior.
- More stored state increases privacy, deletion, and incident scope.

## Book Chapters Supported

- `fast-generation-architectures`
- `resource-economics-and-token-budgets`

## Claims To Add Or Update

- Treat cross-worker KV reuse as distributed state with placement and lifecycle receipts.
- Compare saved computation with storage, transfer, lookup, and governance cost.
- Report cold, warm, burst, and failure regimes separately.

## Open Questions

- Which KV objects deserve persistence beyond one worker or session?
- How should deletion and revocation propagate across tiers?
- When does recomputation beat remote retrieval?
