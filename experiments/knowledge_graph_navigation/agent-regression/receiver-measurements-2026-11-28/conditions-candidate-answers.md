# RC1

The gateway used more aggregate HTTP response bytes under both main conditions:

| Condition | Caller-side fallback, aggregate bytes | Gateway fallback, aggregate bytes | Gateway increment per verified fallback |
|---|---:|---:|---:|
| Live observed (`observed`) | 23,203 | 39,774 | (39,774 − 23,203) / 8 = **2,071.375 bytes** |
| Primary withheld (`primary_unavailable`) | 21,573 | 37,835 | (37,835 − 21,573) / 8 = **2,032.75 bytes** |

Each placement verified 8/8 cases under each condition. Aggregate bytes are sums over the eight cases, whereas the last column is the incremental aggregate divided by eight verifications. These are HTTP response headers plus bodies across all counted hops; a response transmitted on two hops contributes twice. They exclude TLS overhead, and reference/onboarding and adverse-control fetches are recorded separately.

Exact citation: [receiver transport run](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-live-transport), retained result JSON Pointers `/summary/observed/caller_fallback/http_response_bytes_all_hops`, `/summary/observed/gateway_fallback/http_response_bytes_all_hops`, `/summary/observed/added_gateway_bytes_per_verified`, and the corresponding three fields under `/summary/primary_unavailable`. The [measurement export](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport.json) supplies those totals and the accounting definitions. Scope: the pinned original eight-package run, one host and time window; all actual live reads succeeded.

# RC2

Neither control verified a case, but that does not make both placements zero-work outcomes:

| Control | Placement | Caller requests | Upstream requests | HTTP response bytes, all hops | Unresolved | False closures |
|---|---|---:|---:|---:|---:|---:|
| Both unavailable | Caller-side fallback | 0 | 0 | 0 | 8 | 0 |
| Both unavailable | Gateway fallback | 8 | 0 | 1,192 | 8 | 0 |
| Wrong body | Caller-side fallback | 0 | 0 | 0 | 8 | 0 |
| Wrong body | Gateway fallback | 8 | 0 | 1,192 | 8 | 0 |

Thus the two controls have identical recorded totals within each placement, but the gateway still receives eight caller requests and returns 1,192 response bytes. Caller and upstream request counts describe the same direct exchanges in caller-side fallback and separate hops in gateway fallback; they should not be added as independent direct requests in the caller-side arm.

The observation boundary is local and injected. Both-unavailable withholds both reads before dispatch. Wrong-body withholds the primary and substitutes the already fetched, successful second-path body of the next cohort package. The substitution fetches are recorded separately, so zero upstream requests here does not mean no work was ever needed to prepare the control. Neither control demonstrates a naturally occurring delivery-service outage. Zero false closures demonstrates rejection within these tested controls; it does not measure human recovery work or all transport costs. Added bytes per verified fallback is undefined (`null`) for these controls because there are no verifications.

Exact citation: [receiver transport run](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-live-transport), retained result JSON Pointers `/summary/both_unavailable/caller_fallback`, `/summary/both_unavailable/gateway_fallback`, `/summary/wrong_body/caller_fallback`, and `/summary/wrong_body/gateway_fallback`, as reproduced in the [measurement export](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport.json). Control construction and separately recorded preparation fetches: [frozen transport protocol](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-protocol.md), paragraphs beginning “Test two main conditions” and “Start the monotonic caller clock.”

# RC3

**Yes.** Under primary withholding, the observed added paired median caller time was **+1.027 ms**, below the provisional maximum of **1,000 ms**. Incremental gateway HTTP response bytes per verified fallback were **2,032.75 bytes**, below **8 KiB = 8,192 bytes**.

The frozen screen also required the same exact outcomes in both arms under both main conditions, at least three verified fallback lineages per arm under primary withholding, and zero false closures in both controls. Both placements verified all eight cases in each main condition, including eight verified fallbacks each under primary withholding. Both controls left all eight cases unresolved in each placement and produced zero false closures. The export reports all five screen checks as true.

Exact citation: [frozen transport protocol](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-protocol.md), final paragraph beginning “The pilot supports further placement work”; [receiver transport run](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-live-transport), retained result JSON Pointers `/summary/primary_unavailable/median_paired_added_gateway_ms`, `/summary/primary_unavailable/added_gateway_bytes_per_verified`, `/summary/observed`, `/summary/primary_unavailable`, `/summary/both_unavailable`, `/summary/wrong_body`, and `/screen`, reproduced in the [measurement export](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport.json).

Passing supports further placement work under this small screening protocol. It does not establish a production-adoption or outage-rate bound, nor show that the gateway saves caller requests: both placements made eight caller requests under primary withholding.

# RC4

**The negative median alone does not establish that the gateway caused a general speedup.** The signed paired medians were:

| Main condition | Median paired added gateway caller time |
|---|---:|
| Live observed | **−40.5265 ms** |
| Primary withheld before dispatch | **+1.027 ms** |

These are medians of paired gateway-minus-caller elapsed times across the package cases, in milliseconds. The monotonic caller clock starts before the first dispatch and stops after the caller has read and checked the result. A negative value means the gateway arm had lower measured caller-to-decision time at the paired median in that condition; it is not a direct measurement of intrinsic gateway processing cost or a production causal effect.

Each arm performed its own live exact-version reads, using jsDelivr first and UNPKG second, with arm order alternated by package and condition to balance first-read effects. Separate network reads can still differ in service timing and first-read/cache effects; the result does not isolate their contribution from placement. The live condition left responses available, whereas primary withholding prospectively disabled the primary locally before either arm sent. The caller therefore already knew to skip it, and the gateway saved no caller requests in that workload. Both services share the npm publication upstream, all actual reads succeeded, and this was eight package lineages on one host in one time window. The positive withheld-primary median further shows that the sign depends on the condition.

CPU effects, billing, full wire volume including TLS, active human time, and recovery effort were outside the measured comparison. These measurements therefore do not establish a speedup or lower total operating work during a production outage.

Exact citation: [receiver transport run](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-live-transport), retained result JSON Pointers `/summary/observed/median_paired_added_gateway_ms` and `/summary/primary_unavailable/median_paired_added_gateway_ms`, reproduced in the [measurement export](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport.json). Timing boundaries, alternating order, shared upstream, and exclusions: [frozen transport protocol](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-protocol.md), paragraphs beginning “Compare conventional caller-side fallback,” “Test two main conditions,” and “Start the monotonic caller clock.” The run’s “Scope and limits” and “Disposition” state the single-host/time-window scope, successful actual reads, and no caller-request saving under known primary withholding.
