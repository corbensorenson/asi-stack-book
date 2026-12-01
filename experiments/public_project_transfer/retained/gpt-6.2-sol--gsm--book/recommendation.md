# GSM8K 6B accuracy recommendation

Use the 6B verification outputs for accuracy on this file. All 1,319 questions had valid `is_correct` booleans for both variants. Fine-tuning answered 286 correctly (21.68%), and verification answered 515 correctly (39.04%). Verification gained 229 correct answers, or 17.36 percentage points, clearing the five-point threshold. [Supplied records](data)

The decision covers the archived GSM8K outputs. The upstream documentation reports calculator failures in roughly 1% of the archived model samples. Serving cost is unknown because the supplied records contain no serving measurements. [Upstream documentation](upstream.md)

Before changing production serving, run both variants on the same fresh, representative questions with the current calculator and the same hardware and request load. Recheck paired exact-answer accuracy against the five-point threshold, and measure cost per correct answer and queue-inclusive p95 latency. Include verification, discarded samples, and retries in the cost. [Supplied book excerpt](book/source-4.txt)
