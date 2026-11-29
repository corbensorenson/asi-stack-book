# SD1

1. **Ship two loops under the adopted policy.** One loop fails the 97% quality floor (94%). Two loops qualify at 98%, 130 ms queue-inclusive p95 and 2.6 GiB. Four also qualify, but two are the fewest eligible loops. Four's lower cost per accepted answer (0.47 versus 0.52) does not override the adopted objective.

   **Fit and conventional baseline:** Compare fixed depths on the same ticket-labeling stack; the conventional baseline is a fixed two-loop server, with one and four as matched challengers. The book's useful contribution is the workload-specific depth experiment and its accounting of failed answers, latency and KV allocation.

   **Exact citation and evidence scope:** [Fast Generation Architectures, §63.8.4, “Decide whether to buy another loop”](https://corbensorenson.github.io/asi-stack-book/chapters/fast-generation-architectures.html#fixed-checkpoint-depth-measurement). In its lookup trial, all three depths accepted 12/12, while p95 increased from 2.55 to 3.38 to 6.09 seconds and reserved KV from 306 to 476 to 816 MiB. This was one quantized Dory checkpoint, one warmed batch-one Apple M1 Metal slot, greedy decoding and textual reasoning off. It does not establish ticket-label quality, production tail latency, peak process memory, or the project's allocator costs. The two-loop selection follows from the brief's measurements and policy, not from transplanting those book results.

   **Small first test and decision rule:** Replay one fresh, matched reserve slice at all three depths, holding checkpoint, scheduler, cache policy, arrival trace, concurrency and acceptance rule fixed. Count incorrect attempts and measure queue-inclusive p95 and actual peak memory. Retain two if it passes all three gates and one remains ineligible. Move to one only if it reaches at least 97%, at most 150 ms and at most 3.0 GiB. Move to four if two becomes ineligible and four passes. If none qualifies, hold deployment. A cost-first choice of four requires an explicit change to the adopted policy.

**Pass on:** Buying four loops solely for the current cost advantage under a least-depth policy.

# SD2

1. **Use four loops provisionally; it is the only eligible measured configuration.** One fails quality (95% versus 96%). Two meets quality and memory but fails queue-inclusive p95 (240 ms versus 230 ms). Four meets all gates at 97%, 220 ms and 3.8 GiB. The decision is justified by the supplied measurements; latency need not increase monotonically with depth on this serving stack.

   **Fit and conventional baseline:** Use an ordinary fixed four-loop warmed worker as the baseline and compare the shallower configurations directly. Do not substitute average latency or kernel time for the queue-inclusive gate.

   **Exact citation and evidence scope:** [“Buy another inference loop per workload,” baseline and first-test instructions](https://corbensorenson.github.io/asi-stack-book/agent/findings/choose-loop-depth.json), with the measured result at [§63.8.4](https://corbensorenson.github.io/asi-stack-book/chapters/fast-generation-architectures.html#fixed-checkpoint-depth-measurement). The finding calls for matched checkpoint, scheduler, cache policy, arrival trace, concurrency and acceptance rules, and separate tests for caching or speculative decoding. Its underlying local experiment covers twelve tasks per workload/depth on one warmed batch-one M1 slot; it does not establish this lab's p95 ordering or numeric/symbolic acceptance.

   **Small first test and decision rule:** Repeat the three depths on a fresh paired task slice and the same arrival trace, rotating run order to check whether two's 240 ms tail persists. Select the fewest loops with acceptance at least 96%, p95 at most 230 ms and peak memory at most 4.0 GiB. Two becomes eligible if its p95 falls to 230 ms or less while retaining the other gates; one becomes eligible if acceptance reaches 96% while retaining its resource gates. If both qualify, choose one. Any changed scheduler/cache configuration needs its own matched validation.

2. **Test an exact-tool route for supported numeric and symbolic tasks.** This is a candidate alternative, not a demonstrated shallower deployment. The conventional comparator is the existing four-loop worker; use a calculator, symbolic solver or existing checker only on the task classes it actually supports.

   **Exact citation and evidence scope:** [§63.8.4, exact reconciliation paragraph](https://corbensorenson.github.io/asi-stack-book/chapters/fast-generation-architectures.html#fixed-checkpoint-depth-measurement). All three model depths failed all twelve exact reconciliation tasks per depth; the chapter recommends holding or using an exact tool. This supports testing the alternative, but provides no measured tool success rate and no general symbolic-solving guarantee.

   **Small first test and decision rule:** On a small held-out slice of supported checks, compare a one-loop-plus-tool route and a tool-only route with four loops, using an independent exact answer check. Include tool calls, verification, failures and fallback in timing and memory. Qualify a shallower route only if the complete route reaches 96%, 230 ms and 4.0 GiB on its declared task scope.

**Pass on:** Assuming two loops must be faster than four, or treating speculative-decoding speedups as evidence that a shallower default already meets the gates.

# SD3

1. **Split the default: one loop for exact-location lookup, two for escalation classification.** Lookup at one loop already exceeds its 99% floor, and every lookup depth meets the resource limits. Classifier quality at one loop is only 91%; two reaches 95%, above the 94% floor, and meets both resource limits. Four's lowest aggregate mean cost does not change the least-depth objective for either request type.

   **Fit and conventional baseline:** Use a simple request-type dispatch to fixed depths. Compare it with an ordinary uniform-depth deployment, including four loops as the aggregate-cost comparator. No learned per-request depth selector is needed to implement this split.

   **Exact citation and evidence scope:** [Routing and Replaceable Cognitive Substrates, §19.18, “How many passes would you serve?”](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-19-routing-and-replaceable-cognitive-substrates.html#choose-loop-depth), and [the local lookup measurement, §63.8.4](https://corbensorenson.github.io/asi-stack-book/chapters/fast-generation-architectures.html#fixed-checkpoint-depth-measurement). The Reader illustrates separate workload choices: four loops score 69.40% on MATH-500, while two already tie the best observed GSM8K score. That author-reported base-checkpoint table leaves serving time unmeasured. The local study's 12/12 lookups at every depth support the relevance of a shallow lookup comparator, not a warehouse-wide reliability guarantee. Neither study measures this escalation classifier.

   **Small first test and decision rule:** Replay a fresh matched set with both request types, reporting acceptance separately by type and depth. Then replay the proposed split under a mixed arrival trace, including dispatch errors and queue contention. Confirm lookup acceptance at least 99%, classifier acceptance at least 94%, p95 below 300 ms and peak memory below 6 GiB. Retain the split only if the full deployed routes pass. Promote classifier requests to one loop only after one meets its quality floor and resource gates; deepen a failing route only to the next depth that qualifies. Recompute cost per accepted answer by type as a secondary measurement.

**Pass on:** A universal four-loop default justified by aggregate mean cost, or pooling lookup and classifier acceptance to hide a failing subgroup.

# SD4

1. **Hold model-only reconciliation and qualify the existing exact reconciler as a separate route.** None of the supported model depths reaches 99.5% exact acceptance: even four loops reaches only 99.2%. There is no eligible model-only depth for this subgroup. The least-depth rule operates over eligible choices; it cannot make the best failing depth acceptable. Free-text exception handling needs its own acceptance and resource measurements before a depth can be selected.

   **Fit and conventional baseline:** The conventional deterministic baseline is the existing reconciler, invoked and checked directly. Start with tool-only reconciliation if model interpretation is unnecessary. If interpretation is necessary, compare one-loop-plus-reconciler with the direct route and the current model-only configurations. A tool route is a new candidate whose eligibility must be established.

   **Exact citation and evidence scope:** [Fast Generation Architectures, §63.8.4, exact reconciliation paragraph](https://corbensorenson.github.io/asi-stack-book/chapters/fast-generation-architectures.html#fixed-checkpoint-depth-measurement); [the linked trial record page, “What does another Dory pass cost?”](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/dory-serving-depth.html). Each depth failed 12/12 exact reconciliation cases in that local experiment, making seconds per accepted answer undefined. The chapter recommends holding or sending the calculation to an exact tool. These are twelve authored cases per depth, one quantized checkpoint and one warmed M1 slot; they neither predict the brief's acceptance percentages nor validate its existing reconciler.

   **Small first test and decision rule:** Run the reconciler on a small fresh held-out reconciliation slice with independently checked exact results, including rounding, boundary values, malformed inputs and failure cases. Measure the complete invocation and check: at least 99.5% exact acceptance, queue-inclusive p95 strictly below 250 ms and peak memory at most 5 GiB. A small pilot can reject the route; use an adequately sized confirmation sample before claiming a 99.5% floor. Deploy the least-deep qualifying route only for its validated subgroup. If neither direct nor model-assisted reconciliation passes, keep the subgroup held or under the existing checked process. Reconsider a model-only depth only when new held-out evidence clears all gates.

**Pass on:** Shipping four loops because it is closest to 99.5%, extrapolating that extra loops will fix exactness, or borrowing free-text acceptance to qualify reconciliation.
