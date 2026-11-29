## UC1

The gateway wrong-body trial for `socks-proxy-agent@8.0.4` records secondary `requested_url` = `https://unpkg.com/kind-of@6.0.3/package.json` and `final_url` = `https://unpkg.com/kind-of@6.0.3/package.json`. The body came from an earlier successful fetch of `kind-of@6.0.3`, retained and substituted as the wrong lineage. Its `origin` is `retained_other_lineage`; the secondary trace has `http_requests: 0` and retained `http_status: 200`. The trial made **0 upstream requests** and **1 caller request** to the gateway. It remained **unresolved**, with `verified: false` and `false_closure: false`.

Determining citation: [socks-proxy-agent observation](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/socks-proxy-agent-8.0.4.json), `/reading`, `/columns`, `/conditions/wrong_body/gateway_fallback/traces/1` and `/conditions/wrong_body/gateway_fallback/values`; retained result observation pointer `/observations/7`. [Run citation](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-live-transport).

Scope: this package's gateway wrong-body control in the pinned original public distribution transport observation, evidence revision `a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f`. The recorded URLs identify the earlier body-source fetch, not an upstream fetch dispatched during this trial.

## UC2

The caller-side wrong-body trial for `uuid@8.3.2` records secondary `requested_url` = `https://unpkg.com/delayed-stream@1.0.0/package.json` and `final_url` = `https://unpkg.com/delayed-stream@1.0.0/package.json`. The substituted body was the retained successful body of `delayed-stream@1.0.0`. The secondary trace's **HTTP 200 describes that earlier successful fetch**: its origin is `retained_other_lineage`, while its trial `http_requests`, received bytes, and response-header bytes are all zero. It does not establish verification of `uuid@8.3.2`. The caller dispatched **0 upstream requests** and made **0 caller HTTP requests** in this control. The result was **unresolved**, with `verified: false` and `false_closure: false`.

Determining citation: [uuid observation](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/uuid-8.3.2.json), `/reading`, `/columns`, `/conditions/wrong_body/caller_fallback/traces/1` and `/conditions/wrong_body/caller_fallback/values`; retained result observation pointer `/observations/3`. [Run citation](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-live-transport).

Scope: this package's caller-side wrong-body control in the pinned original observation, evidence revision `a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f`; the status and URLs preserve body provenance rather than report a fresh trial fetch.

## UC3

For the gateway arm of `kind-of@6.0.3`:

| Condition | Exact secondary requested URL | Exact secondary final URL | Fetch within the trial | Disposition |
| --- | --- | --- | --- | --- |
| Primary withholding (`primary_unavailable`) | `https://unpkg.com/kind-of@6.0.3/package.json` | `https://unpkg.com/kind-of@6.0.3/package.json` | Secondary origin `live`, 1 upstream request, HTTP 200; primary locally withheld with 0 requests | Verified; unresolved false; false closure false |
| Wrong-body control (`wrong_body`) | `https://unpkg.com/util-deprecate@1.0.2/package.json` | `https://unpkg.com/util-deprecate@1.0.2/package.json` | No upstream fetch: primary withheld; secondary origin `retained_other_lineage`, 0 requests, reusing an earlier successful `util-deprecate@1.0.2` body | Unresolved; verified false; false closure false |

Both trials made 1 caller request to the gateway. Only primary withholding caused an actual secondary upstream fetch during the trial; the wrong-body trace's HTTP 200 belongs to the earlier body-source fetch.

Determining citation: [kind-of observation](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/kind-of-6.0.3.json), `/reading`, `/columns`, `/conditions/primary_unavailable/gateway_fallback` and `/conditions/wrong_body/gateway_fallback` (each arm's `/traces/1` gives the secondary URLs and `/values` gives the disposition and request counts); retained result observation pointer `/observations/0`. [Run citation](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-live-transport).

Scope: these two gateway trials for this package in the pinned original observation, evidence revision `a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f`; this comparison distinguishes a live trial fetch from reuse of a previously fetched control body.

## UC4

**No requested or final primary or secondary URL is recorded in either arm** for `remark@14.0.3` under `both_unavailable`. All four traces have origin `locally_withheld`, `http_requests: 0`, and error `withheld`; their `requested_url` and `final_url` fields are absent.

The caller-side arm made **0 caller requests and 0 upstream requests**. The gateway arm made **1 caller request and 0 upstream requests**: the caller contacted the loopback gateway, but the gateway dispatched neither withheld upstream read. Its 149 response-header bytes account for the recorded gateway exchange; the caller-side arm recorded zero response bytes. **Neither arm verified**: both have `verified: false`, `unresolved: true`, and `false_closure: false`.

Determining citation: [remark observation](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/remark-14.0.3.json), `/columns`, `/conditions/both_unavailable/caller_fallback` and `/conditions/both_unavailable/gateway_fallback` (both `/traces` arrays and `/values`); retained result observation pointer `/observations/6`. The [measurement summary](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport.json), `/request_counts`, explains the separate gateway hops. [Run citation](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-live-transport).

Scope: only the both-unavailable control traces for this package in the pinned original observation, evidence revision `a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f`. URLs present in other conditions do not supply missing URLs for this control. Across these answers, the run covers one host and time window, both delivery services depend on npm, and TLS overhead and human labor were outside the transport measurement.
