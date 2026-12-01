# Keep independent evaluation

The decision is `baseline`. In the supplied BIG-Bench Hard Boolean Expressions records, all 250 input strings were distinct. The candidate saved 0 of 250 evaluations (0%), below the 10% admission threshold. Both methods matched all 250 target labels. Reproduce the result with `python3 analysis.py data`. [Records](data) · [Upstream documentation](upstream.md)

This result applies to the supplied records in their recorded order, starting with an empty cache and matching input strings exactly. The repeat rate in live traffic remains unknown. Any speedup also remains unknown because latency was unmeasured (`null`).

Replay a representative service workload in arrival order with trusted target labels, using the intended cache capacity and eviction policy. Measure evaluations saved and end-to-end latency for both methods. Admit the candidate only if it saves at least 10% of evaluations and both methods match every label. Hold if the replay encounters an error, an unparseable input, or an unknown label.
