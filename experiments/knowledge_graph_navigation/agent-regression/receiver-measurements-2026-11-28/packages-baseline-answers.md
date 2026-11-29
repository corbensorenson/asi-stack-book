# RO1

For xmlchars 2.2.0 with the primary withheld, caller fallback verified with **2,878 HTTP response bytes across hops**; gateway fallback verified with **5,088 bytes**. The gateway therefore added **2,210 bytes**. Each placement made one caller request.

Exact citation: [xmlchars primary-unavailable case](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-live-transport--case-xmlchars-primary-unavailable). The corresponding [graph record](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/knowledge-graph/nodes/1d.json), node `evidence_case:receiver-live-transport--xmlchars-primary-unavailable`, identifies the pinned result location as `/observations/5/conditions/primary_unavailable` in [transport-results.json](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-results.json).

The [pinned transport protocol](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-protocol.md), paragraphs beginning “Compare conventional caller-side fallback” and “Test two main conditions,” specifies jsDelivr first and UNPKG second, with the primary disabled before either arm starts. This identifies the fallback service as UNPKG (`https://unpkg.com/xmlchars@2.2.0/package.json`); the raw-result search also exposed that exact URL. The package-specific header/body breakdown and individual secondary trace fields remain unresolved in the evidence displayed within the reading budget.

Scope: the retained local primary-withheld comparison, not a naturally occurring service outage. The run covers one host and time window, shares npm upstream, and excludes TLS and human labor.

# RO2

The proposed calculation is incomplete unless the two upstream response totals are equal. Under the protocol's accounting, added gateway response bytes equal `(gateway upstream body + gateway upstream headers + gateway-to-caller body + gateway-to-caller headers) − (caller upstream body + caller upstream headers)`. If the upstream bodies match, this reduces to `forwarded body + gateway headers + (gateway upstream headers − caller upstream headers)`.

Exact citation: [pinned transport protocol](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-protocol.md), paragraphs beginning “Compare conventional caller-side fallback” and “Start the monotonic caller clock.” Each arm performs its own reads; response bytes count at each hop, including bytes sent twice.

Unresolved: the displayed evidence did not reach the retained socks-proxy-agent 8.0.4 observed pair. Its exact totals, upstream-header difference, and whether either arm used a secondary read therefore remain unverified. The accounting rule alone cannot establish those package-specific observations.

# RO3

For optionator 0.9.4 under `wrong_body`, **both placements returned unresolved**. Caller fallback charged **0 caller requests and 0 HTTP response bytes across hops**. Gateway fallback charged **1 caller request and 149 HTTP response bytes across hops**.

Exact citation: [optionator wrong-body case](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-live-transport--case-optionator-wrong-body), also listed in [the paired-case CSV](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/cases-receiver-live-transport.csv), rows with `case_id=optionator-wrong-body`.

The nominal primary and secondary evidence have different origins: the primary is locally withheld; the secondary is an injected body taken from the already fetched successful second-path body of the next package in cohort order. They are not two fresh upstream HTTP reads on this decision path. The gateway-to-caller response is a separate HTTP hop and accounts for the gateway arm's one caller request and 149 response bytes. Reference and adverse-control preparation fetches are recorded separately from decision-path costs.

Exact method citation: [pinned transport protocol](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-protocol.md), paragraphs beginning “Test two main conditions” and “Start the monotonic caller clock.” Scope: an injected wrong-body control, not a naturally occurring upstream corruption. The exact package trace origin labels, per-trace request counters, and the 149-byte response's header/body split remain unresolved because those raw fields were not displayed.

# RO4

Unresolved: the displayed evidence did not reach remark 14.0.3's observed and primary-withheld timing records. I cannot give its exact caller elapsed times, package-specific dispositions, or identify which pair had the faster gateway.

The applicable measurement is elapsed caller time from before first dispatch until the caller reads and checks the result. Each arm performs its own reads, and arm order alternates by package and condition. Observed and primary-withheld conditions expose different read paths: the latter disables the primary locally before either arm starts. Exact citation: [pinned transport protocol](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-protocol.md), paragraphs beginning “Compare conventional caller-side fallback,” “Test two main conditions,” and “Start the monotonic caller clock.”

Scope: [the retained run](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-live-transport) is one host and time window, with all actual reads succeeding. It does not establish a constant placement speed effect across conditions or a production latency effect. The remark-specific evidence needed to demonstrate the direction change remains unresolved within the reading budget.
