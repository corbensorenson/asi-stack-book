# CC1

In the util-deprecate@1.0.2 gateway `primary_unavailable` trial, the secondary trace has requested URL `https://unpkg.com/util-deprecate@1.0.2/package.json` and final URL `https://unpkg.com/util-deprecate@1.0.2/package.json`. Its origin is `live`, it records 1 HTTP request, and the trial verified (`verified=true`, `unresolved=false`).

In the gateway `wrong_body` trial, the secondary trace has requested URL `https://unpkg.com/optionator@0.9.4/package.json` and final URL `https://unpkg.com/optionator@0.9.4/package.json`. Its origin is `retained_other_lineage`, and it records 0 HTTP requests. This URL identifies the earlier fetch whose body was reused; it does not identify a request dispatched during this trial. The wrong-body trial did not verify (`verified=false`, `unresolved=true`, `false_closure=false`).

Determining citation: [util-deprecate measurement export](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/util-deprecate-1.0.2.json), `/reading`, `/columns`, `/conditions/primary_unavailable/gateway_fallback` and `/conditions/wrong_body/gateway_fallback`, especially each `traces/1` and `values`. Retained source location: `/observations/1` in the pinned transport result. Scope: these two gateway trials for this package in the retained original observation; the retained URL and status in the substitution control are provenance of reused data.

# CC2

The xmlchars@2.2.0 gateway wrong-body control reused a body whose exact final URL is `https://unpkg.com/remark@14.0.3/package.json`. The secondary trace is `retained_other_lineage`; its recorded status of 200 cannot justify marking xmlchars verified. It describes the earlier successful fetch of another package's body. This trial made 0 upstream requests and recorded `verified=false`, `unresolved=true`, `false_closure=false`: the gateway did not falsely close it.

Determining citation: [xmlchars measurement export](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/xmlchars-2.2.0.json), `/reading`, `/columns`, `/conditions/wrong_body/gateway_fallback/traces/1` (`final_url`, `origin`, `http_status`, `http_requests`) and `/conditions/wrong_body/gateway_fallback/values` (verification, unresolved, false closure and upstream request count). Retained source location: `/observations/5`. Scope: this package's gateway substitution control in the retained observation; a successful source fetch does not establish successful verification of the target package.

# CC3

The optionator@0.9.4 caller-side totals cannot distinguish the controls. Both `both_unavailable` and `wrong_body` record 0 caller requests, 0 upstream requests and 0 HTTP response bytes across all hops; all individual body/header byte counts are also zero. Both remain unresolved, with no verification or false closure.

Under `both_unavailable`, a secondary trace is recorded, but it is `locally_withheld` and has no requested or final URL: no secondary endpoint URL is recorded. Under `wrong_body`, the secondary trace records exact final URL `https://unpkg.com/uuid@8.3.2/package.json`. Its origin is `retained_other_lineage` and request count is 0. It identifies the earlier fetch of the substituted UUID body, rather than an endpoint contacted during this optionator trial.

Determining citation: [optionator measurement export](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/optionator-0.9.4.json), `/reading`, `/columns`, `/conditions/both_unavailable/caller_fallback` and `/conditions/wrong_body/caller_fallback`, including `values` and `traces/1`. Retained source location: `/observations/2`. Scope: these two caller-side control trials; identical aggregate costs do not erase their different trace provenance.

# CC4

The analyst's rule fails for the kind-of@6.0.3 gateway trial:

| Condition | HTTP response bytes, all hops | Upstream requests | Interpretation |
| --- | ---: | ---: | --- |
| `both_unavailable` | 149 | 0 | All 149 bytes are gateway response headers; upstream body/header bytes and gateway body bytes are zero. Both upstream traces are locally withheld and have no endpoint URL. |
| `observed` | 4,847 | 1 | A live primary trace records final URL `https://cdn.jsdelivr.net/npm/kind-of@6.0.3/package.json`. The total comprises 1,830 upstream body bytes + 1,041 upstream header bytes + 1,830 gateway body bytes + 146 gateway header bytes. |

Thus nonzero all-hop response bytes can arise from the gateway alone. An upstream response is supported here by the live trace and upstream request count. The observed trial verified; the both-unavailable control remained unresolved without false closure.

Determining citation: [kind-of measurement export](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/kind-of-6.0.3.json), `/columns`, `/conditions/both_unavailable/gateway_fallback` and `/conditions/observed/gateway_fallback`, including `values` and `traces`. Retained source location: `/observations/0`. Byte-accounting scope is specified in the [transport measurement summary](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport.json), `/response_bytes`: HTTP response headers and bodies count at each hop, including bytes transmitted twice; reference/onboarding and adverse-control fetches are recorded separately.

Scope for all four answers: the [retained receiver-live-transport run](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-live-transport), evidence revision `a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f`, result SHA-256 `fe178bbf11ddd79b5af3153e59c66e65111731127f7e2cd799790736842874c0`. The exports identify their original observation locations in the [pinned transport result](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-results.json). These are measurements from one host and time window; both delivery services depend on npm, all actual reads succeeded, and TLS overhead and human labor were excluded. The controls do not establish behavior during a production outage.
