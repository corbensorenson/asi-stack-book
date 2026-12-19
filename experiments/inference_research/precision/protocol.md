# R03 · Registered numerical comparison and competence dossier

**December 19, 2026, 00:41 CST.** Local preregistration. No external
timestamp, reviewer or replication. See [development registration](development.md)
for sources, preprocessing, seed list and the search space. The development
record SHA-256 is `fc3952355803ec7b7fd4755aa89f0f7f55f5b62247c1c1442dbc3b926672d737`.
No evaluation text or labels were opened for development. No amendments.

## Claim, intervention and boundary

**ASI-INF-R03.1.** At exactly the same number of original-head fallbacks,
the selected scaled gap improves pooled next-character correctness over
the best development confidence control by at least one per 2,000 positions
(0.05 percentage point). The outcome is an exact score on this finite set
of positions and fits. It changes no pre-existing book claim. Fewer
repairs net of damage than this threshold defeats the stated prediction
only for these weights and inputs. A pass would support only the measured
accuracy difference, with no attribution of priority, cost reduction,
general model quality, online speed or transfer to production quantizers.

For hidden vector h and rounded scores with top two rows i,j, calculate
g = score(i) − score(j). Let s be the norm of h times the norm of the
difference of the two weight residuals, plus 10⁻¹². The magnitude of the
change in this pair's score difference is bounded above by s by
Cauchy–Schwarz. Another row can win. The bound cannot tell whether a
change is correct. Ranking by g/s² is an empirically chosen heuristic,
not a certificate. It may select positions where the high precision
model is worse. Raw g is the ablation. Neither rule sees original logits
on the live decision path. The offline experiment computes all potential
outcomes to enable paired scoring.

## Denominator, split and estimand

Use exactly the three fitted networks from the development sweep.
Reconstruct each from training and verify all weight bytes and the loss
history against its development digest. Two numerical paths change only
the final weight rows. In both arms compute the hidden representation
in float32 and widen it and the fitted head to float64. For the rounded
arm reconstruct row values in float64 from signed integers −3…3.
Keep biases unchanged. Choose the first index on ties. One position
is a true prefix of length 12 paired with the following character.
The 23 complete historical texts dated 1937 to 2025, one every four
years, are the evaluation denominator. The [NLTK catalog](https://www.nltk.org/nltk_data/)
lists the corpus as public domain. Pin source bytes and archive names.
The model starts from scratch. Historical quotations, repeated phrases
and correlated adjacent windows remain. There is no exclusion for
prediction difficulty or repeated authors. Do not infer independent
documents, future populations or free generation from these rows.

At each seed in each speech of n eligible positions, route exactly
floor(n/10) positions for a second full output projection. Equal scores
prefer the earliest position. This requires all contexts to be available
as a batch. Never use the labels to choose the primary policy. Random
priorities use NumPy PCG64 seed 10,000 × model seed + speech year.
Compare all positions with rounding alone and original alone. Report
random, raw gap, smallest maximum probability, largest entropy, g/s^0.5,
g/s, g/s² and a clearly invalid deployment oracle sorting by actual net
gain (+1,0,−1). A repair is a wrong prediction becoming right. Damage
is the reverse. Also count agreement with the original head. Include
every score, even when switching changes the prediction between two
wrong characters. No retries, answer normalization or abstentions.

## Statistical analysis and failure rules

The only gate uses the signed count difference pooled across all three
fits divided by three times the number of eligible positions. Require
2,000 times the score difference in counts to reach the denominator.
One more correct prediction is measurable exactly. Require at least
100,000 distinct evaluation positions across the 23 speeches for a
50-position practical threshold per fit on average. The corpus is
exhaustive for this question. No stochastic power claim about new text.
The three seeds diagnose fit dependence and never triple the number of
independent speeches. Report per-seed contrasts, equal-speech weighting,
win/tie/loss by speech and a leave-one-speech-out range. Resample 23
whole speeches with replacement, carrying their three fits together,
4,000 times with Python Random seed 2718. Report sorted ranks 100 and
3,900 as a central 95% sensitivity interval for speech composition. No
population coverage or statistical significance inference. Only one
primary contrast. Other scores, prices and subgroup differences are
descriptive. No selection after opening.

Missing cases, scorer disagreement, stale weights or broken projections
stop the study as N0. Failed learning is N1. Invalid task or label proxies
are N2. Inadequate precision is inconclusive. At most N3 for an intact
implementation-specific miss. Run once and perform one exact local
replication in a new process from newly retrieved pinned inputs. Preserve
failures. Forbid outcome-based tuning, arm changes or unregistered retry.
No evidence transfer to the book's broader quantization claims.

## Competence and resource check

- Numerics and activation passed. Both input readers agree on alignment.
  Ties, zero residuals, zero rows, known rounding, opposite decisions in
  two constructed cases, one repair, one damage and one neutral flip at
  2,000 positions passed. A deliberately favorable oracle found 25,760
  repairs without damage in development. The exact quota is binding.
- The 30 training speeches yield 439,012 positions. All three loss means
  fell from 2.53–2.57 in the first 100 updates to 1.60–1.62 in the last
  100. All original models beat the training-majority character (space)
  and 30% accuracy on development. No failed optimization or rescue.
- All 374,193 development position-fit pairs were scored independently
  with NumPy and PyTorch head projections, separate sort implementations
  and a second scalar transition counter. No disagreements, missed cases,
  false repairs or false damage relative to the other calculation.
  The checks share hidden activations, library random stream, author
  and input bytes. This is local code independence only.
- Both selector families got three alternatives. All saw the same
  37,410 switches. Scaled power two won its development sweep with
  173,781 correct. Raw gap won among confidence choices at 173,048.
  Original scored 180,568 and rounded 170,162. The difference between
  the selected rules is visible at the declared threshold on development.
  See `dev.json` for every arm, year, loss digest and error count.
- The selected rule can precompute 27 × 27 residual distances.
  At run time it adds a 96-coordinate norm, lookup and scaling per
  position. Both choices pay sorting and both retain the original head.
  There are 2,592 weights per projection. In this implementation the
  two reconstructed float64 matrices consume 41,472 bytes together,
  plus 5,832 bytes for the full distance table and further working
  storage. Rounding does not compress resident arrays here.
- The separate timing probe used the first development speech, seed 17,
  one warm-up per arm and eight rotated orders. `profile.txt` records
  nanoseconds per batch in original, rounded, raw gap and scaled order.
  The four medians were 4.51, 4.61, 20.70 and 24.96 ms. Timing starts
  with prepared matrices and hidden states, including ranking, fallback
  and final selection. This establishes overhead in this CPU code only.
  No timing enters model selection. Original-only is a strong practical
  alternative. Reserve under 100 MiB scratch for corpus, rows and replay.
  Python 3.12.5, PyTorch 2.8.0 and NumPy 2.4.2, one CPU thread.
