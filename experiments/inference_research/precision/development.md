# R03 · What deserves the next precision check?

**Local development registration, December 19, 2026.** Is the gap between
the two leading scores more informative about useful repairs when scaled
by the size of the rounding errors that could close it? The scarce resource
is a complete second output projection, with the same representations,
same weights before rounding and same examples. Keep actual accuracy and
agreement with higher precision distinct.

Use [NLTK's public-domain inaugural address collection](https://www.nltk.org/nltk_data/)
pinned in `data.py`. Only its archive identity and year list were inspected
to define this split. In chronological order take the first 30 speeches for
training, the next seven for development, and seal the final 23 (1937–2025).
Keep all eligible positions. Replace runs outside ASCII A–Z or a–z by a
single space, lowercase and trim each address independently. Work on bytes
to isolate encoding differences. Every span of 12 characters predicts the
next character including spaces, without crossing documents. This is
teacher-forced next-character prediction. Repeated and overlapping contexts
are intended. No claim about authors, novelty of text or generative quality.

### Finite development ladder

1. Verify the file digest, splits, vocabulary boundaries, label alignment,
   clipping, ties, exact fallback quota and handling of zero residuals.
   Inject a known change of one repair per 2,000 positions, the proposed
   practical threshold. Also inject damage, a neutral change, and exact ties.
   Simulate favorable and adversarial rankings with known answers.
2. Train three fixed models, seeds 17, 29 and 43. For each use 12-dimensional
   learned character embeddings, flatten, 96 hidden ReLU units and a biased
   linear output head. AdamW defaults except learning rate .003, 1,600
   mini-batches of 256 uniformly sampled training positions with replacement.
   One CPU thread, no held-out stopping. Use deterministic PyTorch float32.
   Require finite losses and development accuracy above both majority and
   30% for every full model. Check a training loss reduction and nonzero
   disagreement with the rounded head.
3. Quantize output rows to seven levels, symmetric scale equal to row
   maximum absolute weight divided by three. Keep biases. Accumulate both
   output projections in double precision to isolate rounding. Quantized
   storage and kernels are outside scope. Compare uniform rounded and
   original weights. Rank one tenth of each speech's positions, rounded
   down, for a second projection. No autoregressive use of future context.
   The scheduling unit is an offline batch of known prefixes. Break ties
   by earlier position. Test random, smallest leading score gap, lowest
   maximum probability and highest entropy. Include an answer-aware upper
   bound at equal quota. Score every switch including harmful ones.
4. Let e be the difference between the two leading rows' original-minus-
   rounded residual vectors. Divide the rounded score gap by
   (‖e‖₂ ‖hidden‖₂ + 10⁻¹²) raised to a power. Search powers 0.5, 1 and 2.
   Smallest ratios go first. Power zero recovers the raw gap ablation.
   Select the highest pooled development correctness separately among
   three scaled variants and three confidence controls. Break ties in
   listed order. Report all alternatives. No further tuning. Charge
   metadata, selection work, both resident heads and fallback count.
5. Compare with independently calculated rankings and scoring. Check that
   the oracle can improve by the stated threshold, that the proposed and
   control switches differ, and that both improvements and harm occur
   under the precision change. Investigate failures on development only.
   Freeze the dossier, analysis, cases and control decisions before
   opening the 23 evaluation texts. Stop on inadequate controls or a
   broken scorer. No search, retries or tuning from their results.

[FlexQuant, `4.4](https://arxiv.org/pdf/2506.12024) uses a moving entropy
signal during decoding. [Jitkrittum et al., ``3–4](https://proceedings.neurips.cc/paper_files/paper/2023/file/1f09e1ee5035a4c3fe38a5681cae5815-Paper-Conference.pdf)
explain why confidence can miss comparative advantage. Our question
concerns two numerical versions of the same fitted output projection,
with a fixed offline quota. It tests neither complete system.
