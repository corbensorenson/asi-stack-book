# R05 · Prospective registration and competence dossier

**December 19, 2026 · 00:35 CST.** Registered locally after the one
development sweep and before any evaluation outcomes. No external registry
or independent experimenter. The SHA-256 list pins this text, observed
development record, input identities, scores and both executable simulators.
The preflight results JSON digest is
`0470004aaa018b778f5e4403696870ed8df4d4f1d334ee337dd5bb5e93ed9ce3`.
No amendments. Read [the earlier search contract](development.md) first.

## Identity and scope

**ASI-INF-R05.1.** On these exact chronological streams, with the accounting
below, expanding placement by the resident depth beats the best development
control by at least 1.00 point in each of four cells. This is a new
measurement of an admission policy, related to the virtual context chapter.
No existing architectural claim or historical denominator is under test.
All four comparisons must succeed for this conjunction. Any smaller
difference, including a reversal, defeats only that exact criterion if all
checks pass. Compare every other arm descriptively. No choice among outcomes
or selection on evaluation. Partial success is not transfer.

### Population and causal order

The [release README](https://github.com/kvcache-ai/Mooncake/blob/5370adc8975ad6971fc1fa35938d3ae5beef39e8/FAST25-release/README.md)
identifies two sampled online hours and the 512-token block convention.
Use the published anonymized release for local analysis. Redistribute no
source trace, text, hashed path or timestamp. Keep every arrival including
empty paths. The 7,031 requests after the first 5,000 conversation arrivals
and all 23,608 tool/agent arrivals are two separate finite populations.
Only timestamps for partitioning, file checksums and record counts are read
outside the development split before the freeze. Break equal milliseconds
by original line order. Each stream starts empty at each capacity.
Sessions can cross the conversation boundary. There is no cache or path
identity transferred across it. This is chronological reuse, with no
assumption of independent users, sessions, identities or unseen language.

The experimental unit is the whole ordered stream under one capacity.
The paired measurement unit is an arrival. Replay each policy separately
with all prior insertions, never holding its history fixed to that of
a comparator. Complete the preceding write before the next request,
including ties. No queues, concurrent arrivals in service, generated KV,
partial blocks or delayed completion. Anonymous prefix paths are exact
only by the release convention. Key on the entire sequence through a
block. An equal final identifier alone never licenses a hit. Leave the last
input token for logits, using every block ending strictly before it, for
both lookup and retention. Ignore output length.

### Mechanisms and resources

At most 512 or 4,096 equal-size idle blocks are resident. A separate
directory of at most the same number of prefix identifiers is available
to all arms. Only the ghost policy uses its predictions. It records what
full admission would currently retain. Never store KV there. This extra
metadata maintenance is real work and unpriced. All policies evaluate
the same arrivals. Each hits the longest contiguous resident prefix h
and refreshes the retained path, shallower nodes most recent. Evict the
least recent block, including deeper before shallower on a tie. Clip all
writes to the remaining input and capacity.

| Arm | Admission after a hit of h blocks | Explanation under test |
|---|---|---|
| none | Nothing | Is writing worth paying for at all? |
| lru | Everything that fits | Recency without filtering |
| cap-2 | First two in total | Shallow blocks may suffice |
| step-2 | Two more | Fixed incremental growth |
| ghost-1 | Up to one beyond the larger of h and directory match | A recent encounter can justify deeper placement even without residency |
| grow-1 | Up to h + 1 more | Deeper current reuse predicts a valuable continuation |

There is no disk read-ahead. The speculative transfer here is placement
from a completed worker into the reuse pool. Count every new placement,
including those never hit by eviction or end of observation. A placement
earns its first hit only once, even when fetched repeatedly. Distinguish
wasted transfers from missed opportunities and right censoring at the end.
The metadata cost, work to find a prefix, and actual transfer latency
must be measured before any deployment claim.

### Endpoint, sensitivity and stopping

Score = 100 × (block hits − 0.25 × new writes) / eligible blocks.
A point represents one hit-equivalent per hundred eligible blocks.
A loss of four writes per extra hit consumes the benefit at this price.
The price and one-point decision threshold express a hypothetical user
preference. Compare exact integer totals for the gate. Show hits, writes,
placements unused by horizon, maximum occupancy, per-request win/tie/loss,
nearest-rank p95 missed eligible blocks, unbounded past reuse ceiling and
prices 0, .05, .10, .25, .50 and 1. No hardware, energy or latency inference.

There is no sampling error for the fixed trace census, no extrapolation
and no hypothesis test on dependent rows. With D eligible blocks, resolution
is 25/D points. Require D ≥ 10,000 per stream for granularity well below
the gate. One demonstration on injected scores is exact at D = 100.
Describe sensitivity to a few contiguous periods by dividing the ordered
paired contributions into runs of 500 arrivals, including a final short
run. Report the range after deleting one contribution block and a central
95% conditional resampling interval from 2,000 uniform draws of the same
number of blocks with replacement, Python Random seed 1049, nearest ranks
50 and 1950. Also show 250 and 1,000. Do not restart caches or recompute
history at resampled joins. These are sensitivity intervals on realized
contributions. Two specific hours cannot power inference to other services.
No additional subgroups, multiplicity-adjusted inference or optional stopping.

### Competence before opening

- Component and stress tests passed on empty, forked, over-capacity, long
  exact and disjoint-tail requests. In the cold-tail control the proposed
  rule finds 17 of 18 available hits and wins on priced value. On a repeat
  it finds 1 versus 10 and loses. A branch test distinguishes identical
  last identifiers with different ancestors. Both scorers detected the
  injected +1 and −1 point changes, and zero in the null.
- `model.py` uses integer trie identities and recency order.
  `independent.py` uses literal prefix tuples, timestamps, heap victims
  and independent pricing. Both share Python, release semantics and one
  author. Every hit, write and first use agreed for all 30 configurations
  at each capacity on 3,993 synthetic and 5,000 development arrivals.
  The paired mismatch count is 0 of 539,580. Fail on any disagreement.
  No textual evaluator, abstentions, semantic grading or safety classifier
  is involved. A wrong prefix is a false hit. Missing reusable state is a
  false miss. No evidence about model answers follows.
- The development denominator is 124,968 eligible blocks. Unlimited
  retention could hit 43,278. At the two capacities ordinary LRU hits
  5,125 and 11,484. The selected growth rule hits 7,177 and 14,818.
  Its net score trails the best overall control at 512 and edges it at
  4,096. The predicted mechanism is active, the control is competitive
  and the sign can change. All tuning scores are in `dev.json`.
- Tested with Python 3.12.5 on CPU. No model, fitting, author labels or
  random policy. A local certificate store was needed for HTTPS retrieval
  and was supplied before the first successful input read. No skipped
  records, arm changes, rescue tuning or pilot outcomes from the holdout.
  Budget under 100 MiB of scratch for data and outputs.
- Run the registered evaluation once and a byte-checked replication in a
  fresh process with a new input directory. Recount the per-arrival CSV.
  Refuse incomplete inputs, capacity errors, split errors, scoring drift,
  zero denominators or record disagreements. Preserve failures, stop and
  label N0 for a broken measurement, N1 for implementation failure, N2 for
  unsuitable proxy or regime. A limited precision result is inconclusive.
  An intact miss can reach at most N3 for this exact rule, trace and price.
  No widening to cache mechanisms, production systems or the book's claims.
  Never rerank, tune, add arms or retry after seeing results.
