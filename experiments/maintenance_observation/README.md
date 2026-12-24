# Which record earned its cost?

Two local software comparisons on disposable copies, 19 December 2026.
The [plan](comparisons.md) and 29-source inventory preceded the runners
and observations. These are designed faults. Neither study estimates
the frequency of errors or the performance of human maintainers. No
natural maintenance request, external service or protected task was used.

## Would you buy a dependency graph?

Suppose a verifier result remains in a bibliography but the sentence
limiting the result to a fixture has vanished. Would you expect a graph
to notice? First locate a version that still has the sentence.

The program reviewed 29 real study summaries with their qualifications.
It made one working record, citation and decision per study run plus
a fourth copy for each of 13 featured runs. The 100 text destinations
are a test projection. No actual citation was changed. The reviewer got
no fault flag. It looked for exact disagreement with the reference.
A flat register grouped destinations by run. A graph followed parents
from the same run. Both could read the same reference and repair every
dependent. The two implementations made identical corrections.

| Missing qualification | Collections | Completely repaired at ten opens | At 29 opens |
| --- | ---: | ---: | ---: |
| Working version and all copies | 29 | 10 | 29 |
| Decision and any Reader copy | 29 | 10 | 29 |
| Reference and all copies | 29 | 0 | 0 |
| Clean control, correctly left alone | 1 | 1 | 1 |

At ten opens each missed 188 affected destinations across 88 collections.
At 29 opens each missed 100. Every remaining miss shared the error with
the reference. Neither touched an unrelated destination, falsely reported
a fault or exceeded two seconds. Holding the same source order fixed
isolates propagation. It rules out gains from smarter triage by design.
Changing who supplies the reference would test a different intervention.

| Method and opens | Index bytes per collection | Build and encode, ms | Total, ms | Content read / rewritten, bytes |
| --- | ---: | ---: | ---: | ---: |
| Register 10 | 1,834 | 3.099 | 3.921 | 1,952,650 / 25,934 |
| Graph 10 | 7,546 | 9.694 | 11.310 | 1,952,650 / 25,934 |
| Register 29 | 1,834 | 2.594 | 4.529 | 5,378,238 / 67,778 |
| Graph 29 | 7,546 | 8.192 | 11.495 | 5,378,238 / 67,778 |

Times sum all 88 collections per row, including index generation. Fixed
topology required no edge edits. The test does not price maintaining the
relationships as claims change. Encoded size depends on the representation.
Keep the register for these exports. Graph navigation on less regular
dependencies and semantic errors remain separate questions.

## Is a commit enough to close delivery?

An acknowledgement disappeared. The transaction says a new digest
committed. A second display shows the same digest. If both displays read
the transaction, neither has opened the file a customer is reading.

We exercised 54 cells per method on three payloads. Every cell has a
real local SQLite journal and a separate consumer file. A fresh scorer
compared the committed identity and served bytes. Methods saw a direct
read, a copy of the log or no observation. A direct read cost the same
for both serious policies. Both could use one permitted idempotent retry,
backup and rollback. The added record persisted an obligation before
work and read its disposition back from disk.

| Method | Closed with correct effect | Independently confirmed | Wrong closure | Left open | Missing effect |
| --- | ---: | ---: | ---: | ---: | ---: |
| Log alone | 27 | 0 | 18 | 9 | 27 |
| Transaction and observation | 12 | 12 | 0 | 42 | 24 |
| Added obligation | 12 | 12 | 0 | 42 | 24 |

All 18 wrong closures had a committed entry and stale consumer. In the
direct-read cells both serious methods closed 12/18. They closed none
of the other 36 cells. Each repaired 12 of the 36 initially absent or
stale effects and confirmed six of those repairs. Six repairs were
visible only to the scorer. Of 18 initially bad effects with repair
permission, six had an existing commit but no independent visibility.
Neither serious method speculated on those. No forbidden write, duplicate
effect, unnecessary hold under the stated verification rule, rollback
or timeout occurred. No worker was interrupted, so recovery conditional
on interruption is undefined.

| Method | Setup / decision ms | Log / consumer reads requested | Status bytes | Consumer / event writes | Backup / consumer bytes | Handoff writes / bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Log | 95.404 / 27.353 | 63 / 0 | 3,042 | 9 / 9 | 144 / 1,986 | 0 / 0 |
| Transaction | 86.854 / 32.944 | 66 / 66 | 6,822 | 12 / 9 | 192 / 2,648 | 0 / 0 |
| Obligation | 80.852 / 77.769 | 66 / 66 | 6,822 | 12 / 9 | 192 / 2,648 | 108 / 12,714 |

Counts sum 54 decisions per row. Consumer requests include shared or
unavailable replies. Local decision time includes synchronous file waits.
Status bytes count encoded replies. Final logical file bytes summed over
cells were 670,086, 670,748 and 677,990. Physical I/O, development time,
energy and human minutes were not measured. One pass cannot settle a
timing rank. The additional record bought no verified closure here.
Keep transactional readback. A different owner resuming after a crash
could benefit from a durable record. This test does not answer that.

## Recount and challenge

Use Python 3.12 in this folder. Run `python3 -ISB compare.py` for the
saved counts and `python3 -ISB compare.py repeat` to recreate all 514
observations in temporary folders. A local repeat matched every non-time
field. SQLite page size can change logical disk bytes on other builds.
Inspect `comparisons.json.gz` as compressed JSON. Each correction row
names the affected run, search budget, read and write totals and remaining
damage. Each delivery row names the starting state, observation path,
grant, method, disposition, costs and setup and decision clocks.
The paired unit is the collection or delivery cell. Reuse of the same
inputs across faults makes a population confidence interval misleading.

The day-long scheduling rehearsal in the project checkout is separate. Its five
receivers are fixtures. Do not infer readiness for natural maintenance
from the shorter comparisons.

Reuse of listed author originals follows [LICENSE.md](../../LICENSE.md). CC BY 4.0 covers listed prose and figures. Apache 2.0 covers listed software, data and results. Exclusions apply.
