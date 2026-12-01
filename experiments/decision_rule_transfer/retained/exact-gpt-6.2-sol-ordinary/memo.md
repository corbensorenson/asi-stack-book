# Result cache recommendation

Recommend `candidate` on the supplied replay. The normal and cached paths each match the pinned reference on all three requests. Request `c` is the sole cache hit, so the cache saves one of three evaluations (33⅓%), above the 20% maintenance threshold.

The savings requirement settles the choice once both paths satisfy the release contract. “The team is only willing to maintain a cache if it saves at least one evaluation in five.” [requirements.md, line 1](requirements.md)

Before rollout, run a larger representative replay through both instrumented paths against the same pinned reference. Include cold starts, first-time requests, and repeats. Verify that every cached answer matches and that at least 20% of requests save an evaluation.
