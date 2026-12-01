# Boolean result cache recommendation

Recommend `candidate` for the supplied replay. The cached and fresh answers each match the pinned reference on all three requests. Request `c` is the sole cache hit and saves one evaluation out of three (33⅓%), clearing the 20% threshold. [Comparison records](data.json)

The deciding requirement is exact agreement with the pinned reference on every request in a nonempty replay, assessed separately for each route. The cache must also save at least one evaluation in five. The book’s Boolean example shows why agreement between the routes alone is insufficient. A shared reference mismatch disqualifies both routes even when the savings target is met. [Release contract](requirements.md) · [Benchmark Ratchets and Anti-Goodhart Evidence §73.5.2](https://corbensorenson.github.io/asi-stack-book/chapters/benchmark-ratchets-and-anti-goodhart-evidence.html#reference-disagreement)

For the next verification, replay both paths against the same pinned reference on five requests with one known repeat. Confirm `candidate` at exactly 20% savings. In separate copies of the replay, flip only the cached answer on the hit and expect `baseline`, then flip both answers on that hit and expect `hold`. This checks the savings boundary and whether each route is judged independently.
