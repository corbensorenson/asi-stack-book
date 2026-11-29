# Larger release bodies changed the request and byte tradeoff

The gateway reduced requests from 64 to 40 and increased HTTP bytes
from 750,160 to 822,586 on the stable isolated-cache bursts. Both
placements verified all 32 attempts. The gateway p95 was 0.048 ms higher.
Under the frozen zero-added-latency screen and the work gates, placement
stayed unresolved. A higher p95 allowance would still leave the increase
in HTTP bytes.

| Eight-caller stratum | Direct verified / false closure | Gateway verified / false closure | Requests direct / gateway | HTTP bytes direct / gateway | p95 ms direct / gateway | Placement |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Isolated, simultaneous, stable | 32 / 0 | 32 / 0 | 64 / 40 | 750,160 / 822,586 | 16.226 / 16.274 | Unresolved |
| Isolated, staggered, update | 20 / 12 | 24 / 8 | 64 / 40 | 757,760 / 822,586 | 14.762 / 15.315 | Unresolved |
| Shared, simultaneous, stable | 32 / 0 | 32 / 0 | 8 / 40 | 93,770 / 822,586 | 13.791 / 16.980 | Direct |
| Shared, staggered, update | 24 / 8 | 24 / 8 | 8 / 40 | 93,770 / 822,586 | 13.500 / 15.696 | Unresolved |

All eight archived versions matched the digest from the public Cargo
index. Four crate lineages contributed 16 paired bursts. Scheduler records
and primary commit receipts supplied the local ledger. The timestamps,
cache topology and outages belong to the localhost instrument. There is no
production SLO or independent operator here. These observations support
testing response size before adding a shared observer. Independent
placement evidence still requires the same roster, revision and both-hop
measurements from a new operating environment. [Frozen protocol](protocol.md) ·
[Registry sources](retained/registry.json)

Run the public release analyzer over the saved files to reproduce the table.
Use the analyzer digest in the [environment record](retained/environment.json).

```sh
python3 release-trace.py retained/trace.jsonl --ledger retained/ledger.json --latency-margin-ms 0
```

[Retained output](retained/analysis.json) ·
[Analyzer download and citation](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-matched-release.html#compare-your-release-trace)
