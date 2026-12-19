# Inference and optimization · work order

**Completed locally December 19, 2026 · opened December 18.** This is the delivery and acceptance
record for all three milestones under the [book roadmap](post_v2_3_maintenance_transfer_and_publication_roadmap.md).
The three milestones have separate gates. Preserve the completed training
course, historical editions, study records and earlier roadmap denominators.

**Which change would get more travellers to the right stop before the
train leaves, and what result would make you reverse it?** Carry the
seven-stop railway from the [training course](../training/guide.qmd) into
serving. Start with one saved prediction. Follow its probability, bytes,
waiting time, verification and cost all the way to a deployment decision.
Keep the exact arithmetic competitor in view. Pair every railway result with
a transfer question about a second workload such as extraction or coding.

## Milestone 1 · Teach inference from first principles

Use twelve unnumbered lessons with a guide, stable anchors and a glossary.
Offer a 20-minute pencil route, a practical lab route and an advanced route
through derivations, papers and research designs. Give actual prerequisites,
time and hardware estimates. Enter from the book opening, training finale,
Reader Unit 23 and relevant technical chapters. Return readers to their
starting edition. Keep the existing reference owners for fast generation,
context, deliberation, hardware, routing and economics. Link their best
examples directly. Use the book manifest and generated scaffold.

| ID | Lesson and scope | Reader can demonstrate |
|---|---|---|
| I01 | From prompt to prediction. Templates, token boundaries, embeddings, positions, masking, attention, residuals, logits, softmax and repeated forward passes. | Trace a ticket to its token ID, compute a probability and catch a misaligned next-token target. Separate the existing fixed-window learner from a new tiny causal Transformer. |
| I02 | Choosing an output. Greedy, temperature, top-k, top-p, min-p, seeded sampling, beam search, constrained output, repetition and stopping. | Compute the actual sampling distribution after filtering, find a beam that beats greedy and explain a valid wrong ticket. |
| I03 | Where time and money go. Prefill, decode, first visible text, gaps, queue, cold start, FLOPs, bytes, arithmetic intensity and the roofline. | Bound two phases independently, change batch size, name the limiting resource and check the bound against a trace. |
| I04 | Attention and state. Full and incremental passes, MHA, MQA, GQA, latent attention, sliding windows and context growth. | Derive cache bytes from tensor shapes, compare reserve with live use, and diagnose an invalid position or mask by comparing logits. |
| I05 | Precision. Floating-point ranges, weight, activation and KV formats, scales, zero points, grouping, outliers, calibration, GPTQ and AWQ. | Round a group by hand, charge metadata and dequantization, test a near tie and locate quality regressions on a separate split. |
| I06 | Kernels and hardware. GPU execution, unified memory, tiling, online softmax, FlashAttention, fusion, compilation and profiling. | Reconstruct tiled attention, count traffic, distinguish fewer transfers from fewer operations and interpret a synchronized profile. |
| I07 | Speculative and parallel generation. Greedy agreement, distribution-preserving verification, residual sampling, bonus tokens, trees, heads, multi-token and diffusion drafting. | Prove a two-token example, price the verification cycle and find where a longer accepted draft loses. |
| I08 | Fitting and reusing a model. PagedAttention, allocation, prefix sharing, eviction, compression, host and SSD offload, isolation and invalidation. | Trace a forked prefix through copy-on-write, count wasted slots and decide when recomputation beats a transfer. |
| I09 | Serving a queue. Static and continuous batches, chunked prefill, fairness, preemption, cancellation, backpressure, admission and overload. | Schedule a mixed trace by hand. Compare open arrivals with clients that wait, include drops and determine goodput under explicit deadlines. |
| I10 | Many devices. Replicas, tensor, pipeline, sequence and expert parallelism, MoE imbalance, interconnects and separate prefill/decode workers. | Draw placements, charge collectives and KV handoff, compute a break-even link rate and test a straggler. |
| I11 | Buying more computation. Early exits, adaptive depth, cascades, search, tools, reasoning, verification and fallback. | Estimate marginal benefit from development data, enforce a budget and catch a selector that uses the answer key. |
| I12 | Experimental inference science. Profiling, matched baselines, search budgets, tails, uncertainty, paired tests, reproducibility and transfer. | Audit a speedup claim, design a fair replication, report failures and choose ship, restrict, retest or stop. |

Include a comparison across autoregressive text, recurrent and state-space
models, image and video diffusion, and streaming speech. Trace what state
persists, what can run concurrently, the user's clock and a quality measure
for each. Supply a symptom-to-measurement troubleshooting guide and a
decision table for competing optimizations. Distinguish equivalent execution,
approximate computation and deliberate changes to the output policy.

**Gate 1.** Each lesson opens with a decision, shows a worked numerical
example with units and assumptions, offers a prediction before revealing an
answer, includes an explanatory visual with text equivalent, a solved
exercise, a failure case, a harder transfer problem and an annotated primary
reading. Check calculations in tests. For each central paper explain the
mechanism, comparison, hardware or workload limits, plausible alternative
and a reproduction challenge. Verify original passages. Start with
Attention Is All You Need, FlashAttention, GQA, GPTQ, AWQ, speculative
sampling, PagedAttention, Orca, Sarathi-Serve, DistServe and SGLang. Reuse
notes first, triage new sources through the book workflow and distinguish
research papers from implementation guides. Run a clean walkthrough of
all three routes. Record what was actually tested.

## Milestone 2 · Build the interactive and practical laboratory

Each experiment needs a prediction, an editable input, a visible consequence,
a reset, a reproducible default, an extreme case, a non-script solution
and a link to its lesson. Use local assets, keyboard controls, named units,
text output and redundant encodings for color. Never present the simulator
as measured hardware. Extend the existing stream clocks and Dory replay.

| ID | Experiment | Acceptance challenge |
|---|---|---|
| L01 | Token generation | Change temperature and a filter. Show normalized probabilities, a fixed random draw, stop and empty-set behavior. |
| L02 | Attention explorer | Reveal a token. Show its allowed keys and weights, prevent future leakage and explain a row sum. |
| L03 | KV cache | Append, branch, evict and reuse. Identify physical blocks and an invalid hit. |
| L04 | Memory planner | Vary parameters, precision, layers, KV heads, length and concurrency. Split weights, state, overhead and headroom. Flag an impossible fit. |
| L05 | Roofline | Vary compute, transfer, context and batch. Find a crossover and label theoretical ceilings. |
| L06 | Quantization | Change group range and precision. Display reconstructed values, saturation, error and a changed decision. |
| L07 | Speculation | Vary agreement, block size and draft cost. Include zero acceptance and the extra target token. |
| L08 | Queue simulator | Replay identical arrivals across policies. Show per-user waits, dropped and late work, tails and fairness. |
| L09 | Economics | Vary usage, energy, price, retries and exact acceptance. Handle zero accepted answers and avoid double billing. |
| L10 | Adaptive compute | Allocate another pass, check or tool. Compare with fixed policies and show cost of mistakes. |
| L11 | Architectures | Vary context and generation length under explicit state and work assumptions. Expose where comparisons cease to be meaningful. |

**CPU lab.** Replay the original trained journey records and compare a
separate small causal Transformer with uncached and cached decoding. Check
equivalence step by step with declared tolerance, break a position on purpose,
quantize, compare batching and speculative verification, and time the exact
rule. Supply seeds, commands, expected outputs, negative controls, small
fixtures and a dependency-light audit. Keep training tests unchanged.

**Real model.** Identify one existing local checkpoint and runtime by digest
and version. Prefer Qwen3-4B. Use fresh public or generated tasks, preserving
other studies' evaluation splits. Fix prompt bytes, output policy, scoring,
budgets and clocks. Collect a baseline and a profile, predict one bottleneck,
change one factor and repeat controls in counterbalanced order. Validate
the selected configuration on fresh cases. Preserve losses, refusals, timeouts,
memory, variation, correctness and cold versus warm state. Report measured
energy only if instrumented. Explain replication on another machine and
where a local recommendation expires.

**Gate 2.** Clean replay and independent arithmetic checks pass. Browser tests
exercise every control, defaults, reset, keyboard, phone and desktop widths,
non-script fallback and offline behavior. A reader can inspect the underlying
data without running a model. A real local model trial is required. A replay
of the existing 72 Dory requests alone cannot close this gate.

## Milestone 3 · Investigate open questions

Build a literature and feasibility matrix for **all nine** leads. Record
nearest work, competing explanations, distinguishing test, compute cost,
evidence gap and pursue, merge or defer decision with a reason for each.
Choose at least two distinct, tractable questions for original controlled
studies after that review. These are candidate directions, without priority
or positive-result assumptions.

| ID | Question | Comparison to challenge |
|---|---|---|
| R01 | Does optimizing correct answers before a deadline change the serving choice? | Optimize throughput, latency or quality separately and evaluate on the same new arrivals. |
| R02 | Can observable difficulty predict useful extra depth? | Strong fixed depths, matched random allocation and an explicitly unattainable oracle. |
| R03 | Can selective precision rescue borderline choices economically? | Uniform low and high precision plus equal-cost random refinement. |
| R04 | When should verification interrupt generation? | End-only, periodic and adaptive checks with false rejection, recovery and verifier time charged. |
| R05 | Is predictive residency more useful than recency? | LRU and size-aware policies at equal capacity, with prefetch waste and shifting locality. |
| R06 | What computation can move between models? | Recompute, exact compatible reuse and a declared approximation with incompatible controls. |
| R07 | When should inference stop, search, retrieve or call a tool? | Best fixed route and budget-matched alternatives under tool error and latency shifts. |
| R08 | When does a recurrent, sparse or hybrid substrate earn its complexity? | Adequate dense baseline at matched quality, context and measured resource budget. |
| R09 | When does extra training pay for cheaper future inference? | Matched training and serving alternatives across lifetime volume and task drift. |

**Before results.** Apply the [experiment standard](claim_bearing_experiment_competence_standard.md).
Search for closest published comparisons, justify the residual question
and separate pilot observations from fresh evaluation. Freeze a dated,
hashed protocol and competence dossier per selected question before opening
held-out results. Define the claim, population, unit of analysis, splits,
practical effect, power or precision rationale, baselines, independent
scorer, matched budgets, controls, exclusions, failure handling, stopping,
uncertainty, multiplicity, falsifier and scope. Log amendments prospectively.
Require positive and negative sensitivity tests. Do not reuse protected study
material or promote a toy, literature review or retrospective recount to a
confirmatory study.

**Gate 3.** Execute both investigations, report every registered arm including
failures, audit records with a separate calculation and reproduce from clean
inputs. Include per-case data where shareable, scripts, hashes, uncertainty,
limits, disconfirming evidence and the next discriminating experiment.
Integrate bounded findings into relevant lessons and reference owners,
updating claim and evidence records where warranted. Inconclusive outcomes
are publishable learning material when accurately scoped. Missing runs,
broken instruments or untested hypotheses do not count. Local replay and
independent external replication have distinct records.

## Operating limits and closeout

- Work locally. No Docker. Use existing weights in place. Before any model
  download report required storage and obtain approval. Keep one temporary
  build at a time, check free space before runs, cap new scratch at 1 GiB
  and target under 25 MiB of retained new teaching and measurement files.
  Stop growing scratch and reduce the build if approaching the cap.
  Remove owned temporary output after checks. Never purge shared caches.
- Keep private paths, prompts, unrelated changes and historical artifacts
  out of deliverables. Follow the manifest, outline, source, changelog and
  Reader workflows. Run focused checks during drafting and the full book,
  publication, source, proof, protocol, visual, Reader and browser checks at
  integration. Verify search, anchors, lab downloads and both directions of
  navigation in rendered HTML. No external publication is requested.
- Update this ledger with paths, commands, actual results and remaining
  limitations at each gate. Do not mark the goal complete on manuscript
  count alone.

| Milestone | State | Evidence and next action |
|---|---|---|
| 1 · Course | Complete | [Guide and I01–I12](../inference/guide.qmd). All three routes, worked examples, source notes, search and edition links checked. |
| 2 · Laboratory | Complete | [Eleven interactive experiments](../inference/_lab.md), [CPU and Qwen trials](../experiments/inference_lab/README.md), repeat measurements and offline audits checked. |
| 3 · Research | Complete | Nine leads screened. [R03 and R05](../inference/experimental-inference.qmd#inference-studies) registered, run and reproduced locally. External replication remains open. |

### December 19 · Teaching preview

The [intake record](../research_backlog_records/inference_course_2026_12_18.json)
routes nine additional readings to Fast Generation. Source checks now
cover 681 notes and 1,553 source and chapter pairs. No research claim
changed. The teaching examples identify invented probabilities, timings
and device assumptions separately from the saved training and Dory runs.

- `python3 -B tests/test_inference_course.py` passed 16 checks. The
  [test source](../tests/test_inference_course.py) reconstructs the
  token and label, filter boundaries, hardware and state bills, numerical
  examples, workload timing, adaptive selection and paired comparison.
- A disposable Quarto render of the guide and twelve lessons was
  postprocessed through `project_course`. With that output as the site
  argument, `node tests/check_inference_labs.cjs /path/to/_site` exercised
  all eleven controls at widths 320 and 1,280, including keyboard,
  boundary and reset cases. The static pass used width 390. The isolated
  project intentionally omitted other chapters. Test the cross-edition
  targets and search with the complete site before closing the gate.
- Scaffold synchronization, Reader refresh, book, publication, schema,
  protocol, source, evidence audit and negative-inference checks passed.
  The one-file preview was checked for internal navigation and width.
  This is local editorial evidence only.
- The installed MLX Qwen3-4B-Instruct-2507-4bit snapshot is
  `50d427756c6b1b2fe0c0a10f67fbda1fc8e82c1b`. Verified weight SHA-256
  `2a73c6c248601ab904e035548abd8e6abb65ea27dcb5f342fb0a8910eb44173f`.
  MLX 0.31.2 and mlx-lm 0.31.3 import offline. No weights were downloaded.

### Research screen · December 19

This is a design screen of primary abstracts, paper passages and data
documentation. It is neither an exhaustive priority search nor a list of
new architectural claims. Recheck closest full papers for each selected
study before freezing. Estimates below are planning envelopes for a first
matched comparison. No research evaluation data were opened for this screen.

| Lead | Nearest comparison and remaining ambiguity | Distinguishing test and resources | Disposition |
|---|---|---|---|
| R01 | [Scorpio](https://arxiv.org/abs/2505.23022) schedules heterogeneous time limits. High attainment may come from easier admitted jobs. | Replay open arrivals with external correctness labels and all rejections in the denominator. Needs an instrumented server, several load levels and repeated traffic windows. | Defer. The local board run is sequential. Anonymous serving traces lack answer labels. |
| R02 | [CALM](https://arxiv.org/abs/2207.07061) varies computation across predictions. A confident early head might simply recognize easy input types. | Compare fixed depths, marginal quality and random depth at equal total work on new task families. Requires a model with trained exits, position and head calibration, and several full decoding passes per example. | Defer. The available Qwen model alone does not supply calibrated intermediate heads. |
| R03 | [Adaptive precision switching](https://arxiv.org/abs/2506.12024) and [confidence-based cascade deferral](https://proceedings.neurips.cc/paper_files/paper/2023/file/1f09e1ee5035a4c3fe38a5681cae5815-Paper-Conference.pdf) motivate switching. Low confidence can indicate ambiguity shared by both paths. | Test a rounding-sensitive top-two margin against raw confidence at an equal number of full-precision fallbacks. Score actual repairs, damage and reference agreement separately on natural next-character inputs. Three small CPU training runs and a few MB of input. | Pursue a bounded numerical study. Identical weights and contexts isolate precision, and full scoring makes the oracle observable. Do not infer kernel speed. |
| R04 | [SpecScale](https://arxiv.org/abs/2609.39334) examines speculative execution with frequent verification. Early interruption can change which candidates reach the scorer. | Execute end-only, periodic and adaptive checks with a common independent verifier, recording every pruned candidate on an offline shadow path. Requires a code execution corpus and three schedules per case. | Defer until a task-specific verifier can score interrupted prefixes without answer access. |
| R05 | [Liu, Yu and Yang](https://arxiv.org/abs/2609.28870) challenge the need to beat LRU. [KVLearn](https://arxiv.org/abs/2610.28637) predicts retention value. Popularity, elapsed time or a few enormous sessions could explain an apparent gain. | Test transfer of a past-only retention rule between [Mooncake conversation and tool traces](https://github.com/kvcache-ai/Mooncake/blob/main/FAST25-release/README.md). Control size, recency, admission, traffic order, capacity and tail losses. Two CPU replays over tens of thousands of requests with an independent implementation. | Pursue a trace-specific study. Keep token savings, unproductive writes and latency distinct. No inference on private text or user intent. |
| R06 | [Cross-model cache mapping](https://arxiv.org/abs/2608.03893) uses relationships across compatible layers. Similar keys may still yield incompatible hidden states and answers. | Compare exact recomputation with mapped, mismatched and same-model state on disjoint prompts. Requires two compatible checkpoints plus activation storage and a fitted translator. | Defer. The verified fixed-model prefix trial cannot establish cross-model reuse. |
| R07 | [Utility-guided orchestration](https://arxiv.org/abs/2603.19896) compares actions under cost. A perfect calculator with pre-parsed inputs would give the tool privileged information. | Pair a parser and tool with answer-only and extra-pass arms under injected delays and tool failures. Requires a new independent tool workload plus multiple paths per case. | Keep as an extension to the adaptive lesson. Existing illustrative benefits are assumed. |
| R08 | [State space duality](https://arxiv.org/abs/2405.21060) links selective recurrent layers and attention. An apparent architecture win may come from kernel maturity. | Match training, parameter and quality budgets, and repeat across context sizes with optimized kernels. Needs separately trained models and hardware profiles. | Defer. The state-count simulator supplies no such quality match. |
| R09 | [Beyond Chinchilla-Optimal](https://proceedings.mlr.press/v235/sardana24a.html) accounts for inference demand. Conclusions can change with utilization and output length. | Match quality across training schedules and cross over hardware prices, usage and drift. Several training recipes, repeated seeds and deployment demand measurements are required. | Defer. A single existing checkpoint lacks the training counterfactual. |

The two selected tests have different outcomes, data and mechanisms. One
checks a per-prediction numerical decision. The other checks a stateful
retention policy that changes future opportunities. The protocols below document each
preflight, frozen design, separate scoring and clean replication. A similar
published method is a baseline to test, never evidence of originality.

### December 19 · Lessons, experiments and machine checks

The [guide](../inference/guide.qmd) routes I01–I12 in order. Manifest
owner `book_structure.json` supplies the course order, scaffold and
reader-facing HTML. [Unit 23](../editions/reader_manuscript/current/chapters/unit-23-generative-compression-and-cognitive-resource-economics.qmd)
and [Fast Generation](../chapters/fast-generation-architectures.qmd#choose-a-generation-mode)
lead into the same first-token and lookup examples. Use the glossary,
symptom table, result worksheet and alternative architecture comparison
to connect the choices. The arithmetic, diagrams, questions and answers
are local. Follow primary links for the original protocols.

| Route | What was checked | Limits |
|---|---|---|
| Pencil | Token and next label, sampling masks, costs and first versus usable answer. Return to Unit 23. | Teaching timings are invented. The 20 minutes is an estimate. |
| Practical | KV bytes, allocation and Dory recount. Cached itinerary, rejected draft and board clocks. | CPU timings and local MLX observations are specific to their implementations. |
| Research | Cache equivalence, tuning control, both frozen study protocols and per-case recounts. | No external reviewer, deployment test or claim-state transition. |

The eleven [interactive experiments](../inference/_lab.md) run from
the local render. The journal of the CPU and local model measurements
is the [lab directory](../experiments/inference_lab/README.md). From
there run `python3 -B audit.py`, `python3 -B repeat.py` and
`python3 -B -m unittest -v test_lab`. Seven tests passed with PyTorch
installed. The archive subset also works without it. A separate
one-nanosecond increase in a recorded prefill was rejected by the
timing identity. The second-process records reconstruct from `repeat.json`
with both SHA-256 checks. Commands, local snapshot requirements and
expected failures are in the lab README.

- The cached and recomputed Transformer matched for 27 complete held
  itineraries. Maximum absolute logit difference was 0.00000477.
  The wrong-position control failed on every trip. The verifier kept
  61 of 118 draft tokens in 62 cycles. Its first median sweep was 33.21 ms
  against 24.74 ms without speculation. A fresh run produced the same
  losses, predictions and proposal traces. Rule and batched times remain
  in the table, including the cheap non-neural alternative.
- Qwen3-4B produced the same output token IDs on two 200-call runs.
  Both policies made the same development mistake on two presentations
  of one service. Both achieved 64/64 correct and on time on the
  confirmation calls in each run, comprising 32 distinct lookups.
  Fresh versus exact-prefix reuse took 204.907 versus 46.259 seconds
  initially and 189.125 versus 42.262 seconds on repeat. OS caching,
  concurrent load and temperature were uncontrolled. The trial measured
  neither energy nor concurrent throughput. See the [worked comparison](../inference/memory-and-reuse.qmd#board-trial).

### December 19 · Controlled studies and evidence boundary

The [second intake](../new_paper_triage_scenarios/inference_research_2026_12_19.json)
and [research record](../research_backlog_records/inference_research_2026_12_19.json)
add five scoped comparisons to the nine teaching sources. The studies
have new, local identifiers. Neither changes any existing architecture,
proof or support state. Prior work informs the baselines. No priority
claim is made.

**R03 · ASI-INF-R03.1.** [Design](../experiments/inference_research/precision/protocol.md)
and [registration](../experiments/inference_research/precision/registration.sha256)
with manifest SHA-256 `4d7ae5e58a07ebc2292d026b90531a13c92d339462f6c6275388887192a805e3`.
The [result record](../experiments/inference_research/precision/evidence/results.json)
contains all ten arms, three fits and 23 evaluation speeches. Using 72,645
fallback calls per selective policy, the squared rule gained 1,148 correct
out of 726,789 position-fit pairs over raw gap. The registered 0.05-point
threshold was met. The gain was 0.158 point with a 0.132 to 0.183
whole-speech sensitivity interval. The original head alone was more
accurate and had a lower median on the separate timing probe. No packed
kernel or online allocation was tested. Read the [lesson](../inference/precision-and-quantization.qmd#rounding-study)
and [reproduction notes](../experiments/inference_research/precision/README.md).

**R05 · ASI-INF-R05.1.** [Design](../experiments/inference_research/residency/protocol.md)
and [registration](../experiments/inference_research/residency/registration.sha256)
with manifest SHA-256 `6900cb3e89a599e6c42bc7f4e7b8d6a29d5a555e3b5e07e7e6a4b6ebd0fe54d8`.
The [result record](../experiments/inference_research/residency/evidence/results.json)
retains all six rules, both capacities and all 30,639 evaluation arrivals.
The required one-point advantage was missed in all four cells. The largest
gain was 0.152 point and changed sign under plausible write prices.
N3 for this exact trace, implementation and objective only. No general
inference against learned eviction or predictive residency. The simulator
prices placement, with no delayed transfer, disk prefetch, concurrent
requests or directory overhead. See the [worked decision](../inference/memory-and-reuse.qmd#residency-study)
and [sensitivity ranges](../experiments/inference_research/residency/README.md).

Both searches and evaluation protocols were frozen locally before their
respective outcomes. New input folders and fresh processes reproduced
both compressed per-case files and both JSON summaries byte for byte.
The separate calculators agreed on every scored decision. Review both
[download tables](../inference/experimental-inference.qmd#inference-studies)
and run `python3 -B audit.py` in each study for offline recounts. Local
hashes provide no independent timestamp. External replication remains
open. For the next discriminating tests, compare an online threshold at
equal measured time and charge for directory operations and delayed
writes. These require new protocols and fresh data.

### December 19 · Integration and acceptance

Rebuild with `python3 -B scripts/sync_scaffold.py` and the current
Reader workflow. The final local pass used a clean disposable copy of
248 explicitly selected project inputs, a full 127-page main Quarto
HTML render and the 29-page Reader render. Installed and checked the
Reader with `scripts/build_human_reader_public_site.py` and applied the
book's edition links, chapter reading aids and course projections. The
separate paper site, internal documentation and a separate experiment's
development readme were outside the copy. Quarto warned about nine
distinct targets in those groups. Each source exists in the checkout.
No course link, study link or lab file was missing. This was a local
reading test and publication-source check. No remote release, deployment,
release attestation, full separate paper render or claim promotion.

Set `SITE` to that integrated HTML directory and `REPORT` to a fresh
path outside the site. These commands reproduce the course checks.

```sh
INFERENCE_SITE="$SITE" python3 -B tests/test_inference_course.py
INFERENCE_SITE="$SITE" python3 -B tests/test_inference_research.py
TRAINING_SITE="$SITE" python3 -B tests/test_training_course.py
python3 -B tests/test_inference_timing.py
node tests/check_inference_labs.cjs "$SITE"
node tests/check_inference_routes.cjs "$SITE"
node scripts/validate_live_human_view_browser.js --site "$SITE" --strict --all-chapters --all-viewports --report "$REPORT"
```

- The 20 course, five research, four training and two timing checks
  passed. Verified all 13 course search entries, MathML, diagram
  descriptions, internal section targets, original training records and
  exact bytes of 14 lab and 32 study files. The study tests reject
  changed protocols, missing evidence, additional attempts and changed
  counts even after updating the mutable output manifest.
- The [interaction test](../tests/check_inference_labs.cjs) exercised
  all 11 controls at 320 and 1,280 pixels offline, with a 390-pixel
  non-script pass. The [route test](../tests/check_inference_routes.cjs)
  followed 13 destinations and returns plus both study links in fresh
  offline contexts. Its first attempt assumed a same-tab Reader link.
  Updated the test to follow the actual new tab and reran all routes.
  The strict browser sweep covered 182 technical and 52 Reader page
  and viewport pairs. This is browser testing, with no claim of human
  accessibility certification or measured learning gains.
- The publication-process, reading-aid and rehearsal regression suites
  passed 31, 10 and 15 checks respectively. The book, source appendices,
  source hygiene, currency, publication, release profiles, schema,
  protocol, source evidence, external grounding, Reader spine, roadmap,
  knowledge graph, negative-inference, visual and proof-manifest checks
  passed. At the time of this intake the graph reported 1,772
  unresolved references. The [later audit](knowledge_graph_reference_audit.md)
  accounts for all 1,772 and records zero unresolved references. The 344-target manifest was current and
  a clean Lean build completed 133 jobs. These are checks of the formal
  library and do not certify either empirical result.
- The local portable ZIP contains the offline course with 14 selected
  companion readings plus 56 programs, protocols and data files. It is
  1,683,693 bytes, SHA-256
  `868950f3d60a710afb7dbd55c4ad4a52d3c76715f9f7f90b76662a88008e98f6`.
  Checked all internal links, widths 320, 390 and 1,280, and all
  eleven reset controls at 390. Extracted the package
  into an empty directory. The training verifier, three archive tests,
  lab audits, exact repeat reconstruction and both research recounts
  passed with third-party Python packages disabled. External readings
  and fresh corpus retrieval require a connection.
- Kept the studies and lab together under 3 MiB. The combined disposable
  workspace including Lean stayed under 600 MiB at the observed high
  point. No container, additional model download or publication was used.
  Removed the temporary builds, source data, diagnostic logs and duplicate
  observations after checking the portable edition.
