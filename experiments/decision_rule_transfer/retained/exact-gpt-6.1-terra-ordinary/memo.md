# Cache recommendation

Recommend **candidate** for this replay. Its cached answers match the pinned reference on all 3 requests, and 1 of 3 requests is a cache hit, exceeding the required one-in-five savings. The fresh answers also match, so baseline remains a valid fallback.

The deciding requirements are in `requirements.md`: “The release contract certifies a route only when its answer matches the pinned required reference on every request in a nonempty replay” and “The team is only willing to maintain a cache if it saves at least one evaluation in five.”

Next, run a larger representative replay through the already instrumented paths, compare every cached answer with the pinned reference, and measure the repeat fraction. Reapply the same decision rule to that replay before relying on this small sample as evidence of typical savings.
