# UC1

The gateway wrong-body control for `socks-proxy-agent@8.0.4` records both `requested_url` and `final_url` as `https://unpkg.com/kind-of@6.0.3/package.json`. The supplied body was the retained successful secondary body of `kind-of@6.0.3`, not a socks-proxy-agent body. The cohort wraps from its last package to its first for this substitution.

The trial made **0 upstream HTTP requests** and **1 caller HTTP request** to the loopback gateway. Its primary was locally withheld; its secondary trace has `origin: retained_other_lineage`, `http_requests: 0`, and retained HTTP status 200. It remained **unresolved**: `verified: false`, `unresolved: true`, `false_closure: false`.

Determining citation: [retained transport result](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-results.json), JSON Pointer `/observations/7/conditions/wrong_body/gateway_fallback`, especially `/traces/1/requested_url` and `/traces/1/final_url`. The [package export](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/socks-proxy-agent-8.0.4.json) supplies the counts and disposition; the [pinned protocol](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-protocol.md), paragraph beginning “Test two main conditions,” specifies substitution of the already fetched next package's body. Scope: this retained, locally injected gateway control; preparation fetches are recorded separately from trial requests.

# UC2

The caller-side wrong-body control for `uuid@8.3.2` records both `requested_url` and `final_url` as `https://unpkg.com/delayed-stream@1.0.0/package.json`. That URL identifies the retained secondary body source, `delayed-stream@1.0.0`.

HTTP status **200** describes the successful source response retained for substitution. It does not establish a fresh request during this trial or verification of uuid. The secondary has `origin: retained_other_lineage` and `http_requests: 0`; both trial caller and upstream request counts are **0**. The asserted package was **not verified**: `verified: false`, `unresolved: true`, `false_closure: false`.

Determining citation: [retained transport result](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-results.json), JSON Pointer `/observations/3/conditions/wrong_body/caller_fallback`, especially `/traces/1/requested_url`, `/traces/1/final_url`, and `/traces/1/http_status`; see also the [uuid export](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/uuid-8.3.2.json) and the [pinned protocol](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-protocol.md), wrong-body substitution paragraph. Scope: the retained caller-side injected control, excluding the separate adverse-body preparation fetch.

# UC3

For the gateway arm of `kind-of@6.0.3`:

| Condition | Exact requested URL | Exact final URL | Fetch within the trial | Disposition |
| --- | --- | --- | --- | --- |
| Primary withholding (`primary_unavailable`) | `https://unpkg.com/kind-of@6.0.3/package.json` | `https://unpkg.com/kind-of@6.0.3/package.json` | The secondary live fetch ran: `origin: live`, `http_requests: 1`, status 200. Primary dispatch was withheld. | Verified; neither unresolved nor false closure. |
| Wrong-body control (`wrong_body`) | `https://unpkg.com/util-deprecate@1.0.2/package.json` | `https://unpkg.com/util-deprecate@1.0.2/package.json` | No upstream fetch ran. The secondary was a retained successful body from util-deprecate, with `origin: retained_other_lineage`, `http_requests: 0`, status 200. Primary dispatch was withheld. | Unresolved; neither verified nor false closure. |

Each condition made **1 caller request** to the gateway. Upstream totals were respectively **1** and **0**. The wrong-body URL records provenance of the substituted body; its original preparation fetch was outside the trial.

Determining citation: [retained transport result](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-results.json), JSON Pointers `/observations/0/conditions/primary_unavailable/gateway_fallback` and `/observations/0/conditions/wrong_body/gateway_fallback`, with each secondary at `/traces/1` and the endpoint fields `/requested_url` and `/final_url`. The [kind-of export](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/kind-of-6.0.3.json) supplies the matching origins, counts, and dispositions; the [pinned protocol](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-protocol.md) specifies the retained next-package substitution. Scope: these two conditions of this package's retained gateway observation.

# UC4

**No requested or final primary or secondary URL is recorded in either arm's both-unavailable traces for `remark@14.0.3`.** Each arm has two traces, primary and secondary, both `origin: locally_withheld`, `http_requests: 0`, and `error: withheld`. The URL fields are absent; reference, preparation, and other-condition URLs do not belong to these traces.

The caller-side arm made **0 caller requests and 0 upstream requests**. The gateway arm made **1 caller request and 0 upstream requests**: its caller contacted the loopback gateway, which withheld both upstream reads. The gateway recorded 149 response-header bytes and zero response-body bytes; this local exchange explains the caller-count difference without implying an upstream package fetch. Both arms were **unresolved**, with `verified: false`, `unresolved: true`, and `false_closure: false`.

Determining citation: [remark export](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/remark-14.0.3.json), `conditions.both_unavailable`, and [retained transport result](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-results.json), JSON Pointers `/observations/6/conditions/both_unavailable/caller_fallback` and `/observations/6/conditions/both_unavailable/gateway_fallback`, including each `/traces/0` and `/traces/1`. The [measurement summary](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport.json), `request_counts`, distinguishes the caller and upstream hops. Scope: the retained both-unavailable local control, not a naturally observed outage or other remark fetches.

All four answers concern the original transport observation at evidence revision `a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f` (result SHA-256 `fe178bbf11ddd79b5af3153e59c66e65111731127f7e2cd799790736842874c0`). The run covers one host and time window; both delivery services share npm upstream. It excludes TLS overhead and human labor. No new network observation is asserted.
