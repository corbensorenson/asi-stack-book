# SA1

Direct fallback is preferable on measured total transport when the separate observer survives the primary outage. In the **down-separate** condition:

| Placement | Verified releases | Caller requests | Total requests | Body bytes |
| --- | ---: | ---: | ---: | ---: |
| Direct fallback | 8 | 48 | 48 | 1,336 |
| Gateway fallback | 8 | 24 | 72 | 2,408 |

The gateway reduced caller requests by 24, but added 24 total requests and 1,072 body bytes without increasing verified releases. Each arm had 24 cases, with 16 unresolved and zero false closures.

Determining citation: [paired-release-observers, “Release decisions and measured work,” down-separate rows](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-matched-release.html#run-paired-release-observers), evidence revision `b25d23654a07db46d9d86a213307076995e92979`.

Scope: both HTTP hops are counted, but bytes are response bodies only, excluding headers and TLS. Separate loopback processes read one filesystem under one operator, with equally assigned faults. Timing describes one host; operator time and natural outage rates remain unresolved. “Separate” here does not establish independent administration or production fault isolation.

# SA2

The study supports ordinary memoization at its tested boundary; it does **not** demonstrate protection against a successful stale index response. Both workflows recovered one missed invalidation/update when a subsequent index read returned the current revision. The index could fail to respond, but successful responses were assumed current.

Both workflows matched the expected route at **66 scripted checkpoints each** and read **75 evidence documents each**. Serialization did not change the expected routing result, including routing the shared copy-09 failure to a specialist. It added **2,367 handoff bytes**; conventional memoization serialized zero handoff bytes.

Determining citation: [verifier-floor-cache, “Result,” “Recorded work across all eleven profiles,” and “Scope and limits”](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-verifier-rollout.html#run-verifier-floor-cache), evidence revision `420775ef7b7b2db2112f3949ab63aa0ed572254d`.

Scope: eleven profiles, two consumers per profile, and three logical ticks. The replay assumes unique case IDs, fixed reference labels, and a current revision whenever the index responds. Successful stale responses were absent. Separate intake controls exposed duplicate-ID and changed-label weaknesses in the archived rule. Independent operation and production fault isolation remain unresolved; CPU timings are diagnostic. Freshness still needs evidence, with a hold when it cannot be established.

# SA3

The lower tick-15 verified count at one arrival per tick reflects less work having arrived, rather than a verification advantage from increasing load or changing queue representation.

| Arrival rate | Queue representation | Arrived at tick 15 | Verified at tick 15 | Arrived at drain | Verified at drain |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 job/tick | TaskQueue | 16 | 12 | 32 | 24 |
| 1 job/tick | ObligationQueue | 16 | 12 | 32 | 24 |
| 2 jobs/tick | TaskQueue | 32 | 24 | 32 | 24 |
| 2 jobs/tick | ObligationQueue | 32 | 24 | 32 | 24 |

At tick 15 the one-job rate has 12 verified plus 4 rejected jobs, while the two-job rate has 24 verified plus 8 rejected; both have zero pending checks. At drain both rates and representations have 24 verified, 8 rejected, and zero pending checks. Thus the common clock time compares different arrived workload sizes. Drain compares the completed common workload, where the low and middle loads agree.

Determining citation: [verification-arrivals case table](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/cases-verification-arrivals.csv), exact `case_id` rows `1-tick-15`, `2-tick-15`, `1-drain`, and `2-drain`, for both `TaskQueue` and `ObligationQueue`. Arrived totals are the verified-plus-rejected totals at these checkpoints, where no checks remain pending. Method and scope: [run-verification-arrivals](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-verification-load.html#run-verification-arrivals), evidence revision `aace49dcf014d42f86fcb2821c6b00f5878152f3`.

Scope: four checks per tick, the same repeating job mix, two FIFO representations, one owner, in-memory logical ticks, and fixed ordered checks. Per-obligation records bought no additional checking capacity. State writes are application updates; staff time, disk latency, independent reassignment, and production overload thresholds remain unmeasured.

# SA4

For **kind-of@6.0.3**, the gateway added **2,284 HTTP response bytes** in the observed condition and **1,976 bytes** with the primary withheld:

| Condition | Caller arm, all-hop response bytes | Gateway arm, all-hop response bytes | Gateway premium |
| --- | ---: | ---: | ---: |
| `observed` | 2,563 | 4,847 | 2,284 |
| `primary_unavailable` | 2,632 | 4,608 | 1,976 |

The successful secondary's exact final URL was **https://unpkg.com/kind-of@6.0.3/package.json** (`primary_unavailable`, both arms, secondary trace, HTTP 200). The withheld primary sent zero requests. In the observed condition both arms instead succeeded on the primary at `https://cdn.jsdelivr.net/npm/kind-of@6.0.3/package.json`.

The gateway response itself contributed the same **1,830 body bytes + 146 header bytes = 1,976 bytes** in both conditions. In `observed`, the gateway's upstream response had **1,041 header bytes**, versus **733** for the caller arm: an additional **308 bytes**, giving 1,976 + 308 = 2,284. With the primary withheld, upstream headers were **802 bytes in each arm**, so there was no upstream-header difference and the premium was 1,976. The 308-byte difference between premiums is therefore accounted for by the recorded upstream response headers, not an extra fallback request.

Determining citation: [kind-of-6.0.3 measurement export](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/kind-of-6.0.3.json), source pointer `/observations/0`; `conditions.observed` and `conditions.primary_unavailable`, arms `caller_fallback` and `gateway_fallback`, `values` interpreted using `columns`, and the secondary `traces[].final_url`. Evidence revision `a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f`.

Decision and scope: direct fallback has the lower measured request/byte burden when the caller already knows to skip the primary; both arms verified this package with one caller request and one upstream request. [Transport measurement definitions and limits](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport.json) count HTTP response headers and bodies at every hop, including retransmitted bytes, with reference/onboarding and adverse-control fetches separate. This is one host and time window, both delivery services depend on npm, and all actual reads succeeded. TLS overhead and human labor are excluded. These per-package differences do not establish a universal gateway premium or production outage savings.
