# Testing the choice between a guide and a source

A reader asking how to run an exercise needs a working control or file. Someone asking which assumption made the example work can need a sentence in the book. The same nouns often lead to both. A blind preference for passages can displace a working exercise. A preference for guides can hide the deciding sentence.

## What the client does

The local ranker first builds its usual list. In the first two distinct results, only a passage or guide can give up its slot. Each of the three leading source sections from the length-normalized text index can compete for one such slot. An existing member of the pair cannot enter again. Exact records, hard clarifications and missing-evidence responses return before this step.

[Python](../lookup.py) and [JavaScript](../web/resolve.js) compute 36 integers per proposed substitution, in the same order.

| Zero-based position | Feature |
| --- | --- |
| 0–4 | Indexed term count, word count, request for an activity, prior suggestion, parameter history among the two results |
| 5–12 | Challenger text strength, term matches, strongest source flag, phrase matches, combined score, subject match, membership in the selected guide, number of guide memberships |
| 13–21 | Incumbent features in the same order with a prior suggestion flag inserted at 19 |
| 22 | Slot, starting at zero |
| 23–28 | Guide, passage and activity flags for the affected result and its companion |
| 29–35 | Challenger minus incumbent for the seven numeric and membership features excluding strongest source |

The model estimates the change in the value of the pair, with one fixed companion. The labels give 1 for a literal target, 0.76 for a guide that opens it, 0.46 for another reading inside a guide and zero otherwise. These are design preferences. They carry no empirical interpretation as probabilities or measures of satisfaction. The target is the author's address fragment. An equivalent explanation elsewhere can receive zero, and a fragment match can point to a passage that fails the actual request.

The client sums 25 shallow trees with integer leaves scaled by 10,000. Keep the existing pair unless the best gain exceeds 400. Require more than 900 for the first slot or a replacement with weaker source text. If the winning edit is vetoed, keep both original results. At most one new source bucket needs to be read. The shipped [table](../selection.json) contains the action vocabulary, margins, bias and tree splits. Neither inference nor a normal edition build needs a training library or access to question records.

## Reproduction

Use the immutable edition for adapter `37c141891` and the private development archive at `build/search-outcomes/correction`. Set SITE to its rendered site directory and RECORDS to the archive. Run with Python 3.12 and scikit-learn 1.6.1 for the two fitting commands.

```sh
python3 -B atlas/tests/selection.py "$SITE"
python3 -B atlas/tests/fit_selection.py "$SITE" "$RECORDS" | cmp atlas/selection.json -
python3 -B atlas/tests/selection_check.py "$SITE" "$RECORDS"
```

The fitter verifies three archive digests. It uses 165 earlier answerable controls and eight retired sets of 120. The four later sets were excluded from fitting. They were available in development, including in the choice of margins. They cannot establish independent accuracy.

The check regenerates the deployed table and refits separate models without the 165 controls. Each refit leaves out one topic, one panel or one group of related destination pages. The topic index uses the common ten-question ordering in the archived panels. A page family includes a reader unit and all its technical owners, or an experiment directory. A question with multiple targets is assigned once by its first sorted family. Purge every training question that shares **any** listed target family with the test group. Omit a question from the page experiment if an alternative cannot be bound. This prevents shared declared destinations across a split. The underlying ranker has seen these panels, and a similar example can appear at other addresses. Follow the separate [independent protocol](SEARCH_PROTOCOL.md) to measure a new system.
