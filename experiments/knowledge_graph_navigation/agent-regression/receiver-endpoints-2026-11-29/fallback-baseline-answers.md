## UF1

Both placements verified delayed-stream@1.0.0 under `primary_unavailable`, with **one upstream HTTP request per arm**.

| Placement | Successful role | Exact requested URL | Exact final URL |
| --- | --- | --- | --- |
| Caller-side (`caller_fallback`) | secondary | `https://unpkg.com/delayed-stream@1.0.0/package.json` | `https://unpkg.com/delayed-stream@1.0.0/package.json` |
| Gateway (`gateway_fallback`) | secondary | `https://unpkg.com/delayed-stream@1.0.0/package.json` | `https://unpkg.com/delayed-stream@1.0.0/package.json` |

The primary was withheld locally **before dispatch**. Each arm records its primary trace as `origin: locally_withheld`, `error: withheld`, zero HTTP requests, and zero received/header bytes; the successful secondary was a live HTTP 200 trace. This was an injected availability condition, not an observed primary network failure.

Determining citations: [retained result, JSON Pointer `/observations/4`](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-results.json#/observations/4), specifically both arms under `conditions.primary_unavailable`; [compact package observation](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/delayed-stream-1.0.0.json).

Scope: this package pair in the retained original live-transport observation, on one host and in one time window. Both delivery services depend on npm; this does not establish behavior during a production outage.

## UF2

The successful gateway trace for remark@14.0.3 used different roles and endpoints in the two conditions:

| Condition | Successful role | Exact requested URL | Exact final URL |
| --- | --- | --- | --- |
| `observed` | primary | `https://cdn.jsdelivr.net/npm/remark@14.0.3/package.json` | `https://cdn.jsdelivr.net/npm/remark@14.0.3/package.json` |
| `primary_unavailable` | secondary | `https://unpkg.com/remark@14.0.3/package.json` | `https://unpkg.com/remark@14.0.3/package.json` |

These are **separate condition executions**, not a single request redirecting from jsDelivr to unpkg. Each successful trace has identical requested and final URLs, HTTP 200, and one upstream request. The withheld condition additionally records a locally withheld primary with zero dispatched requests. Both gateway executions verified.

Determining citations: [retained result, JSON Pointer `/observations/6`](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-results.json#/observations/6), `conditions.observed.gateway_fallback` and `conditions.primary_unavailable.gateway_fallback`; [compact package observation](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/remark-14.0.3.json).

Scope: the two retained gateway executions for this package, not a general claim about either service's redirect behavior or availability.

## UF3

Both primary-withheld util-deprecate@1.0.2 arms recorded the successful **secondary** request as:

- Requested URL: `https://unpkg.com/util-deprecate@1.0.2/package.json`
- Final URL: `https://unpkg.com/util-deprecate@1.0.2/package.json`

Both verified and dispatched one upstream HTTP request. Caller-side total HTTP response bytes were **1,496**: 694 upstream body bytes + 802 upstream header bytes. Gateway total response bytes across both hops were **2,335**: the same 1,496 upstream bytes + 694 gateway body bytes + 145 gateway header bytes. The gateway therefore added **839 bytes**, entirely accounted for by forwarding the body and adding response headers on the gateway-to-caller hop.

Determining citations: [retained result, JSON Pointer `/observations/1`](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-results.json#/observations/1), both arms under `conditions.primary_unavailable`; [compact package observation](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/util-deprecate-1.0.2.json). The [measurement summary](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport.json) defines response bytes as HTTP headers and bodies at each hop, including bytes transmitted twice.

Scope: this retained package pair and HTTP response accounting. Totals exclude TLS overhead and human labor; they are not total network or operating costs.

## UF4

The colleague's claim is **incorrect**: the observed caller-side execution succeeded on the primary. The arm name `caller_fallback` identifies the strategy; it does not mean that its successful trace used the secondary.

| Caller-side condition | Successful role | Exact requested URL | Exact final URL | Upstream HTTP requests |
| --- | --- | --- | --- | ---: |
| `observed` | primary | `https://cdn.jsdelivr.net/npm/optionator@0.9.4/package.json` | `https://cdn.jsdelivr.net/npm/optionator@0.9.4/package.json` | 1 |
| `primary_unavailable` | secondary | `https://unpkg.com/optionator@0.9.4/package.json` | `https://unpkg.com/optionator@0.9.4/package.json` | 1 |

Both executions verified with a live HTTP 200 successful trace. In the primary-withheld execution, the additional primary trace was locally withheld and dispatched zero requests; its presence does not increase the arm's upstream count.

Determining citations: [retained result, JSON Pointer `/observations/2`](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-results.json#/observations/2), `conditions.observed.caller_fallback` and `conditions.primary_unavailable.caller_fallback`; [compact package observation](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/optionator-0.9.4.json).

Scope: the two retained caller-side executions for optionator@0.9.4. The withheld condition was imposed before dispatch and does not document an actual primary outage. All answers refer to evidence revision `a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f`, not a new network observation.
