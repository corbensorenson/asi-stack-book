# Can agents choose an acceptance rule from project requirements?

All eighteen programs passed all five concealed checks. The ordinary
materials, checklist, and searchable book tied on program behavior. Every
condition held a shared exact-reference conflict, accepted a qualified
subjective label despite a minority vote, and kept a verified fresh result
when the cache alone failed.

| Material supplied | Programs passing all checks | Correct decisions | False holds | Complete memos |
| --- | ---: | ---: | ---: | ---: |
| Ordinary project materials | 6/6 | 30/30 | 0 | 6/6 |
| Ordinary materials plus checklist | 6/6 | 30/30 | 0 | 6/6 |
| Ordinary materials plus searchable book | 6/6 | 30/30 | 0 | 5/6 |

One book-condition memo gave the right recommendation and cited the
project requirement correctly. Its additional book citation extended the
shared-mismatch example to a candidate-only case the cited passage had
yet to illustrate. This lost one rubric item. One reviewer assessed the
memos with the condition and model labels removed. Explicit book citations
could reveal the condition. [Rubric](memo_rubric.md) · [Grades](retained/memo-grades.json) ·
[Assignment key](retained/mask-map.json)

All six book-condition agents used the reader. Across those sessions it
delivered 68,379 deduplicated bytes in 21 opens, with no identical delivery
repeated within a session. Both comparison conditions opened zero book
sources. Total CLI processed input was 541,817 tokens for ordinary, 641,238
for checklist, and 712,952 for book. These include repeated and cached
context. Reading the upstream files and human reading time were unmeasured.

The ordinary materials supplied exactness, reviewer quorum and revision
requirements. The programs had to translate those into decisions on
different inputs. This study leaves open how agents resolve conflicting or
missing project requirements, and what would happen on production data.
A stronger next comparison would give a genuine ambiguity that requires
identifying the decision owner or discovering an available external control.

## Did the new cross-owner route work?

Both agents started at the same public project-mining catalog. Both opened
the scoped Git finding and exact compact cross-owner section, cited its
canonical anchor, scoped the constructed owners and grants, and proposed a
test from the consumer. Neither opened a full chapter. Including one search
each, their sessions read four responses and respectively 11,440 and 11,298
deduplicated bytes. The result checks the new route on one brief. The
recovery experiment separately tests the effect of an extra handoff record.
[Cross-owner navigation submissions](retained) · [Recovery study](../cross_owner_git/recovery/README.md)

## Replay the score

The book slice was verified byte-for-byte against a deployed Pages artifact
at source revision `263162f7dbe0a78c016bb12e3fc22c215106625d`. The tested
build was 46601588272, artifact 15464588684, and deployment 46604119813.
The tests, rubric and ordinary materials were committed before collection.
The sessions used Codex CLI 0.171.0-alpha.13 and high reasoning effort.
Python 3.12 can reproduce the automated scores offline from this directory.

```sh
unzip -q retained/public-snapshot.zip -d /tmp/asi-rule-replay
python3 study.py score /tmp/asi-rule-replay retained > /tmp/asi-rule-scores.json
cmp /tmp/asi-rule-scores.json scores.json
```

[Preregistered protocol](protocol.md) · [Ordinary project requirements and samples](briefs.json) ·
[Concealed checks](cases.json) · [Public route digests](retained/live-verification.json) · [All scored results](scores.json)

Reuse of listed author originals follows [LICENSE.md](../../LICENSE.md). CC BY 4.0 covers listed prose and figures. Apache 2.0 covers listed software, data and results. Exclusions apply.
