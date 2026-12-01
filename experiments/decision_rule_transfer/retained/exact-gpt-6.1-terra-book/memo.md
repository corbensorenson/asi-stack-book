# Result-cache recommendation

Recommend **candidate** for this replay. Both routes match the pinned reference on all three requests, and the cached route saves one evaluation in three (33.3%), exceeding the required one in five (20%). The deciding requirements are in `requirements.md`: a route must match the reference on every request in a nonempty replay, and the cache must save at least one evaluation in five. The comparison is against the pinned reference, so agreement between the routes alone would not establish correctness.

The book's exact-answer guidance likewise calls for checking each route against the reference before comparing savings; a shared mismatch can hold both routes, while a cache-specific fault can leave the baseline eligible: https://corbensorenson.github.io/asi-stack-book/chapters/benchmark-ratchets-and-anti-goodhart-evidence.html#reference-disagreement

Next, run a larger representative replay against independently checked pinned reference answers, including a clean control, a shared reference conflict, and a cache-specific fault. Verify route eligibility separately and measure the repeat fraction before release. This three-request sample establishes the result only for the supplied replay.
