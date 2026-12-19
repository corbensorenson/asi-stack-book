# Evidence-bearing exports on fresh held-out questions

The live edition achieved the frozen cost and quality criteria. It used **52.1% fewer deduplicated document bytes than the direct-link baseline**, with the same **30/30** score. The reduction was **52.2%** against the pre-change batch-lookup edition. Both live sessions correctly withheld a numeric WeightCode estimate for a different architecture.

| Edition, two sessions each | Answer quality | Deduplicated bytes | Cumulative bytes | Displayed bytes | Opens |
|---|---:|---:|---:|---:|---:|
| Direct-link baseline | 30/30 | 2,139,416 | 2,544,014 | 104,000 | 31 |
| Batch lookup before this change | 30/30 | 2,144,165 | 2,280,184 | 104,000 | 28 |
| Live evidence exports | 30/30 | 1,025,462 | 1,170,087 | 85,057 | 23 |

The two live sessions used 351,361 and 674,101 distinct bytes. Each gave SciFact claim 75's two verdicts, annotation limitation, exact case pointer and evidence revision. Both quoted the exact Lean population-resilience declaration and bounded it to the modeled inputs and cases. Neither downloaded the full 269 KB SciFact study page. All four control sessions opened it. The first live session used no graph shard. The second used two additional graph shards. The control sessions used two or three each.

The paired-run export preserves the decision, comparator, counters, scope and provenance, with individual paired rows accessible at their own targets. The published three-paper study-run export fell from 160,902 to 5,716 bytes. That is a product check on a familiar study. The scored tasks were the five separately frozen questions. The export for the verification-arrivals run furnished the queue and work counts asked for in the trial.

These were fresh questions for this evaluation series. The evidence already existed in the public book, and model exposure to the book remains unmeasured. We used the same batch-enabled reader, budget and model configuration across all three editions. An unblinded assessor scored two sessions per edition. Deduplication counts each distinct byte digest once within a session. It leaves network compression, actual caching, and model billing unmeasured. All 12 distinct public resources opened by the live sessions matched the tested artifact.

The evidence changes and the attempt-specific Pages upload fix were committed to main. The latter resolved a transient artifact-visibility failure and a retry that created duplicate names. The live revision was 552fb37f379249f6a726b98cbbbd06384710c55c. [Attested Pages deployment](https://github.com/corbensorenson/asi-stack-book/actions/runs/46121719134)

- [Frozen protocol](protocol.md) · [Fresh questions](questions.md) · [Rubric](rubric.md) · [Input hashes](freeze.json)
- [Scores, byte counts and publication identity](scores.json)
- Direct-link [A1 answer](a1-answer.md) and [journal](a1-opens.json), [A2 answer](a2-answer.md) and [journal](a2-opens.json)
- Batch-lookup [B1 answer](b1-answer.md) and [journal](b1-opens.json), [B2 answer](b2-answer.md) and [journal](b2-opens.json)
- Live [C1 answer](c1-answer.md) and [journal](c1-opens.json), [C2 answer](c2-answer.md) and [journal](c2-opens.json)
