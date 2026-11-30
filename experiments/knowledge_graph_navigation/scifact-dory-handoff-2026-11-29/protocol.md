# Fresh brief comparison for the SciFact and Dory handoffs

Compare the tested public edition at e1e7942d321f918389aba90a0abb298d43e1fd71
to the deployment containing both fixes. Verify the revised homepage and exact
passages against the tested artifact before starting any agent sessions.
Freeze these four new scenario files, both model names, the common catalog,
the scoring rules and the eight-open limit before examining responses. Run
each task in each edition with independent sessions and no conversation history.

Both arms start at their own homepage and use the same bounded source reader,
source titles and available paths. The reader supplies the whole JSON export
or a text excerpt from HTML. Both arms can follow the run export's exact
pinned SciFact protocol link for the decision threshold. Its bytes must
match the protocol in each tested replay. The revised arm exposes the direct homepage
Dory route, distinguishes its citation roles and conveys auditable local
numbers there. Its SciFact diagnostics include the follow-up thresholds.

Score the decision and deciding citation by exact match. Score assessment and
next measurement on the rubric below. Mask edition, model and citations for
assessment and follow-up grading. Retain all sessions, including failures.
Report decision, assessment, citation, follow-up and all-four handoff counts.
Also report unique source bytes by SHA-256 within a session, unique bytes of
delivered text, total opens, and full study or chapter opens. Include search
output in both byte measures. The revised arm preserves reading savings in
this set if total unique source bytes do not increase. Report topic-level
costs as well. This is a small targeted comparison with shared tasks and two
model configurations. The homepage and packet effects are bundled, and the
comparison cannot isolate each edit or generalize to other tasks.

| Brief | Decision and exact citation | Assessment required | Follow-up required |
| --- | --- | --- | --- |
| Screening | Keep single. SciFact diagnostics, three-paper run or pinned protocol | Justified releases 21→24 and failed certifications 52→81. Explain that missing annotations are failures to certify and cannot be counted as known erroneous verdicts. | Fresh paired claims, independent paper and citation adjudication, lower endpoint of paired interval strictly above zero net justified releases per 100, no increase in failed certifications, at most 1.8× all model input tokens. Keep single if a gate fails. |
| Strict bound | Keep single. SciFact diagnostics, three-paper run or pinned protocol | The interval's lower endpoint is zero, which fails the strict positive gate, even though the point estimate is positive, failures tie, and 1.3× meets 1.4×. | Fresh paired claims, independently adjudicate the unjudged selections and keep unresolved cases separate. Use a lower endpoint strictly above zero, no more failed certifications, and the 1.4× token cap. The bound or cap can be stated in the assessment if used in the follow-up. |
| Three depths | One loop. Dory eligible-depth policy | All three depths qualify for screening. One is shallowest, with local p95 about 2.55 s and 306 MiB reserved KV, compared with about 6.09 s and 816 MiB for four. | Recheck quality, queue-inclusive p95, and actual peak memory on representative target traffic. Local KV reservation and loopback timing are limited measures. |
| Burst depths | Two loops. Dory eligible-depth policy | One fails exact quality. Two and four pass all gates. Two is shallowest even though four has lower observed p95. The table is project evidence. | On representative new traffic, compare depths with the same setup and remeasure quality, queue-inclusive p95 and peak memory against the gates. |

## Reader repair and URL-format confirmation

The first run exposed concurrent receipt writes that allowed a ninth read.
Retain the full initial run and repeat all briefs and model settings after
serializing the check and write. Keep the original prompt for this repeat.

The initial responses also showed that "exact public passage" could prompt a
quote in the citation field. Run a separate confirmation with the same
scenarios, model settings, budget, and scoring, using an explicit single-URL
requirement in the prompt. No answers or source hints are added. Retain all
three runs with the prompt versions identified. The URL-format confirmation
uses independent sessions on the same brief set.
