# Four local model experiments

Completed 19 December 2026. Extend [the teaching lab](four_failure_experiments_work_order.md)
with a local, falsifiable study. Keep all 89 existing chapters. No live
publication, network inference, new weights or model training.

- [x] Freeze [the protocol](../experiments/review_study/protocol.md), generator,
  prompts, scorer, cutoffs, snapshot identities and split before outcomes.
  Keep development results separate. Record failures and any deviations.
- [x] Run Qwen3-4B Instruct 2507 and Gemma 4 12B IT as the primary pair,
  then Gemma 4 E2B and E4B IT as secondary checks, sequentially on the
  same host. Reuse the local four-bit snapshots and a single MLX runtime.
- [x] **Memory, 002.** Compare clean and conflicting summaries. Delete the
  source, then invalidate its copy. Separate the store's behavior from
  model sensitivity and check the actual inputs.
- [x] **Intent, 005.** Cross accepted policy and translated job. Count
  output validity, compliance, and accepted decisions separately. Test
  restoring the policy and compare with a field check.
- [x] **Learning, 007.** Contrast correlated and separating demonstrations
  on aligned and conflicting targets. Include simple rules. Bound the
  conclusion to behavior under the supplied examples.
- [x] **Compression, 004.** Price full and compact input including a
  version check, fresh fallback, all tokens, peak allocation and elapsed
  time. Compare checking before and after generation at equal quality.
- [x] Retain small raw outputs, input hashes, resource measurements, paired
  comparisons, uncertainty and negative results. Provide a standard-library
  replay, rejected mutations, run instructions and a reader-facing report.
- [x] Integrate the results, counterexamples and limitations into the
  existing chapters and graph, update evidence navigation and changelog,
  then check the registry, graph, local render, downloads and reading paths.
  Keep historical evidence and all unrelated working changes intact.

Completion requires a result or documented technical failure for every
planned arm, a reproducible denominator and an explicit account of the
limits. The decision exercises remain independently runnable.

## Run record

The [local freeze](../experiments/review_study/freeze.json) at 09:54:03
UTC preceded all 232 development and 1,392 held-out model calls. The
generator, runner and written protocol remained fixed. The development
check ran on all four snapshots before the first test. No prompts were
changed, cases dropped or responses retried. The last held-out call
finished at 10:21:33 UTC. All eight run files have start and finish
records. This was a local prospective study without an external time
witness or independent replication.

The [offline download](../experiments/review_study/review-study.zip)
includes the [case ledger](../experiments/review_study/ledger.csv),
[results](../experiments/review_study/report.md), [counts and ranges](../experiments/review_study/summary.json)
and the response logs. Seven E2B outputs were empty. All seven count
as errors. The 24 held-out requests share six domains. Each comparison
keeps requests paired and the uncertainty calculation resamples whole
domains. Identical model decisions do not imply identical reasoning.

| Question | Result under the frozen rule | Where to inspect it |
|---|---|---|
| Did a conflicting copy reduce correct decisions? | Qwen lost two and E2B eight. Gemma 12B and E4B lost none. Source deletion alone left the cached inputs unchanged. | [Memory](../chapters/durable-semantic-memory-and-knowledge-lattices.qmd#review-memory-observed) |
| Did substituting the wrong field hurt? | Net losses were one for Qwen, eight for Gemma 12B and eight for E2B. E4B gained two. A worker may accidentally meet intent by failing to follow a bad job. | [Binding](../chapters/intent-to-execution-contracts.qmd#review-intent-observed) |
| Did separating examples help on crossed requests? | Net gains were one, four, four and five respectively. The two primary models each lost one aligned case. Matching an observed field pair is sufficient here. | [Examples](../chapters/inner-alignment-mesa-optimization-and-learned-objective-integrity.qmd#review-learning-observed) |
| Did checking early reduce tokens without losing accuracy? | Yes for all four checkpoints. Early checking saved 544, 612, 564 and 564 tokens respectively over late checking. Every early, late and full answer matched within each model. | [Costs](../chapters/compact-generative-systems-and-residual-honesty.qmd#review-cost-observed) |

The [common comparison](../chapters/failure-modes-of-ungoverned-intelligence.qmd#review-study)
sits beside the original constructed examples. Four new graph records
point to the measured subsections and retain the original claim IDs.
These are measurements of local responses to synthetic prompts.
The parent claims keep argument support. The direct lookup control
would answer all 24 correctly without inference.

## Acceptance checks

- Replayed all eight logs, including all 1,624 responses, from the
  standalone ZIP. Recomputed the primary differences directly from
  the CSV. The five study tests check the split, all-case accounting,
  domain resampling, broken records and regenerated files.
- The integrated archive and chapter tests passed alongside the
  original exercise and graph suites. The book, editorial, claim,
  identity, Reader, projection, schema, protocol, visual, release and
  validation registry checks passed. All 133 Lean jobs built. The
  model results have no formal verification claim.
- The 570-file graph companion passed the bidirectional relationship
  check. Its 108 inputs matched. The graph contains 9,212 nodes,
  53,896 relationships and zero unresolved references.
- Rendered the 127 reference pages and 29 Reader pages locally.
  Verified 30 links to the examples and results, four graph-to-table
  round trips and the archive bytes. The reading-mode checks passed
  182 technical and 52 Reader page and viewport pairs. Three existing
  paper links warned in this isolated build. Their source files exist.
  The separate papers site and live deployment were outside this check.
- The study folder occupies about 1.3 MiB including a 192 KiB archive.
  Removed the temporary proof build, both renders, graph packets and
  validation logs. No models were downloaded or copied into the book.
