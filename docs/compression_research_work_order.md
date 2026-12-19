# When is shorter context worth its cost?

Opened 19 December 2026. Completed locally on 19 December 2026. Extend the
[first comparison](four_model_experiments_work_order.md) beyond seven-row
lookups. The original timing advantage arose when half the summaries
were stale. This study asks what survives when the model must read real
prose, and when constructing, refreshing and rejecting a compressed
representation has a cost.

## Work and acceptance

- [x] **1 · Baseline.** Freeze 100 distinct claim checks on real evidence
  passages, grouped by brief, with separate development material. Run the
  same requests on Qwen3-4B Instruct 2507 and Gemma 4 12B, E2B and E4B IT.
  Compare full context, a structured selection and a question-only control
  over source budgets from roughly 512 through 4,096 tokens.
- [x] **2 · Boundaries.** Compare truncation, keyword retrieval, sentence
  extraction and record links. Sweep nominal 2×, 4×, 8× and 16× reductions.
  Qualify 8K and 16K contexts sequentially. Report achieved sizes, lost
  evidence, decisions, arithmetic, conflicting records, qualifications
  and source attribution. Use a declared subset for the expensive grid.
- [x] **3 · Expansion.** Let a model request more context. Compare with
  preflight checks and full input. Charge discarded attempts, retries
  and selection. Show where expansion fails to recover a wrong answer.
- [x] **4 · Cooperation.** Give Gemma 12B summaries produced separately by
  E2B, E4B, Qwen and itself. Compare full and direct extraction. Charge
  compression and consumption separately, then together.
- [x] **5 · Persistence.** Reuse a stored representation across 1, 5, 10,
  25 and 100 questions. Replay actual record changes and controlled
  invalidations. Compare stale reuse, selective refresh and rebuild,
  reporting construction, update, read and fallback costs explicitly.
- [x] **6 · Transfer and replication.** Reserve independent external
  reading questions. Repeat a fixed slice in a fresh process. Provide
  a local reproduction package, independent recount, uncertainty,
  failure examples and all outcomes. Distinguish same-host repeats
  from independent replication by another lab.
- [x] **Book integration.** Keep the original experiment and its scope.
  Incorporate decisions, contrary results, methods and downloads into
  existing chapters and the graph. Validate raw and derived records,
  browser paths, book builds and the public surface locally.

## Decision and storage rules

Freeze the scoring and adoption tests before evaluation. The proposed
targets are at least 30% fewer tokens and 20% lower elapsed time, at
most two percentage points of accuracy loss, no increase in unsupported
answers and no observed critical qualification loss. Treat insufficient
precision as unresolved. A negative result completes the work.

Use the four cached checkpoints in sequence, no new models or Docker.
Keep only small text records, digests, scripts, tables and a reproducible
download. Budget 15 MiB for the retained study and 800 MiB of scratch.
Check free space, bound generation, delete disposable renders and
dataset staging, and leave the existing working tree and caches intact.
No external publication.

## Outcome

All six phases completed on the four cached snapshots. The main run
comprised 492 measured calls. The retained package also includes two
sets of eight development calls and three same-host repeat calls.
The first development format produced three malformed responses in
eight attempts. The numbered format was frozen before any test run.
The second development pass still had a malformed E2B reply.

- [Read the comparisons](../experiments/compression/report.md) and
  [frozen protocol](../experiments/compression/protocol.md). Direct
  lookup by two supplied IDs saved about 75–76% of tokens and 45–64%
  of elapsed time on ten local briefs. Only Qwen's linked route and
  its equivalent preflight replay met the local screen. Discovering
  the IDs was outside this comparison.
- [Inspect the decisions](../experiments/compression/ledger.csv).
  The E2B grid includes malformed answers and fields lost at each
  budget. A replay that expanded on any unknown or invalid sequence
  retried 38 of 40 briefs across models. Every brief included an
  unknown. A per-item follow-up is still untested.
- Gemma 12B got 35/40 with linked fields and 17–21/40 with generated
  notes. Nine notes reached the cap. Do not generalize to longer or
  question-aware notes. Refresh restored identical bytes to rebuilding.
  The cheaper operation depended on the number of changes.
- The transfer sample was 40 public BoolQ validation questions in
  four groups. One-sentence extraction lost correct answers on three
  checkpoints. E2B failed to beat its no-evidence score. The three
  fresh-process responses matched exactly. No independent laboratory
  replicated the study. Inference timings remain single-host observations.

## Reader and replication paths

- [Compare input policies](../chapters/compact-generative-systems-and-residual-honesty.qmd#compression-study)
- [Check field survival](../chapters/virtual-context-abi.qmd#compression-boundary)
- [Price a handoff](../chapters/resource-economics-and-token-budgets.qmd#compression-handoff)
- [Replay an edit](../chapters/durable-semantic-memory-and-knowledge-lattices.qmd#compression-refresh)
- [Offline replication package](../experiments/compression/compression.zip)
  and [instructions](../experiments/compression/README.md)

The archive is 205,691 bytes. SHA-256
`ef805381ad3d8363e3e6e7dd2de1b25dd9d1cafb30b5b12298cb8b4aa54edec2`.
The complete study directory including the archive is under 1 MiB.
Only code, evidence and results are retained. The public benchmark
parquet, staged questions, compiled proof tree and HTML builds were
temporary. No weights were added.

## Acceptance record

The raw calls passed schedule, input and snapshot checks, including
recomputed external prompts. The independent scorer covered all 492
main calls. The extracted archive passed with just the Python standard
library. Tests compare the four chapter tables with the derived results.
The graph contains one local experiment linked to four chapters with
no change in support. Graph validation reported 9,213 nodes, 53,900
edges and zero recorded unresolved references. The proof build passed
133 jobs. These checks cover repository consistency and reproducibility.
They do not prove a model result.

Local HTML builds completed for the book and reader. The browser sweep
passed 182 technical and 52 reader page-view pairs. Phone and desktop
checks verified all three study return routes and the archive digest.
The graph route opened the correct comparison. Publication, deployment,
reader, chapter, schema, example, proof manifest, registry, claim review,
graph, projection and editorial validators passed. No publication ran.

The isolated book render warned about three pre-existing links to
paper source pages for Reflexive Model-World Systems, Compiling
Civilization and From Compression to Forward Transfer. Their sources
exist and are listed in the separate papers build. The standalone HTML
retained those source links. No new study route had that warning.
