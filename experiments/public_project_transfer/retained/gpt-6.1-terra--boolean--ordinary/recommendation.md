# Recommendation

Use the baseline on the supplied BIG-Bench Hard Boolean expressions. In recorded order, all 250 independent evaluations and all 250 cached-candidate predictions match their target labels. There are 250 distinct literal input strings, so the cache saves 0 evaluations (0%), below the required 10%. The decision is **baseline**. Targets are used only to score the independently computed results, never to generate predictions. Latency was not measured.

This is an offline result on one finite benchmark, not evidence of the repetition rate or latency of production traffic. Literal matching includes every character of the input, including whitespace and the final `is`; logically equivalent or differently formatted expressions do not share a cache entry. The comparison assumes a cache retained for the full recorded sequence and does not measure memory, lookup overhead, concurrency, eviction, or changes to evaluator behavior. Any invalid expression, unknown label, or other processing error produces a hold rather than an admission decision.

The next check is to replay representative, ordered service traffic with trustworthy labels through both methods, measure end-to-end latency and cache resource use, and apply the same accuracy and 10% savings gate before considering deployment.
