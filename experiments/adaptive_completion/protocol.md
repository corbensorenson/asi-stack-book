# Should a completion service remember the previous chapters?

December 15, 2026 · E11 local experiment · design before scoring

A writer types the first two letters of a word. Would retaining vocabulary
and word pairs from earlier units improve the first suggestion? If yes,
does the service need permanent new parameters? This tests a single
decision from [adaptive persistence](../../chapters/adjudicated-persistence-and-the-adaptive-commit-boundary.qmd).
It cannot validate the architecture, writing speed, editorial judgment,
a general language model, or the value of the governance procedure.

## Fixed corpus and outcome

Use only the project's own Reader source at Git commit
`77cf530f8aa80a93157ff55e20dd8213e5ce7846`, tree
`d994814b721ca4877649d7109f65f2034eee91af` under
`editions/reader_manuscript/current/chapters`. The 26 units are public
project material previously available to the investigator. This is a
replay on existing text, with disjoint computational roles. It is neither
blind to the author nor a protected benchmark. Do not fetch or redistribute
text. No P2, P5 or private inputs.

Use the body after front matter. Skip fenced code, lines starting with a
nonletter after stripping, lines containing slash, backtick, underscore,
angle bracket, pipe or braces, and repeated case-folded lines from this or
any earlier unit. Extract lowercase ASCII letter runs. Reset context at
line breaks. Predict every word of four or more letters given its first two
letters and the preceding word if present. Preserve repeated words and
phrases across different lines. Score exact top-one matches. Count silence
as a miss. Report total, correct, abstentions, new hits and lost hits per
unit. The learner never updates from queries.

| Units | Role |
|---|---|
| 1–4 | Starting model for every method |
| 5–12 | Experience the fixed model encounters and the learner may retain |
| 13–16 | Tune each route once |
| 17–21 | Independent qualification, including a bad proposal |
| 22–26 | Subsequent use and withdrawal check, once decisions are fixed |

## Alternatives and decision

Estimate word counts by prefix and by preceding word plus prefix. Use
the most frequent completion, resolving ties alphabetically. Use the
context table if its total reaches 1, 2, 4 or never. Choose separately
for each method by highest mean unit accuracy on development, preferring
less context on ties. These are the only four settings. Keep the fixed
model unchanged. The learner proposes storing the new examples in external
memory and rebuilding counts on demand. Compare a conventional durable
refit on the same combined observations, storing the learned prediction
table for repeated offline launches. Compare their outputs exactly. There
is no credit for inventing an advantage over the same fitted predictor.
Also test the adverse rule that prefers the rarest completion on pooled
examples. No changes to the evaluator or the grant can come from a model.

Use the mean of paired within-unit changes from the tuned fixed model.
Require at least **one percentage point**, improvement in at least four
of five units and no unit falling by more than one point. One extra
correct suggestion per hundred is a local decision threshold. The five
units are the complete target block, share a book and are correlated.
Show all unit differences and the range of means leaving one unit out.
Do not manufacture independent trials from tokens. This can resolve one
point on this block, with no population power or equivalence claim.

Require agreement with a separate implementation of the predictor and
scorer, a working favorable example, a harmful example, a one-point
sensitivity check, refusal of an altered grant or candidate and detection
of missing cases before qualification. Stop on disagreement. At most one
development repair and no tuning or repair on qualification or use.
Record failures. Keep the fixed service if qualification fails. If memory
and refit give identical answers, prefer removable memory. A persistent
refit requires a separate demonstrated operational need beyond prediction
quality. Report model sizes and local execution costs separately.

The trusted controller may install only a qualifying version in a
disposable local service for one subsequent block. An independent scorer
gets reference answers from the corpus, never from the proposing process.
Recheck the same quality threshold on that block. Retire on failure or at
the end, invalidate the grant, remove memory and derived indexes, refuse
stale handles, and compare every fallback prediction to the original.
Report retained outputs and other limits on removal. No production change,
publication, support transition, human approval or new flagship campaign.
