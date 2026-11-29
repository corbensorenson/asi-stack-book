# RB1

Rewrite the measure as **2,033 additional HTTP response bytes across all measured hops per verified fallback in the primary-withheld condition**, for gateway placement relative to caller-side fallback. The retained value is 2,032.75 bytes, rounded to 2,033. The denominator is the eight verified fallback cases in that condition; it is not all requests, all conditions, or payload size. Multiplying the retained per-verification value by eight gives an aggregate difference of 16,262 response bytes.

The accounting includes upstream HTTP response headers and bodies and gateway HTTP response headers and bodies. Direct fallback counts the service-to-caller response. Gateway fallback counts both service-to-gateway and gateway-to-caller responses, including their respective headers. Thus “extra gateway payload bytes” incorrectly narrows both the response components and the hops being compared. HTTP request bytes and lower-layer wire overhead are outside this response-byte measure; the protocol explicitly excludes interpreting it as full wire volume including TLS. CPU, billing, active human time, and human labor/recovery effort are also outside the measured comparison.

Exact citations: [receiver-live-transport, Result and Scope and limits](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-live-transport); [frozen transport protocol, paragraph beginning “Start the monotonic caller clock”](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-protocol.md); [retained transport result, summary field `added_gateway_bytes_per_verified` for primary unavailability: `2032.75`](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-results.json). Scope: eight package lineages, one host and time window, a loopback gateway, and two delivery services sharing npm upstream. This is not a production cost or total operating-work estimate.

# RB2

**Count both transfers.** Matching manifest contents do not deduplicate transport accounting. In gateway placement, the upstream response transfers the manifest to the gateway, and the gateway response transfers it again to the caller. Each response contributes its own body and headers. Direct placement counts its service-to-caller response. Each arm performs its own reads, so a fetch made by one arm does not stand in for the other's fetch.

The frozen protocol requires onboarding/reference fetches and adverse-control preparation fetches to be recorded separately. They are not silently folded into the main decision-path response-byte comparison, nor treated as having cost zero. The retained result exposes these separately as each observation's `reference.trace` and `adverse_body_preparation`; the decision-path fields live under `conditions`. An unavailable tarball reference remains in the denominator and forces an unresolved outcome.

Exact citations: [frozen protocol, comparison paragraph, control paragraph, and measurement paragraph](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-protocol.md), especially “Counts apply at each hop, so bytes on two hops are counted twice when sent twice”; [retained result, `observations` record for `kind-of@6.0.3`, `reference`, `adverse_body_preparation`, and `conditions.observed`](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-results.json). These rules concern response-transfer accounting and separately recorded setup/control work, not total wire or labor costs.

# RB3

**Equal caller counts do not establish equal transport.** In the primary-withheld condition:

| Placement | Caller HTTP requests | Upstream HTTP requests | Verified fallbacks |
| --- | ---: | ---: | ---: |
| Caller-side fallback | 8 | 8 | 8/8 |
| Gateway fallback | 8 | 8 | 8/8 |

The direct arm's eight caller requests are the eight service requests; these two counters describe the same exchanges. The gateway arm's eight caller requests go to the loopback gateway, which makes eight additional upstream service requests hidden from the caller count. Thus the gateway path has eight caller-to-gateway exchanges plus eight gateway-to-service exchanges. It saves no caller requests here and adds the response transport described in RB1.

The controlled workload prospectively disabled the primary at the local observation boundary before either arm launched. The caller therefore already knew to skip the primary: this was not a sequence of failed live primary requests followed by retries. Both arms used the same reference, integrity decision, exact-version paths, and optional fallback, and each made its own reads. The actual network reads all succeeded. Primary withholding was injected; it does not demonstrate a naturally occurring outage or independent service failure domains.

Exact citations: [run receiver-live-transport, Result, method, and Scope and limits](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-live-transport); [retained result, primary-unavailable summary counters `caller_http_requests` and `upstream_http_requests` (8 for each arm), and `observations` → `kind-of` → `conditions.primary_unavailable` traces (`locally_withheld` primary with 0 requests, live secondary with 1)](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-results.json); [frozen protocol, comparison and condition paragraphs](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-protocol.md). Scope remains this controlled eight-lineage observation on one host/time window with shared npm upstream.

# RB4

The **wrong-body control** withheld the primary and substituted the already fetched, successful second-path manifest body of the next package in frozen cohort order. This tested whether a successful response carrying the wrong package's evidence would be rejected under the same reference/integrity predicate used by both placements. It was an injected evidence substitution, not a naturally observed wrong response.

| Placement | Wrong-body unresolved cases | Wrong-body false closures |
| --- | ---: | ---: |
| Caller-side fallback | 8/8 | 0 |
| Gateway fallback | 8/8 | 0 |

Exact citations: [frozen protocol, paragraph beginning “Test two main conditions,” wrong-body definition](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-protocol.md); [paired-case CSV, all 16 rows whose `condition` is `wrong_body`](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/cases-receiver-live-transport.csv), covering delayed-stream, kind-of, optionator, remark, socks-proxy-agent, util-deprecate, uuid, and xmlchars in both arms; [retained result, `wrong_body` outcomes and `zero_false_closures_in_controls: true`](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-results.json).

This establishes rejection of these eight constructed substitutions in each placement. It does **not** establish a rate of naturally occurring wrong responses, nor a production false-closure rate. The protocol calls for natural errors to be recorded separately and explicitly says this small screening comparison cannot establish an outage-rate or production-adoption bound; the run reports that all actual reads succeeded.
