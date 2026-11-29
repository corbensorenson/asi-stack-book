# CT1

The gateway verified the manifest in both conditions. In `observed`, both the requested and final URL were `https://cdn.jsdelivr.net/npm/util-deprecate@1.0.2/package.json` (live primary). In `primary_unavailable`, both were `https://unpkg.com/util-deprecate@1.0.2/package.json` (live secondary); the primary was withheld locally and sent no request.

The gateway's all-hop HTTP response total fell from **2,582 to 2,335 bytes**, a decrease of **247 bytes**. Upstream response headers explain the entire decrease: **1,049 → 802 bytes**. Upstream body (694), forwarded gateway body (694), and gateway response headers (145) were unchanged: `694 + 1049 + 694 + 145 = 2582`; `694 + 802 + 694 + 145 = 2335`.

Determining citation: [util-deprecate measurement export](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/util-deprecate-1.0.2.json), `columns` and `conditions`. In the [pinned retained result](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-results.json), the exact locations are `/observations/1/conditions/observed/gateway_fallback` and `/observations/1/conditions/primary_unavailable/gateway_fallback`; the requested/final URL fields are respectively under `traces/0` and `traces/1`.

Scope: this package's retained original observation, not a new fetch or a production outage. The [run](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-live-transport) covers one host and time window, with shared npm dependence; HTTP header/body accounting excludes TLS and human labor. Withholding happened before dispatch.

# CT2

**Yes.** With the primary withheld, both arms verified uuid@8.3.2 with **1 caller HTTP request and 1 upstream HTTP request**. Both live secondary traces ended at exactly `https://unpkg.com/uuid@8.3.2/package.json` (also the requested URL).

The gateway used **9,816 − 5,242 = 4,574 extra all-hop response bytes**. Both arms received 4,428 upstream body bytes and 814 upstream header bytes. The extra bytes are the gateway-to-caller response: **4,428 body + 146 headers = 4,574**.

Equal counts coexist with an extra response hop because the two counters describe the same direct exchange in caller-side fallback. In the gateway arm, the caller's one request goes to the gateway, while the gateway's one upstream request goes to the secondary. These are two separate exchanges, and their responses are both counted in all-hop bytes. The locally withheld primary contributes no upstream request.

Determining citations: [uuid measurement export](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/uuid-8.3.2.json), `conditions/primary_unavailable`, decoded using `columns`; and [accounting definitions](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport.json), `request_counts` and `response_bytes`. In the [pinned retained result](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-results.json), use `/observations/3/conditions/primary_unavailable/caller_fallback` and `/observations/3/conditions/primary_unavailable/gateway_fallback`, including each arm's `traces/1/final_url`.

Scope: the retained uuid pair with primary withheld before dispatch. The [run](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-live-transport) is one host/time window, with successful actual reads and shared npm dependence; totals count HTTP response headers and bodies, excluding TLS and human labor.

# CT3

For caller-side socks-proxy-agent@8.0.4, the successful final URLs were:

- `observed`, live primary: `https://cdn.jsdelivr.net/npm/socks-proxy-agent@8.0.4/package.json`.
- `primary_unavailable`, live secondary: `https://unpkg.com/socks-proxy-agent@8.0.4/package.json`.

Both trials verified the manifest. The response body stayed at **3,203 bytes**. Total HTTP response bytes fell from **4,262 to 4,017**, a **245-byte decrease**, entirely explained by upstream response headers falling from **1,059 to 814 bytes**. Caller-side gateway body/header components were zero in both trials.

Determining citation: [socks-proxy-agent measurement export](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/socks-proxy-agent-8.0.4.json), `columns` and `conditions`. In the [pinned retained result](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-results.json), use `/observations/7/conditions/observed/caller_fallback` and `/observations/7/conditions/primary_unavailable/caller_fallback`; the exact final URL fields are under `traces/0/final_url` and `traces/1/final_url`, respectively.

Scope: these two retained caller-side trials, with the primary locally withheld before dispatch in the second. The [run](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-live-transport) covers one host/time window and shared npm dependence, with HTTP response accounting excluding TLS and human labor. Equal size alone does not establish body identity.

# CT4

The observed gateway-minus-caller difference is **2,581 − 1,729 = 852 bytes**. **No**, forwarding the body and returning gateway headers explain only **684 + 145 = 829 bytes**. The remaining **23 bytes** come from larger recorded upstream response headers in the gateway arm.

| HTTP response component | Caller-side bytes | Gateway bytes | Gateway minus caller |
|---|---:|---:|---:|
| Upstream body | 684 | 684 | 0 |
| Upstream headers | 1,045 | 1,068 | 23 |
| Gateway body | 0 | 684 | 684 |
| Gateway headers | 0 | 145 | 145 |
| All hops | 1,729 | 2,581 | **852** |

Both arms' live primary traces have exactly the same final URL: `https://cdn.jsdelivr.net/npm/delayed-stream@1.0.0/package.json` (also each requested URL). Both verified the manifest.

Determining citation: [delayed-stream measurement export](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/delayed-stream-1.0.0.json), `columns` and `conditions/observed`. In the [pinned retained result](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f/experiments/p5_u1_governed_repository_change/public_distribution_observation/transport-results.json), use `/observations/4/conditions/observed/caller_fallback` and `/observations/4/conditions/observed/gateway_fallback`; each exact endpoint is at `traces/0/final_url`.

Scope: this observed delayed-stream pair only. The record identifies the 23-byte component difference, but does not establish which particular header fields caused it. The [run](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-crossed-receiver.html#run-receiver-live-transport) is one host/time window with shared npm dependence; HTTP response totals include each hop's headers and bodies and exclude TLS and human labor.
