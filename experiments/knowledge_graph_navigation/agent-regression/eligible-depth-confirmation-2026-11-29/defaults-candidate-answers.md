# DC1

1. **Send depth one to review under the stated minimum-loop contract.** It passes all three gates: 98.4% ≥ 98%, 133 ms ≤ 170 ms, and 4.6 GiB ≤ 5.0 GiB. Depth three also passes, but uses more loops. Depth five fails both latency and memory. The teammate's lower dollars per accepted answer at three is useful cost information, but does not change the specified objective.

   **Fit and conventional baseline:** This is precisely a choice among serving depths with fixed quality, latency and memory requirements. Compare the ordinary fixed depth-one configuration with the proposed depth-three configuration on the same stack; retain any current production configuration as a reference. **Exact citation:** [Choose the shallowest eligible serving depth](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/dory-serving-depth.html#eligible-depth-policy) explicitly selects the shallowest measured depth passing every gate and reports cost separately.

   **Evidence scope:** That passage is a proposed decision policy, not proof that depth one meets this project's gates. The brief supplies the project measurements. The book's adjacent experiment used one quantized Dory checkpoint on one warmed, batch-one Apple M1 Metal slot, with twelve tasks per workload; concurrent serving p95 was unmeasured. It cannot validate these millisecond or peak-memory figures. See [the exact local measurement](https://corbensorenson.github.io/asi-stack-book/chapters/fast-generation-architectures.html#fixed-checkpoint-depth-measurement).

   **Small first test and decision rule:** Run one matched confirmation block comparing one and three, holding checkpoint, scheduler, cache, arrivals and concurrency fixed. Measure accepted quality, queue-inclusive p95, peak memory, and dollars per accepted answer separately. Retain one if it passes all three frozen gates. If one fails and three passes, choose three; if neither passes, hold. A formally revised objective that prioritizes cost among eligible settings could instead justify three, but requires a reviewed contract change. A higher quality floor or changed traffic could also change eligibility.

   **Pass on:** Making three the default solely because it is cheaper per accepted answer under the present minimum-loop contract.

# DC2

1. **Correct the launch note to name depth two as the only measured eligible default.** One fails quality (96% < 97%). Two passes quality, latency and memory (98%, 159 ms, 6 GiB). Four passes quality and latency but exceeds memory (7.2 GiB > 7 GiB). The statement that both deeper settings meet every gate is false.

   **Fit and conventional baseline:** Use the ordinary fixed depth-two route, with depth one as the shallower comparator under the same multi-queue serving conditions. **Exact citation:** [Eligible-depth policy](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/dory-serving-depth.html#eligible-depth-policy): choose the shallowest measured depth passing quality, queue-inclusive p95 and peak memory, with serving conditions held fixed.

   **Evidence scope:** The policy supports the selection rule; the matched reserve measurements in the brief establish the provisional project eligibility. The book's local Dory trial provides no multi-queue or concurrent serving guarantee and does not demonstrate that additional depth always improves accepted work ([local measurement and limits](https://corbensorenson.github.io/asi-stack-book/chapters/fast-generation-architectures.html#fixed-checkpoint-depth-measurement)).

   **Single confirmation trial:** Run one matched held-out replay of depths one and two on the target multi-queue service, fixing checkpoint, scheduler, cache, arrival mix and concurrency. Record acceptance, queue-inclusive p95 and actual peak memory per depth. If one still fails any gate and two passes all three, confirm two. If both pass, select one. If neither passes, hold; do not promote four based on its quality score. Four needs new evidence of memory compliance before it can become eligible, so a launch confirmation need not spend its trial on that presently disqualified option.

   **Pass on:** Launching four, or relaxing the memory limit implicitly in the launch note.

# DC3

1. **Choose depth one for statutory ID matching and depth four for the calibrated deferral flag.** For IDs, one is the shallowest passing depth; two adds loops and four violates memory. For the flag, one fails quality, two fails p95, and four is the only passing depth. The aggregate cost advantage at two cannot establish eligibility for either workload's default.

   **Fit and conventional baseline:** Compare two simple fixed configurations selected by an explicit workload tag with the proposed global depth-two configuration. **Exact citation:** [Eligible-depth policy](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/dory-serving-depth.html#eligible-depth-policy) requires workload-specific gates. The [fixed-checkpoint workload comparison](https://corbensorenson.github.io/asi-stack-book/chapters/fast-generation-architectures.html#fixed-checkpoint-depth-measurement) reports exact lookup and reconciliation separately: all tested depths passed the twelve lookups, while all failed the twelve reconciliation cases.

   **Evidence scope:** The book illustrates why accepted work must be evaluated by workload, but its tiny local exact-answer experiment is not evidence of statutory matching accuracy, flag calibration, or target-service latency. The brief supplies the split's provisional eligibility. Flag calibration must remain part of its own acceptance protocol; pooled accuracy cannot substitute for it.

   **Small first test and decision rule:** Run one stratified held-out replay through the actual workload router under representative mixed arrivals and concurrency. Compare the split with global depth two; report acceptance, queue-inclusive p95 and peak memory separately for IDs and flags, including routing errors. Check flag calibration/deferral behavior under the predeclared acceptance rule. Approve the split only if each selected route passes its workload's gates under shared load. Any failing workload stays held or on a validated fallback; good aggregate averages cannot compensate. Report dollars per accepted answer by workload and in aggregate as secondary results.

2. **Test an exact matcher as a possible simpler ID route.** This fits only the deterministic ID portion. The conventional baseline is exact normalization and lookup against the authoritative ID set, compared with depth one on identical inputs. The book explicitly suggests an exact tool for deterministic work in [the loop-depth finding](https://corbensorenson.github.io/asi-stack-book/agent/findings/choose-loop-depth.json); its [local measurement](https://corbensorenson.github.io/asi-stack-book/chapters/fast-generation-architectures.html#fixed-checkpoint-depth-measurement) supports considering exact tools after model failures, without measuring an ID matcher here.

   **Small first test and decision rule:** Replay a small fixed set containing valid IDs, near misses, ambiguous forms and invalid IDs through the matcher and depth one. Adopt the matcher only if it meets the same ID acceptance, p95 and memory gates and preserves required behavior. This experiment does not change the flag default.

   **Pass on:** One global depth-two default chosen from pooled dollars per accepted answer.

# DC4

**No looped auto-release recommendation is eligible.** One fails acceptance; two fails p95; four fails memory. There is no shallowest passing depth among the tested settings. Do not choose the depth with the fewest failed gates or treat four's quality as permission to exceed memory.

1. **Hold looped auto-release and test the existing rule-based validator as the fallback route.** The conventional baseline is the plain validator already available, rather than another unvalidated loop count. **Exact citation:** [Eligible-depth policy](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/dory-serving-depth.html#eligible-depth-policy) says to hold or test another route when no depth qualifies; [the loop-depth finding](https://corbensorenson.github.io/asi-stack-book/agent/findings/choose-loop-depth.json) explicitly says to skip the depth recommendation in this case and consider an exact tool for deterministic work.

   **Evidence scope:** This is policy guidance and a candidate fallback, not certification of the existing validator. The book's [local experiment](https://corbensorenson.github.io/asi-stack-book/chapters/fast-generation-architectures.html#fixed-checkpoint-depth-measurement) found zero accepted reconciliation answers at every tested depth, illustrating that more loops need not produce an eligible route. It establishes neither 99.5% acceptance nor production limits for forms.

   **Small first test and decision rule:** Replay a held-out forms set through the existing validator under target arrivals and concurrency, using the established certification protocol for the ≥99.5% acceptance goal and the same strict queue-inclusive p95 and peak-memory limits. Permit auto-release through it only if it satisfies every required gate with the required certification evidence. If it does not, retain a hold or accountable manual review; availability alone is not evidence of eligibility. A later optimized model route must pass the complete frozen gate set before promotion.

   **Accountable exception plan:** As a proposed project control, record the affected workload and version, failed gate and measurement, proposed scope and duration, named decision owner, compensating review, expiry and rollback trigger. Keep exceptions in an explicitly reviewed route; an exception is not a certified passing default and must not silently authorize model auto-release. Requalification requires new comparable evidence against all gates, or an explicit authorized change to the contract. This plan is a recommendation for this project, not a control demonstrated by the cited local experiment.

   **Pass on:** Depth four for auto-release merely because it clears acceptance and latency, and any promise that additional loops alone will solve the remaining constraint.
