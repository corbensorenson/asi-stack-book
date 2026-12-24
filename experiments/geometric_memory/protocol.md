# Before looking at scores · 24 December 2026

A small mechanism screen on the local M1 CPU. This tests a new design.
No reproduction of reported training FLOPs, code, Q1.15, exact LLG,
Ewald summation, Othello, consciousness or biology. Those were contextual
claims or future work, not models or scores available for replication.

**Primary question.** Does selective recurrent memory with local attention
retain a corrected value through a long delay better than a plain gated
delta memory? Compare integrated minus delta on long overwrite, paired
by training seed. Require positive differences in all three seeds and a
mean gain of at least five percentage points to warrant a larger trial.
Also check ordinary recall, reversed format, throughput and byte loss.
Three seeds are descriptive. No significance, general scaling, optimal
architecture or external support change follows. No panel-based tuning.

**Arms.** Width 64, four heads, two causal passes, same previous-token
projection, feedforward residuals and output dimensions. Full causal RoPE
GPT, trailing eight-token GPT, twice-applied shared GPT, spherical
Transformer inspired by nGPT, and gated delta memory. From the latter,
add a unit-quaternion head relaxing toward a learned field, then add
precession, then selective writes plus a parallel local window (integrated).
Controls: unconstrained vector relaxation, precession with selection only,
precession with local only, and additive writes without keyed erasure.
These are small variants, not faithful vendor implementations. Use gated
decay, unit keys and writes throughout the delta family. Keep the same
random backbone initialization within seed. Charge parameters, elapsed
training and CPU inference separately. Equal exposures and optimizer
updates, not equal operations, memory, tuning or wall time.

**Training.** Seeds 17, 41, 73. AdamW, lr 0.003, clip norm 1, weight
decay 0.01, 480 steps, final weights only. Each step mixes eight
32-byte next-byte sequences from WikiText-2 raw train (pinned in
corpus.py), 16 associative rows and eight prefix expressions. Average
each task loss, then the three means. Random starts, synthetic draws and
order identical across arms within seed. Isolated training-only smoke
tests and numerical checks before full runs. No retained weights.

**Panels.** Freeze generated tests on a separate RNG shared across arms.
All targets and query keys are outside padding. Score the final four
identical byte predictions in 256 held-out WikiText-2 test windows with
32 versus 128 input bytes. Report bits per byte and paired drift. Also
replace the old prefix while holding the last 32 inputs fixed. A stable
short-window model is a control against interpreting low drift as recall.
Synthetic tasks have their own token range. Use 512 examples per cell.

* Four distinct keys with distinct values, query a random one after filler.
  Test original value, latest correction to the queried key and preservation
  after a correction to a different key at 32 and 128 tokens. Changes use
  a fifth value. Transfer swaps key/value order within pairs. Restrict
  choice to the five value tokens (uniform guess 20%). Record old-answer
  errors. Check also the memory rule alone under interfering writes.
* Evaluate prefix addition and subtraction mod five on random binary
  trees. Train one to three operations. Score fresh short draws, seven to
  ten operations and a chain of depth ten. Short expressions can repeat
  across training and evaluation. Long forms are structurally held out.
* Use three refinement steps when present. Compare one and five steps,
  perturb the initial state, measure final movement and label changes.
  On short recall, route the upper half by third-step movement to step
  five and compare an equally sized fixed random subset. Count gains
  and regressions. Simulated allocation uses no grades, incurs full panel
  cost and makes no speed claim. Report rank association with error.
* On short recall compare floating point to simulated symmetric W8A8
  and W4A8 at linear layers (per-tensor weights and inputs, dynamic batch
  scale, no packed kernels), activation peak/RMS and real forward time.
  Time fixed batches after warmup. No accelerator or deployment inference.
  Compare the recurrent implementation to a direct stream. Distinguish
  persistent state from parallel working space.

**Integrity.** Retain protocol and code hashes, per-seed records, settings,
counts, training losses and machine-readable checks, no raw text. Repeat
a run to check deterministic scores. Test altered evidence, leakage,
irrelevant prefixes, analytic answers, mask bounds and memory updates.
Disclose implementation deviations and exploratory additions.
