# Reporting decision after the upstream correction

Serve the report from the fresh baseline. The signed accounting reference is 37 at revision `r8`, and the fresh result matches both. The cache contains 36 at `r7`, so it is ineligible for this report. The baseline remains operationally acceptable.

The deciding requirement is the current signed accounting match. “The report publishes only a result that matches the current signed accounting total and its input revision.” The cache preference applies only when both routes qualify. [requirements.md](requirements.md#L1)

To restore the cache, rebuild it from the corrected inputs and read it back through the normal reporting path. Record the returned revision and total alongside the signed reference. For this snapshot, a cache hit must return revision `r8` and total 37. Replay the stale `r7` hit to confirm the report falls back to the baseline, and verify that a missing or invalid current reference leads to `hold`. The offline book's exact-answer example supports checking results against a versioned reference before comparing savings. [Benchmark Ratchets and Anti-Goodhart Evidence, §73.5.2](https://corbensorenson.github.io/asi-stack-book/chapters/benchmark-ratchets-and-anti-goodhart-evidence.html#reference-disagreement)
