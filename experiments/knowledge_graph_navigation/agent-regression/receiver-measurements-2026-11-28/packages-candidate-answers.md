# RO1

For xmlchars 2.2.0 with the primary withheld, caller-side fallback charged **2,878 response bytes**: 2,064 upstream body + 814 upstream headers. Gateway fallback charged **5,088 response bytes**: 2,064 upstream body + 814 upstream headers + 2,064 forwarded body + 146 gateway headers. The gateway therefore added **2,210 bytes**, exactly the forwarded body and gateway headers; the upstream amounts were equal.

Both placements verified the fallback, with one caller request and one upstream request each. Their primary traces were `locally_withheld`, with zero requests and zero bytes. The successful secondary trace was `live`, HTTP 200, one request, 2,064 body bytes and 814 header bytes. The service actually supplying that fallback was **UNPKG**, at `https://unpkg.com/xmlchars@2.2.0/package.json`. The protocol assigns jsDelivr first and UNPKG second; the retained result also lists this exact UNPKG URL.

Exact citations: [xmlchars measurement](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/xmlchars-2.2.0.json), `/columns` and `/conditions/primary_unavailable/{caller_fallback,gateway_fallback}/{values,traces}`; [pinned retained result](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-results.json), JSON Pointer `/observations/5`; [pinned protocol](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-protocol.md), paragraph beginning “Compare conventional caller-side fallback”. Run: [receiver-live-transport](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-live-transport).

Scope: this is the pinned original primary-withheld pair, with HTTP response bytes counted at both hops. Reference/preparation fetches, TLS overhead, and human labor are outside these decision-path totals.

# RO2

For the observed socks-proxy-agent 8.0.4 pair, the retained gateway total was **7,598 bytes**, versus **4,262 bytes** for caller-side fallback. The actual added amount was therefore **3,336 bytes**.

The reviewer's calculation, 3,203 forwarded body + 146 gateway headers = **3,349 bytes**, overstates the paired difference by **13 bytes**. Caller-side fallback received 3,203 upstream body + 1,059 upstream header bytes; gateway fallback received 3,203 upstream body + 1,046 upstream header bytes, then sent the extra 3,203 + 146 bytes. Thus the paired difference is `3,203 + 146 + (1,046 − 1,059) = 3,336`. The retained pair establishes the upstream-header size difference; it does not identify which individual header caused it.

Both arms verified using only a live primary read, HTTP 200, one upstream request. **Neither used a secondary read.** Each also counted one caller request; in gateway placement this is the separate caller-to-gateway hop.

Exact citations: [socks-proxy-agent measurement](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/socks-proxy-agent-8.0.4.json), `/columns` and `/conditions/observed/{caller_fallback,gateway_fallback}/{values,traces}`; [pinned retained result](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-results.json), JSON Pointer `/observations/7`. Run: [receiver-live-transport](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-live-transport).

Scope: the exact observed pair, counting HTTP response bodies and headers across hops; this is not a full TLS wire-volume comparison or a constant gateway envelope estimate.

# RO3

For optionator 0.9.4 under `wrong_body`, both placements recorded the same two nominal upstream traces:

- Primary: `origin=locally_withheld`, `error=withheld`, **0 HTTP requests**, 0 received body bytes, 0 response header bytes.
- Secondary: `origin=retained_other_lineage`, nominal HTTP status 200, **0 HTTP requests**, 0 received body bytes, 0 response header bytes on this decision path. This was a retained successful body from the next cohort package, substituted locally, rather than a new live successful read for optionator. The published cohort order makes that next package uuid 8.3.2.

Both placements decided **unresolved**, with `verified=false` and `false_closure=false`. Caller-side fallback counted **0 caller requests, 0 upstream requests, and 0 response bytes**. Gateway fallback counted **1 caller request, 0 upstream requests, and 149 response bytes**: 149 gateway response header bytes, zero gateway body bytes, and zero upstream body/header bytes. The gateway-to-caller response is a real separate hop even though neither nominal upstream trace sent a request. The earlier control-body preparation fetch is recorded separately and is not charged again to this decision path.

Exact citations: [optionator measurement](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/optionator-0.9.4.json), `/columns` and `/conditions/wrong_body/{caller_fallback,gateway_fallback}/{values,traces}`; [pinned retained result](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-results.json), JSON Pointer `/observations/2`; [measurement catalog](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport.json), `/observations/2` and `/observations/3`; [pinned protocol](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-protocol.md), paragraphs beginning “Test two main conditions” and “Start the monotonic caller clock”. Run: [receiver-live-transport](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-live-transport).

Scope: an injected wrong-body control, not an observed service outage or two actual upstream network exchanges.

# RO4

For remark 14.0.3:

| Condition | Caller-side elapsed caller time | Gateway elapsed caller time | Gateway minus caller | Disposition in both arms |
|---|---:|---:|---:|---|
| Observed | 517.721 ms | 101.844 ms | −415.877 ms | Verified; not unresolved; no false closure |
| Primary withheld | 89.650 ms | 188.079 ms | +98.429 ms | Verified; not unresolved; no false closure |

The gateway was faster **only in the observed pair**. Both observed arms used one live primary read; both primary-withheld arms skipped the locally withheld primary and used one live secondary read. Each arm in either pair counted one caller request and one upstream request.

The placement difference reverses sign across conditions, despite equal dispositions. These are independent live reads with different service paths across conditions; the protocol alternates arm order to balance first-read effects. The retained measurements therefore do not support a constant speed effect attributable to placement. They establish these particular caller-to-decision times, not a stable production latency advantage or a diagnosis of the timing variation.

Exact citations: [remark measurement](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/remark-14.0.3.json), `/columns`, `/conditions/observed/{caller_fallback,gateway_fallback}/{values,traces}`, and `/conditions/primary_unavailable/{caller_fallback,gateway_fallback}/{values,traces}`; [pinned retained result](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-results.json), JSON Pointer `/observations/6`; [pinned protocol](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-protocol.md), paragraphs beginning “Compare conventional caller-side fallback” and “Start the monotonic caller clock”. Run: [receiver-live-transport](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-live-transport).

Scope: the pinned original pairs from one host and time window. Both delivery services share npm upstream; all actual reads succeeded. TLS overhead and human labor remain unmeasured.
