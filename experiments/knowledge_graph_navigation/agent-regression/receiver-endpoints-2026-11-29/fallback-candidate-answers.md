# UF1

Both placements verified delayed-stream@1.0.0 under primary withholding, with exactly **1 upstream HTTP request per arm**.

| Placement | Successful role | Requested URL | Final URL | Verified | Upstream requests |
| --- | --- | --- | --- | --- | --- |
| Caller-side | secondary | `https://unpkg.com/delayed-stream@1.0.0/package.json` | `https://unpkg.com/delayed-stream@1.0.0/package.json` | true | 1 |
| Gateway | secondary | `https://unpkg.com/delayed-stream@1.0.0/package.json` | `https://unpkg.com/delayed-stream@1.0.0/package.json` | true | 1 |

In each arm, the preceding primary trace records `origin: locally_withheld`, `error: withheld`, 0 HTTP requests, and 0 response body/header bytes. This was a prospective local injection: the primary read was disabled at the local observation boundary **before either arm launched**, so no failed primary network request was dispatched. It does not establish a naturally occurring jsDelivr outage.

Determining citation: [delayed-stream measurement export](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/delayed-stream-1.0.0.json), `/conditions/primary_unavailable/caller_fallback` and `/conditions/primary_unavailable/gateway_fallback`, especially each arm's `/traces/0`, `/traces/1`, and `/values` interpreted using `/columns`. The export identifies the retained result location as `/observations/4` in [transport-results.json at evidence revision a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-results.json). Withholding method: [pinned transport protocol](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-protocol.md), paragraph beginning “Test two main conditions on each package.”

Scope: this package's retained primary-withheld pair in [run receiver-live-transport](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-live-transport), on one host and time window. Both delivery services share npm upstream; all actual reads succeeded. TLS overhead and human labor were excluded.

# UF2

For remark@14.0.3 in the gateway arm:

| Condition | Successful role | Requested URL | Final URL |
| --- | --- | --- | --- |
| observed | primary | `https://cdn.jsdelivr.net/npm/remark@14.0.3/package.json` | `https://cdn.jsdelivr.net/npm/remark@14.0.3/package.json` |
| primary_unavailable | secondary | `https://unpkg.com/remark@14.0.3/package.json` | `https://unpkg.com/remark@14.0.3/package.json` |

Both successful traces record HTTP 200 and 1 request, and both arms' verification values are true. These are **separate experimental conditions and requests**, not a single request redirecting from jsDelivr to UNPKG. Each successful trace has identical requested and final URLs. In the withheld condition, the primary trace dispatched 0 requests before the secondary was used.

Determining citation: [remark measurement export](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/remark-14.0.3.json), `/conditions/observed/gateway_fallback/traces/0` and `/conditions/primary_unavailable/gateway_fallback/traces/1`; the corresponding `/values` establish verification and request totals, while `/conditions/primary_unavailable/gateway_fallback/traces/0` establishes withholding. Retained result location: `/observations/6` in [pinned transport-results.json](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-results.json).

Scope: the two retained gateway conditions for this exact package/version in [run receiver-live-transport](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-live-transport), not a general claim about either service's redirect behavior. The observation covers one host/time window and local primary withholding; both services depend on npm.

# UF3

In both primary-withheld util-deprecate@1.0.2 arms, the successful trace is `secondary`, with requested URL **`https://unpkg.com/util-deprecate@1.0.2/package.json`** and final URL **`https://unpkg.com/util-deprecate@1.0.2/package.json`**. Both verified, each dispatching 1 upstream request.

| Placement | Upstream body | Upstream headers | Gateway body | Gateway headers | Total HTTP response bytes, all hops |
| --- | ---: | ---: | ---: | ---: | ---: |
| Caller-side | 694 | 802 | 0 | 0 | **1,496** |
| Gateway | 694 | 802 | 694 | 145 | **2,335** |

The gateway adds **839 bytes = 694 body bytes + 145 response-header bytes** on its response to the caller. The upstream response is identical in byte counts across placements: 694 + 802 = 1,496. The all-hop accounting counts the 694-byte body again when the gateway sends it onward: 1,496 + 694 + 145 = 2,335. The difference is fully accounted for by that additional hop.

Determining citation: [util-deprecate measurement export](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/util-deprecate-1.0.2.json), `/columns`, `/conditions/primary_unavailable/caller_fallback/values`, `/conditions/primary_unavailable/gateway_fallback/values`, and each arm's `/traces/1`. Retained result location: `/observations/1` in [pinned transport-results.json](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-results.json). Accounting definition: [transport measurement summary](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport.json), `/response_bytes` and `/request_counts`.

Scope: this retained primary-withheld package pair in [run receiver-live-transport](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-live-transport). These totals count HTTP response headers and bodies at each hop, excluding TLS; reference/onboarding and adverse-control fetches are recorded separately. They do not measure production billing, CPU cost, or human effort.

# UF4

The colleague's claim is **incorrect** for the retained observed caller-side optionator@0.9.4 result. The arm is named `caller_fallback`, but its observed successful trace used the **primary**. It used the secondary only in the primary-withheld condition.

| Caller-side condition | Successful role | Requested URL | Final URL | Upstream requests |
| --- | --- | --- | --- | ---: |
| observed | primary | `https://cdn.jsdelivr.net/npm/optionator@0.9.4/package.json` | `https://cdn.jsdelivr.net/npm/optionator@0.9.4/package.json` | **1** |
| primary_unavailable | secondary | `https://unpkg.com/optionator@0.9.4/package.json` | `https://unpkg.com/optionator@0.9.4/package.json` | **1** |

Both successful traces record HTTP 200, and both conditions verified. In the primary-withheld arm, the primary trace is `locally_withheld` with `http_requests: 0`; the secondary supplies the one dispatched upstream request. Thus primary withholding changes which endpoint succeeds without adding a failed primary request to the count.

Determining citation: [optionator measurement export](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/optionator-0.9.4.json), `/conditions/observed/caller_fallback/traces/0`, `/conditions/primary_unavailable/caller_fallback/traces/0`, `/conditions/primary_unavailable/caller_fallback/traces/1`, and the two arms' `/values` interpreted using `/columns`. Retained result location: `/observations/2` in [pinned transport-results.json](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-results.json).

Scope: the two retained caller-side conditions for optionator@0.9.4 in [run receiver-live-transport](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-live-transport). This one-host/time-window observation distinguishes available live reads from locally injected primary withholding; it does not establish natural outage behavior or independent upstream failure domains.
