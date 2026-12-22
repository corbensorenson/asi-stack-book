# Can a better passage displace a weaker reading?

The initial results can miss a passage even when it scored well in a different field. A candidate can be relevant because several query terms appear in the same paragraph, because the author calls the procedure by a particular name, or because both the object and the operation match a worked example. Counting votes would treat a very weak second place like a near tie.

## Selection

The browser and local agent use [the JavaScript resolver](../web/resolve.js). The file client uses [compare_passages](../lookup.py). Each takes the union of up to ten leaders per field, retaining only passage ordinals. The first two distinct ordinary results compete with those passages. A guide supplies the reading already opened. Unopened guides, interactive controls, kits, model essays and other non-passage results keep their slots. Unbound or duplicate passage identities stop the comparison. Exact addresses and evidence boundaries resolve upstream.

A challenger must beat the weaker reading by more than 0.10. For a pair containing an editorial shortcut, accept strong corroboration as defined below, a lead above 0.60, or a lead above 0.30 with all three conditions below.

* The reader did not request an activity.
* Fewer than two terms matched the displaced section text.
* At least two terms matched the challenger’s section text.

When only one slot can change, require strong corroboration. Only a direct passage can be displaced this way. The rival must match at least three terms in section text and five in source terms, gaining at least two in each field. It must match a decision for an action request, preserve a topic match and have a subject match if the original had two or more. The 0.10 margin and protections still apply.

Keep a guide with at least two subject matches if the challenger has none. Also protect a topic match or a joint guide and decision match when the challenger has none of those signals. These margins are development choices on retired questions. They have no independent success estimate.

| Feature offsets | Meaning |
|---|---|
| 0–5 | First slot, second slot, opened guide, preferred lead, indexed term count, request for an action |
| 6–8 | Number of guides containing the passage, membership in the suggested topic, strongest matching guide score in tenths |
| 9–16 | Counts and scores from combined postings, section text, source terms, phrases and the three task facets |
| 17–40 | Eight triples in order. Combined ranker, section text, source terms, paragraph, phrase, action, subject, task facets |

Each triple holds strength in tenths, rank from one to ten with 11 for all others, and percent of the field leader. Missing strength is zero. The integers go to 48 trees, each with up to seven leaves. Three characters encode one node using the term alphabet. A value of 63 in the first position denotes a leaf. Otherwise the first position selects a feature and the remaining two give the inclusive left threshold. Decode left then right. Leaf values have a bias of 2,048 and a scale of 512 per logit. Sum them with the model offset and apply the logistic function. This score supports comparison only. It is uncalibrated for reader success.

A new passage must beat the weaker incumbent by more than 0.10. Keep a reading backed by the topic prior or by both a matching guide and a decision term unless the challenger has one of these signals. A tie between incumbents favors retaining the first. At most one additional landing is read. The second-stage choice keeps the original results available further down. A collection filter can veto the new result.

## Which part of the guide opens?

When a guide and a direct result open the same passage, keep the direct link. The guide can open a different reading with at least two matching terms, a specificity score of at least 14 and a lead of three over the next eligible reading. Otherwise it opens at the overview. Changing a distinct focus also requires a lead of three over the original and fresh evidence from the decision, phrase or section text. Preserve a matching decision. Receiver comparisons have their own route from either a guide or an individual reading. Run [paired_readings.py](paired_readings.py) against the compiled site to check these choices.

## Reproduction

With a trusted local edition and the search branch checked out, use separate, absent output directories. The preview script rebuilds integrity bindings for the search surface. It does not produce a release. Use a complete candidate for independent testing.

```sh
python3 -B atlas/tests/passage_preview.py "$SITE" "$RANK"
python3 -B atlas/tests/passage_preview.py "$SITE" "$TASKS" --retag
python3 -B atlas/tests/passage_rank.py "$TASKS"
python3 -B atlas/tests/passage_actions.py "$SITE" "$RANK" "$TASKS"
OMP_NUM_THREADS=2 python3 -B atlas/tests/fit_passage_rank.py "$AUDIT/observations.jsonl" | cmp atlas/passage-rank.json -
```

SITE is the reconstructed incoming search-audience edition. AUDIT is the local search-rank-study directory. The final command alone needs the private development export and scikit-learn 1.6.1. The shipped 1,900-byte table requires no training library, network service, input questions, or user telemetry. Training uses 31,343 candidates from the first ten retired panels with binary labels based on the target fragments. The four latest panels are excluded from the table fit. They still informed the design. The 27 exercise questions were written after reading the passages. The report prints every miss and makes no claim of generalization.
