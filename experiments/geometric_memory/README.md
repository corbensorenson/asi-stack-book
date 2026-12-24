# Which key changed?

**Decision.** Keep the simple gated memory in the next comparison. The
integrated model missed the [frozen criterion](protocol.md). On delayed
edits its counts against plain delta were 196 vs 512, 512 vs 347, and
512 vs 512. That is −9.83 percentage points on average. A ceiling in
two runs makes a strict improvement impossible on this panel. Any harder
test needs a new protocol.

[All tables](results.md) · [Per-seed counts and costs](scores.json) ·
[Work order](../../docs/geometric_memory_work_order.md) ·
[Technical lesson](../../chapters/replaceable-cognitive-substrates-beyond-transformer-monoculture.qmd#paired-memory)

## Try to fool the benchmark

Record A → 2 and B → 4. Then change A → 5. Ask for A. Would a machine
that returned the newest number deserve full credit? Change the edit to
B → 5 without changing anything else, then ask for A again.

**Answer.** The pair requires 5 and 2. Copying the last number scores
512/512 on the original edit panel and 0/512 on this stricter paired
check. See the executable control in [test_audit.py](test_audit.py).
Pair scoring was added after protocol freeze. The primary decision
still uses edit accuracy alone. Each pair changes only token nine.
Four initial records have unique keys and values, and every correction
uses the previously absent value. This cue and a fixed record order
limit what a success means. Repeated keys, reuse of old values and
additional edit positions would make stronger fresh tests.

## What the comparison teaches

* **Retention and format transfer diverge.** Vector relaxation and the
  selective quaternion head solved all 1,536 long pairs each. In a
  separate transfer test we reversed each record in the original
  no-edit sequences. Inputs keep their filler, question and label.
  Vector accuracy fell from 1,536 to 36 correct, selective from 1,536
  to 48. The test supplies no format instruction. It probes immediate
  transfer, leaving performance after adaptation open.
  [Where did the wrong answers come from?](neighbor.py) In 388 cases
  a different value immediately follows the queried key. Across seeds
  the vector control chose it 1,163/1,164 times, the selective head
  1,164/1,164. All correct choices came from the other 124 cases per
  seed. This post hoc count fits a positional shortcut. It cannot
  identify an internal circuit.
* **A loop can disappear.** The vector control uses the same affine
  field throughout. Three steps reduce to one affine operator composed
  with the readout. In [a post hoc check](folded.json) we retrained seed
  17 to the identical weight digest. Across four 128-token panels all
  2,048 choices survived folding, with maximum absolute final-position
  logit difference below 0.000006. Keep this control when testing
  whether a nonlinear loop earns its inference cost.
* **Contraction can coexist with failure.** Adding local attention to
  the precessing head without the selective gate yielded seven correct
  long pairs across seeds. On short lookup the same arm drew all 1,536
  perturbed states closer yet got only 325 answers right. This is one
  directed perturbation, not a Lyapunov exponent. The initial field is
  fixed. An antipodal state can even sit still at the wrong pole.
* **Stable byte prediction is ambiguous.** Window and vector average
  about 3.12 bits per byte at both lengths. One solved zero long pairs
  and the other solved all of them. We scored the same four target bytes
  at the end of each of 256 raw test windows. Windows can overlap.
  The swap column replaces earlier bytes by those of another example.
  These are short diagnostic slices, not corpus-wide perplexities.
* **No convincing arithmetic transfer.** All models were weak even
  on short expressions (21.5–30.5%). Deep performance near 20% gives
  no evidence that any arm learned the underlying algorithm. Improve
  acquisition before attributing failure solely to extra depth.

## Mechanisms and accounting

Two causal blocks use width 64, four 16-wide heads, pre-layer normalization,
a preceding-token linear projection, residual feedforwards of width 128
and one 288-way head. Loss and scoring restrict candidates to bytes or
five symbolic values as appropriate. The model is told the task family
at scoring. Within seeds all arms see the same minibatches. Shared prefixes
of initialization agree where constructors agree. These are jointly
trained models. A changed component can alter the entire training path.

| Arm | Change |
|---|---|
| gpt, window, loop | Rotary attention, then an eight-position variant or the full block reused twice. The mask is dense in this implementation. |
| sphere | Full attention with fixed-radius queries, keys and residual vectors. Inspired by [nGPT](https://arxiv.org/abs/2410.01131). It omits the full paper’s weight constraints. |
| delta, add | [Gated delta](https://arxiv.org/abs/2412.06464) with normalized query and key, learned decay and write strength. Add removes the old-value subtraction. Values are unconstrained. |
| vector | Delta with ordinary relaxation towards a learned affine field. |
| relax | Delta with unit quaternions. Use the imaginary part of the relative quaternion as a tangent direction, step by 0.45 and renormalize. |
| spin | Add half the cross product of the third coordinate axis with that direction. This is a damped rotation analogy on the unit three-sphere. |
| select | Spin with a straight-through gate. Multiply the learned write by 0.05 when its strength is below 0.5. The implementation still computes every write. |
| local | Spin with an eight-position attention branch sharing projections. Combine by addition divided by the square root of two. |
| integrated | Both selection and local attention in the same spin arm. |

The last four arms form a two-by-two comparison. Their long pair totals
are 1,327, 1,536, 7 and 1,062 respectively. Selectivity improved this
outcome in both settings. Combining the branches gave up 474 pairs
relative to selection alone. This comparison is descriptive. The
vector control ties the best score with fewer operations. All geometry
arms constrain the last representation by construction. Smaller peaks
there cannot establish a whole-network quantization advantage.

The [implementation](models.py) uses a lower triangular solve over the
whole training or evaluation block. For a direct stream, each of two
layers holds four 16 by 16 float32 memory matrices (8 KiB total). A rolling
eight-position attention cache costs another 8 KiB for two layers. Full
attention at length 128 would use 128 KiB. Add one previous embedding,
position bookkeeping, parameters and workspace. The dense local mask
and full solve do not realize that incremental memory bound. Only the
block evaluation is timed. The stream equivalence tests check the actual
memory update, including its gradients, and the two-layer outputs.

## Stability, cost and write controls

On short lookup, the kick adds 0.1 times a cyclic coordinate shift of
the starting state, followed by projection in the geometric arms.
Measure the ratio of final to initial Euclidean separation at step three.
Rank the mean squared last-step change against binary error. Null rho
means no varying errors or tension. The adaptive comparison continues
the upper half of that ranking or a predetermined random half to step
five. Ranking uses the batch, so this is an offline routing simulation.
We retain decisions and route masks. Rank correlations, forward times,
peak ratios and perturbation distances are training-run summaries that
require recomputation for independent verification.

Simulated quantization rounds symmetric per-tensor weights and batch
inputs to each linear layer, then evaluates in float. Biases, embeddings,
normalization, attention, rotor arithmetic and accumulators remain float.
Each batch has 32 rows. Only short lookup was quantized. The M1 CPU
timings use 15 forward passes after three warmups per shape, one torch
thread per run, with three seeds run concurrently and some overlapping
verification work. Never interpret them as controlled latency rankings.

[The separate interference control](interference.py) starts 256 memories
with four orthogonal records. Insert 512 random unit-key writes, correct
key zero, then add 512 more. Use decay one. A full keyed edit immediately
recovered all 256 targeted records. After the second half, dense background
updates at 0.95 retained 51/256, weak updates at 0.05 retained 241/256
and skipping them retained 256/256. On the three older addresses weak
writes retained only 273/768. The policy knows which writes are background.
It measures the value of that information, not the ability to discover it.
The exact settings and comparison with additive memory are exploratory.

## Replay

From this folder, inspect scores offline using Python 3.12 alone.

```sh
python3 -ISB audit.py
python3 -BS neighbor.py
python3 -B tables.py
python3 -B -m unittest test_audit
```

The [archive](records.json.gz) contains generated labels, each predicted
choice, byte loss by window, resource measurements, model and input hashes
and the interference summary. The audit checks integrity and rebuilds
the decision from those choices. It cannot establish who produced them.
[repeat.json](repeat.json) is a second local training of delta seed 41.
Its weights, trace, predictions and non-timing fields matched. No external
replication is claimed.

For a new run use a fresh checkout. The local environment was arm64
macOS, Python 3.12.5, torch 2.8.0, NumPy 2.4.2, SciPy 1.15.2,
PyArrow 23.0.0 and requests 2.32.5. Floating results and weight hashes
can differ with platform. Commands below use already installed packages.
The first training command fetches about 7.1 MB of [WikiText-2 raw](https://huggingface.co/datasets/Salesforce/wikitext/tree/b08601e04326c79dfdd32d625aee71d232d685c3/wikitext-2-raw-v1)
by Merity et al. The [dataset card](https://huggingface.co/datasets/Salesforce/wikitext)
gives attribution and terms. Concatenate text fields in file order and
encode UTF-8. No corpus text or checkpoint is redistributed.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 -B -m unittest test_model
for seed in 17 41 73; do python3 -B study.py "$seed" || break; done
python3 -B replay.py
python3 -B study.py 41 delta --dest repeat
python3 -B replay.py --repeat
python3 -B fold.py
```

Runs live in the ignored `build/geometric_memory` directory at the project
root. Existing completed files are reused with matching source digests.
Use an empty output directory for genuine retraining. The comparison
checks non-timing fields exactly. Do not export over the reference when
checking a replay. Numerical and grading controls use no online services.

Reuse of listed author originals follows [LICENSE.md](../../LICENSE.md). CC BY 4.0 covers listed prose and figures. Apache 2.0 covers listed software, data and results. Exclusions apply.
