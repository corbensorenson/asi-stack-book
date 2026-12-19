# R05 · How far past a hit should a server write?

## Development contract · December 19, 2026

This is a local registration for a new, finite trace measurement. It never
changes an existing book claim. The target is the write bill for reusable
prefix state. A server has just finished a prompt. It could move every
completed block to a separate idle pool. Could the length of the prefix
already found there predict how much more to save?

Reserve the first 5,000 conversation requests in stable timestamp order for
development. Access only timestamps outside that segment during preparation.
Use the synthetic release for instrument checks. Keep all remaining
conversation requests and the complete tool trace sealed until the dated
competence dossier, selected settings and outcome code are frozen. Start
each evaluation segment with an empty cache. The target is this transfer
between the two published streams, with no inference about individual people.

### Finite development ladder

1. Validate pinned inputs, block lengths and ordering. Stop on damaged data.
   Use complete 512-token blocks only and keep at least one token for logits.
   Check path identity, capacity and tie order independently.
2. Trace activation on small known hit, branch, scan, long-gap and empty
   requests. Inject a one-point change in normalized net value and verify
   direction and denominator. Demonstrate that a hot short prefix followed
   by a long cold suffix can favor selective admission. Show the cost on a
   long exact repeat. Compare to an unbounded history ceiling.
3. Implement each rule twice. Compare every row on synthetic and development
   workloads. Fix faults here and record changes. Use one search over
   k = 1, 2, 4, 8, 16, 32, 64 per family. Nothing learns from evaluation.
   Tune each at 512 and 4,096 resident blocks together by mean net value
   across these two capacities. Break ties toward fewer writes, then smaller k.
4. Use LRU within every rule. Admit everything, nothing, the first k
   blocks total, up to k new blocks per arrival, or up to k plus the hit
   depth in new blocks. The last is the proposed rule. Add a two-touch
   comparator with an independent recent-history directory of one cache
   capacity and the same opportunity to admit k unseen blocks. Measure
   speculative placements that expire unused, including end of stream.
   No pulls from disk or guesses about future token contents are permitted.
5. Price one block written at one quarter of a block hit. This is a stated
   preference, not a measured transfer ratio. Compare hits minus priced
   writes divided by all eligible blocks. Keep the separate counts and test
   price sensitivity. Do not optimize on time. Require a one percentage
   point advantage over the strongest development control for a practical
   win in each held stream and capacity. Keep all controls visible.
6. Stop before evaluation on failed controls, incomplete denominators,
   scorer disagreement, degenerate identical actions or an insensitive
   instrument. No development rescue after evaluation. Only a clean replay
   of identical frozen inputs may follow.

The design builds on the [FAST '25 release](https://github.com/kvcache-ai/Mooncake/tree/5370adc8975ad6971fc1fa35938d3ae5beef39e8/FAST25-release).
The original [Mooncake study, `3.2](https://www.usenix.org/system/files/fast25-qin.pdf)
describes storage and eviction. [Liu, Yu and Yang, ``4–5](https://arxiv.org/pdf/2609.28870)
find recency strong and discuss filtering one-hit state. [KVLearn, `4](https://arxiv.org/pdf/2610.28637)
uses estimated reuse and transfer costs to choose admissions. [Learned
Prefix Caching, `3](https://papers.nips.cc/paper_files/paper/2025/file/414f642a1ea9350006669774cba9bcd4-Paper-Conference.pdf)
uses conversation content unavailable here. This test isolates the value
of the already resident length as a signal for additional placement,
conditional on a fixed recency discipline. It cannot rank these systems
or establish novelty of an admission heuristic.
