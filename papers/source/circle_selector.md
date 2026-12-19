# What can a selector actually know?

**Lessons  ·  Research collection  /  14 December 2026  /  Local review draft**

These exercises belong to the teaching review queue. The saved task outcomes support retrospective calculations. They cannot establish prospective policy performance.

## A lesson for Routing Heads and Governed Deliberation

**Predict before reading on.** Seven routing policies answer the same 32 tasks. The best fixed policy succeeds 21 times. A special oracle succeeds 24 times. If you could always pick the right one of the seven, would you get 24?

**Answer.** You would get **23**. On nine tasks every ordinary policy failed the recorded answer check. On the other 23 at least one passed. The book's special oracle receives the gold route and, for nonterminal routes, can search the underlying candidates using the answer rubric. Its menu differs from the seven completed outputs. The original 24 remains a valid record of that procedure. Subtracting 21 from 24 would overstate the opportunity for this particular seven-way selector by one success.

| Same 32 tasks, different choices | Best fixed | Choose the best available output per task | Extra successes |
|---|---:|---:|---:|
| Seven ordinary routing policies | 21 | 23 | 2 |
| Four stopping policies | 12 | 14 | 2 |

The second comparison is useful in class. Direct generation, adaptive stopping and verifier-gated stopping each got 12 right. Fixed deliberation got 11. Its two repairs and three corruptions disappear in the net loss of one. The union of all four policies' successes reaches 14. **A policy can lose on average and still supply every additional success in a portfolio.** Even the direct and fixed outputs alone attain that union in hindsight.

**Transfer question.** Would a learned router therefore improve accuracy by 6.25 percentage points? That is the ceiling on these saved outputs. A stopping selector must find the two useful repairs without seeing their grades and without giving back its gains elsewhere. The record charges a matched three-candidate budget. Simulating selection does not demonstrate reduced generation cost. Route-label agreement, answer-rubric success, authorization and useful completion must be reported separately.

### How many reviews would prove it?

We treated one review as disclosing which outputs pass on **one task**. Before a review we know which recorded answers are identical within that task. We allow any subset of distinct answers to pass, including none. Identical answers must have the same grade. Unreviewed tasks can vary independently. This is a deliberately broad uncertainty model for an auditor with hidden rubrics. The original book experiment already had the grades.

| Minimum number of task reviews, chosen with hindsight | Seven routes | Four stopping rules |
|---|---:|---:|
| Certify at least one extra success | 2 | 2 |
| Certify at least two extra successes | **4** | **5** |
| Rule out three or more extra successes | **27** | **22** |

These are separate questions about the very same completed rows. Certifying a lower bound on the gain can be much cheaper than certifying an upper bound. The numbers give a retrospective minimum for a whole-task review, not a blind ordering algorithm or a bill for individual annotations.

**Check the four-row proof yourself.** Use the fixed order LLM-first, hard rule, learned router, semantic cache, LLM-first tool agent, modular tool system and full reflexive route. Each 1 means that the answer passed. These task labels abbreviate `m6-` IDs.

| Task | Seven grades | What the row demonstrates |
|---|---|---|
| 06 | `0000001` | Only the final policy succeeds. |
| 09 | `0110000` | The final policy fails and another succeeds. |
| 10 | `0000001` | Only the final policy succeeds again. |
| 11 | `1111110` | The final policy fails a second time. |

Every fixed choice misses at least two available successes among the four rows. No future revelation can remove these misses. The checker also rules out every three-row proof. The five-row stopping witness uses tasks 05, 11, 12, 16 and 26. These two classifications reuse one pool. They are not independent replications.

### Derivation and independent check

Let $y_{ij}$ denote the binary grade of policy $j$ on task $i$ and $b_i=\max_j y_{ij}$. Then the number of successes an all-knowing selector can add is

$$
G=\sum_i b_i-\max_j\sum_i y_{ij}=\min_j\sum_i(b_i-y_{ij}).
$$

On revealed rows count the missed successes for each policy. A positive certificate for $G\ge k$ needs at least $k$ misses per policy. This is sufficient by nonnegativity and necessary because all hidden rows may fail uniformly. The minimum is a set multicover problem. This argument allows several distinct answers to pass. The binary-classifier rounding theorem in paper B has different hypotheses.

To search for a completion reaching $k$, on each hidden row it suffices to let **one answer class** pass. Starting with several passing classes, retain one. Its members still have zero misses, and the other classes can only gain misses. Starting with none, giving one class credit also decreases no miss count. The program tracks the remaining miss counts capped at $k$. If a completion reverses the proposed verdict, any sufficient certificate must disclose at least one row on which it differs from the actual grades. Branch on those rows.

A second check avoids that search. For routing, 27 separate single-row changes can each produce a third extra success. All 27 rows must be reviewed. For stopping, 17 rows are mandatory this way. Among the rest, 23 pairs can reverse the verdict when changed together. An exhaustive minimum vertex cover of those pairs requires five further rows. For each upper bound, direct enumeration over the remaining hidden answer classes rules out a reversal. These matching lower and upper checks establish the two negative minima for this audit model.

![Available successes compared with the strongest fixed policy. Both menus draw on one common task pool. The gold-assisted route is outside the first menu.](figure.svg)

## A second lesson for Verification Bandwidth

**Predict before reading on.** In the book's SciFact-Open comparison, choosing among three retrieved papers certified 24 of 213 claims, compared with 21 using the first. How many of those 24 required the third candidate under the existing selector?

**Answer.** On this pool, **zero**. Replaying the stored score vectors and citation checks with a two-paper cutoff recovered the same 24 certified claims. The third paper added 426 model readings, 61,056 input tokens and 20 releases that failed the certification rule. This comparison concerns the first two ranks of one frozen retrieval and scoring procedure.

| Policy | Certified | Released without certification | Held | Model readings | Input tokens |
|---|---:|---:|---:|---:|---:|
| First only, original | 21 | 52 | 140 | 426 | 61,267 |
| Best of two, retrospective | 24 | 61 | 128 | 852 | 124,526 |
| Best of three, original | 24 | 81 | 108 | 1,278 | 185,582 |
| Read the second only after a nonneutral first verdict | 22 | 51 | 140 | 572 | 82,716 |
| Read the second only after a neutral first verdict | 23 | 62 | 128 | 706 | 103,077 |
| Read the second only on the three known gains, hindsight | 24 | 51 | 138 | 432 | 62,238 |

The last row uses future grades. It illustrates precisely the leakage that G studies. The other new rules were chosen after the data were available. The first two candidates alone already required nine more uncertified releases than the original baseline. The book's rule required no increase in these failures and a positive lower interval endpoint. Keep the original decision. The nonneutral gate is worth testing prospectively because it gained one certification with one fewer uncertified release, at the price of 146 readings. A one-case change is fragile.

**What this adds to H.** Every first-policy success was also a three-policy success. An oracle switching between those policies can therefore add **zero** certifications over always searching three, if certifications are the only objective. The price, failure count and abstention rate can still favor a different policy. This is an example where routing for quality and routing for cost ask different questions.

**What if missing judgments were collected?** The original first and three policies released 33 and 57 unjudged selections respectively. In a *different* scoring exercise, let only those currently unjudged releases receive new binary credit, with repeated selections on a claim graded identically. Keep all other results fixed. The possible oracle advantage over the better fixed arm runs from **0 to 14 claims**. For two policies the advantage is the smaller of the two exclusive win counts. Only 12 different-document pairs of unjudged releases and two first-unjudged versus recorded-failure pairs can create a first-only win. Fourteen such wins can coexist with at least 14 three-only wins. The script enumerates every attainable count. This is a sensitivity range under permissive judgments. It is neither a confidence interval nor a prediction of how reviewers would vote.

**Next experiment.** On fresh, disjoint claim groups, freeze the first-only, two, three and conditional rules, including tie breaking. Blind adjudicators to retrieval rank and policy identity. Charge all attempted readings, judgment effort and latency. Report paired gains, losses, held outputs, unanswered judgments and reasons for certification failure. Preserve the original protocol's claim-group dependence and adoption test. Do not treat three overlapping candidate lists as independent trials or the third reading as paper A's single-change signal.

## Third exercise · Resource Economics and Token Budgets

Eight locations cost one each to check. With probability .1 one changed, uniformly. A hint costs .25 and names the changed location, or a uniform location if nothing changed. Could a one-in-a-million chance of naming a different location change the price of certainty?

**Answer.** A perfect report needs one check. With silent error a negative check leaves seven possibilities. A scan costs $8-.1(7/2)=7.65$. Under symmetric misdirection immediate purchase followed by checking the reported location first costs $.25+.9(8)+.1(1+4\epsilon)$. At $\epsilon=10^{-6}$ this is 7.5500004 versus 1.25 at zero. Paper A proves endpoint optimality by concavity. A marked loss permits different exclusions. Ask learners which zero in the table would have to be warranted by the instrument.

## Editorial handoff

| Destination | Evidence and boundary | Adopt only if |
|---|---|---|
| Routing Heads and Specialist Cores, Governed Deliberation and Test-Time Scaling | P4 route and stop grades on the same tasks, including the separate gold-assisted procedure | Preserve the action menu, whole-task review definition and three-candidate charge |
| Verification Bandwidth and Context Adequacy | SciFact-Open saved scores and judgments | Keep all retrospective cutoffs labeled, original failure gate and missing judgments visible |
| Resource Economics and Token Budgets | A, symmetric support example and Answerability Atlas section 5.2 | State the static support assumption and compare against information already present. Do not import the price formula into a coupled build budget |

The book's intake, editorial approval and release process remain separate. No chapter change is proposed as a completed experiment. The review register and evidence hashes travel with the local package.

Source locations below are relative to the local ASI Stack checkout. The evidence comes from the records and source text.

- **Study inputs** — `experiments/p4_routing_deliberation/results/confirmatory_result.json`, `experiments/scifact_three_papers/observations.json` and `experiments/scifact_three_papers/results.json`.
- **Definitions** — `experiments/p4_routing_deliberation/design.json`, `scripts/evaluate_p4_m6_routing_deliberation.py`, `experiments/scifact_three_papers/protocol.md` and `experiments/scifact_three_papers/score.py`.
- **Teaching context** — `editions/reader_manuscript/current/first-lesson.qmd`, `chapters/routing-heads-and-specialist-cores.qmd`, `chapters/governed-deliberation-and-test-time-scaling.qmd` and `chapters/verification-bandwidth-and-context-adequacy.qmd`.
- **Other comparisons** — `papers/answerability_atlas_synthesis.qmd`, `experiments/decision_value_transfer/README.md`, `docs/circle_kv_cache_receipt_slice.md` and `docs/claim_bearing_experiment_competence_standard.md`.
- **Editorial boundaries** — `docs/project_improvements.md`, `docs/book_outline.md`, `book_structure.json`, `sources/source_inventory.json` and `docs/living_update_workflow.md`. The book checkout reported HEAD `77cf530f8aa80a93157ff55e20dd8213e5ce7846`. Input digests identify the actual study files.

## Evidence and limits

| Proposed mechanism | What the comparison isolates | Resource charged |
|---|---|---|
| Route or stop | Saved graded outputs | Whole-task reviews and all generated candidates |
| Read farther | Nested candidate lists | Model readings, input tokens and releases |
| Buy a report | Mathematical example only | Expected inspections and fee |

**Transfer.** A teaching replay can reveal a missing control. Only new disjoint data and a frozen choice rule can test the policy suggested by that replay.

## Reproduction

Recompute the four-row cover first. `python3 scripts/wo11_asi.py --book ../AI_book` in the original tree compares the full saved studies. Offline checks operate on retained grades and totals.

Start with `python3 check.py Lessons` from the collection root. Figure inputs and transformations are in `figures.py`. Workspace paths in this guide refer to the original research tree. The comparison register identifies prior work and limits of the search.
