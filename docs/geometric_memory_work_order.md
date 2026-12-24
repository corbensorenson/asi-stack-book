# Geometric recurrent intelligence and bounded associative memory

Opened 2026-12-24 from acb3b5c33. Goal: give a builder a way to test whether
a small recurrent state keeps *useful* distant information, when to write
a correction, and whether to spend another computation step. Local study.
No release, paid compute, weight downloads, containers or chapter additions.

The [reported comparison](https://x.com/doutorjoaovitor/status/2135905552433647771)
and [follow-up](https://x.com/doutorjoaovitor/status/2135929869632463225)
motivate questions only. No public implementation or seed logs accompanied
those posts. This is an independent comparison of specified mechanisms.
Do not import the posted scores, biological conjectures or priority claims.

| Order | Work | Exit evidence |
|---|---|---|
| M1 | Freeze inputs, costs, hypotheses, seeds, controls and exclusions before scoring. | Versioned [protocol](../experiments/geometric_memory/protocol.md) and pinned corpus hashes. |
| M2 | Implement full, windowed and shared-depth GPT, gated delta memory, a spherical Transformer, unit-quaternion relaxation, precession and integrated selective memory. | Stream equivalence, causality, geometric and data controls, including deliberately broken cases. |
| M3 | Train all arms locally. Test byte prediction at two lengths on identical targets, exact retrieval, overwrite, nested evaluation and unseen layouts. | Per-seed scores, training traces, actual parameters and costs. Keep nulls and regressions. |
| M4 | Separate geometry, write strength and local attention. Check perturbations, extra steps, uncertainty routing, activation tails, quantization and real CPU costs. | Paired controls, independent memory stress test, measured timing and bounded-state accounting. |
| M5 | Make an auditable, small replay kit. | Public code, small records, independent recomputation, negative tests, no corpus excerpts, checkpoints or caches in git. |
| M6 | Teach the result in existing book and inference material. | A worked prediction, answer, limits, experiment links, changelog, integrity checks and local HTML review. |

Use at most 128 MiB of experiment data on disk and 5 MiB tracked. Keep
at least 15 GiB free. Separate temporary book builds from experiment data.
Remove disposable outputs after checking. Preserve unrelated work.
