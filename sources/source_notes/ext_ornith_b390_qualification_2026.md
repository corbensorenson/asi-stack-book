# Ornith-1.5-35B-A3B on Arc B390

| Field | Value |
|---|---|
| Source ID | `ext_ornith_b390_qualification_2026` |
| Publication | Sybil Solutions, 2026-11-16. |
| Passage checked on December 13, 2026 | See the pinned files under Evidence. |

## Thesis

On the tuned B390 recipe, the single-user tuning median was 53.0 tokens/s, the clean-build Lab measured 41.0 tokens/s, and four tuning streams produced 103 tokens/s in aggregate.

## Mechanisms

Divide accepted tokens by elapsed time over a specified window. For concurrent streams, sum the accepted tokens over the same clock interval before reporting aggregate throughput.

## Evidence

The tuning table reports the one-user median over eight runs. The Lab record uses a different build and measurement window. Neither reports how the four-stream total was distributed across users.

- [Tuning table and mixed-load limitation](https://github.com/sybil-solutions/local-ai-registry/blob/21aa72aaf7aeee148a358b349577f240dfae5a03/data/sources/ornith-b390-exl3/hillclimb-2026-11-16/README.md#results-intel-arc-b390-64-gb-lpddr5x-ac-power-performance-profile)
- [Lab run, evidence.speed](https://github.com/sybil-solutions/local-ai-registry/blob/21aa72aaf7aeee148a358b349577f240dfae5a03/data/sources/ornith-b390-exl3/evidence/lab-run.json)
- [Qualification report and prior Lab comparison](https://github.com/sybil-solutions/local-ai-registry/pull/453)

## Failure Modes

The Lab counted accepted tokens for 30 seconds after the first token. Neither the single-user median nor the aggregate establishes a per-user guarantee under mixed load.

## Book Chapters Supported

- [Fast Generation Architectures](../../chapters/fast-generation-architectures.qmd#b390-decode-qualification)

## Claims To Add Or Update

Keep tuning, clean-build qualification and concurrent throughput on separate rows. A change between the first two cannot be attributed to the build alone.

## Open Questions

Under a fixed request mix and clock, does the slowest stream still meet its latency target when the aggregate rises?
