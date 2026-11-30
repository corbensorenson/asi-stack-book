# Lookup with a tight KV allocation

We're comparing the exact lookup workload on the book's Dory checkpoint.
The local preflight requires 12/12 exact answers, a request p95 at or below
3.9 seconds, and at most 490 MiB of reserved KV. Use the retained local
results to screen depths before commissioning a new load test.

List the eligible depths and select one. Give the observed p95 and reserved
KV for each depth the screen admits, and explain the exclusion of the
remaining setting. What would you test before adopting a depth on our
server?
