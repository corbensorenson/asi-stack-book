# Both routes reached the same research decisions

All 16 sessions gave the correct bounded decision, decisive input
assessment, exact citation and follow-up measurement. The project-mining
route used 0.18% more deduplicated source payload bytes and one additional
source open. The comparison found parity on the scored outcomes.

| Measure | Ordinary navigation | Project-mining route available |
| --- | ---: | ---: |
| Correct bounded decision | 8/8 | 8/8 |
| Decisive input assessment | 8/8 | 8/8 |
| Exact citation | 8/8 | 8/8 |
| Decision-changing next measurement | 8/8 | 8/8 |
| All four criteria | 8/8 | 8/8 |
| Source opens | 33 | 34 |
| Deduplicated full source payload bytes | 5,052,950 | 5,062,002 |

Two models assessed all four fresh authored project briefs in both routes
after the public book was verified. Each session opened the same site
homepage and could use the same analyzer. The project-mining route also
offered compact findings and evidence. The verified snapshot was
`af81ca8648eed8bdd4099fd0375b2631c90e90d6`.
[Deployment](https://github.com/corbensorenson/asi-stack-book/actions/runs/46282529210) ·
[Frozen protocol](protocol.md) · [Source receipt](retained/source-manifest.json)

All calibration readers qualified the gateway only for the supplied burst.
All museum readers identified a scheduled caller missing from both arms
and held placement. All transit readers distinguished the scheduler list
from the missing commit history and declined to treat the copied digests
as independent. All handbook readers retained the single-paper reference
and distinguished unjudged selected papers from verdict disagreements.
[Scores](scores.json) · [Decisions and read journals](retained/)

## Where the reading went

All 16 sessions opened at least one full study source payload, either as
the complete page or through an anchor. In total, readers opened full pages
without an anchor seven times in the ordinary route and five times in the
project-mining route. Only two sessions opened a compact finding. None opened
the project-mining index. The two routes converged on similar materials,
including the shared analyzer in all twelve release-project sessions.
An exploratory calculation over the delivered excerpts counted 2,661,368
deduplicated bytes for ordinary navigation and 2,053,460 for the
project-mining route, 22.8% less. The prespecified full-payload accounting
charges the entire page even when the reader extracted an anchor.
[Open journals](retained/) · [Reader](read.py)

This identifies the next question for discovery research. Can readers find
the compact policy and diagnostic fields from ordinary homepage links
before opening a study page? The current trial does not establish a
benefit from offering the compact route. Both routes shared access to the
provenance-aware analyzer and the same citation diagnostics, so it also
does not isolate the effect of those changes on decisions.

The four scenarios are authored inputs with simulated telemetry. Each
scenario appears in two model settings per route. The assessor graded
assessment and next measurement on shuffled submissions with the
citation and route labels removed. Wording could reveal a route. The
outcomes describe these briefs and this offline reader. The byte counts
exclude supplied project files and do not measure billing or network
transfers. [Masked grades](retained/rubric-grades.json) ·
[Mask mapping](retained/mask-map.json)

## Replay the scores

From this report's directory, use Python 3.11 or later.

```sh
python3 score.py retained > replay-scores.json
cmp replay-scores.json scores.json
```
