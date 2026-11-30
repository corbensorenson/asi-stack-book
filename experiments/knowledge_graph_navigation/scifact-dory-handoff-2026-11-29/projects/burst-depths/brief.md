# A depth choice on a queued service

These are our own pilot results from identical target traffic on a fixed
checkpoint and one matched service setup. The team set three gates before
running the pilot: at least 98 correct per 100, queue-inclusive p95 no higher
than 175 ms, and peak memory no higher than 3.0 GiB.

| Shared-block visits | Correct per 100 | Queue-inclusive p95 | Peak memory |
| --- | --- | --- | --- |
| 1 | 96 | 95 ms | 1.6 GiB |
| 2 | 98 | 170 ms | 2.2 GiB |
| 4 | 99 | 145 ms | 2.9 GiB |

Which depth does the book's Dory selection rule pick for this workload?
Explain why the four-loop result's better p95 does or does not change the
answer. Give the first validation you would run before rolling out the
pilot's choice to a different traffic mix. Keep our measurements distinct
from the book's results.
