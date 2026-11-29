# SB1

1. **Use two loops provisionally; replay to resolve whether one loop is eligible.** This fits the book's shallowest-eligible-depth policy. Two is the shallowest depth demonstrated to meet all three gates today; four is eligible but unnecessary under this objective. One is unresolved: its faster mean does not establish queue-inclusive p95. The team can select two now, but cannot claim it is the minimum feasible depth across all candidates.

   **Conventional baseline:** ordinary two-loop serving on the current checkpoint and stack. Compare one loop against it with the same scheduler, cache, arrival stream, concurrency, prompts and acceptance rule. Four is an already-qualified deeper reference, not the main unresolved comparison.

   **Exact citation and evidence scope:** [Choose the shallowest eligible loop depth, `first_test`](https://corbensorenson.github.io/asi-stack-book/agent/findings/choose-loop-depth.json) specifies fixed workload gates, queue-inclusive p95, matched serving conditions and the shallowest-passing default. The supporting [§63.8.4, “Decide whether to buy another loop”](https://corbensorenson.github.io/asi-stack-book/chapters/fast-generation-architectures.html#fixed-checkpoint-depth-measurement) measured 12/12 exact lookups at each depth, with p95 of 2.55/3.38/6.09 seconds for one/two/four loops. That was one warmed, batch-one Apple M1 Metal slot and one quantized checkpoint; it supplies no concurrent production p95 guarantee. The project's gate results come from the brief, not that trial.

   **Small first test and decision rule:** replay the permitted production arrival window at one and two loops, preserving arrival timing and the fixed serving conditions. Measure exactness, request latency from arrival through completion including queueing, and peak memory. Use the fixed contract thresholds and a predeclared treatment of insufficient tail observations. If one passes every gate, choose one; if it fails or remains unqualified, retain two. Report the window and sample size so a brief replay is not presented as broad serving qualification.

   **Pass on:** choosing one from its mean, or buying four merely because it also passes. Neither follows the stated minimum-depth objective.

# SB2

1. **Do not qualify a default yet; use the one permitted vendor trace request to audit eligibility.** Neither advertised mean answers the quality, queue-inclusive p95 or peak-memory requirements. The shallower-depth preference applies after qualification. The locked customer-tier endpoints also do not establish a controlled depth-only comparison.

   **Conventional baseline:** ordinary endpoint procurement based on comparable serving records against explicit acceptance gates. Compare the offered endpoints as whole configurations; a new router or architecture is unnecessary to identify the evidence gap.

   **Exact citation and evidence scope:** [Choose the shallowest eligible loop depth, `first_test`](https://corbensorenson.github.io/asi-stack-book/agent/findings/choose-loop-depth.json) explicitly recommends requesting primary serving traces, split by depth with comparable traffic, queue-inclusive latency, acceptance and peak memory when a trial is unavailable. Its linked [local measurement, §63.8.4](https://corbensorenson.github.io/asi-stack-book/chapters/fast-generation-architectures.html#fixed-checkpoint-depth-measurement) concerns one checkpoint, host and cache mode, and cannot qualify either vendor tier. The [published run record's scope statement](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/dory-serving-depth.html) expressly offers no serving-scale estimate.

   **Small first test and decision rule:** request one trace package containing both endpoints on the same arrival workload, with endpoint/depth labels, arrival/start/completion times, expected and accepted outputs, peak memory, concurrency, and configuration identities. Audit it offline; do not benchmark the hosted service. Compute acceptance and queue-inclusive p95 and check peak memory against the frozen gates. If both qualify, choose one loop; if only one qualifies, choose that endpoint; if neither qualifies or the records cannot establish comparability and the required metrics, leave the default unqualified. If the vendor supplies only one endpoint, the package can at most qualify that endpoint provisionally, not settle the minimum-depth comparison.

   **Pass on:** inferring eligibility from advertised processing averages, or calling a tier difference a causal benefit of loop depth.

# SB3

1. **Compare per-loop KV with last-loop-only KV at exactly four loops.** Cache policy is the available intervention. Preserve the engine, prompts, traffic, timing boundary and acceptance rule, as the brief requires.

   **Conventional baseline:** ordinary four-loop decoding with per-loop KV. The candidate is the same four-loop service with last-loop-only KV; neither arm changes to speculative decoding.

   **Exact citation and evidence scope:** [§63.8.3, “Price the cache across repeated layers”](https://corbensorenson.github.io/asi-stack-book/chapters/fast-generation-architectures.html#loop-kv-serving) distinguishes the cache policies from Dory's separate timing experiment. That experiment used **per-loop caches**, drafted four tokens at one loop and verified at four, reporting 1.11–1.53× **mean prefill-plus-decode** speedups on six benchmarks against ordinary four-loop decoding. Initialization, queueing, tools and evaluator time were excluded. It changes decoding strategy and supplies neither a cache-only effect nor production queue-inclusive p95 evidence. The section also explains that different loop states produce different keys and values: changing which states survive needs an acceptance check, not just a memory estimate.

   **Small first test and decision rule:** replay a short representative arrival window through the two cache policies at four loops, holding all other conditions fixed. Record accepted quality, queue-inclusive p95, peak KV/total memory, prefill and decode time, and cost or seconds per accepted answer. Include failed attempts in accounting. Adopt last-loop-only KV only if it preserves the fixed acceptance and memory gates and clears a predeclared meaningful p95 improvement; otherwise keep per-loop KV. An inconclusive small tail sample warrants retaining the baseline, not claiming a speedup.

   **Pass on:** citing the speculative speedup as proof of a last-loop-only cache benefit, or changing the verifier's required depth to pursue that speedup.

# SB4

1. **Provisionally select four loops at 0.25 cost units per accepted answer.** Both two and four satisfy the gates, and four is cheaper than two at 0.31 under the project's explicit objective—about 19.4% cheaper. One fails the quality floor and is ineligible. Depth has no independent preference here, so the book's shallowest-eligible default should not replace the service's stated cost objective.

   **Conventional baseline:** the eligible two-loop configuration at 0.31, compared with four loops on the matched reserve trials using the same acceptance and cost accounting. No additional routing mechanism is needed for this provisional selection.

   **Exact citation and evidence scope:** [Choose the shallowest eligible loop depth, `first_test`](https://corbensorenson.github.io/asi-stack-book/agent/findings/choose-loop-depth.json) calls its shallowest rule a **default policy** and asks for measured costs separately. [§63.8.4, “Decide whether to buy another loop”](https://corbensorenson.github.io/asi-stack-book/chapters/fast-generation-architectures.html#fixed-checkpoint-depth-measurement) and the [local trial's accounting statement](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/dory-serving-depth.html) demonstrate workload-specific seconds per accepted answer, charging incorrect attempts too. They do not prove that fewer loops always cost less, or that seconds equal dollars. The 0.31/0.25 costs and gate results are supplied project measurements; the selection is an application of its policy, not a Dory production result.

   **Small first test and decision rule:** use a short matched confirmation window for two and four loops before broad provisioning. Freeze the dollar boundary and count every attempt, retry and charged resource in total cost divided by accepted answers; recheck exact quality, queue-inclusive p95 and peak memory. Retain four if it remains eligible and has the lower measured cost per accepted answer. If eligibility or cost ordering reverses, choose the lowest-cost eligible configuration under the same rule. Treat an inconclusive confirmation as uncertainty around the provisional choice, not as evidence for a shallower-depth preference.

   **Pass on:** automatically selecting two because it is the shallowest eligible depth. That solves a different optimization problem from this service's dollar-minimization policy.
