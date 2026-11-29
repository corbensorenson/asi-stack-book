# Compare release observers on your own trace

Run this from the root of the extracted study replay. Python 3.11 or later
is sufficient.

```sh
cd experiments/matched_publication_boundary/crossover
python3 analyze.py example.jsonl > example-reanalysis.json
cmp example-reanalysis.json example-analysis.json
python3 audit.py
```

Copy your paired records into a JSON Lines file. Use one object per burst
and arm. Run `python3 analyze.py your-trace.jsonl`. The output has both
arms' metrics and a placement decision per stratum.

| Field | How to map it |
|---|---|
| `pair` | Match the same release, workload and planned conditions in each arm. Use a unique key per paired burst. |
| `stratum` | Give each prespecified workload and condition a name. Keep burst versus spread traffic, cache-sharing topology and update timing separable. |
| `lineage` | Group multiple bursts tied to one original release or source lineage. Repeated bursts share that label. |
| `arm` | Use `direct` or `gateway`. Give both arms the same authority, underlying observation, deadlines and freshness rule. |
| `requests` and `http_bytes` | Count all work for this burst, on both hops when relevant. Count a coalesced exchange once. HTTP bytes include request and response start lines, headers and bodies. Use `null` if the total is unavailable. |
| `calls` | Include each scheduled caller exactly once, even on a hold. Use the same caller IDs within a pair. |
| `calls[].expected_digest` | Derive an independent expected SHA-256 from the latest commit at this attempt's decision time. Use an authoritative history or audit store with sufficient timestamp precision. |
| `calls[].observed_digest` | Record the accepted digest. Use `null` if the caller withheld its decision. A different digest from the independently expected one is a false closure. |
| `calls[].decision_ms` | Elapsed milliseconds from scheduled arrival through the decision, including waiting. |

If an instrumentation gap hides the inner hop, keep the known caller
counters separately and leave the corresponding total unknown. Recover
both hop logs before choosing a placement on total work. If authoritative
history is missing, you cannot classify a closure under this protocol.
Recover that history or report the comparison as unassessable.

The sample has three strata. In `stable-isolated` the gateway qualifies
under the 3 ms p95 allowance. In `missing-inner-hop` gateway work is
unknown, so placement remains unresolved. In `late-revision` aggregate
traffic looks attractive but a gateway caller accepts a stale digest, so
placement remains unresolved there too. These are teaching records.

Before comparing new data, freeze workload strata, hold out fresh release
lineages, and agree on the safety, work and latency gates. The script
implements this study's gates, including at least as many verified calls in
each paired burst and the 3 ms allowance. Report any different policy
explicitly. The displayed p95 values describe the supplied trace. Small
samples or repeated releases warrant a larger confirmation for deployment.
