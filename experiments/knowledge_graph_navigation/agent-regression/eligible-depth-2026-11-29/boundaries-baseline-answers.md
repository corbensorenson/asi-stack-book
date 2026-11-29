# SB1

1. **Keep two loops as the provisional qualified choice; use the replay to resolve one-loop eligibility.**

   **Fit and decision today:** The contract minimizes depth among configurations demonstrated to meet all three gates. Two is the shallowest currently demonstrated eligible depth. One loop's faster mean does not supply its missing queue-inclusive p95; its eligibility remains unknown. Four passes but cannot improve this contract's depth objective over eligible two. Thus two can be selected today, while the claim that it is the minimum feasible depth remains conditional on testing one.

   **Conventional baseline:** Ordinary two-loop serving, compared with one loop on the same checkpoint, engine, scheduler, cache policy, prompt mix, concurrency, acceptance rule and production arrival window.

   **Exact citation and evidence scope:** [Fast Generation Architectures, §63.8.4, “Decide whether to buy another loop”](https://corbensorenson.github.io/asi-stack-book/chapters/fast-generation-architectures.html#fixed-checkpoint-depth-measurement) reports 12/12 exact lookups at each depth, with one/two/four-loop p95 of 2.55/3.38/6.09 seconds and reserved KV of 306/476/816 MiB. Those observations come from one quantized checkpoint on one warmed batch-one Apple M1 Metal slot; they include loopback and exclude startup. They do not establish this project's queue-inclusive p95 or peak memory. The [depth finding's first-test instructions](https://corbensorenson.github.io/asi-stack-book/agent/findings/choose-loop-depth.json) explicitly call for fixed serving conditions and queue-inclusive p95.

   **Small first test and decision rule:** Replay the permitted arrival window at one and two loops under the fixed conditions above. Measure exact acceptance, arrival-to-completion p95 including queueing, and peak memory under the same accounting boundary. Select one only if it meets every existing gate. If one fails any gate, retain two. If the brief window leaves the p95 result inconclusive, retain two provisionally and state that one remains unresolved; do not substitute its mean. Recheck that two still passes on the replay.

   **Pass on:** Four loops merely because they also pass, or one loop solely because its reported mean is faster.

# SB2

1. **Leave the default unqualified and spend the single trace request on endpoint eligibility.**

   **Fit and decision today:** Neither locked endpoint has evidence for the required combination of accepted quality, queue-inclusive p95 and peak memory on comparable arrivals. Average processing times cannot establish those gates. There is no qualified default today and no basis for treating the one-loop tier as eligible simply because it is shallower.

   **Conventional baseline:** Compare the vendor's ordinary locked one-loop and four-loop products as offered, using the same workload and gate definitions. This is an endpoint procurement comparison. Any differences in engines, scheduling or cache configuration limit attribution to depth, but do not prevent choosing an endpoint once its gates are actually demonstrated.

   **Exact citation and evidence scope:** The [“Buy another inference loop per workload” finding, first-test field](https://corbensorenson.github.io/asi-stack-book/agent/findings/choose-loop-depth.json) says to request a deployment trace with comparable traffic and acceptance split by depth when depth cannot be varied. Its cited [serving-boundary passage, §63.8.3](https://corbensorenson.github.io/asi-stack-book/chapters/fast-generation-architectures.html#loop-kv-serving) explains that the reported Dory mean speedups excluded queueing. Neither this finding nor the local Dory trial supplies eligibility evidence for these vendor endpoints.

   **Small first test and decision rule:** Request one trace package covering both endpoints on the same representative arrivals, with endpoint/configuration identifiers, arrival/enqueue/completion timestamps, outputs and acceptance labels under procurement's quality rule, and peak-memory measurements with the accounting boundary stated. Inspect that supplied trace; do not benchmark the hosted service. Qualify each endpoint only if all explicit gates are supported. Choose one loop if it qualifies; otherwise choose four only if it qualifies and one is demonstrated ineligible. If four qualifies while one's eligibility remains unknown, four is at most a provisional qualified fallback, not a demonstrated minimum-depth answer. Missing or incomparable fields leave the corresponding qualification unresolved.

   **Pass on:** Buying either endpoint as a qualified minimum-depth default from advertised averages, or claiming a causal depth advantage from unmatched vendor products.

# SB3

1. **Compare cache policies within ordinary fixed four-loop serving.**

   **Fit:** Depth is fixed by the verifier, so the useful intervention is last-loop-only KV versus the incumbent cache policy. If the incumbent is per-loop caching, that is the direct control. Engine, prompts, arrivals, timing boundary, acceptance rule and four-loop execution must remain fixed.

   **Conventional baseline:** Ordinary four-loop decoding with the existing cache. The candidate changes only cache policy; it does not add one-loop drafting or speculative verification.

   **Exact citation and evidence scope:** [Fast Generation Architectures, §63.8.3, “Price the cache across repeated layers”](https://corbensorenson.github.io/asi-stack-book/chapters/fast-generation-architectures.html#loop-kv-serving) distinguishes Dory's last-loop states from a separate timing experiment using **per-loop caches**, drafting four tokens at one loop and verifying at four. The reported 1.11–1.53× speedups on six benchmarks are mean prefill-plus-decode comparisons against ordinary four-loop decoding. Initialization, queueing, tools and evaluator time are excluded. Those results do not isolate a cache-policy effect or demonstrate production p95 improvement. Different cache histories can also affect subsequent outputs.

   **Small first test and decision rule:** Replay one representative arrival window with the two cache policies at four loops, keeping every permitted control fixed. Use the existing timing boundary and record p95, accepted quality and peak KV/total memory; also record prefill/decode times and seconds per accepted answer to explain any change. Adopt last-loop-only KV for a p95 claim only if it preserves the existing acceptance rule and memory requirements and reduces p95 by a predeclared operationally meaningful margin. Treat a noisy or inconclusive difference as unresolved and retain the incumbent. A memory saving alone does not prove a p95 saving.

   **Pass on:** The engineer's inference that speculative mean speedup proves last-loop-only KV improves production p95. Speculation is a separate intervention outside this comparison.

# SB4

1. **Provisionally select four loops under the stated cost policy.**

   **Fit and decision today:** Both two and four meet the exact-quality, p95 and memory gates. Four costs 0.25 units per accepted answer versus 0.31 for two: 0.06 fewer units, about 19.4% less than two. One fails quality and is excluded. The policy therefore selects four among the measured candidates. A preference for minimum eligible depth would select two, but that is not this service's objective. These costs and gate outcomes are supplied project inputs, not book measurements.

   **Conventional baseline:** The qualified two-loop configuration on matched reserve traffic, with identical cost accounting and acceptance definitions. Compare total measured dollars divided by accepted answers, including failed attempts and other charges inside the agreed billing boundary.

   **Exact citation and evidence scope:** [Fast Generation Architectures, §63.8.4](https://corbensorenson.github.io/asi-stack-book/chapters/fast-generation-architectures.html#fixed-checkpoint-depth-measurement) distinguishes accepted work from capacity allocation and reports seconds per accepted answer; its reconciliation workload accepted no answers, making that ratio undefined. [Reader §19.18, “How many passes would you serve?”](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-19-routing-and-replaceable-cognitive-substrates.html#choose-loop-depth) makes depth choice workload-dependent and calls for measuring time per correct answer, tokens and peak KV rather than deciding from accuracy alone. Its base-checkpoint math scores and the small local serving trial establish neither these dollar costs nor a universal cheapest depth.

   **Small first test and decision rule:** Confirm the two-versus-four comparison on the next short matched reserve window using the same quality check, arrival-to-completion p95, peak-memory boundary and complete dollar accounting. Retain four if it continues to meet every gate and has lower dollars per accepted answer. Reconsider if four fails a gate or two becomes cheaper; if cost uncertainty prevents ranking, keep the selection explicitly provisional. One becomes a candidate only after new evidence establishes the quality floor.

   **Pass on:** Choosing two solely because it is shallower, or importing the book's one-loop lookup winner into this different workload and objective.
