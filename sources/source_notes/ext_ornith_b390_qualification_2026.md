# Ornith-1.5-35B-A3B on Arc B390

Source ID `ext_ornith_b390_qualification_2026`. Sybil Solutions, 2026-11-16.

## Thesis

On the tuned B390 recipe, the single-user tuning median was 53.0 tokens/s, the clean-build Lab measured 41.0 tokens/s, and four tuning streams produced 103 tokens/s in aggregate.

## Failure Modes

The Lab counted accepted tokens for 30 seconds after the first token. Neither the single-user median nor the aggregate establishes a per-user guarantee under mixed load.

## Passages reviewed

- [Tuning table and mixed-load limitation](https://github.com/sybil-solutions/local-ai-registry/blob/21aa72aaf7aeee148a358b349577f240dfae5a03/data/sources/ornith-b390-exl3/hillclimb-2026-11-16/README.md#results-intel-arc-b390-64-gb-lpddr5x-ac-power-performance-profile)
- [Lab run, evidence.speed](https://github.com/sybil-solutions/local-ai-registry/blob/21aa72aaf7aeee148a358b349577f240dfae5a03/data/sources/ornith-b390-exl3/evidence/lab-run.json)
- [Qualification report and prior Lab comparison](https://github.com/sybil-solutions/local-ai-registry/pull/453)

## Book Chapters Supported

- [Fast Generation Architectures](../../chapters/fast-generation-architectures.qmd#b390-decode-qualification)
