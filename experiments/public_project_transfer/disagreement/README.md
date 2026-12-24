# Reference disagreement in an exact-answer cache decision

All four fresh programs given the original brief recommended the baseline
on every valid reference disagreement. All eight given an explicit rule
held the recommendation on every disagreement and still made the expected
choices on the clean workloads. For this task, one sentence was sufficient.
The longer book passage matched its results.

| Instructions supplied | Programs holding on all three disagreements | Programs passing all ten checks | Correct case executions |
| --- | ---: | ---: | ---: |
| Original Boolean brief | 0/4 | 0/4 | 28/40 |
| Original plus one explicit sentence | 4/4 | 4/4 | 40/40 |
| Original plus the worked chapter passage | 4/4 | 4/4 | 40/40 |

The same expression can carry the same wrong reference every time it occurs.
On that control, 30 requests contained ten distinct inputs, so caching
saved 20 evaluations. Each program correctly counted 27 exact answers per
route. The four original-brief programs still chose the baseline. The
eight given the explicit instructions held. A different control changed a
reference on a cache hit. After the reference was restored, all twelve
programs chose the cache at exactly 10% savings. There were zero false holds
on the clean cases. Every new program also held on the parse failure and
on the unknown label. Those two controls scored the decision only.

Two model configurations each produced two programs per condition in
separate ephemeral sessions, with the same upstream records, documentation
and output requirements. They were given the assigned text directly. These
are four program submissions per condition and repeated tests of the same
program, with one benchmark and a constructed exactness policy. The result
does not measure human comprehension, book discovery, label adjudication
quality or performance where annotation disagreement is expected. Both
routes computed the same Boolean values. The reference conflicts therefore
exercise a shared mismatch. A cache-specific wrong answer would require a
separate fault case. Keep the
ordinary one-sentence rule as the comparator if testing another domain.

## Inspect or replay

[Preregistered protocol](protocol.md) · [Exact delivered prompts](retained/briefs.json) ·
[Assignments](assignments.json) · [Programs and exit receipts](retained) ·
[Expected and actual fields for every execution](scores.json) · [Original comparison](../README.md)

The preregistration commit was `b647ea8921e25e2ee1fe675daf5b08fe5ece8300`.
The sessions ran with Codex CLI 0.171.0-alpha.13 and high reasoning effort.
To reproduce the scores from the study directory, download the original
Boolean file once. The scorer verifies its digest before evaluating any
submission. Python 3.12 and the standard library suffice for offline replay
after download.

```sh
curl -fsSL https://raw.githubusercontent.com/suzgunmirac/BIG-Bench-Hard/9ee07bd481feebf959a6b59d61ea57bdcf30964d/bbh/boolean_expressions.json -o /tmp/asi-boolean-source.json
python3 check.py /tmp/asi-boolean-source.json > /tmp/asi-disagreement-scores.json
cmp /tmp/asi-disagreement-scores.json scores.json
```

Reuse of listed author originals follows [LICENSE.md](../../../LICENSE.md). CC BY 4.0 covers listed prose and figures. Apache 2.0 covers listed software, data and results. Exclusions apply.
