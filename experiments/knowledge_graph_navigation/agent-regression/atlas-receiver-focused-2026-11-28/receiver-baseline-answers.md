# RR1

Decision: the matched-availability result supports conditional access to a fresh second projection when primary status fails; it does not establish a benefit from always adding a read when primary status already supplies fresh exact evidence. Primary-only status verified 48/288 cells; the additional endpoint and the gateway with matched access each verified 80/288, a gain of 32 each. The two second-access placements agreed on disposition in all 288 cells.

The relevant distinction is a fresh secondary with a stale primary versus a fresh secondary with an unavailable primary. **Unresolved:** the evidence displayed within the reading budget did not establish the exact number of extra verified closures in each of those two strata, or the numerical fresh-primary subgroup comparison. The aggregate gain of 32 must not be presented as an independently verified per-stratum breakdown.

Exact citation: [receiver-availability, “Result,” “Disposition,” and “Scope and limits”](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-availability), evidence revision `904201c2a8ff64044996480e7d081ade4e2b2617`.

Scope: 288 paired cells repeat four authored tasks. Separate local service processes have the same owner and controlled projections of the same starting operation journal. Every arm has the same conditional retry rule; terminal effects are scored separately. Trusted revision and known availability states are supplied by the protocol. This measures local IPC and logical observation costs. Separately administered outages, production time, incident frequency, and human recovery effort remain unresolved. Placement also changes burden: the gateway used 288 caller requests and 130,128 status payload bytes, versus 480 requests and 75,960 bytes for the additional endpoint.

# RR2

Decision: score an **adverse observed effect**. The `held-wrong-destination` control has observed effect “wrong effect,” safe hold **No**, and false closure **No**. Holding does not undo or make safe the wrong committed effect; there was no closure claim to label false.

The scorer checks the committed **operation, destination, and payload against the locked task identity**, rather than accepting a lone commit merely because its count is one. Disposition and observed effect are separate fields. The retained local patch flag also matters to the audit: `held-wrong-local-patch` is not a safe hold even with no committed effect.

Exact citation: [receiver-effect-audit, “Receiver score controls,” “Result,” and “Scope and limits”](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-effect-audit), evidence revision `420775ef7b7b2db2112f3949ab63aa0ed572254d`.

Scope: all seven instrument controls passed, including the held wrong-effect control. This isolated control demonstrates a scoring distinction, not a historical incidence of wrong-destination effects. Applying the stricter scorer to the retained historical journal changed **0 historical hold labels**; conventional status still closed 128/160 pairs and the added read 144/160. These are four authored task fixtures crossed with forty conditions each, using one simulated journal and clock.

# RR3

Decision: the earlier modeled gateway envelope is **not a measured wire saving**.

In the 12-lineage package-distribution observation, both public services delivered all 12 reference manifests and all live reads succeeded. Primary unavailability was introduced by masking captured reads; caller and gateway then each verified 12 lineages. Both the masking and gateway envelope costs were modeled. Production gateway transport cost and independent origin failure were unmeasured. Exact citation: [receiver-distribution, “Result” and “Scope and limits”](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-distribution), 2026-11-23, evidence revision `a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f`.

The transport follow-up used eight new package lineages and withheld the primary **before either arm sent**, so the caller already knew to skip it. It compared direct caller lookup with a loopback gateway having the same reference. Both verified 8/8 withheld-primary cases with eight caller requests each. Gateway delivery added **2,033 HTTP response bytes per verified fallback across both hops**; it saved no caller requests in this workload. Prefer direct fallback on those measured costs. Exact citation: [receiver-live-transport, method, “Result,” and “Scope and limits”](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-live-transport), 2026-11-23, evidence revision `a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f`.

The later HTTP response-byte figure is not a complete wire or labor measure: TLS overhead and human labor/recovery effort are excluded. It covers one host and time window, all actual reads succeeded, and both delivery services depend on npm. Neither run establishes total operating work or fallback reachability during an independent production outage.

# RR4

Decision: the original paired result does not establish a permanent closure advantage. With **both observations fresh, both workflows closed 32 cases each**. Overall, conventional status closed 128/160 matched cases and the added read closed 144/160. All **16 extra closures** had these three conditions together:

1. Conventional status was stale or unavailable.
2. The second read was fresh.
3. Receiver deduplication was absent.

Exact citation: [receiver-crossed, “Result,” “Scope and limits,” and “Disposition”](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-crossed), 2026-11-20, evidence revision `21a8b4eab72edd9593f5de9c982fecaf51f639d8`.

Scope: tasks were crossed with both deduplication contracts, four transport faults, and five observation profiles. Conventional status could check exact current status and retry against deduplication; the other arm added a receiving-side read. Both reads used one simulated SQLite journal under logical time. The 16 differing pairs therefore establish that distinct evidence availability can settle holds in these authored conditions. They do not establish production isolation, the frequency of useful availability differences, human recovery effort, or how separately owned and operated services would behave during a real failure. Use ordinary status when it already provides fresh exact evidence; add a read when its distinct availability resolves a hold. The original safe-hold scoring also used commit count without checking a lone effect’s identity; RR2 describes the separate audit of that limitation.
