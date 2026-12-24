# When should a write survive?

**Correction · 24 December 2026.** The original binary control wrote with
strength 1. On the same 96-event panel exact rejection with one learned
strength solved 1,232 and 1,251 pairs at widths 96 and 384. Full strength
solved 840 and 846, learned admission 857 and 851. On a new panel the
matched controls solved 1,229 and 1,208 against 763 and 752 at full strength.
Each total counts five fits on the same 512 pairs. The head comparison
depended on what survived the store. [New controls and limits](../december_review/README.md#overwrite).

**Use a table for this job.** Sixteen one-byte slots and the supplied
approval rule solve every case. The best reason to study a lossy matrix
here is that we can point to exactly which information it lost.

[Work order](../../docs/memory_transfer_work_order.md) ·
[Prospective protocol](protocol.md) · [All measured tables](results.md) ·
[Original study](../geometric_memory/README.md) ·
[Book exercise](../../chapters/replaceable-cognitive-substrates-beyond-transformer-monoculture.qmd#write-admission)

This local synthetic study asks whether to keep a second memory, which
writes to admit, and whether to spend more time refining a readout.
The first study's primary comparison still failed. Here we changed
the generator, interface, controls and grading rule. The two studies
cannot be pooled. Neither runs a language model or measures KV cache
replacement, consciousness or biological plausibility.

## Three engineering decisions

1. **Keep the extra attention branch?** No evidence here that serving it
   pays. The learned blend gained 42 pairs and lost 26 against separately
   trained matrix memory at width 96. At width 384 the counts were 45 and
   12. Those differences are 0.625 and 1.289 percentage points over 2,560
   opportunities at each width. Both miss the five-point criterion.
   Within the trained vector hybrids the local mixture weight averaged
   below 0.001 on recent accepted edits. Setting that weight to zero
   actually gained two pairs and lost none at each width. This intervention
   measures choices. The code still computes the branch, so the cost of
   an optimized removal remains open.
2. **Trust the learned gate?** It learned to prefer matching bits, with
   only the answer objective and state residual for feedback. That beats
   a gate blind to the distinguishing bit by more than 33 points at both
   widths. A deterministic bit-blind model must score zero on paired answers.
   That makes this a low bar. The original comparison used
   a full-strength binary approval gate on the same lossy memory. It solved 840 and
   846 pairs against 857 and 851 for learned admission. The learned gate
   let rejected writes influence memory. Never use it to enforce access.
3. **Pay for more reasoning?** Full LLG gained one direct pair over
   damping alone at each width. At width 384, following the largest
   movements from three steps to six cost 53 net correct decisions.
   Six steps for everyone cost 188. Even the fourth-step residual
   penalty left long extrapolation fragile. With it, the width-96 LLG
   head fell from 4,681 correct decisions at step three to 4,001 at
   step nine. Without it the counts were 4,679 and 3,944. The vector
   head had 4,715 and 4,492. Keep the simpler control and test the cost
   of an earlier exit before buying extra steps.

### A failure hidden by the average

Try a pair with a later proposal for the **same** register. Make it
unauthorized in both histories. Should this change your answer?
An exact reader ignores it. A gate that still writes with strength 0.13
can erode the old value.

A **post hoc** split of the original long panel found the following
counts for older edits. Run [verify_panel.py](verify_panel.py) for
both age groups. No threshold or weight was changed.

| Later rejected proposal for this key | Opportunities | Learned / binary at 96 | Learned / binary at 384 |
|---|---:|---:|---:|
| None | 190 | 35 / 28 | 30 / 27 |
| At least one | 1,090 | 79 / 113 | 80 / 121 |

The hard gate is ahead where the unwanted edits occur despite losing
on aggregate. Longer histories after the edit also offer more chances
for a collision. This split cannot isolate the cause. A fresh test
could randomize only the key of a later rejection at fixed lag and
keep the query, distractor count and correct answer unchanged.

## What the models could see

* [The generator](task.py) makes a full random map of 16 keys to
  values in the same set. Values can repeat. A planted edit always
  changes the queried value when accepted. Later edits for this key
  are rejected. Each pair varies one bit. The model processes each
  history on its own. Pair order and labels are outside the network.
  Typed field tags and a fixed parser handle the reordered layouts.
  There is no learned format transfer. Success on both answers for a
  direct query is the primary unit. Calibration uses a separate 256
  pairs. The two evaluation lengths use 512 distinct pairs each,
  shared across seeds and arms. The totals are descriptive.
* [The matrix](core.py) uses two orthonormal bases of eight dimensions,
  the identity and a normalized Hadamard basis. A write with unit key
  $k$, value indicator $v$ and strength $b$ applies
  $S' = S + b k (v^T - k^T S)$. Keys from different bases interfere.
  The learned gate is a four-entry sigmoid table over the two bits.
  The scalar and all-write controls ignore the bits. The oracle arm
  uses exact bit equality but stores its result in the same lossy
  matrix. Only the conventional array keeps one isolated slot per key.
  The array needs 16 payload bytes, the float matrix 512, plus a window
  for hybrid serving. Neither figure counts code, keys or workspace.
* Local attention scores the last eight events including the events
  also seen by the matrix. It uses key equality, age and admission
  strength plus a zero abstention option. A small network uses the
  two peak scores, local mass and agreement to blend the tables.
  The second query uses a softmax over eight times the first evidence
  vector to index this table. It never receives the correct pointer.
  Training solves a triangular system over each history. The streaming
  check updates one event at a time and keeps eight records. Evaluation
  batches retain the input histories separately. The largest absolute
  difference in evidence between paths was below 0.00000054.
* The four projection matrices initialize a state, drive a field, feed
  back the state and read the final logits. For each unit triple $m$,
  the dimensionless LLG derivative with field $h$ is
  $-(m \times h + \alpha m \times (m \times h))/(1+\alpha^2)$.
  Projected Euler takes a step of 0.5 and renormalizes. The field is
  $\tanh(Wx+b+Um)$ over the whole state. Full LLG uses $\alpha=1$.
  Pure precession uses zero at width 96 only. Damping alone drops
  the first cross product at the same coefficient. The vector update
  moves one quarter of the way toward the field. All start with unit
  triples. Training adds 0.1 times the mean squared step from three
  to four except in the free LLG arm. [Numerical tests](test_design.py)
  check direction, tangency, the analytic constant-field solution,
  training and streaming gradients, event layouts and operation counts.
* [The perturbation](measure.py) adds 0.1 times the initial vector
  rolled one coordinate and renormalizes each triple. The report
  compares separation after three steps with separation at the start.
  A single kick yields neither a Lyapunov exponent nor a global bound.
  The online routes use step-three mean squared movement, entropy
  or negative top-two margin above the development 75th percentile.
  Selected rows are compacted before steps four through six. The
  seeded random mask is shared. The grader checks every routed
  decision against its saved fixed-depth counterpart. Routing times
  include signal computation, selection and scatter on batches of
  128. Memory construction and calibration are separate.

## What was matched

[Training](train.py) used five seeds, 11 arms at width 96 and ten at
384. Each fit used 600 AdamW updates on 32 pairs of 32 events with two
questions per history. The draw hash matches across models within a
seed. Every arm computes the same candidate branches with constant
masks at its width. Inactive parameters do no useful learning. Matching
operations does not imply equal effective capacity, optimized kernels
or wall time. The parameter counts include inactive paths.

The training head alone uses $4d^2+48d$ dense multiply-accumulates per
decision, including the residual step. Three-step inference uses
$3d^2+48d$, or 32,256 and 460,800 at the two widths. These counts omit
memory, nonlinearities and biases. The operation signature and PyTorch
profiler count agree across all arms within each width. Covered
forward and backward work per update was 37,560,320 or 472,850,432
FLOPs, excluding optimizer work and operations the profiler omits.
The width comparison also changes training work. The M1 ran up to
five single-thread training workers concurrently. The timing runs
followed training. [One extra fit](route_cost.py) at width 96, fusion,
seed 47 matched the weight digest, training trace and long decisions.

## A smaller file or a faster head?

[The C++ kernel](head.cpp) processes one evidence vector at a time.
It uses NEON float multiply-add or signed integer dot products with
32-bit accumulation. Four-bit rows stay packed until unpacked in
registers. Symmetric absolute-maximum scaling uses one float per
weight row and a dynamic scale per input vector. Biases, nonlinearities
and state remain float32. [A separate PyTorch implementation](native.py)
agreed on every top choice at the corresponding precision. Logits
differed by up to 0.00370. A match to the quantized reference does
not mean agreement with float.

The width-384 vector head used 666,688 bytes at float32, 173,696
at eight bits and 90,752 at four bits. Median times were 90.18,
19.81 and 23.39 microseconds per decision. Eight bits changed seven
choices, repairing two and spoiling two. Four bits changed 42 choices,
repairing four and spoiling eight. This compares these implementations
on one CPU and one training seed. The float loop is a hand-written
baseline. No vendor library, GPU or end-to-end speed comparison follows.

Each representation ran in a new process in forward and reverse format
orders. Each process warmed up once and timed five sweeps. The recorded
columns are payload bytes, elapsed nanoseconds, macOS process energy
delta in nanojoules, sampled physical footprint, instruction delta and
a cumulative checksum including warmup. The footprint is a snapshot.
Three of 120 energy deltas were zero, all at width 96. The table keeps
those intervals in its mean. Treat these estimates as noisy process
counters. They do not measure the machine at the wall.

## Recount or rerun

From this directory, Python 3.12 with only the standard library can
check the archive, grade the decisions and regenerate [the tables](results.md).

```sh
python3 -ISB audit.py
python3 -BS -m unittest test_audit
python3 -BS tables.py | diff -u results.md -
```

[The archive](study.json.gz) stores source hashes, case hashes, ages,
gold, controls, per-run metadata, predictions, interventions, thresholds,
routing masks, counters and the repeat record. Each hexadecimal digit
represents one answer. The first 1,024 digits are direct and the next
1,024 chained, with acceptance then rejection in adjacent positions.
No trained weights, raw histories or downloaded files are required
for this recount. The digest guards against accidental drift. Regrading
cannot independently establish the origin of a run.

To regenerate the cases and check the 16-byte alternative, run
`python3 -B verify_panel.py` with NumPy. For full numerical replay use
a clean checkout with an empty `build/memory_transfer` directory.
The recorded environment was Python 3.12.5, NumPy 2.4.2, PyTorch
2.8.0, macOS 26.6.2, Apple M1 and Apple clang 21.0.0. Only the native
step needs the Apple compiler, CPU and process counters. Exact
numerical identity across other builds is untested.

```sh
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 -B -m unittest test_design
python3 -B train.py 19 47 83 109 137
python3 -B measure.py
python3 -B native.py
python3 -B route_cost.py
python3 -BS audit.py --replay
```

The replay comparison checks non-timing records against the preserved
archive. The author-only pack option overwrites the archive and is
unnecessary for replay. The study used about 40 MiB of scratch.
Training refuses to start another fit below 15 GiB free or above
120 MiB already in scratch. After verification, remove the replay
directory created by your run.

Reuse of listed author originals follows [LICENSE.md](../../LICENSE.md). CC BY 4.0 covers listed prose and figures. Apache 2.0 covers listed software, data and results. Exclusions apply.
