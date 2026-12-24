# Second screen · prospective local design

Fixed before observing outcomes. This is a new structured memory problem,
not a replication of a social post or a direct extension of the first
study's numeric scale. The same events go to every model within a seed.

## Paired input

Sixteen named registers hold values in 0..15. Start with a random complete
map in random order. Later proposals can repeat keys and values. A proposal
takes effect when its two bits agree. Choose a query independently and
plant a proposed change to that key at a random early or recent location.
Make its new value different from its previous effective value. No later
accepted edit may overwrite that key. Present both accepting and refusing
versions, differing in one bit. Filler includes valid unrelated edits and
invalid proposals. The primary score requires **both** answers to the
one-step question to be right. Also ask for the register indexed by the
answer, as a two-step stress test, using the same shared map. Check
queries with unchanged two-step targets separately. Exact validation
with a conventional 16-slot array is an available engineering alternative.

A deterministic parser reads typed fields. Challenge positional rules
with shuffled order, delimiters and value-first layouts. Credit any
permutation invariance to the parser. Compare last proposal, last matching
key ignoring authorization and positional reading. Keep generated rows
out of source control. Distinct RNG streams for train, calibration and
evaluation. Use 512 pairs per test length, 32 records near training and
96 for extrapolation, half with a planted edit in the last eight. The
same test panel is reused across seeds. Uniform single-answer chance 1/16.

## Controls and costs

Address keys with a fixed overcomplete code of 16 unit vectors in eight
dimensions. Store an 8 by 16 real delta matrix. Contrast a learned
bit-dependent sigmoid gate trained by answer loss only with a scalar
gate, unconditional updates and perfect admission. Compute exact softmax
over the last eight records. Compare each branch alone, a fixed mean
and a learned fusion. Force branch and write changes at evaluation to
separate an inference effect from retraining. Score short and distant
cases separately. Record counterfactual wins and regressions. Verify
incremental decoding against the training operator.

Use a shared nonlinear field conditioned on the evidence and current
state. Test Euclidean relaxation, normalized tangent-only damping,
Landau–Lifshitz–Gilbert (LLG) dynamics with and without a residual
penalty, and pure precession. Use spin triples, three training steps,
read at 1, 3, 6 and 9. Keep step and coefficient fixed. Validate against
an analytic constant field. Perturb the starting state. Movement is a
candidate signal, not proof of correctness. Calibrate movement, entropy
and inverse margin on 256 separate long pairs for about one-quarter
continuation from 3 to 6. Compact the chosen rows before further work.
Measure actual continued rows, latency and the counterfactual gains
and losses. Include fixed depths and a seeded random policy. Never
choose a threshold using test outcomes.

Use CPU float32, AdamW lr 0.003, clip 1, 600 updates on batches of 32
paired 32-event histories (both queries). Final step only. Seeds 19, 47,
83, 109, 137. Run all controls at width 96. Repeat memory, fixed and
learned fusion, ungated, vector, damped and full LLG contrasts at width
384. Match executed operations **within width** by computing all candidate
paths with constant masks and a shared parameter layout. Count dense
multiply-accumulates and audit operation shapes and profiled training
FLOPs. Do not claim equal optimized inference speed. Record actual
training times. Only training-input checks and code debugging before runs.

Primary test: learned fusion minus memory-only, learned admission and
vector head held constant, on 96-event one-step pairs. Require a mean gain
of at least five percentage points and positive differences in at least
four of five seeds at **both** widths to recommend a new hybrid trial.
Compare learned writes to all writes and LLG to vector under the same
rule as secondary screens. Report all seeds, no statistical independence
across reused cases. No retuning after evaluation. Test mechanism-specific
benefit against the immediate simpler control before recommending use.

## Native follow-up

Compile local C++ on arm64. Use seed 19 at both widths, learned fusion
with ordinary and LLG heads. Run the actual trained iterative decision
head on long cases, with float, signed 8-bit and packed signed 4-bit
weights, dynamically quantized 8-bit inputs to integer dot products.
Retain floating nonlinearities. Check decoded choices against reference,
actual packed bytes and process footprint separately, time warmed
forwards, sample the macOS process energy estimate. Keep memory
construction separate. No claim about device-wide energy or packed
end-to-end service. Disclose any missing counter or changed scope.

Retain per-seed records, code identity and reproducible reductions.
Check a repeated trained model and reject changed inputs and incomplete
records. Integrate outcomes into existing chapters or lessons. Keep
unverified inspiration outside the evidence chain.
