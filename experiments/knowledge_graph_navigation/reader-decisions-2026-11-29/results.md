# Shorter paths to the same decisions

The revised edition cut deduplicated agent source payload by **49.2%** on
four fresh project briefs. Both editions scored 8/8 on the bounded choice
and decisive input assessment and 7/8 on the exact citation. The revised
edition met all handoff criteria in six sessions, down from seven. Both
revised mirror sessions held placement when the gateway saved requests
but increased bytes, and gave reciprocal conditions for changing that
decision. [Agent scores](scores.json) · [Frozen protocol](protocol.md)

## Human-facing routes

Scripted browser journeys used the two tested artifacts at desktop
and mobile widths. Both widths gave the same destinations and payload
sizes. The earlier edition was `b8eece43`. The revised edition was verified
live at `e1e7942d321f918389aba90a0abb298d43e1fd71` before retesting.
[Browser observations](browser-results.json) · [Live verification](retained/live-verification.json) ·
[Deployment](https://github.com/corbensorenson/asi-stack-book/actions/runs/46350882370)

| Task | Earlier edition | Revised edition |
| --- | --- | --- |
| Open the home page | 282,619 HTML bytes | 126,077 HTML bytes |
| Reveal the first approval answer by keyboard | 107,973-byte guide | 50,149-byte first lesson |
| Find the same SciFact claim 1201 | 14,211,810 index bytes | 943,510 bytes from the evidence index and one case shard |
| Switch from the Dory exercise to the technical passage and back | Switch opened the research homepage | Both switches retained their exact passage |
| Open the saved Condensed core-claim link | All nine matching overlays applied, 361,965 HTML bytes | All nine applied, 205,401 HTML bytes plus a 15,364-byte chapter overlay |
| Find the historical release latency failure | 362,193-byte study page | 4,322-byte result page plus an optional link to the full study |

The revised browser route also disclosed the release exercise's unresolved
outcome after both work gates were applied. The exact case search kept its
original citable anchor. Browser requests were served from the tested
artifacts. Bytes describe uncompressed responses. These are interface
checks. Participant comprehension and time remain unmeasured. The first
browser run exposed a desktop-only selector for the search button. The
recorded rerun uses Quarto's mobile control at the narrower viewport.

## Agent routes

| Metric | Earlier edition | Revised edition |
| --- | ---: | ---: |
| Bounded decision | 8/8 | 8/8 |
| Decisive evidence and scope | 8/8 | 8/8 |
| Exact citation | 7/8 | 7/8 |
| Decision-changing follow-up | 8/8 | 7/8 |
| All four handoff criteria | 7/8 | 6/8 |
| Release and SciFact study HTML opens | 6 | 3 |
| All source opens | 33 | 34 |
| Deduplicated full source bytes | 3,981,363 | 2,024,344 |
| Deduplicated delivered excerpt bytes | 780,381 | 461,868 |

The release history showed why a stable eight-caller gateway could save
both work counters and still exceed the frozen p95 allowance. Three revised
sessions opened the short historical JSON. One still opened the full
historical page. The smaller homepage also reduced a fixed cost for every
session.

In both editions one Dory reader cited the exact original measurement
passage. The frozen rubric required the serving policy anchor for the
shallowest-eligible decision. One revised SciFact handoff proposed an
independently adjudicated comparison on fresh claims. It omitted a
prespecified decision or resource threshold. Those misses explain the
handoff totals. [Read journals and decisions](retained/) ·
[Masked grades](retained/rubric-grades.json)

Two model settings each assessed four authored projects in both conditions.
Route and citation were removed before one assessor judged the assessment
and next test. Wording could reveal an edition. The executable analyzer
statements were identical. Guidance, routes, and packaging changed
together. Reading counts describe the local source reader, including
entire payload charges for anchor reads. [Source manifests](retained/source-manifest.json)

## Replay the agent scores

From this directory, run with Python 3.11 or later.

```sh
python3 score.py retained > replay-scores.json
cmp replay-scores.json scores.json
```
