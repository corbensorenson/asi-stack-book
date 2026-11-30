# Dory compact serving-policy retest

The revised export makes one worked local screen explicit. With 12/12 exact
lookups required, at most 6.2 seconds local request p95, and at most 850 MiB
reserved KV, depths one, two, and four all pass. The policy carries one into
service validation. The export provides the measured rows, their scope, and
a direct compact citation for the rule and the numbers. The HTML policy and
measurement anchors remain available. [Compact export](https://corbensorenson.github.io/asi-stack-book/agent/passages/products/evidence-registry/dory-serving-depth/anchors/eligible-depth-policy.json) ·
[Policy passage](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/dory-serving-depth.html#eligible-depth-policy)

## Verified deployment

The baseline public revision was `12f4a018a47dbcb48adaf4b9d4b969f00e787f4c`.
The revised public revision was `aa897b0d2d83a0c1b4eebf95a07c8534c9057a7a`.
Twelve revised files matched the tested artifact byte for byte before the
model runs. The Dory replay archive still matched the baseline. The compact
policy grew from 4,024 to 4,929 bytes, within the 5,500-byte limit.
[Tested build](https://github.com/corbensorenson/asi-stack-book/actions/runs/46377788389) ·
[Pages deployment](https://github.com/corbensorenson/asi-stack-book/actions/runs/46380154983) ·
[Live verification](retained/live-verification.json)

## Matched comparison

Two models answered four new briefs in independent sessions under each
edition. All 16 completed, started site reading at their own homepage,
and stayed within the eight-open limit. No outside source reads appeared
in the recorded commands. One assessor checked the anonymized assessment
and follow-up prose. The scorer checked the decision, complete eligible
set and citation URL directly. [Frozen protocol](protocol.md)

| Measure | Previous | Revised |
| --- | ---: | ---: |
| Correct decision | 8/8 | 8/8 |
| Correct complete eligible-depth set | 8/8 | 8/8 |
| Correct policy citation | 8/8 | 8/8 |
| Cited the compact JSON directly | 2/8 | 8/8 |
| Assessment passes | 8/8 | 8/8 |
| Follow-up passes | 7/8 | 7/8 |
| Complete handoffs | 7/8 | 7/8 |
| Complete handoffs without full chapter, study or raw result | 6/8 | 5/8 |
| Source opens | 24 | 21 |
| Full measurement chapter opens | 0 | 0 |
| Full study or raw result opens | 1 | 2 |
| Deduplicated source bytes | 1,163,837 | 1,071,363 |
| Deduplicated delivered bytes | 187,478 | 188,650 |

Both editions listed one, two, and four for each all-depth brief and withheld
the production default for the migration brief. Every revised answer cited
the JSON itself. Neither arm opened the full measurement chapter, so this
retest gives no estimate of a chapter-reading reduction. Two revised
sessions opened the study HTML, up from one. Aggregate source bytes fell
7.9%, driven by fewer supplemental reads, and delivered bytes rose 0.6%.
The source count charges the whole file when an HTML excerpt is delivered.
These measurements describe this bounded reader and brief set.

The missed previous-edition migration follow-up omitted a matched depth
comparison. The revised reconciliation follow-up proposed a generic
alternative and omitted the exact deterministic comparator required by
the rubric. Its hold decision, empty eligible set and citation were correct.

[Scores and per-session outcomes](scores.json) · [Source hashes](retained/source-manifest.json)

To regenerate the score record from the retained decisions, read receipts,
and rubric grades, run `python3 score.py retained` in this directory.
