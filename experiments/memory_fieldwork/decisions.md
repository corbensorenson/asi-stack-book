# Operational details before held-out inference

The frozen protocol is the local commit 8db39b647 (no external
registration). These implementation choices were made during development.

* Read a menu letter from the final logits, append the letter and a fixed
  comma and predict the next. No sampling or supplied earlier answers.
  Use five values including unknown for log reading, binary choices for
  disposition and path membership. Apply the native chat template with
  thinking disabled. This evaluates recognition under constrained decoding.
  It cannot evaluate spontaneous abstention or generation in a free format.
* Use all 50 development histories to estimate a log-frequency write score
  and fit a logistic relevance model from query membership, disposition and
  position. The exact store takes the last approved value for each key.
  Lexical retrieval ranks by unique shared terms then recency. The concept
  baseline groups records by their canonical entity before recency. It is
  a typed entity baseline. None receives a list of relevant row IDs.
* The hybrid reserves three state entries for the ranker and adds the last
  three events, restoring chronological order and removing overlaps.
  Include the ranked three alone and a second Qwen hybrid that admits
  every relevant entry before adding the same recent events. Measure the
  cost of a separate Qwen admission pass, alongside direct execution of
  the learned gate and exact store. Count correct readings, false assertions
  and unknowns on answerable keys. Time one in-process call including
  template, prefill and answer, plus selection. Exclude program start,
  checkpoint verification and one warmup. Preserve costs separately.
* On the reference families, continue when maximum per-slot menu entropy
  reaches the second highest of the five development reference values.
  Compare the corresponding minimum-margin threshold (second smallest),
  a random sample with the same count (seed 883), any two requested log
  values in conflict, one or more unknown answers and always or never.
  Compare answers before replacing. For a cross-model replay escalate
  lexical Qwen to full Gemma 12B when its lexical answer disagrees with
  Qwen's. Charge both first opinions. No test outcomes select a policy.
* The four routes shared across checkpoints are full history, lexical
  retrieval, structured state and hybrid. Use 20 matched scenarios per
  model, including ten Qwen references already in the 25-family screen.
  Resample complete families 5,000 times (seed 941). Use nearest empirical
  endpoints at 2.5% and 97.5%. Preserve all ties and losses.
* The isolated persistence test uses one prior audit per setting with
  explicit keep/skip feedback. Derive a status-code table by exact
  consistency. Save it with the original demonstrations. Load in a fresh
  Qwen process and compare identical downstream questions with all five
  contexts. The shuffled rule rotates the sorted entries. Reuse a rule
  on previously unseen entities. Report this as system-level transfer.
* All four models passed one development smoke question. We changed the
  order of the menu and query and separated queried entities by line in
  development. An early development setup error in record filtering was
  fixed before the scored run. Neither the timeout pilot nor development
  choices enter the test results. One temporary runtime wheel supplies
  Gemma unified support. The model snapshots are unchanged.
