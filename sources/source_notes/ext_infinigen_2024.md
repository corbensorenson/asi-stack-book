# Source Note: InfiniGen

| Field | Value |
|---|---|
| Source ID | `ext_infinigen_2024` |
| Source title | InfiniGen: Efficient Generative Inference of Large Language Models with Dynamic KV Cache Management |
| Ingestion date | 2026-07-23 |
| Source version / URL | arXiv:2406.19707 / OSDI 2024, https://arxiv.org/abs/2406.19707v1 |
| Ingestion basis | July abstract review. Selected primary passages checked on 2026-12-12. No local run. |

## Thesis

InfiniGen is a primary source for speculative physical-state prefetch: perform
a minimal rehearsal using current-layer input and partial next-layer state to
predict important tokens, then fetch selected host-resident KV entries early.

## Mechanisms

- Offload KV state to host memory for long-text generation.
- Use current inputs plus a partial next-layer query-weight and key-cache view.
- Speculate which token entries will matter to the next attention layer.
- Prefetch only selected KV entries rather than the complete host cache.
- Overlap prediction and data movement with inference work.

## Evidence

[Table 2 and the cache pool discussion, p. 11](https://arxiv.org/pdf/2406.19707v1#page=11)
compare eviction policies at 80% of the full cache size. On OPT 13B
with WikiText-2, perplexity is 30.99 for FIFO and 10.55 for the
counter policy. The full pool also displays 10.55. The memory limit
alone cannot explain the difference. Recency-based eviction also
gives 10.55 in this cell. Keep that simpler comparator.

The denominator for 80% is the cache pool. Total device occupancy,
answers on individual requests and language-model perplexity require
separate measurements. The [OSDI version](https://www.usenix.org/conference/osdi24/presentation/lee)
and preprint count as one study.

## Failure Modes

- A predictor miss can change attention if the exact fallback is absent or late.
- Prediction overhead can erase saved transfer time.
- Partial state can fail under shifted attention patterns.
- Selected KV fetch can be mislabeled exact simply because full state remains
  in host memory.

## Book Chapters Supported

- `fast-generation-architectures`
- `resource-economics-and-token-budgets`

## Claims To Add Or Update

- Define speculative paging as predicted physical-state prefetch with an exact
  miss/fallback path.
- Measure prefetch precision, recall, unused reads, late reads, quality, and
  miss penalties.
- Keep it distinct from speculative decoding.

## Open Questions

- What exact fallback preserves target-model semantics on a late prediction?
- How does the predictor behave under adversarial attention shifts?
- Can the method compose safely with paged or contiguous-virtual KV layouts?
