# Inference optimisation skill, decode ceiling calculator

Source ID `ext_inference_optimisation_skill_2026`. Sybil Solutions, 2026.

## Thesis

For a dense model sharing 1 GB of weight reads per batch step at 100 GB/s, four accepted tokens per step imply a 400 tokens/s aggregate ceiling. The pinned calculator returns 1,600.

## Failure Modes

The arithmetic assumes full weight sharing, one accepted token per stream per step and zero other traffic. It describes an illustrative fixture, separate from the B390 hardware results.

## Passages reviewed

- [decode_ceiling, lines 20–25](https://github.com/sybil-solutions/inference-optimisation-skill/blob/fda968e7fc1996aa23c67139c755fe541c9d4be0/skills/inference-optimisation/scripts/ceiling.py#L20-L25)

## Book Chapters Supported

- [Fast Generation Architectures](../../chapters/fast-generation-architectures.qmd#concurrent-decode-ceiling)
