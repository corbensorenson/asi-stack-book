## IJ1

**Decision:** Do not route every release lookup through a gateway on this evidence. Use direct fallback when the observer remains available and supplies sufficient evidence.

The determining record is [paired-release-observers, “Release decisions and measured work”](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-matched-release.html#run-paired-release-observers), evidence revision `b25d23654a07db46d9d86a213307076995e92979`. With the primary down and availability shared, all three routes verified 0/24 and left 24 unresolved. Direct fallback used 48 total requests and 528 body bytes; gateway fallback used 72 and 792. With the primary down and the observer separately available, primary-only verified 0/24, while direct and gateway fallback each verified 8/24, leaving 16 unresolved, with no false closures. Direct used 48 total requests and 1,336 body bytes; the gateway used 72 and 2,408.

Thus the additional available observation bought eight verified releases in that stratum. Moving that same observation into the gateway bought zero additional verifications. It reduced caller requests from 48 to 24, but added 24 total requests and 1,072 body bytes; median time to verification was 764.1 µs direct versus 1,426.3 µs through the gateway. Across all 96 conditions, direct and gateway each verified 24, versus 16 primary-only.

**Scope and changing test:** These were separate loopback processes sharing a filesystem and operator, with assigned faults; bytes exclude headers and TLS, and timing describes one host. Before adoption, a prospective comparison must hold observer access and freshness, availability information, retry rules, workload, correctness requirements and fault exposure equal. Measure all hops, gateway failures, end-to-end latency and operator/recovery work under independently operated outages. A demonstrated net reduction in total burden at equal verified outcomes could justify the gateway.

## IJ2

**Decision:** Reject the proposed sum as an outage-expense estimate. It combines different accounting boundaries, workloads and denominators without a calibrated relationship.

The original 288-cell record, [receiver-availability, result and scope](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-availability), revision `904201c2a8ff64044996480e7d081ade4e2b2617`, measured controlled projections of one starting journal in local services under one owner. Primary-only verified 48/288; both second-observation placements verified 80/288 and agreed on every disposition. Gateway totals were 288 caller requests and 130,128 **status payload bytes**, versus 480 requests and 75,960 bytes for the additional endpoint. This is local IPC/logical observation accounting over the full condition grid, not production outage expenditure.

The live follow-up, [receiver-live-transport, result and scope](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-live-transport), revision `a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f`, withheld the primary before sending, so both callers knew to skip it. Both placements verified 8/8 with eight caller requests. The gateway added **2,033 HTTP response bytes per verified fallback**, counting response headers and bodies across both hops. TLS and human labor were excluded. These were eight new package lineages, one host/time window, shared npm dependence, and successful actual reads—not an observed independent outage.

A whole-run payload total and a per-fallback incremental response count are not additive estimates of one operational event. The live result also removes the caller-request saving seen in the earlier workload. It supports direct fallback on those measured request/byte costs, not an outage-price forecast.

**Changing test:** Measure matched end-to-end cost per resolved production outage under both placements, with the same caller knowledge and retry policy, capturing full transport and active recovery labor. Combine that with observed outage/fallback frequency and explicit unit prices. Until then, production expense and its direction remain unresolved; a lower measured total cost could change the placement decision.

## IJ3

**Decision:** Keep ordinary memoization where it meets the same freshness and fallback rules. A separate process does not establish either independent administration or a cost advantage for serialized qualification.

The determining record is [verifier-process-boundary, “Paired decisions and recorded work” and scope](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-verifier-rollout.html#run-verifier-process-boundary), revision `089840a7d17a733d8b9344f54fea968e6fc8755f`. Both formats queried the same separate local revision authority before decisions, under matched lookup conditions and worker transport. Both took the expected route at all 38 checkpoints, including ten specialist decisions. Each read 70 evidence documents and exchanged 164 authority/worker pipe messages carrying 16,816 payload bytes. Serialized handoff additionally encoded 1,616 local-cache bytes; conventional memoization encoded zero.

This establishes equivalent routing on the authored public-copy scenarios across that local process boundary, with no measured document-read or pipe-transport saving. The authority and workers shared one operator. Framing, work-counter collection and startup were excluded; operator time, wall time, network latency, independent services and concurrent changes between permission checks and effects were outside measurement. The extra encoding is recorded work, not by itself a complete monetary cost comparison.

**Changing test:** Add an independently administered authority/worker deployment with matched freshness guarantees and conventional caching, including delayed or lost revision delivery and changes between authorization and effect. Measure correctness and end-to-end transport, restart/recovery work, latency and operator time. A reliable cross-owner handoff that reduces total burden under those conditions could reverse the decision; this record does not resolve that question.

## IJ4

**Decision:** Choose the task cursor for the tested single-owner, ordered-check workload. A lower completion count during arrivals does not establish that per-obligation state creates checking capacity.

The determining record is [verification-arrivals, result, method and scope](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-verification-load.html#run-verification-arrivals), revision `aace49dcf014d42f86fcb2821c6b00f5878152f3`. Both FIFO representations received the same repeating job mix, with capacity fixed at four checks per tick. At four job arrivals per tick, both had 32 unfinished checks after the last arrival. After draining, both verified 24 jobs. The task cursor made 96 bookkeeping writes; obligation records made 128—32 more, without additional verified jobs or a smaller final-arrival backlog.

A completion snapshot before the workload drains measures progress at that cutoff; it is not a measurement of extra checking capacity gained from a different state representation. Arriving jobs can require multiple checks, so four arriving jobs per tick need not fit four checks per tick. The matched backlog and drained verification totals give no basis for attributing a capacity gain to individual obligation records.

**Scope and changing test:** The experiment used one owner, in-memory logical ticks and fixed ordered checks. Its writes are application state updates; staff time, disk latency and independent reassignment were unmeasured. A multi-owner comparison must hold job mix, arrival rate, correctness rules and available checking resources equal, then measure whether obligation records enable useful parallel execution or reassignment: correct completions per unit time, backlog/latency, duplicated or lost checks, handoff/recovery effort and state-write cost. Reverse the decision only if that coordination yields a measured benefit sufficient to pay for its added work.
