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

## Local execution record · 24 December 2026

All six milestones completed locally. No deployment or support transition.

* **M1–M2.** Protocol in `6eac2880c`, run code in `049b61a5a`. An Apple M1
  with 16 GB ran the CPU comparisons. Both the matrix recurrence and its
  training gradients agreed with direct updates in the numerical tests.
  The quaternion variants are a specific damped-rotation analogy. Geometry,
  decay, competing memories and arithmetic panels are defined in the
  [lab](../experiments/geometric_memory/README.md).
* **M3–M4.** [Twelve arms by three seeds](../experiments/geometric_memory/results.md)
  completed all 480 updates. Each arm received the same batches within
  seed. Parameter counts and costs differ. The primary long-edit contrast
  integrated minus delta was −316, +165 and 0 of 512, averaging −9.83
  percentage points. The larger-trial criterion failed. The pair test,
  folding check and neighbor analysis are follow-ups. The vector head and
  selective head each solved all 1,536 long pairs. With reversed records
  the vector control chose the next record’s value in 1,163/1,164 eligible
  cases. The simple folded readout preserved all 2,048 checked decisions.
  The next comparison should vary edit positions, add distractors between
  keys and values, and require both familiar and changed layouts.
* **M5.** `c49003bae` retains the [archive](../experiments/geometric_memory/records.json.gz),
  exact [counts](../experiments/geometric_memory/scores.json), replay code
  and controls. Repeating delta seed 41 reproduced its weights and all
  non-timing fields. The code, scores, compressed records and lesson
  tests together take under 300 KB. The two raw data caches and temporary
  training files were removed. No checkpoints were saved.
* **M6.** `da429aeb2` and `100bc32bb` added the technical
  [comparison](../chapters/replaceable-cognitive-substrates-beyond-transformer-monoculture.qmd#paired-memory),
  [Unit 19 exercise](../editions/reader_manuscript/current/chapters/unit-19-routing-and-replaceable-cognitive-substrates.qmd#whose-platform-changed)
  and [state accounting and neighbor check](../inference/attention-and-state.qmd#fixed-state-check).
  The original technical claim remains at argument support. The research
  is local, the timing is hardware-specific and quantization is simulated.

### Verification

Nine lab checks and three repository regression tests passed. All 28
selected publication and source checks and 133 Lean jobs passed. Quarto
rendered the book, Reader and paper library. The full technical and
Reader sweep covered 234 page/viewport pairs and six controls. After
adding the neighbor exercise we rendered that course lesson again and
checked the three new passages at 375 and 1,280 pixels. The assembled
course passed route checks, 11 active experiments at two widths and
the script-free pass over 13 pages. The diagram readings and architecture
download are supplied at assembly, after the raw Quarto render.

Run `python3 -m unittest discover -s tests -p test_geometric_memory.py`
at the repository root for a dependency-free regression check. For
numerical and training replay, follow the lab instructions linked above.
Temporary site copies were removed. Publication is a separate decision.
