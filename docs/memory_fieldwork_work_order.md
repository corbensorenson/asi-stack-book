# Memory III · Which change took effect?

**24 December correction.** E1–E8 below refer to the original forced choices. Asking for values reversed the exploratory Qwen ranking, from 47 hybrid versus 44 approved to 80 versus 96. See the [four-model check and decisions](../experiments/december_review/README.md#values) before using any conclusion.

Opened 24 December 2026 from `a68eaa929`. The goal is to finish eight
linked investigations on the existing M1 and teach the decisions in
existing chapters. Keep [study I](geometric_memory_work_order.md),
[study II](memory_transfer_work_order.md) and the
[compression comparison](compression_research_work_order.md) intact.
The [protocol](../experiments/memory_fieldwork/protocol.md) owns the
denominators and the decision rules.

| Step | Deliverable | Check before closure |
|---|---|---|
| E1 | A reusable benchmark in five work settings and a separate Git replay | 50 development and 250 held-out scenarios, four decisions each. Change one cause within matched histories. Check actual repository trees independently. |
| E2 | Select writes with simple rules, learned admission and a language model | Separate unauthorized writes from missing retrievals and bad readings. Include an exact table. |
| E3 | Change Qwen’s actual key and value cache | Check the representation, positions, stored bytes, process costs, grade changes and long-context limits. |
| E4 | Compare full history, retrieval, versioned state and a hybrid | Discover the requested records. Charge construction, retrieval, prefill and decoding. Include a conventional solver. |
| E5 | Isolate interference | Change authority, entity, frequency, distance, similarity and layout in matched histories. Track both losses and recoveries. |
| E6 | Spend a second call selectively | Freeze rules before test, run conditional calls, compare fixed and random baselines, include regressions and total work. |
| E7 | Persist useful experience | Learn from verified demonstrations. Restart the process. Compare new tasks with no memory, transcripts, retrieval, a procedural record and a shuffled control. |
| E8 | Transfer and repeat | Lock the same comparisons across Qwen3 4B and Gemma 4 E2B, E4B and 12B. Repeat a slice in a fresh process. Report failures. |

Use cached weights only, one model at a time. No paid API, container,
model training, publication or change to support states. Keep experimental
scratch including temporary libraries under 512 MiB, leave 20 GiB free,
retain at most 25 MiB and remove scratch and separate temporary renders.
Store decisions and regeneration instructions instead of tensor dumps.
Check the portable recount, source and book validations, rendering and
browser paths. A negative result completes a test.

## Completion record · 24 December 2026

The [lab](../experiments/memory_fieldwork/README.md) includes a
model-free exercise, [all tables](../experiments/memory_fieldwork/results.md)
and a portable recount. The protocol was frozen locally in `8db39b647`.
The [implementation choices](../experiments/memory_fieldwork/decisions.md),
[archive length amendment](../experiments/memory_fieldwork/cache_protocol.md)
and [additional diagnostics](../experiments/memory_fieldwork/followup.md)
are separate from that freeze. The two earlier studies retain their own
questions, results and denominators.

| Study | Decision and limit |
|---|---|
| E1 | Qwen3 4B answered 451 of 1,000 forced choices across 250 generated logs. On nine actual book migrations it tracked 7 of 18 changing paths correctly on both sides, versus 18 for Gemma 4 12B. This tests membership given a patch. |
| E2 | The fitted text filter classified 300 writes correctly on familiar status words. Qwen admitted 47 invalid writes and missed one approval. When the fields are available, keep direct state updates. |
| E3 | All 24 cache probes completed through 16,384 tokens. Four-bit storage reduced the longest prefix from 2,304 to 648 MiB after full prefill. This one long log gives no reliable speed or accuracy estimate. |
| E4 | On 100 reference decisions the hybrid repaired 16 and spoiled 13 versus structured state. Its three-point gain missed the target. The direct table solved all 100. |
| E5 | Changing rejection to approval required a new answer. Qwen got both sides right in 0 of 25 pairs. Reversing field order alone changed 38 of 100 answers. |
| E6 | Eleven entropy-triggered rechecks fixed three and broke five. On single questions all five largest movements found repairs in an offline comparison. Starting with the structured read was faster and more accurate. |
| E7 | Direct rule execution got 100 right after restart. Describing the rule gave Qwen 29, versus 27 without examples and 24 with a wrong rule. This tests an external codebook and leaves the model unchanged. |
| E8 | The common panel favored the hybrid by four decisions for Qwen and disfavored it by 11, 18 and three for Gemma 4 E2B, E4B and 12B. Four Qwen calls repeated all 16 choices. This is a single-machine repeat. |

### Reader route

Start with [the three branch decisions](../chapters/durable-semantic-memory-and-knowledge-lattices.qmd#field-memory).
Ask [what to save across restarts](../chapters/procedural-memory-and-cognitive-loop-closure.qmd#restart-rule),
[what 72 MiB buys](../inference/attention-and-state.qmd#cache-fieldwork)
and [whether to pay for a second call](../inference/adaptive-inference.qmd#second-reading).
The experiments have no effect on chapter support states.

### Verification and storage

All four model manifests matched the local compression-study snapshots.
No model or dataset download was needed. The only added runtime was a
temporary mlx-lm 0.32.2 package for checkpoint compatibility. The
199,538-byte archive in `c7250d375` matched the scratch records before
cleanup. The 24 token sequences and pin counts were regenerated, the
nine Git changes were checked against both trees, and Python 3.11 and
3.12 regenerated identical results. The models and local source data
remain in their original locations.

The 20 tracked lab files total 339,433 bytes. Experimental scratch stayed
below 7 MiB in the observed checks, including the temporary runtime.
Separate disposable site builds left over 40 GiB free. Validation covered
14 memory tests, nine portable checks, three numerical cache tests, 133
Lean build jobs and 35 project checks. The rendered courses, paper
library, status, product projections and local release channels passed.
The browser report for `682200162` covers 182 technical and 52 reader
page-view pairs and six controls. The four new sections also passed
dedicated phone and desktop checks. No public release was attempted.

Removed the temporary site copies, runtime and loose observations.
The archived evidence passed a fresh recount and reproduced the tables
byte for byte after cleanup.
