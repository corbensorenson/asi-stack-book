# SciFact follow-up and Dory policy handoffs

With the citation field specified as one URL, the revised book matched the
previous edition on complete handoffs and reduced deduplicated source bytes
by 7.2% and delivered excerpt bytes by 28.6%. All eight revised answers
picked the right decision and gave an exact citation. The revised SciFact
answers supplied all four follow-up designs, up from three. All four revised
Dory answers cited the serving policy. All four previous Dory answers also
used the policy in this run.

The published SciFact diagnostics distinguish the original strict gate from
the thresholds and work cap a new project freezes. The Dory policy export
carries the six observed workload and depth rows, their scope, and separate
citation URLs for the policy and the measurements. Its homepage and agent
entry links go straight to that export. [SciFact diagnostics](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-citation-retrieval.html#citation-certification-failures) ·
[Dory selection policy](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/dory-serving-depth.html#eligible-depth-policy)

## Verified publication

Comparison source revisions are `e1e7942d321f918389aba90a0abb298d43e1fd71`
and `c5b4a7649d85e85044706f0487a8b93547c881fe`. The former is the previous
verified reading edition. The revised site was rendered, validated and
deployed from the tested artifact. Twelve public files matched the artifact
byte for byte before the first model session. Both replay archives also
matched the baseline bytes. [Tested build](https://github.com/corbensorenson/asi-stack-book/actions/runs/46352906823) ·
[Pages deployment](https://github.com/corbensorenson/asi-stack-book/actions/runs/46354793350) ·
[Live verification receipt](retained/live-verification.json)

## Comparison with the URL field specified

Four briefs authored for this comparison ran in two independent model
configurations per edition. All 16 sessions in this round started their
recorded site reads at the homepage, stayed within eight source opens, and
submitted an answer. The source menu and access to the pinned SciFact
protocol were identical across editions.
The grader scored the anonymous assessment and follow-up text against the
frozen rubric. Decision and citation fields were matched exactly by script.

| Measure | Previous | Revised |
| --- | ---: | ---: |
| Correct decisions | 8/8 | 8/8 |
| Assessments meeting every rubric item | 8/8 | 7/8 |
| Exact citations | 7/8 | 8/8 |
| Follow-ups meeting every rubric item | 7/8 | 8/8 |
| Complete handoffs | 7/8 | 7/8 |
| Source opens | 45 | 27 |
| Full study, chapter or raw study opens | 9 | 9 |
| Deduplicated source bytes | 2,384,718 | 2,212,194 |
| Deduplicated delivered excerpt bytes | 718,399 | 513,019 |

The previous edition's missed screening follow-up allowed a positive point
estimate to pass even when the lower interval endpoint did not exceed zero.
It also supplied a text-fragment URL outside the frozen citation set. The
revised edition's missed lookup assessment correctly selected one loop
and reported the one- and four-loop measurements with the right policy
citation. It omitted that two loops also cleared the local gate.

| Topic | Previous source bytes | Revised source bytes | Previous delivered bytes | Revised delivered bytes |
| --- | ---: | ---: | ---: | ---: |
| SciFact | 1,791,538 | 1,382,311 | 569,800 | 421,129 |
| Dory | 593,180 | 829,883 | 148,599 | 91,890 |

One revised lookup session opened the 246,846-byte chapter to see its
measurement section even after opening the compact policy. This accounts for
the Dory source-byte increase. The reader delivers an excerpt of an HTML
section, so both source and excerpt bytes matter. Source bytes estimate
whole-file reading cost under this experiment's transport model. Neither
measure records API tokens or real browser transfer. The small targeted set
and repeated model configurations limit what can be inferred beyond these
briefs.

Four previous-edition sessions and one revised-edition session also opened
the installed book-maintenance skill outside the bounded source reader.
It provides editorial instructions and contains no SciFact or Dory case
answers. Those reads are outside the site-byte totals. Charging the
7,792-byte skill once to each of those sessions gives 2,415,886 versus
2,219,986 bytes, an 8.1% reduction.

## Reader audit and prompt sensitivity

The initial run exposed a race in the bounded reader. One previous-edition
session recorded nine opens when concurrent commands checked the journal
before either wrote its receipt. That run is retained as a diagnostic.
Serializing the limit check and receipt write allowed exactly eight successes
in a 16-request concurrency check. All sessions in the two subsequent rounds
followed the limit.

The original prompt said to provide an exact passage and some responses
put its quotation in the citation field. With that prompt retained after
the reader repair, exact citation fields scored 3/8 and 4/8, even though
responses sometimes contained the right URL elsewhere. The added
confirmation specified a single bare URL and repeated every task and model
under both editions. It tests source choice with an unambiguous output format.
The releases, briefs, and scoring rules were shared across the rounds.

| Round | Previous complete | Revised complete | Previous source bytes | Revised source bytes |
| --- | ---: | ---: | ---: | ---: |
| Initial diagnostic | 2/8 | 3/8 | 2,272,196 | 1,924,178 |
| Atomic reader, original prompt | 3/8 | 4/8 | 2,218,919 | 2,184,629 |
| Atomic reader, bare URL prompt | 7/8 | 7/8 | 2,384,718 | 2,212,194 |

[Protocol and frozen rubric](protocol.md) · [Initial scores](initial-scores.json) ·
[Original-prompt repeat scores](repeat-scores.json) · [URL confirmation scores](scores.json)

Run the following in this directory to regenerate the score records from
the retained decisions, source receipts, and rubric grades.

```sh
python3 score.py initial
python3 score.py repeat
python3 score.py retained
```
