# RC1

The gateway used more aggregate HTTP response bytes in both main conditions:

| Condition (8 cases each) | Caller-side fallback placement | Gateway fallback placement | Gateway increment | Increment per verified result |
| --- | ---: | ---: | ---: | ---: |
| Live observed | 23,203 bytes | 39,774 bytes | 16,571 bytes | 2,071.375 bytes |
| Primary withheld before dispatch | 21,573 bytes | 37,835 bytes | 16,262 bytes | 2,032.75 bytes (rounded: 2,033) |

Each placement verified 8/8 cases in each condition. These are aggregate **HTTP response header plus body bytes across hops**, not request bytes or complete wire traffic. A manifest returned on both upstream and gateway hops counts twice. The per-result values divide the gateway-minus-caller aggregate by eight verified results; in the live observed condition the primary succeeded, so those eight verifications were not eight secondary-path fallbacks. Under primary withholding, all eight were verified fallbacks.

Exact locations: the condition rows of the [pinned transport report](https://github.com/corbensorenson/asi-stack-book/blob/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-result.md), and the main-condition summaries' `added_gateway_bytes_per_verified` fields in the [pinned recorded result](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-results.json). The [frozen protocol, paragraph beginning “Start the monotonic caller clock”](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-protocol.md) defines the accounting boundary.

# RC2

Neither control verified a case, but zero verification did not mean zero transport work. For **each** control separately, the totals across eight cases were:

| Control | Placement | Caller HTTP requests | Upstream HTTP requests | HTTP response bytes across hops | Unresolved | False closures |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Both unavailable | Caller-side fallback | 0 | 0 | 0 | 8 | 0 |
| Both unavailable | Gateway fallback | 8 | 0 | 1,192 | 8 | 0 |
| Wrong body | Caller-side fallback | 0 | 0 | 0 | 8 | 0 |
| Wrong body | Gateway fallback | 8 | 0 | 1,192 | 8 | 0 |

Thus the controls matched on closure outcomes, while the gateway still received eight loopback requests and returned eight responses (149 response bytes per case). Both controls had zero upstream requests during the measured attempts.

The observation boundary matters: both-unavailable locally withheld both reads; wrong-body locally withheld the primary and substituted an already fetched successful second-path body from the next cohort package. It did not measure eight new wrong-body network fetches. Reference/onboarding and adverse-control preparation fetches were recorded separately. These are injected local availability/evidence controls, not observations of a naturally failing remote service; all attempted live reads succeeded. Zero measured HTTP traffic also does not establish zero CPU or human work.

Exact locations: the `both_unavailable` and `wrong_body` summaries and their placement fields `caller_http_requests` and `upstream_http_requests` in the [pinned recorded result](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-results.json); the “Both withheld” and “Wrong-body control” rows in the [pinned report](https://github.com/corbensorenson/asi-stack-book/blob/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-result.md); and the [frozen protocol's “Test two main conditions” and “Start the monotonic caller clock” paragraphs](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-protocol.md).

# RC3

Yes. The primary-withheld run cleared both provisional cost screens:

| Screen | Frozen maximum | Observed gateway-minus-caller value |
| --- | ---: | ---: |
| Added paired median caller time | 1,000 ms | +1.026999999999994 ms (about +1.027 ms; report rounds to +1.0 ms) |
| Added HTTP response bytes per verified fallback | 8 KiB = 8,192 bytes | 2,032.75 bytes (about 2,033) |

The outcome gates also required both arms to verify the same exact outcomes in both main conditions, at least three lineages to reach verified fallback in each arm under primary withholding, and zero false closures in both controls. The run verified all eight lineages in both arms in both main conditions, including eight fallbacks per arm under withholding. Both controls left all eight cases unresolved per arm and produced zero false closures. An unavailable tarball reference would remain in the denominator and force an unresolved outcome.

Exact locations: the final paragraph of the [frozen transport protocol](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-protocol.md) gives the screens and outcome gates; the primary-withheld summary fields `median_paired_added_gateway_ms` and `added_gateway_bytes_per_verified` and the true checks `paired_median_added_gateway_ms_within_1000` and `added_gateway_response_bytes_within_8192_per_verified` appear in the [pinned result](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-results.json). The [report's opening and condition table](https://github.com/corbensorenson/asi-stack-book/blob/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-result.md) confirm passage and outcomes. Passing supports further placement work within this small screen; it does not establish a production-adoption or outage-rate bound.

# RC4

No: a negative median here does not prove a gateway-caused speedup. The signed paired medians were **−40.5265 ms in the live observed condition** and **+1.026999999999994 ms (about +1.027 ms) under primary withholding**. They measure the median across matched packages of gateway caller elapsed time minus direct-caller elapsed time, from before first dispatch until the caller has read and checked the result. They are neither isolated gateway processing time nor differences between two arm medians.

The arms performed separate upstream network reads; the gateway was a real loopback HTTP hop served by a worker thread in the same process. Arm order alternated by package and condition, but the paired differences still contain variation in independent fetches. The observed-condition negative value therefore does not identify acceleration caused by gateway placement. Under primary withholding, the caller already knew to skip the primary before dispatch: both placements verified 8/8 with eight caller requests each. This did not test loss of an actual request, delayed replies, or recovery from an unknown outage.

The evidence covers eight fresh package lineages, one host and time window, with successful actual live reads; both delivery services share npm as their publication origin. CPU effects, billing, complete wire traffic including TLS, active human time, and human recovery effort were not measured. Consequently these medians do not establish lower total operating work or a production speedup.

Exact locations: the main-condition summaries' `median_paired_added_gateway_ms` fields in the [pinned result](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-results.json); the [pinned report's paragraphs beginning “In the primary-withheld condition” and “The measured gateway”](https://github.com/corbensorenson/asi-stack-book/blob/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-result.md); the [protocol's clock/accounting paragraph](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-protocol.md); and the [canonical run's “Scope and limits”](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-live-transport).
