# Source Note: CacheBlend

| Field | Value |
|---|---|
| Source ID | `ext_cacheblend_2025` |
| Source title | CacheBlend: Fast Large Language Model Serving for RAG with Cached Knowledge Fusion |
| Ingestion date | 2026-07-23 |
| Source version / URL | arXiv:2405.16444v3, https://arxiv.org/abs/2405.16444v3 |
| Ingestion basis | July intake covered the abstract and record. The December 11 review checked the v3 evaluation. No code or benchmark was reproduced. |

## Thesis

Independent KV caches for retrieved chunks cannot simply be concatenated when
the chunks occupy new positions or depend on preceding context. Selective
recomputation can restore part of the missing cross-attention while retaining
some reuse.

## Mechanisms

- Cache KV state for reusable knowledge chunks.
- Retrieve several chunk caches for one RAG request.
- Selectively recompute token KV state to account for new context.
- Pipeline recomputation with slower-tier KV retrieval.

## Evidence

The July summary overstated the quality result. In
[§7, p. 10](https://arxiv.org/pdf/2405.16444v3#page=10) Yao and
colleagues summarize score drops in the 0.01–0.03 range. Read each
comparison with its own population and baseline.

- In the [discussion of Figure 12 on p. 12](https://arxiv.org/pdf/2405.16444v3#page=12), the authors
  report a 2.2–3.3× reduction in time to first token against full
  recomputation. They describe F1 and ROUGE-L decreases within 0.02
  compared with recomputation and prefix caching. Directly reusing
  all the cached states was faster and scored worse.
- Figure 16 on that page varies how much work is repeated on Yi-34B.
  For 5–18% recomputation, the paper reports losses of at most 0.002
  on those metrics relative to full recomputation. This narrower
  result cannot set a tolerance for other models or guarantee any
  individual answer.
- In the [extended workloads on p. 11](https://arxiv.org/pdf/2405.16444v3#page=11), each set of
  1,500 parent queries supplies three generated variants per parent.
  The authors omit the first 1,000 requests during warm-up and restrict
  the comparison to baselines of similar quality. Include cold starts
  when pricing a service that restarts. Keep variants with their parent
  when estimating uncertainty.

The [EuroSys publication](https://doi.org/10.1145/3689031.3696098)
and the v3 preprint describe one study. The page numbers above refer
to v3. The book has yet to measure these effects on its own system.

## Failure Modes

- Naïve concatenation omits cross-attention and can change the answer.
- The selector can recompute too little to preserve quality.
- Retrieval and storage overhead can erase the latency benefit.
- A quality result on a few tasks does not establish exact equivalence.
- Cached chunks can be stale, revoked, or unauthorized even when numerically reusable.

## Book Chapters Supported

- `fast-generation-architectures`
- `resource-economics-and-token-budgets`

## Claims To Add Or Update

- Classify non-prefix KV fusion as approximate unless full recomputation or an
  accepted equivalence argument restores the same computation.
- Require method-specific quality tests for selective recomputation.
- Keep context validity separate from numerical cache compatibility.

## Open Questions

- Which token-selection signals transfer across models and tasks?
- What exactness or quality contract should govern partial recomputation?
- How should cache reuse interact with changing retrieval order?
