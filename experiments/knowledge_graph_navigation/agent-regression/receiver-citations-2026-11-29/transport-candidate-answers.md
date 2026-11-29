## CT1

The gateway verified the manifest in both conditions:

| Condition | Successful trace | Exact requested URL | Exact final URL |
| --- | --- | --- | --- |
| `observed` | live primary, HTTP 200 | `https://cdn.jsdelivr.net/npm/util-deprecate@1.0.2/package.json` | `https://cdn.jsdelivr.net/npm/util-deprecate@1.0.2/package.json` |
| `primary_unavailable` | live secondary, HTTP 200 | `https://unpkg.com/util-deprecate@1.0.2/package.json` | `https://unpkg.com/util-deprecate@1.0.2/package.json` |

Gateway all-hop HTTP response bytes fell from **2,582 to 2,335**, a **247-byte decrease**. The entire decrease is upstream response headers: **1,049 → 802 bytes**. Upstream body (694), forwarded gateway body (694), and gateway response headers (145) were unchanged: `694 + 1049 + 694 + 145 = 2582`; `694 + 802 + 694 + 145 = 2335`.

Determining citation: [util-deprecate package export](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/util-deprecate-1.0.2.json), `columns` and `/conditions/{observed,primary_unavailable}/gateway_fallback/{values,traces}`; original source pointer `/observations/1`. Scope: this package's retained gateway trials, with the primary locally withheld before dispatch in the second condition; these are successful live reads, not an observed CDN outage.

## CT2

**Yes.** Under `primary_unavailable`, both arms verified uuid@8.3.2 with **1 caller HTTP request and 1 upstream HTTP request**. Each successful live secondary trace ended at exactly `https://unpkg.com/uuid@8.3.2/package.json` (also its requested URL), HTTP 200. The locally withheld primary made zero HTTP requests.

The gateway used **9,816 − 5,242 = 4,574 extra all-hop response bytes**: **4,428 forwarded body bytes + 146 gateway header bytes**. Each arm received the same 4,428-byte upstream body and 814-byte upstream headers.

Equal counts do not imply equal physical hops. In caller-side fallback, the caller's direct request to the secondary is also the upstream request, so one exchange occupies both count categories. In gateway fallback, the caller makes one request to the gateway and the gateway makes one upstream request. Its two response hops count the body twice while each request category still equals one.

Determining citations: [uuid package export](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/uuid-8.3.2.json), `columns` and `/conditions/primary_unavailable/{caller_fallback,gateway_fallback}/{values,traces}`, original source pointer `/observations/3`; [transport measurement summary](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport.json), `request_counts` and `response_bytes`, for the hop-count definitions. Scope: this package and withheld-primary condition, not aggregate request savings or general outage behavior.

## CT3

For `caller_fallback`, the successful final URLs were:

- `observed`, live primary: `https://cdn.jsdelivr.net/npm/socks-proxy-agent@8.0.4/package.json`.
- `primary_unavailable`, live secondary: `https://unpkg.com/socks-proxy-agent@8.0.4/package.json`.

Both returned HTTP 200 and a **3,203-byte body**. Body size did not change. Total HTTP response bytes fell **4,262 → 4,017**, a **245-byte decrease**, entirely accounted for by response headers falling **1,059 → 814 bytes**. Both caller-side records have zero gateway body and header bytes.

Determining citation: [socks-proxy-agent package export](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/socks-proxy-agent-8.0.4.json), `columns` and `/conditions/{observed,primary_unavailable}/caller_fallback/{values,traces}`; original source pointer `/observations/7`. Scope: the two retained caller-side trials for this package; the primary was locally withheld in the second trial, and the comparison establishes recorded byte accounting rather than a causal explanation for individual header differences.

## CT4

The observed gateway-minus-caller difference is **2,581 − 1,729 = 852 bytes**. **No**, forwarding the body and returning gateway headers explain only **684 + 145 = 829 bytes**. The remaining **23 bytes** are the difference in upstream response headers: **1,068 gateway-arm bytes − 1,045 caller-arm bytes**. The upstream body is 684 bytes in each arm and contributes zero to that component's difference.

| Response component | Caller arm | Gateway arm | Gateway minus caller |
| --- | ---: | ---: | ---: |
| Upstream body | 684 | 684 | 0 |
| Upstream headers | 1,045 | 1,068 | 23 |
| Gateway forwarded body | 0 | 684 | 684 |
| Gateway headers | 0 | 145 | 145 |
| All-hop total | 1,729 | 2,581 | 852 |

The live primary trace's exact final URL in the caller arm was `https://cdn.jsdelivr.net/npm/delayed-stream@1.0.0/package.json`; in the gateway arm it was also `https://cdn.jsdelivr.net/npm/delayed-stream@1.0.0/package.json`. Each trace requested that same URL and returned HTTP 200; both arms verified the manifest.

Determining citation: [delayed-stream package export](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport/delayed-stream-1.0.0.json), `columns` and `/conditions/observed/{caller_fallback,gateway_fallback}/{values,traces}`; original source pointer `/observations/4`. Scope: this observed matched package pair; the 23 bytes are a recorded upstream-header difference, without evidence here identifying a particular header as its cause.

All four answers concern the pinned original transport observation, evidence revision `a3e9a06203978c6c3b9c5bbeb8d1f1acd640762f`, result SHA-256 `fe178bbf11ddd79b5af3153e59c66e65111731127f7e2cd799790736842874c0`. The [measurement summary](https://corbensorenson.github.io/asi-stack-book/agent/measurements/receiver-live-transport.json), fields `response_bytes`, `limit`, `unmeasured`, and `rerun_scope`, limits these findings to one host and time window, shared npm dependence, and successful actual reads. Totals count HTTP response headers and bodies at each hop; reference/onboarding and adverse-control fetches are recorded separately. TLS overhead and human labor are excluded. No requested quantity remains unresolved within that scope.
