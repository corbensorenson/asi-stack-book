# SA1

In the **down-separate** condition, direct fallback and gateway fallback each verified **8 of 24 releases**, with zero false closures and 16 unresolved.

| Placement | Caller requests | Total requests | Body bytes |
| --- | ---: | ---: | ---: |
| Direct fallback | 48 | 48 | 1,336 |
| Gateway fallback | 24 | 72 | 2,408 |

The gateway halved caller requests, saving 24, but added 24 total requests and 1,072 body bytes without increasing verified releases. On these measured costs, use direct fallback when its separate observer survives the primary outage.

Determining citation: [Three placements across 96 matched release conditions, “Release decisions and measured work,” rows “down-separate · Direct fallback” and “down-separate · Gateway fallback”; “Scope and limits”](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-matched-release.html#run-paired-release-observers), evidence revision `b25d23654a07db46d9d86a213307076995e92979`.

The comparison rotates workflows through matched conditions and independently checks committed bytes. Total requests count both HTTP hops. These are separate loopback processes reading one filesystem under one operator, with equally assigned faults. Body bytes omit headers and TLS; timing describes one host. Operator time, natural outage rates, and independently operated failure domains are not established by this result.

# SA2

The reviewer’s interpretation exceeds the study. Both workflows caught **a missed invalidation/update notification when the index next returned the current revision**. The run allowed an index to fail to respond but assumed that a successful response contained the current revision; it did **not** test a successful stale index response.

Both workflows matched the expected route at **66 scripted checkpoints each** and read **75 evidence documents each**. Serialization did not change the expected routing result or reduce evidence reading. It added **2,367 serialized handoff bytes**; both recovered one missed update. The shared copy-09 failure routed to a specialist.

Determining citation: [Absolute floor and equal memoization, “Result,” “Recorded work across all eleven profiles,” and “Scope and limits”](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-verifier-rollout.html#run-verifier-floor-cache), evidence revision `420775ef7b7b2db2112f3949ab63aa0ed572254d`.

The result covers eleven profiles, two consumers, and three logical ticks, with unique case IDs, fixed reference labels, and a shared authoritative revision index. It supports ordinary memoization at that tested boundary. Protection against a successfully stale response, independent operation, and production fault isolation remain outside this comparison; CPU timings are diagnostic.

# SA3

At the common tick-15 observation, both representations have identical counts at each arrival rate:

| Arrival rate | TaskQueue arrived | TaskQueue verified | ObligationQueue arrived | ObligationQueue verified |
| --- | ---: | ---: | ---: | ---: |
| 1 job/tick | 16 | 12 | 16 | 12 |
| 2 jobs/tick | 32 | 24 | 32 | 24 |

The arrival totals follow from the recorded completed outcomes and zero pending checks: at one job/tick, 12 verified plus 4 rejected; at two, 24 verified plus 8 rejected. Neither representation reports unsupported outcomes.

At drain, **both rates and both representations have 32 arrived, 24 verified, 8 rejected, and zero pending checks**. The lower tick-15 verified count at low load reflects fewer jobs having arrived by that observation, rather than lost checking capacity or worse final verification. Both rates have zero mean wait among finished jobs in the recorded rows.

Determining citation: [Verification-arrivals case table](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/cases-verification-arrivals.csv), `case_id` rows `1-tick-15`, `2-tick-15`, `1-drain`, and `2-drain`, each for `TaskQueue` and `ObligationQueue`. Scope citation: [Task cursor or individual obligation records under load, “Method” and “Scope and limits”](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-verification-load.html#run-verification-arrivals), evidence revision `aace49dcf014d42f86fcb2821c6b00f5878152f3`.

This is one owner, in-memory logical ticks, a repeating job mix, fixed ordered checks, and capacity of four checks per tick. It does not establish production capacity, staff time, disk latency, or independent reassignment costs.

# SA4

For **kind-of@6.0.3**, the gateway premium in HTTP response bytes across all hops was:

| Condition | Caller arm | Gateway arm | Gateway added bytes |
| --- | ---: | ---: | ---: |
| `observed` | 2,563 | 4,847 | **2,284** |
| `primary_unavailable` | 2,632 | 4,608 | **1,976** |

The successful secondary’s exact final URL was **`https://unpkg.com/kind-of@6.0.3/package.json`**, with HTTP 200 in both primary-withheld arms. In the observed condition, both arms succeeded on the primary at `https://cdn.jsdelivr.net/npm/kind-of@6.0.3/package.json`.

Each gateway response adds a 1,830-byte body and 146 header bytes: **1,976 bytes**. In the observed condition, the gateway’s upstream response also had **1,041 header bytes versus the caller’s 733**, adding another **308 bytes**: 1,976 + 308 = 2,284. Under primary withholding, both upstream secondary responses had **802 header bytes**, so there was no upstream header difference. The differing measured premiums therefore reflect the observed header counts as well as the extra gateway hop; they do not demonstrate a fixed condition-dependent transport charge.

Determining citation: [kind-of@6.0.3 package measurement export](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/kind-of-6.0.3.json), source pointer `/observations/0`, `columns` and `conditions.observed.{caller_fallback,gateway_fallback}`, plus `conditions.primary_unavailable.{caller_fallback,gateway_fallback}` and their secondary `traces[].final_url`; evidence revision `a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f`.

The [measurement summary’s `response_bytes`, `request_counts`, and `limit`](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport.json) define the boundary: HTTP response headers and bodies count at each hop, including retransmitted bytes; direct caller/upstream counts describe the same exchange, while gateway counts describe separate hops. Reference/onboarding and adverse-control fetches are separate. Primary unavailability was imposed before dispatch, all actual reads succeeded, both delivery services depend on npm, and this is one host and time window. TLS overhead and human labor are excluded.
