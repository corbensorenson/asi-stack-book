# Inference optimisation skill, decode ceiling calculator

| Field | Value |
|---|---|
| Source ID | `ext_inference_optimisation_skill_2026` |
| Publication | Sybil Solutions, 2026. |
| Passage checked on December 13, 2026 | See the pinned files under Evidence. |

## Thesis

For a dense model sharing 1 GB of weight reads per batch step at 100 GB/s, four accepted tokens per step imply a 400 tokens/s aggregate ceiling. The pinned calculator returns 1,600.

## Mechanisms

One shared gigabyte at 100 GB/s takes 0.01 seconds per step. With four accepted tokens per step the batch delivers at most 4 ÷ 0.01 = 400 tokens/s under the stated assumptions.

## Evidence

In the linked function, accepted tokens already scale with concurrency inside the denominator. A second multiplication by concurrency yields 1,600 in this example. At one stream both formulas give 100, which hides the discrepancy.

- [decode_ceiling, lines 20–25](https://github.com/sybil-solutions/inference-optimisation-skill/blob/fda968e7fc1996aa23c67139c755fe541c9d4be0/skills/inference-optimisation/scripts/ceiling.py#L20-L25)

## Failure Modes

The arithmetic assumes full weight sharing, one accepted token per stream per step and zero other traffic. It describes an illustrative fixture, separate from the B390 hardware results.

## Book Chapters Supported

- [Fast Generation Architectures](../../chapters/fast-generation-architectures.qmd#concurrent-decode-ceiling)

## Claims To Add Or Update

Keep this as a unit check on a calculation. Measure accepted tokens and elapsed time independently before estimating a machine’s throughput.

## Open Questions

With all other traffic held at zero, does doubling the stream count double the estimate or quadruple it?

## December 18, 2026 · From the calculator to the client clock

The original mapping concerns the calculator. This additional reading
uses the same revision for a separate [measurement exercise](../../chapters/fast-generation-architectures.qmd#stream-clocks).
The exercise's numbers are invented independently of the B390 runs.

- [Methodology, counting and noise](https://github.com/sybil-solutions/inference-optimisation-skill/blob/fda968e7fc1996aa23c67139c755fe541c9d4be0/skills/inference-optimisation/references/methodology.md#counting)
  distinguishes the unit of output from the stream transport and proposes
  interleaved controls. The recommended sample counts and thresholds are
  tuning heuristics. Workload variability and the cost of a mistaken
  deployment determine what a qualification test needs.
- [Server.chat, lines 72–97](https://github.com/sybil-solutions/inference-optimisation-skill/blob/fda968e7fc1996aa23c67139c755fe541c9d4be0/skills/inference-optimisation/scripts/bench.py#L72-L97)
  records the first nonempty piece on either channel. It uses the server's
  completion count minus one and a client end time taken after stream
  handling. If the first piece is hidden or contains several tokens,
  this need not equal the delivery rate after the first visible burst.
  When no piece arrives the code substitutes the end time for the missing
  first timestamp. Keep that case separate in a user-facing latency report.
- [Run loop, lines 183–225](https://github.com/sybil-solutions/inference-optimisation-skill/blob/fda968e7fc1996aa23c67139c755fe541c9d4be0/skills/inference-optimisation/scripts/bench.py#L183-L225)
  includes a warm-up, a median over available decode rates and a shared
  wall interval for concurrent completions. Inspect missing usage records
  before comparing arms. A missing completion count contributes zero to
  the aggregate. Prompt tokens divided by first-event latency include
  other delays. The retrieval counter checks for substrings and cannot
  by itself certify the absence of extra or contradictory answers.
- [Memory sampling, lines 133–149](https://github.com/sybil-solutions/inference-optimisation-skill/blob/fda968e7fc1996aa23c67139c755fe541c9d4be0/skills/inference-optimisation/scripts/bench.py#L133-L149)
  can skip a failed probe. A sampled peak needs its coverage record.
  An empty measurement cannot substantiate a low memory requirement.

These are observations about the source code. No Sybil server, tuning
queue or memory probe ran for this exercise. The [tuning trial](../../chapters/fast-generation-architectures.qmd#tuning-trial)
adds a fresh confirmation panel and an explicit deadline metric.
