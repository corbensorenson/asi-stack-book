## CC1

In `util-deprecate@1.0.2`, `gateway_fallback`:

- **Primary withheld (`primary_unavailable`):** the secondary trace requested `https://unpkg.com/util-deprecate@1.0.2/package.json` and its final URL was `https://unpkg.com/util-deprecate@1.0.2/package.json`. Its origin was `live`, with `http_requests: 1`. This was a request made during the trial. The trial **verified** (`verified: true`, `unresolved: false`, `false_closure: false`).
- **Wrong-body substitution (`wrong_body`):** the secondary trace's requested URL was `https://unpkg.com/optionator@0.9.4/package.json` and its final URL was `https://unpkg.com/optionator@0.9.4/package.json`. Its origin was `retained_other_lineage`, with `http_requests: 0`. These URLs identify the reused response's provenance, rather than a request dispatched during this trial. The trial **did not verify** (`verified: false`, `unresolved: true`, `false_closure: false`).

Determining citation: [util-deprecate package export](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/util-deprecate-1.0.2.json), `/conditions/primary_unavailable/gateway_fallback` and `/conditions/wrong_body/gateway_fallback`, specifically each `traces/1` and the outcome fields decoded using `columns`. Scope: these two gateway trials in the retained original observation, evidence revision `a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f`.

## CC2

The substituted body's exact final URL was `https://unpkg.com/remark@14.0.3/package.json`. The secondary trace identifies its origin as `retained_other_lineage`. Its recorded HTTP status of **200 does not justify marking xmlchars verified**: it belongs to the retained response from another package lineage. The `xmlchars@2.2.0` gateway wrong-body trial recorded **0 upstream HTTP requests**, `verified: false`, `unresolved: true`, and `false_closure: false`. The gateway **did not falsely close** the trial.

Determining citation: [xmlchars package export](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/xmlchars-2.2.0.json), `/conditions/wrong_body/gateway_fallback/traces/1` for final URL, origin, status and zero trace requests; `/conditions/wrong_body/gateway_fallback/values`, interpreted using `columns`, for upstream request count and outcome. Scope: this package's gateway wrong-body control in the retained original observation; the status describes reused evidence, not a fresh successful xmlchars fetch.

## CC3

For `optionator@0.9.4`, `caller_fallback`, **the byte and request totals cannot distinguish the controls**. Both `both_unavailable` and `wrong_body` recorded **0 caller HTTP requests, 0 upstream HTTP requests, and 0 HTTP response bytes across all hops**; every listed body/header byte component was also zero. Both remained unresolved, unverified, with no false closure.

- **Both unavailable:** a secondary role trace exists, but it is `locally_withheld`, with error `withheld`, and has **no requested or final endpoint URL recorded**.
- **Wrong body:** a secondary endpoint is recorded. Its exact final URL is `https://unpkg.com/uuid@8.3.2/package.json`. The origin is `retained_other_lineage` and the trace has `http_requests: 0`. This URL identifies the retained uuid response used for substitution, rather than a live request during the optionator trial.

Determining citation: [optionator package export](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/optionator-0.9.4.json), `/conditions/both_unavailable/caller_fallback` and `/conditions/wrong_body/caller_fallback`; compare `values` using `columns` and the secondary traces at `traces/1`. Scope: these two caller-side package controls; identical traffic totals do not imply identical evidence provenance.

## CC4

The proposed rule fails: nonzero response bytes across all hops can come entirely from the gateway's response to its caller.

- **Both unavailable, gateway:** **149 total HTTP response bytes**, **0 upstream HTTP requests**. The 149 bytes are gateway response headers; upstream body and header bytes and gateway body bytes are all zero. Both upstream traces are locally withheld, with no endpoint URLs recorded. The trial remained unresolved and unverified.
- **Observed, gateway:** **4,847 total HTTP response bytes**, **1 upstream HTTP request**. The live primary trace's exact final URL is `https://cdn.jsdelivr.net/npm/kind-of@6.0.3/package.json`. Its upstream response contributed 1,830 body bytes and 1,041 header bytes; the gateway response contributed 1,830 body bytes and 146 header bytes. The trial verified.

Determining citation: [kind-of package export](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/kind-of-6.0.3.json), `/conditions/both_unavailable/gateway_fallback` and `/conditions/observed/gateway_fallback`, with `columns` defining `values`; the live URL is at `/conditions/observed/gateway_fallback/traces/0/final_url`. The [transport measurement summary](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport.json), `response_bytes`, explains that totals count HTTP response headers and bodies at each hop, including bytes transmitted twice. Scope: these individual kind-of gateway trials in the pinned original observation, on one host and time window. The measurement excludes TLS and human labor; both delivery services depend on npm, and all actual live reads succeeded.
