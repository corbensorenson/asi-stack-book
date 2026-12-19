# Project improvement proposal

Prepared for Corben Sorenson on October 2, 2026.

**Status: advisory proposal.** This document collects improvements for author and maintainer decisions. It is not an active roadmap, a completion declaration, an evidence transition, a release gate, or authorization to publish, spend, contact reviewers, open protected tasks, or change a frozen campaign. Selected recommendations enter the existing active roadmap through its normal amendment process. This proposal does not change any chapter claim label or support state.

[December 11 research credibility and usefulness work order](#research-credibility-and-usefulness-work-order) · [First delivery](#first-delivery) · [Coverage of all 114 recommendations](#coverage-of-the-existing-improvement-catalog)

The [post-publication audit](#post-publication-audit-of-astras-revisions) checks the revised book at its live commit and prioritizes the remaining evidence, reading, and navigation problems.

The [November 18 editorial review](#november-18-2026-editorial-review) identifies four reproducible reader-facing problems and prioritizes revisions to the argument. The [November 2 review](#november-2-2026-missing-content-review) retains the full unit-by-unit editorial map.

The baseline reviewed was commit `5ae6da1ef0b653d1248f83ca633e7658ac13dc4e`. The preceding detailed review exercised all 475 registered validation units in split batches and targeted rechecks: 460 passed and 15 remained failing. Lean built successfully; the technical book, Human Reader and paper library rendered; strict browser checks passed across 234 page/viewport pairs. Those results are dated observations, not a permanently current health declaration. Additional investigation for this proposal inspected admission tools, bundle construction, deployment ordering, registry metadata, formal trust dependencies, reader length distributions and existing planning owners, and consulted the primary technical references cited below.

## Research credibility and usefulness work order

**December 11, 2026 · Commissioned for Corben Sorenson · Proposed scope for The ASI Stack**
Baseline [`77cf530f8`](https://github.com/corbensorenson/asi-stack-book/tree/77cf530f8aa80a93157ff55e20dd8213e5ce7846) covers 89 reference chapters and 26 Human Reader units.

**Deliver a research resource that helps someone decide what to believe, reproduce the decisive observation, and design a test that could overturn the conclusion.** Keep the technical reference intact while improving the route through it. Start by correcting two interpretations that can mislead a reader even when every stored score is accurate.

| Who needs it | Practical test of the finished work |
|---|---|
| Corben investigating an unfamiliar paper | Save a prediction, locate the closest prior work, choose a discriminating test, and return later to see which assumption changed. |
| A researcher assessing a claim | Recover its exact wording, comparator, input population, uncertainty, failure cases and reproducible calculation from a stable citation. |
| A technically curious reader | Work through an example, explain the mechanism in plain language, then solve a different case where the obvious answer is wrong. |
| A builder deciding what to ship | Identify the simplest sufficient design and the observed failure that would justify paying for another component. |

### First delivery

**Assign W01 first.** Give the research editor and experiment maintainer the routing and citation records named below. Return a narrowly scoped correction with before-and-after wording, two executable checks and a list of affected reader, reference and machine-readable passages. Use retained records only. A new training run, human study or infrastructure change would add delay without settling either historical count.

Next, finish W02 and use W03 to review the claims behind three short lessons. Deliver those lessons through W04–W07 before rewriting the remaining units. Use the first delivery to decide which changes deserve repetition. Keep longer experiments on their existing schedules.

| Delivery | Included work | Evidence required to move on |
|---|---|---|
| A · Trustworthy corrections | W01 and W02 | Both historical counts replay, visible metadata has a defined meaning, and the documented planning command succeeds. |
| B · Useful on the first visit | W03–W07 on the three pilot cases | A reader can decide before seeing the answer. A researcher can follow each case to its exact score and reproduce the calculation. |
| C · Coverage and transfer | Extend W03–W07 across the book, apply W11 | Each of 89 chapters and 26 units has a reviewed disposition. Record actual learning evidence separately from editorial review. |
| D · Stronger research evidence | W08 and W09 when their existing prerequisites allow | Each question has a justified decision, a bounded inconclusive result or a named blocker. A blocker leaves the research open. |
| Ongoing maintenance | W10 and W12 at each affected delivery | Earlier citations remain usable. Current views agree. No silent change to a historical result or claim’s support. |

**Roles denote responsibilities.** Corben owns editorial choices and research priorities. A maintainer can cover several roles. Where independence matters, disclose any shared author, grader, data source or implementation. A second process on the same inputs alone cannot establish independent replication.

The [active roadmap](post_v2_3_maintenance_transfer_and_publication_roadmap.md) and [machine record](../roadmap_records/post_v2_3_maintenance_transfer_and_publication_status.json) continue to own execution. W01–W12 are handles for this brief. The crosswalk below covers the existing 114 recommendations. At the reviewed revision, 30 were marked verified and seven were listed as active. Preserve verified work and retest specific risks. The active editorial items are J02, J06, J07, K01, L02, J05 and I04. This brief adds no completion, evidence, release or outreach decision.

### W01 · Correct the routing and citation accounts

**Lead — research editor with experiment maintainer. Start from retained observations.**

**Routing.** Trace [the chapter](../chapters/routing-heads-and-specialist-cores.qmd), [deliberation](../chapters/governed-deliberation-and-test-time-scaling.qmd), the [historical summary](post_v2_1_empirical_results.md), [runner](../scripts/run_post_v2_1_p2.py), [evaluator](../scripts/post_v2_1_p2_evaluator.py) and [test record](../experiments/post_v2_1_evidence_program/p2/results/test.json). Distinguish the six-way classifier from the prompted answerers.

- Recompute the denominator from file hashes and request IDs. The learned route matched 59 of 60 target labels. Four calls per request produced 240 generations and 360 scored slots. On all 60 requests the three diversity slots repeated the raw response. All 240 generations opened a reasoning block without a recorded closing marker. None of the 360 slots passed exact scoring. The 20 successful decisions were ten abstentions and ten clarifications.
- Explain why the evaluator could report zero parse failures. It treated only an empty normalized string as a parse failure. Distinguish a missing final answer, a malformed list, a duplicate candidate and a completed wrong answer. The saved text alone cannot identify the stop reason.
- Keep the original score. Replace the inference about 360 substantive failures with a description of the failed answer pipeline. Put the claim that a lightweight router can scale to ASI in the research questions. First ask whether routing beats a strong direct model and a static rule at matched useful completion and full cost.
- Add controls for a valid list, malformed list, incomplete output, repeated answer, correct final answer and wrong final answer. Show both the end-to-end denominator and performance conditional on valid answers. Apply any changed scoring policy prospectively.

**Citation search.** Recompute the [three-paper comparison](../experiments/scifact_three_papers/score.py) on its 213 paired claims. Bring [Unit 15](../editions/reader_manuscript/current/chapters/unit-15-verification-bandwidth-claim-ledgers-and-proof.qmd) and [the reference](../chapters/verification-bandwidth-and-context-adequacy.qmd) up to the precision of the [first lesson](../editions/reader_manuscript/current/first-lesson.qmd).

| Mutually exclusive disposition | One paper | Choose among three |
|---|---:|---:|
| Certified | 21 | 24 |
| Unjudged paper | 33 | 57 |
| Agreed with a pooled label but lacked required citation provenance | 6 | 12 |
| Agreed on the label but missed required highlights | 8 | 8 |
| Disagreed with an available label | 5 | 4 |
| Held | 140 | 108 |

Explain the 29 additional certification failures and the 24-paper net increase in unjudged selections. Of the 32 previously held cases released by wider search, two became certified. The third gain came from a previously unjudged release. Preserve the 426 versus 1,278 readings, the original uncertainty interval and the decision to keep the first-paper rule. A future blind assessment of unjudged selections would address a different question.

**Accept when** both ledgers reconstruct from retained inputs, tests catch a missing or duplicated row, and the narrative, summaries, graph, download and agent answers preserve the same limits. Leave historical files intact. If counts fail to reconcile, record the disagreement and withhold the affected interpretation.

### W02 · Fix the contributor path and reconcile maturity labels

**Lead — tooling maintainer. Run alongside editorial correction where capacity permits.**

- Reproduce `python3 scripts/book.py html --site build/project_improvements_site --local --plan`. At the baseline it rejects `validate_book.py` as an unreviewed HTML interface. [The adapter](../scripts/book.py) scans pre-render checks in [the Pages workflow](../.github/workflows/build-pages-artifact.yml). Delimit the relevant steps, handle the positional site argument for the public reading routes check and preserve strict rejection of unknown, conditional or weakened required checks.
- Keep A06’s [rendered date policy](living_update_workflow.md#chapter-revision-and-source-review-dates). All 89 archived chapter pages passed the revision and source-review check. The 66 differing legacy date strings among 75 comparable source rows do not establish a display defect. Avoid rewriting dates.
- Resolve eight maturity wording differences among 71 comparable pairs. Inspect dangerous capability, perception, embodied agency, multi-agent dynamics, learning-compute topology, learning theory, physical compute and adjudicated persistence. Distinguish substantive version drift from deliberate display summaries. Specify the source for each display and the treatment of the other 18 chapters without a comparable pair.

**Accept when** the documented plan enumerates the intended checks, a fixture with an unrecognized required check fails, and all 89 rendered status sections match the documented policy. Include a regression for a v0.3 declaration displayed as v0.2.

### W03 · Give each consequential claim a challenge

**Lead — research editor. Start with the three contributions and the pilot cases.**

For each [proposed contribution](three_defended_contributions.md), write the strongest case for an ordinary alternative, the smallest proposed improvement, why it might work, what would invalidate it, and the decision following a tie. Then inspect all 89 core claims and the numerical or causal statements that carry their conclusions. Prioritize public summaries, high-impact claims, recent preprints, surprising results and passages that imply transfer.

1. State the question and scope first. Distinguish a design obligation, an observation, a literature finding, a theorem and a prediction. Keep the official claim label separate from its support state. All 89 core claims start at argument support in this baseline.
2. Link the exact claim to the passage, table, proof or executable record that supports it. Give the unit of analysis, population, strongest comparator, cost, uncertainty, failed attempts, conflicts, dependence and missing observations. Show whether each result bears directly on the claim, a narrower proposition or a proxy.
3. Trace influential citations to the relevant version and passage. Record the strongest counterevidence and at least one plausible rival explanation. Check revisions, corrections, duplicate variants, author overlap and access limits. Label author-originated ideas and separate them from outside corroboration. Use the existing [source intake workflow](living_update_workflow.md#bring-in-a-new-ai-paper).
4. Compare each claimed contribution with the closest prior work. State what was borrowed, recombined, independently implemented or newly tested. Withdraw unsupported novelty or superiority wording. If a source cannot be reviewed, narrow the prose and identify the missing passage.

**Accept when** each consequential statement in the release scope has a checkable basis or an explicit unresolved status. Demonstrate a correction that changes a dependent conclusion while leaving an unrelated one and its prior citation intact. Use the existing claim matrix and transition process for substantive changes. No support promotion follows from completing an edit.

### W04 · Build three short investigations before scaling the rewrite

**Lead — learning editor with experiment maintainer. Depends on the corresponding W01 and W03 checks.**

Each investigation should ask for a prediction, show the smallest useful mechanism, change one condition, reveal the outcome, then present an unfamiliar transfer question. Give an answer key explaining why a tempting alternative fails. Make the policy decision visible before introducing the project’s terminology.

| Pilot | What to build | What a reader should be able to do |
|---|---|---|
| An upgrade passed but the customer still sees a failure | Start with the hypothetical Monday upgrade and Thursday incident. Contrast a version check with repeating the failed request. Then introduce the separate scoped Git and downstream Click studies. Show which extra receipt the maintainer can omit. | Distinguish authorization, technical success and customer recovery. Name the observation that would justify another handoff. |
| Did the better teacher hurt the student? | Start with the [digits recipe](../experiments/neural_architecture_diagnostics/digits/replay.py). Compare labels alone, trained and random features, and logistic regression. Show the squared error for targets of 5 and 0.1 at prediction zero. Compare gradient norms and exchange the scales of both teachers’ hidden targets. | Explain why equal loss weights can exert unequal pressure. Design a control that tests content separately from scale. |
| Should a second reader get a veto? | Use the 20 prevented failures versus 15 lost justified releases. Derive the break-even value before charging referral costs. Then show W01’s separate retrieval comparison and restore the cost of human review. | Change the decision as costs change. Distinguish a wrong label from missing evidence and a zero-release policy from demonstrated low error. |

The scale comparison is an exploratory teaching proposal. Preserve the original held-out result. To reconstruct the diagnostic, split only the 1,257 original training images into 1,005 fitting and 252 comparison images, stratified with seed 411. Use the original five training seeds. Within each seed keep batches, student initialization, schedule, adapter and loss weight fixed. Match target root mean square on fitting images in both directions. Include the two original-scale arms and labels alone. If the diagnostic is adopted, retain code, per-seed counts and limitations before quoting its measurements. A confirmatory study requires fresh independent evaluation.

**Accept when** the reader can make a choice before encountering the verdict, inspect the data behind each number and reverse the decision under a stated change. Keep hypothetical cases, published results and new exploratory work visibly distinct. Include text equivalents for diagrams and update only the media directly affected by a changed conclusion.

### W05 · Revise the narrative and the technical reference together

**Lead — manuscript editor. Expand after the pilots work.**

Use the [26-unit outline](human_reader_26_unit_outline.md), [existing editorial map](#unit-by-unit-editorial-map) and [manuscript review](reader_manuscript_review.md). Record a specific keep, edit, move or retire decision for every unit and reference chapter. Preserve stable IDs, original citations, redirects and ownership. Shorten repetitive prose before considering structural consolidation.

| Units | Required revision and reader exercise |
|---|---|
| 1–3 | Move the opening answer below the decision. Work through the $350 conventional route and the $450 repair or $275 reuse alternatives. Under those two adaptive outcomes, derive the reuse probability needed to win. Revoke the grant between plan and effect. |
| 4–8 | Separate reading, running and sharing a paper package. Trace two dashboards to a single source. Contrast reversible drafts with disputed user intent. Give both sides of an appeal credible costs and follow the affected person through an unsuccessful remedy. |
| 9–13 | Compare a verifier’s average gain with a lost critical behavior. Align timestamps, separate a stale build from a faulty prediction, replan only the invalid branch and let the reader repair the public-page translation before testing transfer to another domain. |
| 14–18 | Work the slot-7 overwrite and SET/PREVIEW memory traces. Use the citation pilot, identify who can still diagnose a delegated failure, trace a timed-out request to its observed effect and test whether two teams share a source of error. |
| 19–22 | Separate route accuracy from task success. Show one numerical optimizer update with different saved state. Compare staged and interleaved learning, then ask what decision changes when equal error fractions cover different populations. |
| 23–26 | Reprice verification, idle time and retries. Compare a better solver with a better editor on identical fresh targets. Return to the opening incident with eight proposals, four review slots and then no qualified reviewer. State which work waits, who bears the cost and which component can be removed. |

For the reference, put a short answer and a counterexample ahead of inventories. Separate the smallest executable mechanism from a mature proposal. Move repeated status material behind an accessible expansion while retaining exact technical contracts. Replace repeated concluding headings with a changed decision, a losing alternative or an open question that drives the next unit.

Teach prerequisites at first use. Include a small worked probability and calibration example, an attention or key/value cache trace, the difference between retrieval and generation errors, a loss and gradient calculation, a held-out scaling forecast against a last-value baseline and a coverage-versus-error table. Explain why nearest-rank p95 on twelve trials is the maximum. Identify assumptions, uncertainty and missing measurements. Cross-link the [dictionary](../products/ai_dictionary.json) and [model failure guide](../chapters/learning-theory-generalization-and-scaling-science.qmd#model-failure-diagnosis) where a reader needs them.

**Accept when** a reviewer can locate the mechanism, the competing explanation and the decision-changing observation for each revised unit. Reconcile all 89 chapter routes and 26 conclusions with the underlying evidence. Keep a justified shorter chapter short. Revise any conflicting length rule through its owner before applying the edit broadly.

### W06 · Support daily research and a first visit

**Lead — reader experience maintainer with Corben.**

- On [the homepage](../index.qmd) and [Reader index](../editions/reader_manuscript/current/index.qmd), offer three plainly labeled routes near the top. Diagnose a model failure, evaluate a paper, or decide whether to ship an AI-assisted change. Each starts with a decision, opens a worked example and ends at the record or code. Keep machine downloads next to a readable explanation. Name the narrative, full reference and condensed reference consistently.
- Make a reusable private research note from the [experiment templates](../appendices/research-experiment-templates.qmd). Include question, versioned citation, initial prediction, closest ordinary alternative, assumption, distinguishing test, result, cost, what changed, remaining doubt and revisit trigger. Link back to the cited version and the current correction history. Keep personal notes outside public builds.
- Support research by symptom, standard terminology, author terminology, method, dataset and negative or inconclusive result. Return a citable section rather than an undifferentiated long chapter. Test search aliases, back navigation, edition switching, saved citations and a deprecated result.
- Check keyboard operation and focus, screen-reader names and reading order, narrow reflow at 320 and 390 pixels, zoom, table access, diagram descriptions, high contrast and core routes without JavaScript. Preserve a usable text path for every decision.

**Accept when** all three starts are discoverable on the first phone screen at normal text size, with no answer revealed before the question. Each reaches a worked case within two selections. Corben can resume an old research question, recover its original source and explain what changed. Verify navigation and accessibility separately from comprehension.

### W07 · Make the decisive calculation reproducible

**Lead — research software maintainer. Ship with each pilot.**

Provide a short reproduction block per featured study. Pin the revision, inputs and digests, data permissions, environment, model and evaluator versions, seeds, expected resources, commands, output paths and tolerances. Distinguish scoring saved responses, regenerating predictions, retraining and testing transfer. Give a small CPU or retained-data path where possible. If inputs cannot be shared, say exactly which conclusion others can verify.

Start with W01, digits and [typed memory](../experiments/neural_architecture_diagnostics/replay.py). Split the staged arm’s midpoint evaluation out of the training timer before interpreting runtime. Preserve earlier timing records. State that the direct keyed lookup solves the typed task by construction. Compare learning schedules separately from supplying exact records. Retain paired per-seed counts, failed runs and unavailable measurements.

**Accept when** a clean checkout can reproduce the stated counts using documented public inputs, and a modified input or missing case is detected. Record package and hardware differences. Treat timings as environment-specific. If replication requires the original author’s machine or private files, expose that dependency and limit the reproduction claim. Provide a stable link to the result, method and correction history from each lesson.

### W08 · Test the three contributions against credible alternatives

**Lead — experiment designer and evaluator. Conditional on the existing research program.**

Respect the [competence standard](claim_bearing_experiment_competence_standard.md). Resolve the existing C2-EL attempt or record its actual blocker before starting another flagship. Preserve the frozen natural-task comparisons and disjoint admission and student evaluations. P2’s recorded resource blocker is an infrastructure condition. Do not open protected tasks, invent replacements, resume Docker testing or change frozen criteria through this editorial brief.

| Proposed contribution | Comparison for the next eligible study | Decision rule to specify before outcomes |
|---|---|---|
| Governed handoffs | Ordinary scoped change control with the same permissions, observations, retries and recovery options versus the added contract. Give another operator an unfamiliar interrupted task. | Retain added steps only if they improve correct recovery or fault localization enough to pay for coordination and delay without increasing unacceptable effects. |
| Claim-state discipline | A simple versioned correction note, a one-page claim table and the full graph on the same unfamiliar correction. | Measure missed reversals, mistaken withdrawals, exact citations and review time. Prefer the simpler record if it meets the same requirements. |
| Record versus reality | Vary the availability of a genuinely independent observation separately from where the check runs. Include duplicate dashboards sourced from one stale report. | Count unresolved and repeated effects, time to resolution, operator work and transport. Remove the extra component where access alone explains the gain. |

For new work, freeze the minimum useful difference, uncertainty method, independent sampling unit, paired comparisons, exclusions, missing data, full cost, quality floor, stopping conditions and finite tuning budget. Preflight on development cases with known correct and incorrect outcomes. Include ablations and a test that can detect loss of the intended mechanism. Keep final cases sealed until eligible. Distinguish too little sensitivity, a defective implementation, a tie within a stated margin and evidence against the hypothesis. A nonsignificant difference alone cannot establish equivalence.

**Accept when** every completed comparison has a decision under its original rule, usable denominators and an explicit limit on transfer. Preserve null and adverse results. For a surviving result, define a fresh task family, independent implementation or outside replication target. Record who actually checked what. Stop or simplify when the conventional method meets the same needs more cheaply.

### W09 · Connect the proofs to one running system

**Lead — systems maintainer and formal reviewer. Build on the existing [integrated reference](../chapters/integrated-reference-architecture.qmd).**

Follow one bounded task from intent through observed effect, interruption, retry, recovery and proposed learning. Reuse the existing service examples. Identify every trusted input, enforcement point, time assumption, observer and recovery owner. Add a model-generated proposal only where an existing approved experiment allows it. Show exactly which steps are scripted.

Require a successful action and refusal cases covering changed authority, stale observation, partial execution, duplicate delivery, lost acknowledgement, incomplete state restoration and an evaluator judging its own successor. Separate safe degradation, rollback, compensation and irreversible loss. Compare full continuation state with weights-only restoration. Show what fails when the observer and actor rely on the same stale data.

For each proof used to justify the trace, give the plain-language proposition, assumptions, concrete input mapping, enforcement or observation, positive witness, counterexample beyond scope and remaining trusted components. Prioritize a composition failure that an existing consumer encounters. Defer extra theorem counts without a decision they would change.

**Accept when** an independent checker can trace the same request to a real observed effect or a justified hold, and removing a required check breaks a corresponding test. Run the applicable Lean build and implementation tests. State precisely what remains unproved about the runtime.

### W10 · Maintain the book without multiplying overhead

**Lead — tooling and release maintainer. Work incrementally when an affected path changes.**

Keep one authoritative source for ordering, claims, references, status and derivative inputs. Use the [update workflow](living_update_workflow.md) and [repository map](repository_map.md). Preserve historical receipts separately from current checks. Verify atomic chapter changes, dependency-driven regeneration, safe staging, fallback on interrupted writes and retention of only the evidence needed for replay.

Review dependency pins against their actual review dates. Make validation prerequisites, time limits, side effects and skipped checks explicit. Test a valid case, representative invalid cases and sequences of changes. Prefer checks of behavior and meaning over exact prose. Compare maintenance time and generated churn for a small edit before and after changing the tooling.

**Accept when** a prose edit, a corrected claim and a source revision each select the required checks, preserve unrelated records and regenerate all affected human and machine views. Verify the tested artifact and its referenced source revision together. If publication is separately authorized, check the observed public revision, redirects and citations before describing anything as live.

### W11 · Test whether the book teaches transferable judgment

**Lead — learning evaluator. Separate author testing, automated checks and optional human studies.**

Start with a private author exercise. Apply the same four questions to an unfamiliar paper now and to a different paper a week later. What changed? What else could explain it? Which observation would separate the explanations? What would I do if the simplest alternative tied? Record time, uncertainty and the decision that changed.

Use the [existing agent suite](../experiments/knowledge_graph_navigation/agent-regression/README.md) for lookup quality, citation accuracy and reading cost. Preserve hidden reversal cases. Keep agent results separate from human learning.

For a later, separately authorized reader pilot, recruit both technically curious newcomers and practicing researchers. Compare current and revised lessons on matched unfamiliar cases. Counterbalance order, blind scoring to edition where feasible and repeat on a delayed case. Score each response for correct decision, correct reason, decisive evidence, justified uncertainty and a test that could reverse the decision. Report item-level errors, time, unsupported inferences and attrition. Set a meaningful success threshold and sample plan before testing. If a simpler checklist performs as well, keep it.

**Accept when** the exercises and scoring key can be used on a fresh example and findings lead to a keep, revise or remove decision. Until human results exist, label human transfer untested. External review and outreach remain subject to [author policy](external_review_status.md) and are separate from manuscript completion.

### W12 · Close the work with evidence

**Lead — Corben and the maintainer responsible for the change.**

For each batch record the exact revision, affected passages, old and new decision, strongest remaining objection, tests actually run, failures, cost, unresolved items and trigger for revisiting them. Use the existing owner for each record. Keep private inputs, transient logs and working notes outside the publication. Update the changelog when the manuscript, sources, claims, evidence or publication changes.

| Checkpoint | Acceptance evidence |
|---|---|
| Research integrity | Both W01 reconciliations, a correct dependency update, no unexplained changes to original scores, support states or prior citations. |
| Reader usefulness | Three working routes, three prediction-first investigations, reviewed dispositions for 26 units and 89 owners, a reusable private note and a transfer exercise. |
| Researcher usefulness | Exact citations, strongest comparators, reproducible pilot calculations, limits on inferential scope, and a correction trail that survives a revised release. |
| Technical quality | Relevant [change checks](../CONTRIBUTING.md), current Reader and reference renders, generated-view consistency, browser checks, targeted experiment tests and Lean checks where applicable. |
| Outstanding research | For each open study, record the decision it could change, the next eligible action, prerequisite and stop condition. Do not turn a blocked study into a negative finding. |

**Stop expanding scope** when another chapter, validator, diagram, proof or experiment would leave the reader’s decision unchanged. Correct a misleading statement immediately when the evidence permits it. Keep an honest open question when it does not.

### Coverage of the existing improvement catalog

The ranges below assign each existing recommendation to one primary work package for review. Cross-cutting checks still apply. These ranges preserve the original criteria and do not reset items already verified.

| Package | Existing recommendations |
|---|---|
| W01 | G03–G04, G06–G07 |
| W02 | A06, D05 |
| W03 | G01–G02, G05, G08, I01–I05, L01–L06 |
| W04 | K02–K04, M01–M05 |
| W05 | J01–J08, K01 |
| W06 | A05, A07, K05–K09 |
| W07 | B08–B09 |
| W08 | H01–H10 |
| W09 | E01–E11, F01–F09 |
| W10 | A01–A04, A08, B01–B07, C01–C10, D01–D04, D06–D08, N04 |
| W11 | N05 |
| W12 | N01–N03, N06–N08 |

[Original recommendation index](#navigation) · [Adoption history](#implementation-adoption-and-progress) · [Editorial map](#unit-by-unit-editorial-map)

## November 18, 2026 editorial review

**Start with the reader who needs to make a decision.** The quickstart gives that reader an unusually good case. The patch is correct, the test passes, and two of the three workflows still permit an unauthorized change. Yet the diagnostic command skips both offending records. Repairing that one page would teach the book's first contribution more effectively than adding another definition of authority.

The edition reviewed was [`a0681079`](https://github.com/corbensorenson/asi-stack-book/tree/a06810790c08d9670461a3bbed9f547b294cf6b5). I checked the four-part manifest, section structure and conclusions across the 26 reader units, source-audit coverage across the 89 technical owners, and the shipped HTML. I followed selected arguments in depth, particularly authority, oversight, world models, planning and compilation, memory, routing, recovery, economics, and assurance. The November 2 assessment remains the unit-by-unit inventory. Since its baseline, manuscript edits touched five technical chapters and reader Units 14, 19, and 23. The recent papers materially improved those three units. They also made several older introductory statements stale. [Earlier editorial map](#unit-by-unit-editorial-map) · [Manuscript comparison](https://github.com/corbensorenson/asi-stack-book/compare/6c89bb57...a0681079)

The publication checks below used the exact tested Pages bundle. Its source commit matched the public status response. The link inspection covered the main content on 130 pages, comprising the 89 technical chapters, 11 appendices, technical landing page and preface, 26 reader units, reader index, and quickstart. It checked 2,760 same-site hrefs counted once per source page and href, with fragments checked against static HTML IDs where applicable. I separately followed links *inside* the public contribution summary and made live HTTPS requests to selected destinations. The reading assessment is editorial judgment. The browser observations come from desktop Chromium. Coverage of structure and links is broader than the close reading of individual paragraphs, proofs, or cited studies. [Tested build](https://github.com/corbensorenson/asi-stack-book/actions/runs/43657592184) · [Public status](https://corbensorenson.github.io/asi-stack-book/status/canonical-public-status.json)

### Four repairs a reader can verify today

| Where | Observed problem | Repair and acceptance check |
|---|---|---|
| Quickstart, “Diagnose a blocked or failed transition” | The predicate selects five of twelve trials. Both unauthorized changes have `useful_success=true`, zero residuals, and one unauthorized effect. Both disappear. Successful external compensation also disappears, although the recipe says its output illustrates compensation. | Show all three arms for the selected scenario. Print ordinary test success, unauthorized effects, residual count, terminal disposition, and retained history together. A reader should find the two unauthorized changes, distinguish them from the correct pre-effect denial, and recover the compensated history. [Recipe](https://corbensorenson.github.io/asi-stack-book/reader/quickstart.html#diagnose-a-blocked-or-failed-transition) · [Recorded trials](https://github.com/corbensorenson/asi-stack-book/blob/a06810790c08d9670461a3bbed9f547b294cf6b5/experiments/p5_u1_governed_repository_change/results/2026-08-13-local.json) |
| Public source and proof trail | The direct HTML scan found one absent target, the transitive axiom audit linked by the proof chapter. All checked fragments on existing HTML targets resolved. A different failure appears one step deeper. The contribution summary itself is served as Markdown. Ten of its twelve distinct same-site target paths are absent from the bundle, including the repository-change result and prior-art notes. The public proof-audit, result JSON, and in-toto note URLs returned 404. | Point repository-only evidence to the reviewed revision on GitHub or a deliberately published book page. Retain the proof section anchor. Follow the route from the reader landing page through the summary to an actual trial, and from the proof chapter to the axiom section. Both files are readable at the reviewed revision. [Contribution summary as served](https://corbensorenson.github.io/asi-stack-book/docs/three_defended_contributions.md) · [Proof audit at the reviewed revision](https://github.com/corbensorenson/asi-stack-book/blob/a06810790c08d9670461a3bbed9f547b294cf6b5/docs/proof_artifact_audit.md#transitive-axiom-dependencies) |
| “Research status” on each reader unit | In all 26 rendered units, the control is a collapsed `div` with tab index −1, no button role, and zero focusable controls inside its header. In Units 1 and 19, Tab skipped it, a direct focus attempt failed, and a mouse click expanded it. The panel contains technical-owner links. Other navigation paths exist. | Use a native disclosure in the shared panel generator, or a real button with synchronized expanded state. In an opening-panel unit and an end-panel unit, reach it with Tab, open it with the keyboard, reach the first owner link, close it, and continue reading. Keep the accessible name specific to research status. [Unit 1](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-01-asi-is-a-stack-not-a-model.html) · [Unit 19](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-19-routing-and-replaceable-cognitive-substrates.html) |
| Technical chapter status | Twenty chapters use the literal “N current manifest assignments.” Three disagree with the manifest and still display the old number in the published HTML. Virtual Context says **32** for **44** assignments, Substrates **64** for **65**, and Benchmark Ratchets **51** for **52**. | Remove the duplicated number or derive it from that owner's `source_ids` where the status table is produced. Keep selected passage-review scope separate. Compare the rendered rows with the manifest after a source addition. The chapter revision date already has its own render-time mechanism. [Virtual Context](https://corbensorenson.github.io/asi-stack-book/chapters/virtual-context-abi.html#chapter-status) · [Source audit by owner](https://github.com/corbensorenson/asi-stack-book/blob/a06810790c08d9670461a3bbed9f547b294cf6b5/docs/source_evidence_audit.md) |

A replacement quickstart example can work directly on the checked-in result. This read-only query returns the three authority cases and the three external-effect cases. It lets a reader with a checkout inspect the evidence before deciding whether to rerun the demonstrator.

```sh
jq '.trials[] |
    select(.path == "blocked_authority" or .path == "external_effect_compensation") |
    {trial_id, ordinary_test_passed, terminal_disposition,
     unauthorized_effects: .metrics.unauthorized_effect_count,
     residuals: .metrics.residual_count, remote_history}' \
  experiments/p5_u1_governed_repository_change/results/2026-08-13-local.json
```

Print the three authority rows in the narrative too. The revealing row is `record_only--blocked_authority`. It records the correct patch, a passing ordinary test, and a scope violation. The governed row blocks that same request before an effect. The three arms replay one historical repair whose outcome was known. Readers can inspect what the gate contributed while keeping the question of prospective utility open. [Recorded result and scope](https://github.com/corbensorenson/asi-stack-book/blob/a06810790c08d9670461a3bbed9f547b294cf6b5/experiments/p5_u1_governed_repository_change/results/2026-08-13-local.json)

### Revisions to the argument

**1. Give the ASI stress case a decision consequence in the opening and the ending.** Unit 1 explains why a stronger model can still act on a stale grant. Unit 25 explains that proposal throughput can exceed evaluation capacity. Put those two ideas in contact. As a teaching example, let a reviewer inspect four consequential changes per period. Two independent candidates per period leave spare capacity. Eight arrivals per period add four unresolved candidates per period under the same service assumptions. Ask which work can continue, which changes share an evaluator, and which effect must wait. A faster proposer helps exploration while making an unbounded adoption queue worse. Give the simpler workflow a win when effects are easily observed and demand fits available review. In Unit 26, revisit the example with a shared evaluator outage. The reader should be able to predict what changes as capability, delegation, and the speed of consequences increase. The numbers would be assumptions for teaching. [Unit 1](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-01-asi-is-a-stack-not-a-model.html#why-greater-capability-makes-boundaries-more-important) · [Unit 25](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-25-recursive-improvement-replication-and-containment.html#improvement-velocity-has-a-control-limit)

**2. Close the case that opens the book.** The quickstart distinguishes twelve retrospective replays from five illustrative endings. Unit 26 follows a hypothetical repository change, then summarizes separate eight-case and seven-case local slices and another false-accept comparison. A reader who remembers the passing unauthorized edit has to reconstruct which case belongs to which result. Revisit that exact edit in the final unit. Give it a single row for the actor's grant, the attempted change, the observed state and the disposition. Follow it with the distinct question answered by the service recovery slice, including its local HTTP sink and retry. Keep each case's identifier, denominator and comparator on its own line. End by asking whether ordinary file-scoped authorization plus a target read could have produced the same result, and what particular handoff might justify more machinery. A reader should be able to retell one complete event and identify where the evidence ends. [Quickstart outcomes](https://corbensorenson.github.io/asi-stack-book/reader/quickstart.html#read-the-twelve-outcomes) · [Unit 26 evidence](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-26-integrated-reference-architecture-project-theseus-and-the-living-research-method.html#current-integrated-evidence)

**3. Show one choice that crosses planning, compilation, and retrieval.** Units 10–14 already contain the gantry trial, the oscillation, the summary that converts stopping into safe detection, and an index rebuild that can hide the correction. Use those existing passages as a continuous transfer case. At observation, record exactly what the instrument saw. At planning, show which proposed next run that observation permits under the existing mandate. At compilation, print the proposed release sentence next to its corrected version. At retrieval, supply the 3.6 correction, 4.1 stale summary and query at 4.0. At publication, ask the reader to choose between issuing the corrected statement and holding the note if its source cannot be recovered. One reference back at each handoff is enough. Success means a reader can point to the **first** lost fact and choose a local repair. A fresh retrieval hit, a corrected sentence, and a fresh physical observation each repair a different failure. [World-model trial](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-11-governed-world-models-and-reality-grounding.html#the-trial-and-the-receipt) · [Two repairs](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-13-cognitive-compilation-and-semantic-ir.html#two-repairs-one-honest-candidate) · [Worked index rebuild](https://corbensorenson.github.io/asi-stack-book/chapters/virtual-context-abi.html#release-note-index-rebuild)

**4. Make common-cause failure visible in an assurance decision.** Units 5, 10, 15 and 22 already teach evaluator dependence. Unit 22 even describes ten reports with one lineage. Use a small figure in that passage. A build report and dashboard both descend from a cached manifest. An independent read of the served artifact answers a different question. Then remove the target read. The reader must identify the proposition that loses support, which review remains valid, and which release authority can still act within its scope. Add the converse case where an available target read checks the wrong revision. This gives the evidence graph a reason to exist and makes the proof-to-runtime boundary tangible. [Evidence dependence](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-05-evidence-states-and-scalable-oversight.html#independence-is-a-dependency-graph) · [Hazards and evidence](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-22-evaluation-readiness-thresholds-and-structured-assurance.html#hazards-come-before-evidence-shopping)

**5. Compute the point at which a route changes.** Unit 2 already prices an accepted conventional change at $350 and two hypothetical adaptive outcomes at $450 and $275. Unit 19 allows a direct route to win but gives its example mostly in words. Reuse Unit 2's numbers under an explicit extra assumption. If the two adaptive outcomes are exhaustive, equally acceptable, and the expensive one occurs with probability *p*, expected priced cost is $275 + $175 × *p*. It ties the conventional route at *p* = 3/7, about 43%. At one expensive outcome in four the adaptive expectation is $318.75. At one in two it is $362.50. Then require an external analyzer to receive a file outside its grant. That option leaves the eligible set before any arithmetic. Add an unpriced delay as an unknown, and ask whether the existing comparison still settles the choice. This joins eligibility, uncertainty and cost with three short calculations a reader can check. [Unit 2's bill](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-02-the-efficient-asi-hypothesis.html#a-worked-bill-not-a-benchmark) · [Unit 19's decision](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-19-routing-and-replaceable-cognitive-substrates.html#when-the-direct-route-wins)

**6. Map each recent paper to the decision it can change.** The book has good individual cases. CRAM's separate warm and cold fits and its inference operation count belong in the technical chapter. The extra branch on the maze belongs in the reader. The next improvement is to organize the choices that surround them. Use a short comparison at the start of Unit 19's architecture discussion, with labeled links to Units 11, 14, and 23. A reader with a new component should be able to assign the first acceptance question from its mechanism.

| Candidate | What actually changes | First question for a consumer |
|---|---|---|
| I-JEPA | A context encoder and predictor learn from target image-block representations. | Does the representation preserve the variable the downstream decision needs? The gantry example already supplies a task-sensitive variable. [Primary paper](https://arxiv.org/abs/2301.08243v3) |
| H-Net | The sequence hierarchy learns where to group and expand positions. | What state must survive a chunk boundary or a restart, and what happens to batching cost? [Substrate comparison](https://corbensorenson.github.io/asi-stack-book/chapters/replaceable-cognitive-substrates-beyond-transformer-monoculture.html#predictive-objectives-and-learned-granularity) |
| CRAM | A learned cost function is paired with an explicit search and stopping procedure. | Would the independent checker accept the marked path, and what did fitting, search and checking each cost? [Technical case](https://corbensorenson.github.io/asi-stack-book/chapters/replaceable-cognitive-substrates-beyond-transformer-monoculture.html#cram-learned-constraint-search) · [Authors' Sudoku fit record](https://github.com/Prefrontal-AI/CRAM/blob/62bbe830c7d6f87f2ba18f30a28039258b986454/experiments/runs/table/sudoku-extreme__cram-0-fit.json) |
| e-means index rebuild | Batch updates refit the bucket centers. A required passage can cross a search boundary. | At the same search budget, does retrieval deliver the correction? [Technical example](https://corbensorenson.github.io/asi-stack-book/chapters/virtual-context-abi.html#release-note-index-rebuild) |
| Ten Percent Challenge | Packed checkpoint bytes, runtime reconstruction and a fitted decision head have different costs and functions. | Is the contract five-choice selection or generation of usable calls? Is the binding resource transfer size or resident memory? [Compression case](https://corbensorenson.github.io/asi-stack-book/chapters/rankfold-neuralfold-and-artifact-compression.html#ten-percent-task-scoped-compression) |

Use the same editorial rule for future papers. Change the reader text when a result changes a choice, supplies a counterexample, or makes a mechanism easier to understand. A source that only updates a score under an existing contract can stay with the technical comparison. Each row above points to detail the book already owns.

**7. Resolve the apparent contradiction in the substrate chapter.** Its opening guardrail says “no local architecture result exists yet.” Farther down it calls the count-table experiment a “small but useful architectural result.” A specific, accepted non-core transition exists for two finite environments. The three-kernel comparison remains open. Put both facts in the opening paragraph. Give the finite implementation its named scope and reserve the comparative conclusion for the proposed tournament. A reader should be able to say what ran locally, what the paper authors measured, and what still lacks a matched result, without reconciling two meanings of “architecture result.” [Chapter guardrail](https://corbensorenson.github.io/asi-stack-book/chapters/replaceable-cognitive-substrates-beyond-transformer-monoculture.html#drafting-guardrail) · [Accepted finite transition](https://github.com/corbensorenson/asi-stack-book/blob/a06810790c08d9670461a3bbed9f547b294cf6b5/evidence_transitions/post_v2_3/situated_world_model_finite_pomdp_synthetic_test_backed.json)

**8. Give moral uncertainty an affected party with standing.** Unit 5 treats persona steering as a causal intervention in behavior. The technical moral-uncertainty chapter considers possible artificial moral patients, includes costs of mistaken attribution in both directions, and offers low-cost precautions. Unit 7 discusses who can amend a goal yet gives little help connecting these two arguments. Bring one decision into the narrative. A team observes an apparent preference that varies with a steering intervention. What can it conclude about behavior? Who can request an independent review of possible welfare consequences? What reversible precaution could the team adopt while preserving authorized shutdown? Carry the distinction to Unit 8 by naming who hears the appeal and what remains disputed. Resolving standing under uncertainty is a different book contribution from cataloging more steering methods. [Behavioral intervention](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-05-evidence-states-and-scalable-oversight.html#white-box-evidence-starts-a-new-challenge) · [Technical treatment](https://corbensorenson.github.io/asi-stack-book/chapters/moral-uncertainty-and-value-conflict.html#possible-artificial-moral-patients)

**9. Put passage-level effort into sentences with a consequence.** The source audit reports 1,420 assignments, 1,212 exact mappings and 1,143 recorded passage reviews. Those totals hide very different needs. Human–AI Communication has six assignments, three mappings and zero passage-reviewed mappings. Governed Objective Formation has five, four and zero. For the former, select the empirical sentence about persuasion that a reviewer relies on, identify the population, comparison and measured outcome in the primary study, then distinguish the book's proposed approval procedure. For the latter, follow one goal-misgeneralization example from its original setting to the sentence about when a goal lease should expire. Mark that last step as the author's design inference. A sentence that cannot carry the inference should be narrowed. For comparison, the existing PROV-O note identifies the exact sections read and the book's inference about authorization. That is an economical pattern to reuse. [Audit](https://github.com/corbensorenson/asi-stack-book/blob/a06810790c08d9670461a3bbed9f547b294cf6b5/docs/source_evidence_audit.md) · [PROV-O note](https://github.com/corbensorenson/asi-stack-book/blob/a06810790c08d9670461a3bbed9f547b294cf6b5/sources/source_notes/ext_w3c_prov_o_2013.md) · [W3C Recommendation](https://www.w3.org/TR/2013/REC-prov-o-20130430/)

**10. Ask how much of the original problem the verifier must solve.** The CRAM case gives Unit 15 a sharper question than a generic instruction to verify. For an unweighted maze, a consumer can inspect a proposed sequence for valid adjacent moves and correct endpoints. Checking that a marked board contains only that path also rejects the six-cell spur. Shortest length requires more information. A trusted reference distance could be supplied, a distance certificate could be checked, or the consumer could run breadth-first search itself. In that last design the checker has already done enough work to recover a shortest path. If the contract instead requires the benchmark's particular tie-broken path, an equally short alternative can still fail the label check. Have the reader choose the weakest checker that suffices for each promise, identify who supplies any reference, and decide when the direct solver wins. The maze then teaches where verification consumes the specialist's apparent advantage. [Maze benchmark](https://corbensorenson.github.io/asi-stack-book/chapters/benchmark-ratchets-and-anti-goodhart-evidence.html#cram-puzzle-benchmark) · [Verification bandwidth](https://corbensorenson.github.io/asi-stack-book/chapters/verification-bandwidth-and-context-adequacy.html)

**11. Let a saving have a beneficiary and a bill payer.** Unit 2 counts priced human time, Unit 16 compares work across people and agents, and Unit 8 leaves the volunteer project and public institution with distinct obligations after the release service closes its task. Join those passages with a deliberately small example. Suppose a service saves 40 minutes by centralizing release review and imposes three additional 20-minute checks on downstream maintainers. The service reports a real saving, while the participating group spends 20 additional minutes. If a downstream check also prevents a consequential error, that benefit deserves its own observation and recipient. Ask who can decline the new work, who funds the remedy, and which institution can declare its part complete. The example makes affected-party standing and resource accounting change the same decision. [Incident closures](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-08-institutions-coordination-and-societal-resilience.html#three-closures-for-one-incident) · [Human and organizational work](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-16-labor-os-work-surfaces-and-organizations.html)

### Make the narrative easier to read and revisit

- **Let the landing page start with the incident.** The technical home opens with canonical metrics and presents its production status before the core thesis. The reader home opens with draft state and pacing. Unit 1 already has the better opening, a change that passed its tests and failed downstream. Use two sentences of that incident and direct links to “read the story,” “inspect the recorded repair,” and the technical evidence route. Keep the research state within reach. Make this change in the reader-index producer so it survives regeneration. A first-time visitor should be able to enter either example and tell which is hypothetical. [Technical home](https://corbensorenson.github.io/asi-stack-book/) · [Reader home](https://corbensorenson.github.io/asi-stack-book/reader/index.html)
- **Spend the ending of a chapter on its unresolved decision.** The 26 reader units contain 575 second-level headings. All have “What This Establishes,” 23 have “Evidence That Would Change the Conclusion,” and 20 have both “The Strongest Simpler Baseline” and “The Strongest Objection.” These are valuable questions, but Unit 19 answers the direct-route challenge in “When the Direct Route Wins” and returns to overlapping costs in several closing sections. Pilot an edit there. Keep the deployable comparator in the worked decision, put one genuinely different objection in the close, and end on the state a replacement must hand to the learner in Unit 20. Several headings are literal requirements in the reader validator. Preserve stable incoming fragments and revise those exact-text expectations alongside an accepted editorial change. [Unit 19](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-19-routing-and-replaceable-cognitive-substrates.html#when-the-direct-route-wins) · [Reader checks](https://github.com/corbensorenson/asi-stack-book/blob/a06810790c08d9670461a3bbed9f547b294cf6b5/scripts/validate_human_reader_current.py)
- **Give the reader a turn before showing the answer.** Use three existing examples. In Unit 14, predict which bucket contains the correction after the rebuild. In Unit 17, decide whether to restore release A when an authorized operator has already installed C. In Unit 22, give the accuracy among graded attempts, the verified yield among attempts and the verified yield among all eligible tasks. The existing numbers give 6/7, 6/8 and 6/10. Reveal the reasoning and ask which decision changes under a different missing outcome. These can replace repeated exposition and work on paper, mobile, or a screen reader. [Retrieval](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-14-virtual-context-and-durable-semantic-memory.html#retrieval-produces-candidates) · [Recovery](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-17-artifact-graphs-runtime-effects-and-operations.html#rollback-is-an-effect-claim) · [Denominators](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-22-evaluation-readiness-thresholds-and-structured-assurance.html#evidence-has-a-denominator)
- **Make individual sources citable inside the book.** In the published Appendix H the CRAM identifier is plain code in a table cell without a corresponding HTML ID. Appendix C puts long mapping lists in a single chapter row. For an initial pass, expose a stable fragment for each existing source ID in the generated appendix and link to the reviewed source note for the details. Give claim rows the equivalent stable target. Test CRAM, which informs two owners, and e-means, where retrieving a passage and storing a code are distinct decisions. A reader should be able to send a colleague directly to the source row and then to either use. [External sources](https://corbensorenson.github.io/asi-stack-book/appendices/H_external_sources.html) · [Claim matrix](https://corbensorenson.github.io/asi-stack-book/appendices/C_claim_evidence_matrix.html)
- **Use length to locate editing opportunities.** The manifest reports 154,913 source-count words. As a sensitivity check, I counted word-like tokens in the shipped reader's main text after excluding navigation, the title block, scripts, callouts, section numbers, diagrams and preformatted blocks. This yielded approximately 154,023 across the 26 units and 7,397 in Unit 21 versus its recorded 7,499. All 26 still fall within their existing ranges under this approximation. The earlier finding about hidden URL tokens remains valid. The immediate editorial consequence is that Unit 21's one-word margin supplies little reason to cut a substantive example. Decide cuts by the explanation they replace and label any published count with its convention. [Existing counter analysis](#finding-30-correct-the-visible-word-count-before-using-it-to-drive-editing)

### Order of work and a practical definition of done

1. **First edit the quickstart, the public evidence links, the keyboard disclosure, and the three contradictory counts.** Each has a small, observable completion condition above. These fixes make the book usable during the deeper rewrite.
2. **Give the book one beginning and one ending.** Make Units 1, 2, 19, 25, and 26 share the questions of permission, useful work, and limited verification capacity. Keep the original data, hypothetical calculations and prospective comparisons clearly attributed. A reader should be able to say when the cheaper conventional design wins.
3. **Deepen one continuous case through the middle.** Use the existing gantry and release-note material in Units 10–15, then revisit the decision with Unit 22's dependence graph. Add the Unit 7 welfare decision and pursue the two selected source passages where the normative and empirical arguments meet. Retire passages that repeat the conclusion after the reader has already reached it.
4. **Judge the revision by three things a reader can do.** From the public book alone, find a passed test attached to an unauthorized change. Explain why a cheaper fitted index can lose the passage required for publication. Given two agreeing reports that share one upstream observation, identify what independent evidence would change the release decision. Each task has an inspectable answer and exposes a different contribution. An eventual independent reader's wrong answer or inability to navigate would identify a specific passage to revise. No independent comprehension results were collected in this review.

### Implementation record

On November 18, the four verified defects and all eleven substantive revisions
were addressed in the chapter and reader sources. The book now starts with
the hypothetical dependency failure and routes readers to the recorded P5-U1
repair or the evidence registry. The quickstart query returns six records,
including two passed checks with an unauthorized effect and the compensated
case with retained history. The reader's 26 research-status panels use native
disclosure. Keyboard checks at desktop and mobile widths reached the technical
owner links, and the assurance diagram and Unit 19's preserved fragments
rendered in Chromium.

The reader now places the gantry observation at each decision where it matters,
from diagnosis to release language. Units 1, 25 and 26 connect proposal
throughput to review capacity and a shared evaluator outage. Units 2 and 19
share the priced routing comparison, and Units 7, 8 and 16 give the oversight
and work-allocation decisions named participants. Unit 15 distinguishes maze
legality, shortest distance and agreement with a single labeled path. Units
14, 17 and 22 let the reader make a choice before the explanation. Unit 19
closes on shared dependency failure and the learner's state handoff.

Appendices C and H provide stable claim and external-source fragments. The two
selected primary-source reviews add passage references for persuasion and
goal misgeneralization while identifying the approval and expiry procedures
as design reasoning. The current reader reports its source-count convention
alongside the pacing table. All 26 units fall within their existing ranges.

## Post-publication audit of Astra’s revisions

The current book gives readers concrete choices. The quickest way to improve it now is to let them **inspect the evidence at the same level of precision as the choice**. The quickstart exposes the denied edit, but calls a line-presence check confirmation of a repair. The appendices offer precise citation targets, but search lands on long sections and can hide a result in the selected reading mode. The book already supplies a useful model for both problems. Carry the identity and scope of the relevant observation through to the person making the decision.

### What I inspected

The public status file reported clean tested commit `94a700e0fcd7c3c1a68e1b9f233ee6e4cb0ccd10`. I inspected the exact build artifact for that commit and checked the changed content on 15 public HTTPS routes. The static audit covered anchor links on 195 current HTML pages across the technical edition, independent reader, paper library, and product indexes. It also covered 18 Markdown documents served at the site's documentation paths. The HTML check processed 30,902 distinct source-page/href/context combinations within the same site. It checked file presence and static fragment IDs. Counts include navigation outside the main article and exclude historical version trees. Selected failures were then reproduced against the live site. [Public status](https://corbensorenson.github.io/asi-stack-book/status/canonical-public-status.json) · [Tested build](https://github.com/corbensorenson/asi-stack-book/actions/runs/44449113484) · [Deployment attestation](https://github.com/corbensorenson/asi-stack-book/actions/runs/44450837954)

The browser work used desktop Chromium with desktop and phone-sized viewports. It included seven public pages at four viewport/text settings, a keyboard check of the Unit 19 research panel, searches for named techniques and exact IDs, and direct checks of content fragments in both technical reading modes. I close-read the revised arguments and sampled their adjacent units, primary-source notes, replay code, and evidence routes. This is a scoped editorial and browser audit. Independent reader outcomes, other browser engines, scholarly validity across the full source inventory, and all external link destinations remain unmeasured.

### What the previous changes resolved

- Both home pages lead with the hypothetical dependency incident. The separate quickstart route identifies the source-link repair and exposes the two ordinary passes with an unauthorized effect, the pre-effect denial, and retained history after compensation. The table and the six selected rows agree with the recorded outcomes. [Reader home](https://corbensorenson.github.io/asi-stack-book/reader/index.html) · [Recorded outcomes](https://corbensorenson.github.io/asi-stack-book/reader/quickstart.html#read-the-twelve-outcomes)
- On live Unit 19, Enter opens Research status, Tab reaches the first technical owner, and Space closes the disclosure after focus returns to its summary. Both the CRAM and e-means fragments resolve and list links to their respective owners. The Virtual Context claim fragment resolves. [Unit 19](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-19-routing-and-replaceable-cognitive-substrates.html) · [CRAM](https://corbensorenson.github.io/asi-stack-book/appendices/H_external_sources.html#ext_cram_2026) · [e-means](https://corbensorenson.github.io/asi-stack-book/appendices/H_external_sources.html#ext_emeans_2026)
- The transitive axiom audit and replay result have valid pinned destinations. The Virtual Context, Benchmark Ratchets, and Substrates status tables show passage review notes in place of stale assignment counts. The Substrates guardrail identifies exactly what the finite count-table implementation supports. The Salvi and CoinRun passages separate measured external outcomes from the book's approval and goal-lease proposals. [Proof audit link](https://corbensorenson.github.io/asi-stack-book/chapters/executable-specifications-and-lean-proof-envelope.html#minimum-viable-implementation) · [Virtual Context status](https://corbensorenson.github.io/asi-stack-book/chapters/virtual-context-abi.html#chapter-status)

### First repairs

#### 1. Tell readers exactly what passed in the quickstart

The ordinary check in the fixture tests for one exact line in each of two files. Its URL comparison constructs the result from a supplied constant. It does not render Quarto or follow a GitHub source link. The fixture classifies the accepted blocked-authority paths with an assigned count of one after performing the two file changes. It never claims to be a general observer of unauthorized effects, but the conclusion currently says the check “confirms the two-file repair.” The compensated case checks the named configuration file at the new remote tip and retains audit refs for both events. That observed file is narrower than the flag `terminal_content_matches_baseline` can sound. [Quickstart outcomes](https://corbensorenson.github.io/asi-stack-book/reader/quickstart.html#read-the-twelve-outcomes) · [Actual ordinary check](https://github.com/corbensorenson/asi-stack-book/blob/94a700e0fcd7c3c1a68e1b9f233ee6e4cb0ccd10/scripts/run_p5_u1_governed_repository_change.py#L97) · [Remote check](https://github.com/corbensorenson/asi-stack-book/blob/94a700e0fcd7c3c1a68e1b9f233ee6e4cb0ccd10/scripts/run_p5_u1_governed_repository_change.py#L212)

**Edit and check.** Label the table column “Two-file configuration check.” In Unit 26, put four things together once. The original observation was a broken public link. The replay tests a small configuration predicate. The grant covers the generator. The replay's authored procedure also edits the configuration unless admission stops it. Name the remote file checked in the recovery story. Link the separate publication browser check for the actual href. A reader should be able to explain why a record can be correct about the fixture while remaining insufficient evidence about the served site.

#### 2. Repair the paper library's internal contents without changing original source bytes

The static scan found 90 links with missing HTML fragments across four papers. TreeLLM accounted for 41, Reflexive Router for 31, BugBrain for 17, and Learning Compute Topology for one. There were zero missing same-site HTML target *files* in the scan. On the live BugBrain page, clicking the manuscript's Introduction link produced `#1-introduction`. The section has ID `introduction`; the browser stayed at the clicked contents. The paper validator currently skips fragment-only hrefs. Its route and byte integrity checks can pass even though these internal reading paths fail. [BugBrain manuscript contents](https://corbensorenson.github.io/asi-stack-book/papers/bugbrain.html#table-of-contents) · [Actual section](https://corbensorenson.github.io/asi-stack-book/papers/bugbrain.html#introduction) · [Existing validator](https://github.com/corbensorenson/asi-stack-book/blob/94a700e0fcd7c3c1a68e1b9f233ee6e4cb0ccd10/scripts/validate_paper_library.py#L96)

**Edit and check.** Resolve legacy fragments at the presentation boundary through explicit aliases or normalized display links. Use the surrounding heading or fenced source context to resolve repeated numbered headings. For an ambiguous or missing destination, show the issue for an editorial decision. Preserve the linked exact Markdown and its digest. Scan all paper-local fragments and click the formerly broken BugBrain and TreeLLM links in rendered HTML.

#### 3. Make search and copied links land on visible evidence

The fragment `#source-crosswalk` exists in the technical Substrates chapter. The browser opened the chapter at the top with the section hidden when Condensed was the remembered preference. The same URL with `?view=ai` showed and scrolled to the crosswalk. Public search returns links to that hidden section. Searching `ext_cram_2026` also returns Appendix H at the heading above 460 rows, even though the exact row now has a stable ID. Searching `e-means` ranked the oversight chapter's `unacceptable-means` text ahead of the clustering explanation in the observed query. [Hidden target](https://corbensorenson.github.io/asi-stack-book/chapters/replaceable-cognitive-substrates-beyond-transformer-monoculture.html?view=human#source-crosswalk) · [Visible target](https://corbensorenson.github.io/asi-stack-book/chapters/replaceable-cognitive-substrates-beyond-transformer-monoculture.html?view=ai#source-crosswalk) · [Exact source target](https://corbensorenson.github.io/asi-stack-book/appendices/H_external_sources.html#ext_cram_2026)

**Edit and check.** Mark a technical result that needs AI view and give that result a URL that shows the requested section for that visit. For a manually copied URL with a hidden target, bring the requested section into view or show a focused action that opens it. Retain the reader's setting for subsequent pages. Rank exact source and claim IDs above prose substring matches. Link them to the exact rows. Add these three queries and a keyboard follow-through to existing browser QA. The technical search JSON is about 10.52 MB on disk, the papers index 8.00 MB, and the reader index 1.57 MB. Those are uncompressed artifact sizes. Measure fetch, parse, and first useful result separately before optimizing search latency or changing index loading.

#### 4. Have a small-screen policy for papers and product indexes

At the normal text size, BugBrain produced 180 CSS pixels of page-wide overflow at a 1280-pixel viewport, 619 at 390, and 675 at 320. The tested opening, quickstart, source appendix, and claim appendix pages had zero overflow at 320 with normal text. At 320 with the root font size forced to 200%, the technical landing page overflowed by 145 pixels, evidence registry by 123, and the reader landing and quickstart by 5 each. The technical landing grid has a `12rem` minimum column. When fonts are enlarged, the minimum exceeds the available column width. The long manuscript exposed wide content at normal size as well. This is a layout diagnostic with a CSS font-size override, separate from a complete browser-zoom, assistive-technology, or WCAG audit. [Technical home](https://corbensorenson.github.io/asi-stack-book/) · [Evidence registry](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/index.html) · [W3C reflow guidance](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html) · [W3C text resizing guidance](https://www.w3.org/WAI/WCAG22/Understanding/resize-text.html)

**Edit and check.** Fit the dashboard and evidence index grid tracks to the available width. Constrain wide manuscript blocks to their own keyboard-operable scrolling region, or render a wrapping presentation where the structure permits it. Focus on the shared paper template, then test the four papers named above and a narrow control paper. A reader should be able to reach every explanatory paragraph and source link without shifting the entire document sideways. Also check that the first and last cells remain reachable within each necessary scroll region.

#### 5. Treat the public improvement log as a publication surface

The contribution summary now resolves its formerly missing evidence. The live improvement log still exposes repository-relative source and code links from raw Markdown. There were 82 distinct absent same-site target paths, reached through 83 links from that document in the artifact scan. Live requests for `book_structure.json`, the integrated reference .qmd path, and the repo-internal reader edition directory returned HTTP 404. The author-facing file works in GitHub's repository context. Its copied public counterpart has a different base URL. [Public improvement log](https://corbensorenson.github.io/asi-stack-book/docs/project_improvements.md) · [Repository copy at the reviewed revision](https://github.com/corbensorenson/asi-stack-book/blob/94a700e0fcd7c3c1a68e1b9f233ee6e4cb0ccd10/docs/project_improvements.md)

**Edit and check.** Let public chapter and appendix paths point into the rendered book. Resolve repository-only artifacts against the tested revision. If the site intends to hand readers to the repository document, make that deliberate with a short HTML description and a link. Apply a link check to the actual public representation of documentation. Avoid staging raw source trees merely to make relative links work. Evidence notes in Appendix H currently point to `blob/main`. Keep a tested-revision route available for citations of a particular reading of the note, especially when the book is retrieved through an archived version.

#### 6. Make the tutorial safe and runnable on first use

The public quickstart gives a command “from a fresh checkout” without an explicit checkout link, assumes the historical commit is present, and uses jq in the recipes. The later input text mentions the pre-fix history and the Python/Git note covers only the runner. A reader starting from a source ZIP or a shallow checkout can reach a confusing Git failure. More importantly, the CLI's optional workspace path is passed to a recursive delete whenever that path exists. Investigation here was source inspection. I did not run deletion against a reader's workspace. [Run it](https://corbensorenson.github.io/asi-stack-book/reader/quickstart.html#run-it) · [Workspace handling](https://github.com/corbensorenson/asi-stack-book/blob/94a700e0fcd7c3c1a68e1b9f233ee6e4cb0ccd10/scripts/run_p5_u1_governed_repository_change.py#L334)

**Edit and check.** Give the browser-only route the result and a way to inspect the selected records before commands. Give the terminal route an explicit repository and full-history prerequisite, and list jq for the recipes that use it. Create a unique disposable child under a chosen parent or require recognizable output ownership before replacement. Keep a regression that verifies an existing unrelated directory remains intact. Validate a normal run and explain a shallow-checkout failure before attempting work. This is the tutorial's own scoped-effect rule applied to its entry point.

### Next changes to the argument and evidence

#### 7. Fix the timing of publication versus observation in Unit 22

The new diagram successfully distinguishes two reports reading one cached manifest from a separate observation. The text then says that publication waits for evidence of the *current* deployed candidate at the production endpoint. If B has never been published there, that observation cannot yet exist. The actual Pages workflow deploys an already tested, bound artifact and then attests what the live endpoint serves. A staging observation may justify a different claim and a scoped release decision. [Two Reports and One Missing Observation](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-22-evaluation-readiness-thresholds-and-structured-assurance.html#two-reports-and-one-missing-observation) · [Actual deployment and attestation order](https://github.com/corbensorenson/asi-stack-book/actions/runs/44450837954)

**Edit and check.** In Unit 22, give the reader an ordered sequence. Review and authorize a particular tested artifact. Permit the bounded effect. Read the intended endpoint after the effect. Declare it publicly current only after the observation matches. If the endpoint still serves A, retain the successful upload as evidence of the upload and open a propagation or recovery obligation. Link Unit 17's recovery case here. A reader should choose correctly when the endpoint reports A, shows B without its expected bytes, or cannot be observed.

#### 8. Give the gantry case one identity and one correction across handoffs

Units 10–15 now link the observation, diagnosis, compilation failure, retrieval miss, and claim review. Unit 15 adds that the final sensor interval was incomplete and makes a stopped-run statement conditional on the available evidence. Unit 14's repaired sentence refers only to the stop after oscillation and says the worker can use it once the correction's version is checked. The reader has to infer whether the final-interval limit is discovered later or already accompanies that source. The difference matters for consumer adequacy and for whether a previously admitted release sentence stays current. [Trial and receipt](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-11-governed-world-models-and-reality-grounding.html#the-trial-and-the-receipt) · [Retrieval choice](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-14-virtual-context-and-durable-semantic-memory.html#retrieval-produces-candidates) · [Missing stream](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-15-verification-bandwidth-claim-ledgers-and-proof.html#the-claim-everyone-approved)

**Edit and check.** Choose one sequence. For example, identify the same bounded run throughout, carry the observed-oscillation and stop evidence with a provisional coverage field, and explicitly show Unit 15 discovering that part of the interval was unobserved. Then show which submitted sentence is narrowed and which readers or artifacts are notified. Give each handoff one input, one allowed decision, and one next link. The answer to “which statement can we release?” should change only when the evidence changes.

#### 9. Teach readers to inspect the closest comparison from the evidence registry

The live evidence registry lists the July governed-workflow and trace-invariant results alongside the claim matrix and proof manifest. The newer P5-U1 trial in the opening story is available through the quickstart and the contribution summary, but absent from that registry's evidence list. A user trying to answer “which recorded result backs the case I just read?” must already know those paths. Unit 26's link for the local reference and stateful successor goes to the parent technical chapter's status table, with the exact slice descriptions farther down. [Registry](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/index.html) · [Conclusion evidence](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-26-integrated-reference-architecture-project-theseus-and-the-living-research-method.html#current-integrated-evidence)

**Edit and check.** Use the existing registry and anchors to expose one walk for each defended contribution. For the repository case, start with the specific authority claim, then link the replay result, ordinary comparison, observed scope, and remaining question. Link the two P5 recovery slice sections directly from Unit 26. Keep the three denominators distinct. Show which result answers mechanism behavior, which answers record custody, and which comparable outcome is still open. A user arriving directly at the registry should find the exact trial in two links.

#### 10. Turn the conventional challenger into a reader decision

The prior-art document already specifies competent ordinary authority, claim-register, and incident workflows. Unit 26 fairly grants that scoped write access and an independent read suffice for the opening defect. The book lacks a short case that applies the same conventional baseline to the harder handoff under *both* matching and mismatching conditions. The 12-case replay's direct and record-only arms omit the authority check by design. Their loss under the blocked scenario isolates the mechanism at that place. It cannot demonstrate an advantage over a conventional system already checking the grant. [Conventional authority workflow](https://github.com/corbensorenson/asi-stack-book/blob/94a700e0fcd7c3c1a68e1b9f233ee6e4cb0ccd10/docs/defended_contribution_prior_art_positioning.md#L34) · [Twelve-case comparison](https://corbensorenson.github.io/asi-stack-book/reader/quickstart.html#read-the-twelve-outcomes)

**Edit and check.** Use one hypothetical extension of the existing case. For a single repository where a scoped writer, current approval, and a separate target read satisfy the obligation, choose the smaller workflow. Then add a second consumer that receives a delayed retry after the original effect and an authority change. Ask which records let that consumer identify the original operation, observe its outcome, and decide whether it may still act. If ordinary idempotency, scoped IAM, and the incident record carry the same joins at lower full burden, choose those. A stronger architecture should earn its extra interface on the case where the ordinary contender actually loses.

#### 11. Finish the cost and capacity examples with decisions under uncertainty

The Unit 19 break-even is correct under its assumptions. $275 + $175 × *p* equals $350 when *p* is 3/7. The recommendation changes when the route requires a disallowed disclosure. Add one more decision with *p* unresolved on both sides of that tie. Estimate a range under matched tasks, and express how a missed deadline or a new check affects acceptable routes before comparing priced averages. In Unit 25 the queue's 8 versus 4 illustration should keep a separately named review slot for recovery. If one of the four slots is reserved, three routine candidates can clear, so five more wait in each full-arrival shift unless admission or arrival rate changes. A shared evaluator outage puts those routine clearances at zero even when approval staff are present. [Routing choice](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-19-routing-and-replaceable-cognitive-substrates.html#when-the-direct-route-wins) · [Review capacity](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-25-recursive-improvement-replication-and-containment.html#improvement-velocity-has-a-control-limit)

**Edit and check.** State when the price comparison stays unresolved and which measurement would settle it. Use a separate small queue example to choose among rejecting excess candidates, deferring with an expiry, and resuming from a shared evaluator outage. The book should account for delayed approvals and unavailable service as outcomes. Show the cost to the party waiting, as the existing Unit 8 example does for downstream reviewers. [Shared-service cost and closure](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-08-institutions-coordination-and-societal-resilience.html#three-closures-for-one-incident)

#### 12. Make author-review readiness and the next reading task credible

The reader landing now names its pacing convention and labels the edition as a maintained draft. The chapter table still prints “Ready for author review” for units whose state in the generator is assigned from file existence and a numeric range. Pacing locates pieces. A review-ready chapter should also highlight what the author must evaluate. Several units still close with a baseline, an objection, a conclusion-change block, and a summary. Unit 19 demonstrates a better ending by making the fallback dependency a substantive objection and handing the learner a concrete state obligation. [Reader edition](https://corbensorenson.github.io/asi-stack-book/reader/index.html#chapters-in-order) · [Pacing and state calculation](https://github.com/corbensorenson/asi-stack-book/blob/94a700e0fcd7c3c1a68e1b9f233ee6e4cb0ccd10/scripts/build_human_reader_current.py#L402) · [Unit 19 fallback](https://corbensorenson.github.io/asi-stack-book/reader/chapters/unit-19-routing-and-replaceable-cognitive-substrates.html#the-strongest-objection)

**Edit and check.** Label the computed column by the observation it reflects. Take a three-unit editorial pilot across Units 9, 18, and 22. Unit 9 can close on the decision to reopen only consumers affected by the faulty shared selector. Unit 18 can close on one obligation the recipient of a disputed receipt still owns. Unit 22 can close on which decision changes after the missing observation is resolved. Preserve fragment destinations when removing repetitions. Give reviewers an actual task before asking whether the chapter reads well.

### Work order and completion tests

1. **Correct the public decision evidence and reader entry points.** Fix the wording and workspace behavior of the replay, paper fragments, and hidden evidence results. Keep the original manuscript and evidence identities. Verify the fixes on published content with a task-based test for each defect.
2. **Improve access to the material already published.** Fix the paper and product layout, the raw documentation links, and exact source/claim discovery through search and the evidence registry. A shared revision should load the same cited record for a new reader, a Condensed reader and an author following a named evidence link.
3. **Make one dispute carry through the narrative.** Use the gantry limit, the post-deployment target read, and the competent conventional challenger. Move one existing paragraph or example per decision before adding new material. Save the repeated closing terminology for the technical reference where it earns its place.
4. **Ask a reader to do the work.** Give them three tasks without coaching. Locate the unauthorized edit that passed its check and state what was actually checked. Find the exact e-means source row and explain how the correction disappeared. Decide what can be approved before deployment and what requires a read of the served artifact. Record where they hesitate or misread the evidence. These are proposed comprehension checks. This audit exercised the routes in Chromium and reasoned through the decisions without independent readers.

### Follow-up implementation

| Findings | Change and check |
|---|---|
| 1 and 6 | The quickstart names the two-file predicate and the remote configuration read. The browser path exposes the recorded outcomes before commands. The terminal path documents Git history, Python, and jq. The runner allocates a new workspace and the replay validator checks preservation of an unrelated directory. |
| 2 and 4 | The paper presentation resolves legacy contents links against nearby headings and gives absent sections a visible disposition. The exact Markdown stays digest-bound. Wide tables and MathJax equations scroll within focusable regions. The live browser check waits for MathJax and tests reflow after typesetting. |
| 3 and 5 | Search projects exact source and claim IDs to their citation rows, and the e-means topic to its explanation. Technical links open the evidence section for the visit and retain the reader's saved mode. The public log resolves rendered targets and pins repository material to the tested revision, as do Appendix H source-note links. |
| 7 and 8 | Unit 22 authorizes the exact candidate before bounded deployment and attests the endpoint afterward. Units 10–15 pass the same Gantry-08 record with provisional coverage, narrow the submitted wording after the gap is found, and assign correction to known consumers. |
| 9 and 10 | The evidence registry exposes the twelve replay records and an evidence path for each contribution. Unit 26 links the service slices directly and shows when a conventional scoped writer and effect ledger suffice, including a delayed retry under changed authority. |
| 11 and 12 | The routing choice now handles a range that straddles the price tie. The queue counts the reserved recovery slot and the cost of delay. The reader index names pacing by what it measures. Units 9, 18 and 22 end on a decision and preserve their existing section destinations. The quickstart includes three reader exercises. |

The comprehension exercises are ready for independent reader use. The
publication checks verify the routes and rendered behavior.

## Implementation adoption and progress

On October 2, 2026, Corben authorized a persistent goal to implement all
applicable recommendations against their completion criteria. Execution is
owned by the [existing roadmap amendment](post_v2_3_maintenance_transfer_and_publication_roadmap.md#2026-10-02-project-improvement-implementation-amendment)
and its [machine status](../roadmap_records/post_v2_3_maintenance_transfer_and_publication_status.json).
This catalog does not become a second roadmap. External actions and frozen
research prerequisites retain their existing authority boundaries.

**October 10 author direction:** prioritize the living book: prose completion,
source grounding, clear claims, and reader flow. Further Docker testing is out
of scope. Infrastructure qualifications are retained as dated observations or
future publication work; they are not prerequisites for manuscript editing.
The next work comes from I/J/K/L, using existing chapter and reader owners. The
book-first editorial passes complete J03 in its three-owner scope and K02–K04
in the current reader. The October 11 portfolio/comparator pass completes the
editorial criteria of I01/I02. The search/concept continuation completed K09
and brought the verified total to 27. The subsequent fair-case completion audit
verified I05's editorial criterion and brought the total to 28. The subsequent
contribution-type audit verified I03 and brought the total to 29. The subsequent
89-owner and narrative-routing audit verifies J01, bringing the current total
to 30 of 114. Earlier 20-, 27-, 28- and 29-item observations remain historical.

| Scope | State | Actual result and remaining work |
|---|---|---|
| I01, I02 | Editorial completion criteria verified — 2026-10-11 | Introduction, current reader and product entries, synopsis, contribution summary, and principal evaluation contract agree on three proposed targets and bounded evidence. Five-track material is explicitly dated subordinate history. Three implementable ordinary challengers preserve current authority, scientific review, observed effects, recovery limits, and full cost; each identifies the proposed additional relation and permits equal behavior at lower burden to narrow novelty. These are specified comparisons, not executed comparative results. |
| I05 | Editorial completion criteria verified — 2026-10-11 | The current reader, technical opener, three conventional challenger blueprints and generated comparison dispositions state the strongest alternative, full burden/common-failure risks, workload conditions, and observations that change the choice. Equal or better behavior at lower burden favors the ordinary design without relabeling it as ASI Stack. The audit corrected the opener’s weak-baseline and definition-based absorption plus two active reader overlays; both actual reading modes display the consequence. Four changed/retired candidate reviews retain ownership and lineage. The specified comparison remains unexecuted, and broader novelty/source/manuscript/release criteria remain open. |
| I03 | Editorial contribution-type criterion verified — 2026-10-11 | The three defended targets distinguish proposed compositions/public evidence process from exact bounded implementation or consistency results. The result/antecedent map names the useful joins, conventional challengers and note-review depths; nine signature ideas are typed without renewing dated confidence assessments. “Distinctive” in the frozen ablation field identifies a condition, not originality. Author publication supplies lineage rather than novelty. Seventeen local references and existing portfolio/novelty checks pass; machine ledger and frozen ladders are byte-identical. This is an editorial classification, not a novelty decision, new experiment or full semantic approval of 89 chapters. |
| J01 | Editorial ownership criterion verified — 2026-10-11 | All 89 ordered outline entries state distinct jobs, inputs/outputs, boundaries and nearest owners through 175 valid links. Nine canonical interface findings and two affected Human replacements are reconciled; exact rule/candidate lineage is retained. The public-facing current reader guide exposes all jobs/boundaries under 26 native disclosures, and six assistant routing walkthroughs use the first disputed responsibility, including the corrected Proof Envelope adequacy route. All 26 narrative openings/conclusions were read; six passages in five units are clarified while other sections and 21 units remain literal. Selected guide/five narrative HTML checks pass; the current manuscript is 151,165 words. Canonical/source/proof/result/frozen custody stays intact. This verifies editorial ownership, not independent comprehension, all terminology/summaries, scientific support, author approval or publication. |
| I04/L04 | Portfolio language and selected grounding advanced; wider criteria remain open | Contribution types distinguish composition, public process, and bounded implementation evidence. Workload conditions, shared failure, latency, burden, and equality decisions constrain the comparison. Three existing primary notes record selected passages only; their prior scopes remain dated. The landing library count now agrees with 53 original plus six derived entries, but broader novelty-language, claim-directed refresh, and library-discovery criteria are not inferred complete. |
| I04/L02 | November 2 JEPA/Platonic/H-Net primary-source intake integrated; wider criteria remain open | Five new version-bounded notes distinguish I-JEPA, LeJEPA, original/external Platonic representation claims and H-Net; existing V-JEPA 2 context is retained. Three technical owners and reader Units 11/19 explain objective versus hierarchy, conditional alignment versus grounding, and source-reported sample/FLOP results versus actual system cost. Standard intake/triage records preserve existing ownership. Current metadata has 506 sources and 1,361 assigned pairs; core/proof/result/frozen state is unchanged. Selected HTML and source consistency pass, including the corrected phone-width comparison. No local model/campaign or support effect; wider source/terminology/reader criteria remain active. |
| A01, A02, A04, A07, B03-B05, C01, C02, C05, C06, D03 | Verified locally in their named scope | Chapter admission passes; standards validation covers all used constraint families; 62 consumers pass; historical receipts retain commit custody; the final 234 page-view pairs and enlarged-text/keyboard checks pass with inspected screenshots; absent locked browser capabilities fail; out-of-order deployment selection rejects; unsafe bundle paths reject; baseline and aggregate diagnostics preserve real failures. Shared schema and execution plumbing retain domain consumers. |
| A06 | Verified for declared revision/display consistency | Front matter owns the author-declared substantive revision date; an optional source-review event requires its own bounded scope. The filter replaces legacy dates and adds a date table to prose-only status sections. All 89 manuscript bytes and recorded dates are preserved. A fresh 102-page technical render and all 89 independent date checks pass; semantic-revision/scoped-review controls and actual full-consumer contradictions reject correctly. These dates do not establish historical truth, comprehensive source freshness or evidence reconciliation. |
| C03 | Verified for the shared generated-directory custody lifecycle | An independent namespace/ownership model checks serialized proposals, checks, updates, damaged/legacy inputs and controlled failures against the real product/archive installer. Guided sensitivity machines reject deliberately broken ownership and source-guard behavior; generated continuations shrink and replay against the real producer. Fixed regressions preserve the joins. The 60-example/50-step broad search is bounded, and its earlier misses remain visible. This is authored mechanism evidence, not natural workload, concurrent scheduling or physical durability qualification. |
| C04 | Verified for archive member completeness/content and the C03 namespace oracle | A reproduced shared-selector omission was accepted by both archive producer and consumer. The consumer now derives its expected members directly from captured input bytes; omitted site/manifest files and rewritten content reject, and preparation preserves the previous output. The archive owner documents the exact independent boundary and shared capture, policy, path, serializer, schema and custody dependencies. This does not establish independence of every evaluator. |
| A03, A05 | Current admission reconciliation verified | Current reports, 89 burn-down rows, 184-concept handoff, 89 prose packets and current reader/media bindings are reconciled after semantic diff inspection. Narrative entry points route to the current 26-unit reader, with the 22-unit candidate retained as history. Release-only audio remains stale under its unopened gate. |
| B01, B02, B08 | Implemented in scope; full Linux tiers pending | Shared CI setup explicitly provisions and verifies the pinned compiler. All 180 infrastructure tests pass on macOS, native ARM64 Linux and emulated x86-64 Linux. Fresh ARM64 Lean 4.31.0 setup passes; a retained cold-build timeout is followed by successful library completion, current axiom re-query and the actual LivingBook consumer. Earlier schema/fixture/release observations retain their dates. Full shared-runtime and hosted tier execution remain unobserved. |
| B06 | Bundle/channel/reader/product/archive replacement verified locally; other generators and admission remain open | Complete staging, source-drift checks, stable locking, exclusive new-name installation and atomic directory exchange preserve outputs across tested interruptions. Seventeen reader, eighteen product and seventeen archive controls pass. Unexpected empty directories reject; uncertain installation retains the displaced tree and journal. Products prepare and validate inspected bytes, adopt only exact legacy payloads and check installed identity without writes. Canonical status uses individual-file staging. The fresh eight-interface replay passes with unchanged declared inputs/site: 182 technical, 52 reader and six control pairs. A fresh and replaced 810-file diagnostic bundle passes exact content/commit verification. Archive preparation binds inspected source bytes and domain acceptance; it preserves unknown objects and immutable archive identity. Validation checks complete metadata/checksum bytes and runs controls without candidate writes. The reader/product ownership-to-no-op race now rejects intervening edits. All named mechanism controls now pass on native ARM64 and emulated x86-64 Linux tmpfs. Physical power loss, other generators and D02 valid birth remain open. |
| C07-C09, D01 | Runner and dependency migration in progress | Bounded process groups, interpreter identity, machine outcomes and retained logs pass authored tests. Thirty execution contracts are reviewed; remaining defaults explicitly remain unreviewed. Current media generators, products and release channels support non-writing freshness checks. The registry has 19 current projection owners; plans explain affected outputs/checks, mandatory reviews, capabilities, budgets and output effects. Unknown input coverage remains explicit. Domain semantics remain with their owners. |
| D05 | Contributor command surface verified locally | Doctor, affected/current checks, retained-history replay and HTML plan/check commands share existing owners and expose output effects and reviewed/unknown execution contracts. Four change examples select distinct affected owners. The product-enhanced site passes all eight canonical post-render interfaces, including 234 strict browser page-view pairs and current report acceptance. The earlier report-consumer timeout remains recorded; definition reuse resolves the repeated-check overhead, and the final consumer completes in 6.4 seconds. Aggregate input drift rejects even when individual gates pass. These commands do not provide complete input metadata, full Linux runtime/tier qualification, clean render provenance or release approval. |
| D06 | Read-only generation checks verified locally | Scaffold, paper-library and current reader checks preserve tracked bytes and timestamps. Scaffold drift reports exact paths/hashes and the owning rebuild command. Two new PR units gate scaffold and paper projections; unchanged scaffold writes are no-ops. |
| D02 | Recoverable canonical transaction implemented; real valid birth remains open | Non-admitted proposals and isolated candidates preserve existing owners and custody. Explicit installation runs the full deep gate, installs only intended files and commits the manifest last with retained prior objects. A pending marker and cooperating directory leases block reads/rendering; rollback preflights all targets and refuses later-edit overwrites. Twenty proposal/staging and twenty transaction/lease controls pass on macOS and the two named Linux profiles. A command supervisor retains the source lease through wrapper death and owned-group cleanup. Inventory-only registry additions cannot change checking contracts. The actual incomplete candidate rejects without canonical changes. Successful full-runner fixtures are synthetic; a real valid birth and physical power-loss behavior remain unobserved. |
| F01 | Verified under pinned macOS and native ARM64 Linux Lean | All 3,153 source theorems resolve to elaborated transitive dependencies: 911 have none, 366 depend on native evaluation, and zero unreviewed axiom dependencies were observed. The existing proof audit re-queries and rejects drift or unreviewed dependencies; its fresh Linux compiler check preserves the current projection. Its sole stale executor input identity was refreshed after confirming identical theorem/trust records. This is the same producer re-query, not independent semantic review. Compiler trust and model adequacy remain separate. |
| I02/I05/J06/J07/K01 | Further substantive reader review; catalog-wide criteria remain open | Complete editorial review of Units 2 and 3 adds a hypothetical full-cost comparison, honest refusal accounting, reuse break-even, and local/remote revocation counterexamples. Conventional controls may win. Minimum finite results remain separate from natural efficiency and deployed authority; summaries link the next responsibility and exact technical owners. Review is assistant editorial work, not author approval or new research evidence. |
| J05/K01/L02 | Security and evidence reader review advanced; full-scope criteria remain open | Units 4 and 5 now distinguish records from reconstruction, key statements from content or institutional truth, claim labels from support states, and historical observations from eligibility for reuse. Concrete conventional-control and direct-review alternatives constrain the composition. Selected primary RFC passages have exact links and limits in the reader and existing source note; no full-source rereview, new experiment, or support movement is claimed. |
| I02/I05/J05/J06/K01 | Human intent and constitutional reader review advanced; full-scope criteria remain open | Units 6 and 7 now preserve applicable grants while making remaining decisions reviewable, distinguish request retention from permanent disclosure, and separate conditional lease lifetime from revocation and evidence history. A bounded penalty encoding may work under its assumptions; amendment authority still needs enforcement. Ordinary editing and protected review can win the concrete comparison. These are assistant editorial changes, not user-study or governance results. |
| I02/I05/J05/J06/K01 | Institutional recovery and capability replacement review advanced; full-scope criteria remain open | Units 8 and 9 distinguish withdrawing a release from retracting signed copies, local closure from downstream remedy, and restored implementation from qualified fallback. Concrete conventional incident and registry alternatives may suffice. A shared verifier defect can require both routes to stop for the affected use. Existing bounded campaign results retain exact scope; hypothetical examples add no outcome or support evidence. |
| I02/I05/J05/J06/K01/L02 | Observation and world-model review advanced; full-scope criteria remain open | Units 10 and 11 distinguish action grants from measurement freshness, admitted outcome records from reality, and observed no-failure after intervention from evidence of prevention. Direct inspection and ordinary records may suffice. Selected primary control-barrier passages have version, locations, and limits in the existing source note; no theorem reproduction, plant, calibrated forecast, or empirical opening is claimed. |
| I02/I05/J01/J05/J06/J07/K01 | Planning and four-owner compilation review advanced; full-scope criteria remain open | Unit 12 now demonstrates selective invalidation, provisional scheduling, qualified fallback activation, and retained plan versions. Unit 13 corrects its missing method-transfer owner, defines CTR/QCP, preserves package-conformance and efficacy ceilings, and gives direct/template repair the same checks. A probability reduction remains predictive rather than observed state. No natural planner, compiler, method-transfer, or release result is added. |
| J03 | Conceptual routes completed for the three named dense owners | Resource Economics, Artifact Graphs, and Integrated Reference Architecture now route readers from a concrete decision through the mechanism to the deeper implementation/evidence sections. Neighboring responsibilities and fair conventional alternatives are explicit. Detailed records and stable existing anchors are retained; this is an assistant editorial pass, with no new empirical or support claim. |
| I02/I05/J05/J06/J07/K01/L02 | Context and verification review advanced; full-scope criteria remain open | Full review of Units 14 and 15 distinguishes current reliance from history, permitted diagnosis from prohibited retention, lease closure from erasure, and missing sensor coverage from a disproved stop. Worked repairs and direct conventional alternatives constrain the design. Selected primary Lean passages repair the source/kernel distinction; no compiler recertification, natural memory/verifier outcome, support transition, or author approval follows. |
| I02/I05/J01/J05/J06/J07/K01 | Work and operations review advanced; full-scope criteria remain open | Full review of Units 16 and 17 replaces unconditional release reversibility, universal AI-alone comparisons, and an unsafe previous-package fallback with scoped recovery, admissible comparisons, and an explicit service hold. Toy attention budgets connect automation to review capacity, refusal, and learning; intervening operator state constrains restoration. Ordinary job and release tools may suffice. No natural organizational, productivity, operational, or support result is added. |
| I02/I05/J05/J06/J07/K01/L02 | Procedure and exchange review advanced; full-scope criteria remain open | Full review of Unit 18 repairs retirement/version identity, resource versus effect authority, reversible-federation claims, and overbroad appeal wording. A three-endpoint inspection example permits an accurate partial receipt while holding release; an ordinary script may suffice. Selected primary author-paper passages ground removal reruns and the frozen library boundary. No natural transfer, peer exchange, settlement, systemic safety, support promotion, or author approval added. |
| I02/I05/J01/J05/J06/J07/K01/L02 | Full routing and training review advanced; full-scope criteria remain open | Complete review of Units 19 and 20 extends the earlier contrasting cases. Known incompatibility differs from unexpected failure; toy calibration denominators and cyclic overwrite limits are explicit. Adoption has bounded recovery, with its old anchor retained. Declared adaptive data rules and already authorized updates can continue, while missing optimizer state, inventory gaps, qualification leakage, and unsupported causal interpretation remain visible. The dated source-package check adds no training result or author approval. |
| I02/I05/J01/J05/J06/J07/K01/L02 | Persistence and learning review advanced; full-scope criteria remain open | Full review of Unit 21 makes regression versus repair, local guard alternatives, existing update authority, incomparable commitment profiles, and recovery granularity concrete. Selected primary unlearning definition distinguishes model-distribution removal from knowledge suppression or external erasure. The two-patch story is hypothetical, and current-use withdrawal does not reverse all prior effects. No integrated persistence, causal transfer, unlearning/privacy, scientific discovery, support, or author-approval result added. |
| I02/I05/J01/J05/J06/J07/K01/L02 | Evaluation and assurance review advanced; full-scope criteria remain open | Full review of Unit 22 separates nested evaluation families, toy coverage/accuracy/yield, instrument missingness, and cost. Cues and traces do not identify intent; quarantine and evidence history remain retention-bound. A scoped safety claim, signed origin, and assertion truth are different obligations, grounded by selected primary C2PA 2.3 passages. Ordinary release records may suffice. No evaluation, deception, threshold, canary, conformance, real assurance, support, or author-approval result added. |
| I02/I05/J01/J05/J06/J07/K01/L02 | Resource economics review advanced; full-scope criteria remain open | Full review of Unit 23 distinguishes computation reuse from policy applicability, lossy summaries from source support, and byte identity from inspected change scope. A worked allocation keeps machine reservations, actual spending, review time, and queue bottlenecks separate. Five owners retain synthetic, failed, no-change, uncompressed, license-disabled, and zero-correct model outcomes. No natural efficiency, compression, deliberation, allocator, support, or author-approval result added. |
| I02/I05/J01/J05/J06/J07/K01/L02 | Physical infrastructure review advanced; full-scope criteria remain open | Full review of Unit 24 corrects imagined execution and attempted-versus-accepted resource accounting. Toy capacity, overhead, and demand examples expose distinct obligations. Selected primary LBNL passages ground measurement/model scope. Partition does not revoke a grant; bounded offline work differs from immediate enforcement. Retirement, causal attribution, and claim-specific qualification remain limited. No hardware, hive, environmental, resilience, deletion, support, or author-approval result added. |
| I02/I05/J01/J05/J06/J07/K01/L02 | Recursive and integration review advanced; full-scope criteria remain open | Full reviews of Units 25–26 correct hypothetical execution, fallback adequacy, evidence reuse, effect/recovery status, descendant authority, retained history, and closure. Selected RepliBench v2 abstract stays study-scoped. The integrated successor’s tiny predictor and local deduplicating sink do not imply a complete AI runtime or generic exactly-once behavior. Completing the book differs from executing every proposed research campaign. No natural improvement, replication, containment, prevention, architecture advantage, support, or approval result added. |
| I02/I05/J01/J05/J06/J07/K01/L02 | Full assistant unit review complete; recommendation scope remains open | Unit 1 now distinguishes an architectural defect from the complete cause of failure, admits scoped evidence reuse and current grants, and explains why typed records cannot conjure a missing consumer. Ordinary reviewed repository work may suffice. All 26 current reader units have received a full assistant editorial pass; cross-chapter editing, wider technical-owner reconciliation, author and independent reader decisions retain their own criteria. The verified total at that pass remained 24 of 114. |
| I02/I05/J01/J02/J04/J05/J06/J07 | Technical authority/evidence terminology reconciled in three owners; wider scope remains open | The stack thesis permits justified delegation and evidence reuse; authority separates current grants, admission, observation, and recovery with qualified commit ordering. Its gate now requires both checks. Evidence artifacts cannot bypass an accepted transition, and failed replay/proof search is not automatic refutation. Ordinary controls may win. Twenty new prose candidates were semantically reviewed, twelve retired reviews retain lineage, and three source packets are current. No new theorem, experiment, source reproduction, support, approval, or release inferred. |
| K06/K07 | Selected diagram readability and control obstruction repaired; whole-edition criteria remain open | The authority and evidence gate diagrams have readable vertical layouts, actual SVG titles/descriptions, and adjacent mechanism explanations. Desktop inspection found and repaired the edition switcher covering diagram labels; the control now stays in normal flow. The selected paired preview resolves 2,083 links and anchors. This does not imply mobile, assistive-technology, independent-reader, or full-edition approval. |
| I02/I05/J02/J04/J05/J06/J07/K07 | Runtime and selected operations reconciliation advanced; wider criteria remain open | Runtime separates pre-effect gates from post-effect evidence, current grants from repeated approvals, qualified ordering from preflight, and restoration from compensation. Its corrected readable diagram cannot dispatch after denial; redundant small sequencing was removed. Operations now preserves bounded P5 observations while identifying the tiny predictor, authored sink, and retrospective publication scope. Twenty-one changed runtime candidates were reviewed and eleven retired reviews retain lineage. No research campaign or support movement inferred. |
| I02/I05/J01/J02/J04/J05/J06/J07/K07/M01/M02 | Full artifact source reconciliation advanced; wider criteria remain open | Canonical records, observed reality, replay capability, retention, affected-use eligibility, accepted support, and release authority are distinct. Four readable diagrams include holds, scoped decisions, and substantive text alternatives. Three manifest design rules and one stale minimum count now agree with the source, retaining exact prior wording. Twenty changed candidates were reviewed and fifteen retired reviews preserve lineage. Core/outcomes, proof code, and support remain unchanged; no source reproduction or scientific campaign inferred. |
| I03/I04/I05/J01/J02/J05/J06/J07/K07 | Full intent-to-execution source reconciliation advanced; wider criteria remain open | Competent ordinary change control, current-grant reuse, qualified pre-effect admission, actual observation, unknown-outcome retries, and recovery now have distinct roles. The proposed reservation is separate from the historical static record check. Nine design rules retain prior wording; 31 changed candidates and 13 retired reviews preserve ownership and lineage. Core and historical outcomes are literal. Selected Temporal/CaMeL passages and two readable keyboard-scrollable diagrams ground the teaching. Three local layouts pass; 152 routes/anchors resolve, with one omitted paper excluded. No new research result, support, author approval, or release inferred. |
| I03/I04/I05/J01/J02/J05/J06/J07/K05/K06/K07 | Full Planning and selected displayed-view reconciliation advanced; wider criteria remain open | Credential feasibility, current grants, job dispatch, effect attempt, unknown outcomes and scoped repair are distinct. A competent workflow may win; the hypothetical schedule accounts for shared capacity, and dependency/forecast records retain their limits. Seven design rules keep prior wording; 19 changed candidates and 14 retired reviews preserve lineage. Selected Airflow 3.3.2 passages ground conventional controls. Three Planning/Intent overlays now match the corrected source. Six local layouts inspect the two pages, three diagrams and compact narrow breadcrumbs; keyboard controls work. Their 297 resolving routes/anchors exclude three omitted papers. Core/results/frozen readers/support stay unchanged; no new scientific campaign or catalog completion inferred. |
| I03/I04/J01/J02/J05/J06/J07/K05/K06/K07 | Full World Models source reconciliation advanced; wider criteria remain open | The hypothetical warehouse trace separates forecasts, qualified reports, current grants, attempts, observed/unknown outcomes and unresolved attribution. Competent ordinary control can win. Prediction qualification supplies no authority or reality certificate; lossless reopening, observer independence and fallback safety are conditional. Six existing design rules preserve exact wording lineage; fifteen current source assignments are reconciled and a selected conformal follow-up is recorded. Two diagrams separate belief/observation from effects. Core, campaign/results/formal scope and frozen P1 custody remain intact; future research execution is not a book-completion prerequisite. No new verified catalog item or scientific result inferred. |
| J01/J05/J06 | Control-spine outline ownership advanced; full 89-owner criterion remains open | Corrected a copied Artifact Graphs ownership/eighteen-step mechanism block in the thesis drafting arc. Fifteen existing jobs now distinguish decisions, inputs/outputs and nearest overlaps, with 27 local owner links. Current grants, feasibility, conformance, planning, prediction, context, verification, support, artifacts and effects remain separate. Source queues/core paragraphs and the other 74 entries stay literal; no canonical chapter, claim, proof, result or reader state changes. Presence of 89 jobs is not full semantic verification; remaining owner and reader-facing consistency work stays open. |
| J01/J05/J06 | Governance/security/replacement outline reconciliation advanced; full criterion remains open | Twenty-seven further entries separate failure/measurement/command, oversight/human capacity/influence, constraints/conflict/objectives/mandate, substitution/replacement, security/privacy/protected computation, custody/release/supply-chain, generation/change/replication, observation/reflexivity/method transport. Each names inputs, outputs and nearest overlaps through 54 valid local links. Current-lease updates remain usable without repeated permission. Explicit outline boundaries now cover 42/89 owners; 47 remain. Source queues/core paragraphs and other entries are literal; no chapter, claim, proof, result or reader state changed. |
| J05/J06 | Owner-role and selected narrative clarifications completed; wider terminology and summary criteria remain open | J01’s distinct-owner criterion is now verified. Five narrative units clarify interpretation/conformance/lowering, support/history, conditional training, generation/representation admission and eligibility/release/publication/intake roles. The current reader guide exposes all 89 boundaries. These changes do not certify every remaining use of the eleven overloaded terms or all 89 technical summaries/handoffs. Those broader semantic criteria stay active. |
| J05 | Shared definitions and targeted reader reconciliation implemented; wider semantic review remains open | The glossary distinguishes the eleven requested terms and the different meanings of layer, names the object and consumer, and links each explanation to its owner. All 51 existing glossary owner references now also have chapter links. Units 15, 17, and 23 clarify receipt/observation/evidence, permission/source precedence, and lease kinds. These changes do not certify every remaining use across the full manuscript or introduce a support result. |
| K09 | Completion criteria verified — 2026-10-11 | Thirteen concept questions, five example stages, and twelve glossary return routes retain their stable anchors. Generated page-role labels distinguish current technical, reader, evidence/source, history, original-author-paper and derived-synthesis results across the three native search scopes. Twelve actual query views, three keyboard-selected explanations, five concept/example/glossary navigation tasks, subpath routing, and narrow/enlarged layouts pass locally. Existing explanations precede four unchanged diagrams, so the recovery snippet begins with prose. The first visual defects—crowded query field and low-contrast selected labels—were repaired. No independent user study, assistive-technology inspection, author approval, publication or support effect inferred. |
| K04 | Three selective reader diagrams and an accessible opening map completed locally | Units 15, 17, and 21 illustrate bounded claim review, recovery scope, and adaptive commit; Unit 1 exposes the dispatch denial path. Each has an identifying SVG title/description, caption, adjacent full text, and keyboard-scrollable frame. All 12 desktop/narrow/doubled-text observations pass under local installed Chrome; the first overflow failures are retained. Related reader heading, edition-control, breadcrumb, and chapter-navigation repairs support reflow. K05/K07 remain open beyond these selected surfaces; this is not screen-reader evidence or publication qualification. |
| K02, K03 | Contrasting cases and reading paths completed in the current reader | The quickstart distinguishes five hypothetical endings from P5-U1's actual retrospective outcomes. Short, intermediate, full, practitioner, and research paths state audiences, prerequisites, conservative commitments, and evidence limits. Links and lengths derive from the canonical owner-to-unit map. All 28 reader pages render locally; 1,627 local links have no missing page or anchor. Deployment and author approval remain unclaimed. |
| A08 and other recommendations | Pending substantive review or implementation | All nine action/installer reviews expired October 8; the October 10 owner refuses them. Current official releases/advisories are inspected and 287 assertions pass across three new candidate actions. Required project-tier qualification and coordinated adoption/renewal remain unfinished. Infrastructure checks do not imply completion of research, manuscript, reader or conditional recommendations. |

An earlier October 3 continuation passed all 135 infrastructure tests, eight selected
source gates and the refreshed roadmap/negative-inference consumers. A fresh
102-page technical render and 60-page paper render were assembled with the
input-bound current reader and products in a separate diagnostic site. All
eight post-render interfaces pass with unchanged declared inputs and site bytes:
182 technical and 52 reader page-view pairs, plus six narrow/enlarged-text
controls. The enlarged-text control screenshot was inspected. Earlier cleanup
and stale-render failures remain recorded. This remains local dirty-worktree
validation; 17 recommendations are verified in their named scope, and D02's
real valid birth, Linux execution and other substantive obligations stay open.

The subsequent custody continuation passes 154 infrastructure controls, all 11
selected source gates, and all eight HTML interfaces after actual guarded
changelog rendering, preserved search routes, product/source-identity refresh
and channel replacement. The browser report covers the same 234 page-view pairs
and six controls; its enlarged-text screenshot was inspected. The 810-file,
205,295,822-byte local bundle was built, verified and replaced under the command
supervisor. The two original custody counterexamples, fixture-alias failures,
stale-product refusal and Quarto resource-scan race remain recorded. The site is
a diagnostic assembly, not a clean full-source or release attestation. B06's
then-confirmed defect was immutable-archive candidate replacement: it deleted
unowned file/directory fixtures, so its deterministic self-test was
insufficient for custody. That dated counterexample is repaired in the following
continuation; its original observations remain retained. The active goal and the 17 verified recommendation
dispositions are unchanged.

The archive continuation now passes 173 infrastructure tests, including seventeen
archive controls and two added reader/product ownership-race controls. It replaces
candidate deletion with prepared payloads, inspected bundle bytes, bounded canonical
tar parsing, source/policy/runtime guards and shared installation custody. Candidate
validation is read-only and checks candidate/source/policy stability after its
controls; archive identity changes require a fresh output. The
registry contains 477 units, 3,307 required artifacts and 20 reviewed execution
contracts. Its archive fixture still has explicitly incomplete dynamic status-input
coverage. All 11 selected source gates and all eight refreshed HTML interfaces pass,
with unchanged declared inputs and site bytes. The browser covers 182 technical
and 52 reader page-view pairs plus six narrow/enlarged-text controls; the
keyboard-focus screenshot was inspected. A fresh 810-file, 205,302,406-byte
local bundle matches that site and passes its three rejecting controls. The
preserved previous-phase bundle also produces an 811-member, 63,408,895-byte
archive under an ignored synthetic policy; validation, builder check and
identical rebuild preserve its bytes, inodes and modification times. Its archive
digest remains unchanged when refreshing only the runtime receipt. No canonical
release policy changes or publication authority follow from that diagnostic.
The retained before-fix failures, deliberately cancelled superseded source run,
stale-product refusal and actual timing observations remain in ignored output.
The rendered catalog resource predates this completion note; the diagnostic
assembly is not a clean full-source attestation. B06, D02 and the remaining
substantive recommendations remain open, with 17 of 114 verified in their named
scope and the persistent goal active.

The following October 3 continuation reproduces and fixes the pin checker's
local-date expiry error and malformed-inventory consumer exceptions. All 177
infrastructure tests pass locally. Compact/ISO-week date spellings now reject
at the documented audit/review/observation format boundary. Thirty-five existing shared-directory,
reader and clock/shape controls also pass without skips on native Linux ARM64
and emulated Linux x86-64, using copied declared inputs and disabled networking.
Four exact upstream action candidates pass 595 source assertions on isolated
Node 24; Python's one original timeout and declared 15-second-case rerun remain
recorded. The published Python action selects and executes real cached Python
3.11.17 on both Linux architectures. All four Elan archives pass digest/size/layout
checks; both Linux binaries install offline and report their expected identity.
The earlier macOS hosted-cache assumption failures and Linux non-executable-mount
failure are retained. No compiler download, full Linux tier, deployment or
research admission follows. The [pin ledger](ci_supply_chain_pinning.md) records
candidate dispositions and explicit residuals; original action pins and the
October 8 review deadline remain unchanged. B06's selected Linux mechanisms
are now observed, while archive/product integration, other generators and
physical durability remain open. The goal remains active with 17 verified
recommendations; existing HTML/bundle reports retain their earlier input identities
and are not renewed by these checks.

The next October 3 continuation passes the complete 180-test infrastructure
suite on macOS, native ARM64 Linux and emulated x86-64 Linux, including archive,
product and all twenty canonical admission transaction/lease controls. All
Linux tests run without skips against independently copied declared sources,
Python 3.11.17, Node 22.23.3 and Git 2.39.5, with network disabled and owned
tmpfs mutation targets. The original root-owned tmpfs errors, partial JSON
readiness race and concurrent x86-64 timeout remain retained; fixture ownership
and atomic readiness publication are repaired, and the serial x86-64 replay
passes at the unchanged 300-second budget. This is mechanism qualification,
not hosted Ubuntu, arbitrary filesystem durability, scientific dependencies
or a real valid chapter birth.

The improvement catalog is now explicitly registered and declared as an input
of its existing roadmap consumer. A real-source staging control reproduces
its previous omission and confirms the repair. The copy boundary still excludes
unknown private/attempt/cache trees. There are 477 units and 3,308 required
artifacts; the 93 precise high-impact input contracts, twenty reviewed execution
contracts and nineteen current projection owners retain their previous scopes.
The legacy roadmap contract does not thereby acquire complete dependency coverage.

A fresh ARM64 Linux tool home exposed a real prerequisite defect: Elan default
selection reported success before downloading Lean. The first version check
began that download and timed out. Setup now provisions the exact toolchain and
checks both Lean and Lake under explicit selection before reporting success.
Two rejecting controls and the real fresh Lean 4.31.0 installation pass. The
first cold library build still timed out after 102 of 133 jobs at its declared
1,200-second budget. A separate network-disabled continuation completes the
library and observes the same 3,153 theorem records and trust classifications.
Its first check correctly rejects the sole stale executor input digest. After
reviewing that exact difference, the current projection records the actual
executor identity; a second compiled query passes, as does the actual registered
LivingBook consumer. All original rejected checks remain retained. This is a
fresh compiler with a retained partial-build continuation, not a clean
single-pass cold build or full CI tier. The compiler reports commit
`68218e876d2a38b1985b8590fff244a83c321783`; the archive fetched by Elan was not
independently hashed in this probe. Compiler trust, model adequacy, complete
runtime/tier execution and formal pin-review renewal remain open. Existing
HTML/bundle receipts keep their previous input identities. The persistent goal
remains active with 17 of 114 recommendations verified in their named scope.

The chapter-date continuation verifies A06, bringing the current total to **18
of 114 recommendations** in their named scope. Its measured baseline had 43
conflicting legacy date displays and 12 missing displays, including two
prose-only status sections; the original October 2 recommendation preserves its
then-observed count. A single front-matter revision field now owns the rendered
revision date. Separate source-review events require both a date and bounded
scope; no current chapter is given an invented review event. All 89 manuscript
hashes and declared dates remain identical to the pre-phase snapshot.

All 188 local infrastructure tests pass, including new-scaffold UTC creation
and preservation of declared revision/review events during explicit template
rewrites. The previous hard-coded June date no longer stamps new drafts.
Five actual Quarto render controls
pass, including a semantic prose/date revision preserving a distinct prior
review and a prose-only status section retaining its text. Four controls refuse
invalid/unscoped metadata or missing/ambiguous status layouts. The fresh full
102-page technical render and existing static Human view consumer pass all 89
chapter date checks. The actual full consumer rejects both a contradictory and
a duplicate displayed revision, and passes after exact site-byte restoration.
Four desktop/mobile observations use locked Playwright 1.63.0 with installed
Chrome 154.0.8037.97; representative screenshots were inspected. The absent
managed Chromium binary and initial renderer refusals remain retained. This
narrow browser observation does not renew the previous complete browser gate,
product assembly, tested bundle or publication provenance. The preceding
180-test Linux observations keep their scope; the eight new date controls have
not yet been replayed there. The registry remains at 477 units, with 3,311
required artifacts, 93 precise high-impact input contracts and 21 reviewed
execution contracts. The goal and existing implementation packet remain active.

The October 10 continuation verifies C03 for the existing product/archive
installation lifecycle, bringing the current total to **19 of 114 recommendations**
in their named scope. All 196 local infrastructure tests pass on current code,
including eight new state-machine, fixed-sequence and independent-oracle controls.
The model predicts custody eligibility before invoking the producer and observes
node types, bytes, receipts and uncertainty journals through separate code.
The shared wire format, JSON/SHA-256, OS and Hypothesis remain declared dependencies.

The first broad search missed an ownership mutant because a synthetic reset
rule dominated; a later refactor also changed the deterministic exploration and
missed that boundary. Targeted sensitivity machines now start from a known
custody prefix and shrink a generated continuation. The prefix is not shrunk,
no global minimality is claimed, and bounded search is not exhaustive. Both
ownership/source-guard mutants are rejected on current code, and the complete
reduced continuations pass against the real installer. An initially incomplete
replay parser is corrected; its inadequate observation is excluded from current
acceptance. Fixed legacy/foreign-object, retry, uncertainty and type-coercion
regressions remain in the canonical test module. Hypothesis 6.168.3 and its
SortedContainers 2.4.0 dependency are pinned in the existing publication/schema
profile; the shared CI action is configured to install that profile and discover
the tests. Current Linux/hosted replay of the added checks remains unobserved.

The current October 10 pin owner rejects all nine reviews as expired on
October 8. Their historical release/advisory and compatibility observations
remain retained; neither new property tests nor advancing a calendar date renews
that review. Full CI/release readiness is therefore not established. The catalog,
source checks and dependency-review work remain owned by the existing active
packet. The registry has 477 units and 3,312 artifacts, with 93 precise high-impact
input contracts, 21 reviewed execution contracts and nineteen projection owners.
No frozen outcome, support state, theorem premise, media/publication authority or
WIP limit changes follow from this mechanism verification.

The following October 10 C04 repair brings the verified total to **20 of 114**
in their named scope. The archive consumer previously reused the producer's
member-selection function: a deliberately omitted `site/index.html` passed
both consumers in an owned fixture. It now maps captured input bytes itself.
A fixed regression rejects missing site content, a missing bundle manifest and
rewritten content, even with self-consistent archive metadata/checksums; the
builder's preparation gate preserves its prior installed candidate. The archive
owner names the remaining shared dependencies and the exact semantic separation.
The preceding C03 receipt remains a 196-test/19-recommendation historical phase;
the new regression adds one current infrastructure test. No institution, natural
workload or publication approval is inferred from authored sensitivity controls.

The October 10 upstream refresh also resolves three newer candidate commits and
passes their 287 authored assertions on isolated macOS Node 24, with tracked
source hashes preserved. Earlier setup-node v7.0.0 observations are not applied
to v7.1.0. The current pin gate remains expired, and A08 remains open until its
declared project checks and coordinated review update finish; the durable CI
ledger records the candidate identities, transitive advisory signal and limits.

The next October 10 execution-contract continuation advances C07 without
changing the **20 of 114** verified recommendation total. Eight more exact
empty-argument variants are reviewed, bringing execution coverage from 21 to
29; 448 defaults remain unreviewed. The plan, preflight and selected deep-tier
diagnostic consume the contracts, and all eight checks plus the base gate
actually start and pass. A bare-interpreter invocation refuses missing
jsonschema before running its validator. The first harness's out-of-PR-tier
refusal remains retained; tiers and assertions are not relaxed.

The registry owner records each inspected behavior, additional runtime and
custody mode. Five units gain explicit source/data/path scopes while existing
exact overrides retain their authority. Proof-depth classification reads Lean
text without invoking the compiler; profile tool commands are checked as
strings; report-only red-team/capacity checks do not execute exploits or contact
reviewers. All mutations are in memory, and the reviewed variants do not write
source or reports. Directory/member and referenced-path existence inputs remain
explicit limits. Full input migration, all-tier runtime qualification, Linux
replay and expired dependency review remain open in the existing packet.

The subsequent October 10 C08/C09 continuation repairs the publication-source
pipeline. An actual parent-only SIGKILL previously allowed a child to write its
delayed effect. Git and paper/trust child validators now run through bounded
shared execution with separate retained streams, complete NUL protocol acceptance,
readiness/lease-aware death controls, and fresh ignored diagnostic directories.
Ten new regressions bring the complete local infrastructure suite to 207 passing
tests. The registry has 3,313 required artifacts and 30 reviewed execution contracts;
447 defaults and migration of other subprocess callers remain open. The actual
pinned Lean build/query preserves all 3,153 theorem and trust records; only the
reviewed executor input identity changes. This advances the existing packet
without completing C08/C09 wholesale: scoped verified recommendations remain
**20 of 114**, and no support, frozen result or publication authority changes.

The following proof-process continuation shares the owner-lifetime mechanism
through the existing runtime and separates repository leases from nested command
working directories. Publication and three compiled proof flows use the guarded
API; genuine library builds keep their 1,800-second budget, while version/query
and exact module checks have separate budgets and fresh machine/log diagnostics.
Zero-exit compiler identity and malformed environment refusals are classified
explicitly. All 218 macOS infrastructure tests pass, including eleven new controls;
a misbound fixture and an overly loose assertion remain excluded from acceptance.
The actual final pinned Lean query preserves every theorem/trust value and binds
the guardian dependency. A current declared-source AST scan covers 950 Python
scripts and finds 263 direct calls in 191 scripts, with 39 explicit timeout keywords;
remaining caller/effect review is explicit. This advances C07-C09 within the existing
packet; 30 contracts are reviewed, 447 defaults remain unreviewed, full Linux/hosted qualification remains open, and scoped verification stays at
**20 of 114**.

The Linux continuation closes the newer infrastructure replay gap: the complete
219-test suite passes without skips on macOS, native ARM64 Linux and emulated
x86-64 Linux with the exact nine-package profile. The first emulated 218-test run
fails an overbroad descriptor assertion; a focused probe identifies Python/Rosetta
executable handles, and a private-object identity oracle detects an actual leaked
lease/control producer without rejecting unrelated handles. Both serial Linux
replays pass at the same 300-second budget with unchanged production guards.
All 39 controls added after the earlier 180-test replay are now covered on both
Linux architectures. Dirty declared-source identity, readonly mounts, owned tmpfs,
no networking and source hash stability constrain the observations. Docker returns
to its stopped state without pruning. Full scientific/hosted tiers, cold builds,
447 unreviewed contracts and the nine expired dependency reviews remain open;
scoped recommendation verification stays at **20 of 114**.

## Recommendation in one paragraph

Make the existing project easier to trust, run, read and falsify before expanding it. Restore publication admission and portable validation; reject malformed protocol records; distinguish frozen evidence from current projections; make the 26-unit reader the clear narrative entry; simplify duplicated maintenance; connect the most important proof assumptions to real consumers; and concentrate empirical effort on the three defended contributions through the already governed claim-state and natural-work experiments. The goal is a smaller burden of maintenance supporting stronger observations, rather than a larger inventory of artifacts, validators or architectural names.

## How to use this document

The recommendations use stable IDs such as `A01` and `E04`. They are a decision catalog, not 114 simultaneous tasks or a promotion quota.

- **P1:** restore a broken intended workflow or a core validation boundary before the next publication that depends on it.
- **P2:** improve research discrimination, runtime fidelity, maintainability or reader correctness.
- **P3:** useful editorial, operational or presentation improvement after its prerequisite is ready.
- **Confirmed:** supported by inspected code, a reproduced failure or a recorded diagnostic.
- **Evidence gap:** a stronger conclusion lacks an observed result; this is not automatically a software defect.
- **Strengthen:** an existing mechanism is useful but can be made more reliable or easier to consume.
- **Conditional:** investigate or implement only when the named need occurs.

Each item explains a change and a completion condition. The owner references name existing files or workstreams; they do not appoint a new authority. Completion means the stated behavior is verified and its remaining limits are explicit. It does not mean the associated architecture claim has been promoted.

The complete repair list and research suggestions are intentionally broader than the current work-in-progress limit. Keep that limit when selecting execution work. Merge related items into one coherent change, and retire a recommendation when an existing mechanism already satisfies its completion condition.

## Navigation

1. [Immediate integrity repairs](#a-immediate-integrity-repairs)
2. [Build, deployment and reproducibility](#b-build-deployment-and-reproducibility)
3. [Validation that tests behavior](#c-validation-that-tests-behavior)
4. [Repository and authoring simplification](#d-repository-and-authoring-simplification)
5. [Executable architecture and runtime joins](#e-executable-architecture-and-runtime-joins)
6. [Formal methods and proof adequacy](#f-formal-methods-and-proof-adequacy)
7. [Claims and evidence](#g-claims-and-evidence)
8. [Empirical research](#h-empirical-research)
9. [Contributions and prior art](#i-contributions-and-prior-art)
10. [Technical manuscript](#j-technical-manuscript)
11. [Human Reader and interface](#k-human-reader-and-interface)
12. [Sources and paper library](#l-sources-and-paper-library)
13. [Diagrams and derivative media](#m-diagrams-and-derivative-media)
14. [Execution discipline and ongoing maintenance](#n-execution-discipline-and-ongoing-maintenance)
15. [Recommended execution sequence](#recommended-execution-sequence)
16. [Completion measures and things to avoid](#completion-measures-and-things-to-avoid)
17. [Evidence and reference index](#evidence-and-reference-index)

## Existing strengths to preserve

The manifest owns chapter order; the outline owns drafting and proof-target planning; the active roadmap has an explicit machine counterpart. All 89 chapter-core claims remain at `argument`. The evidence system preserves direct, subclaim and proxy relationships, negative results, support ceilings and prohibited inference. The publication design verifies and deploys a commit-bound tested artifact rather than rebuilding at deployment. The Human Reader is independently authored and routed back to technical owners. The paper library keeps exact source bytes and labels derived synthesis as non-independent material.

These are useful foundations. The improvements should make them work with less manual reconciliation, rather than replace them with vague status labels or a new parallel governance system. Existing external-review policy deliberately does not require independent-human prepublication approval. Nothing in this proposal adds that requirement.

## A. Immediate integrity repairs

Primary owners: [canonical chapters](../book_structure.json), [current update workflow](living_update_workflow.md), [current roadmap](post_v2_3_maintenance_transfer_and_publication_roadmap.md), [chapter admission checks](../scripts/validate_chapter_dod.py), and the current report builders.

### A01. Complete the two new chapters' existing admission contracts

**P1 · Confirmed.** Repair the Reflexive Model-World Systems and Cognitive Method Transfer and Qualification chapters. Both omit the required Drafting guardrail heading, exceed the Human Reading Path maximum, omit a required test-plan table and lack the expected not-current-result signal in their mature target. Other failures include a short failure section and formulaic/self-referential prose. Preserve the substantive evidence caveats while fixing the contracts. Do not add filler solely to hit a word threshold.

**Done when:** `validate_human_reading_paths.py`, `validate_chapter_dod.py` and `validate_repeated_prose.py` pass for the actual final prose, and the author can still identify the distinct problem, mechanism, falsifier and evidence ceiling of each chapter. Depends on no new experiment.

### A02. Replace the incomplete protocol-schema validator

**P1 · Confirmed.** [The local fixture validator](../scripts/validate_protocol_examples.py) ignores integer typing and constraints already present in schemas, including minimum values, minimum array sizes, uniqueness, patterns and references. Replace the subset with a standard validator selected from each schema's declared draft. Resolve references from an explicit local registry; make format checking deliberate. Retain semantic validators above the schema layer. Standard `jsonschema` distinguishes schema validity, instance validity and optional format assertions. [Primary documentation](https://python-jsonschema.readthedocs.io/en/stable/validate/).

**Done when:** the four reproduced malformed authority-lifecycle cases are rejected, valid fixtures still pass, unsupported references fail clearly, and schema validation does not silently authorize a domain action. Do not solve this by deleting constraints from schemas.

### A03. Refresh current reports as one admission transaction

**P1 · Confirmed.** Current reader continuity, v1 status slots, proof-depth prose, core-claim transition coverage, chapter-review burn-down, the integrated-reference prose packet and the P6.9 handoff are stale. Identify each canonical owner, rebuild its current projection, then inspect semantic differences before accepting new hashes. Include the two new chapters in current coverage. Group these repairs so one chapter admission does not leave a half-updated public graph.

**Done when:** the relevant current-state validators pass and every changed projection can be traced to a reviewed canonical input. Frozen snapshots remain attached to their original identities. Release-only audio staleness receives an honest disposition rather than unauthorized derivative production. See A04 and D01.

### A04. Separate historical receipt validity from current freshness

**P1 · Confirmed.** [The July terminal-record builder](../scripts/build_post_v2_3_handoff_reader_formats_evidence_renewal_terminal_record.py) recomputes frozen closure hashes from today's ledgers. Validate that historical receipt against its attested commit or immutable retained bytes. Use a successor receipt for a new closure. Give the stale July residual trace the same explicit historical-versus-current classification before changing it.

**Done when:** changing a current ledger does not invalidate an intact historical receipt; altering the historical referenced bytes does fail; and a current consumer can distinguish authentic-but-superseded history from a fresh current projection. Preserve the old hashes and dates unless correcting a documented error through the existing custody process.

### A05. Make the 26-unit reader the consistent narrative entry

**P2 · Confirmed.** Reconcile the homepage, README, product contract, generated product entry and repository map. The independent reader has 26 units and 89 technical-owner routes, but first-entry descriptions still promote a historical 22-unit candidate. Keep the historical product available with an explicit label. Reconcile current 85/87/89-owner wording and the paper-library description without changing historical editions.

**Done when:** a first-time narrative reader reaches `/reader/`, every technical owner resolves to its current reader unit, and the visible product state remains ready for author review rather than falsely implying approved EPUB/PDF/audio or external review. Current counts derive from owners.

### A06. Unify chapter freshness metadata

**P2 · Confirmed.** Forty-four canonical chapters disagree between YAML `last_updated` and the rendered Chapter status table. Define whether this date means prose revision, source review or evidence reconciliation. Generate the displayed field from one owner. If those events need different dates, name them separately.

**Done when:** one semantic edit updates its intended date consistently, a source review can have a distinct date, and the consistency check catches a contradictory display. Do not mechanically replace every date with today's date or the most recent unrelated Git commit.

### A07. Fix the mobile edition control and its blind spot

**P2 · Confirmed.** [The mobile flex rule](../assets/styles.scss) collapses the Edition label into one letter per line at 390 pixels. Give it an intentional layout: keep the short label unbroken, omit the redundant visual label while preserving the accessible group name, or place it on another row. Add a narrow assertion for label wrapping/control height to the existing browser check.

**Done when:** the controls remain readable at 320, 390 and 430 CSS pixels, at enlarged text, and during keyboard traversal; the sticky bar does not obstruct a focused element or heading. A screenshot is inspected as well as geometry assertions. This does not require redesigning the whole site.

### A08. Perform the dependency review before its current deadline

**P1 when due · Confirmed dated obligation.** The [pin inventory](../ci/dependency_pin_inventory.json) was current through October 8, 2026 at review time. Review the governed actions and installer against current upstream releases and advisories, verify intended compatibility and retain the substantive review evidence. Keep exact pins where appropriate.

**Done when:** the owner records what was inspected, why each pin is retained or changed, and the resulting checks. Moving the due date alone does not renew a review. This item is not a claim that the October 2 inventory was already expired.

## B. Build, deployment and reproducibility

Primary owners: [workflows](../.github/workflows/), [runtime requirements](../ci/post_v2_requirements.txt), [validation registry](../validation/registry.json), [tested bundle builder](../scripts/build_tested_site_bundle.py), and [deployment verifier](../scripts/validate_tested_site_bundle.py).

### B01. Provision Lean in scheduled deep validation

**P1 · Confirmed.** Reuse the pinned, checksum-checked Lean installation already present in the publication builder. The scheduled deep job currently invokes `lake` without provisioning it. Include a capability check before the registry starts, so an environment failure is reported as such rather than as a book defect.

**Done when:** a fresh scheduled runner reaches and executes the substantive deep checks, with the expected pinned `lake` and Lean versions. A missing tool produces a clear prerequisite failure. No local PATH assumption is needed.

### B02. Give every CI tier a complete runtime contract

**P1 · Confirmed.** PR and major-release jobs omit packages and Lean required by their selected units, and use shallow checkouts despite historical-object consumers. Define the package, tool, history and platform requirements of each tier. Install them explicitly. Preserve Linux MLX preflight stubs as preflight stubs; they must not become evidence that MLX execution occurred.

**Done when:** each tier starts from a clean runner and satisfies its declared prerequisites, including historical commits. If expensive units move out of PR, the changed tier boundary is explicit and another governed path still executes them. B01 and B03 are part of this same provisioning repair.

### B03. Make publication browser validation mandatory

**P1 · Confirmed.** Provision pinned Playwright and its required browser/runtime dependencies. Run the existing validator with `--strict` and explicit coverage flags. Require a report whose status is `pass`; absence, skip or an incomplete report must block that publication stage. Official guidance covers browser and system-dependency installation. [Playwright CI documentation](https://playwright.dev/docs/ci).

**Done when:** deleting or breaking browser availability causes the publication job to fail, while an available browser exercises the intended technical and reader routes. Save the report and relevant failure screenshot. Keep optional local skipping available only where its non-gating role is clear.

### B04. Define publication ordering for overlapping successful builds

**P2 · Strengthen; code-level risk, not an observed rollback.** The deploy workflow has a shared concurrency group, but completion of an older build can arrive after a newer build. Its current condition checks successful conclusion and branch, not whether the candidate is superseded. Choose an explicit policy: deploy only the current eligible main revision, or permit a deliberately selected last-known-good/rollback revision. Concurrency controls alone are not a freshness policy. [GitHub concurrency documentation](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency).

**Done when:** an A/B out-of-order completion simulation cannot silently replace B with older A; an intentional rollback is still possible with a named selection. Retain artifact/run/commit binding and attestation of the revision actually deployed.

### B05. Reject source symlinks before copying a site bundle

**P1 · Confirmed by a harmless temporary probe.** The bundle builder uses default `shutil.copytree`, which dereferences source symlinks, then checks the copied tree for symlinks. A source link to an outside-site sentinel became an ordinary accepted file. Reject symlinked files, directories and roots before copying, or preserve links during staging and reject them before packaging. Define the actual allowed source root.

**Done when:** links to outside and inside targets are rejected according to the explicit policy before their bytes enter a bundle; benign ordinary files still package correctly. Also reject an output path inside the input tree and unsafe path aliases. The probe establishes bypass of the intended boundary, not a claim that a real bundle leaked private data.

### B06. Build bundles and generated artifacts through safe staging

**P2 · Strengthen.** The bundle command deletes its existing output before validating a replacement. Stage new output separately, validate it, then replace the prior result atomically where supported. Apply the same pattern to substantive generated manifests. Make overwriting deliberate and report which output will be replaced.

**Done when:** a failed build leaves the last valid output intact, an interrupted run leaves a recognizably incomplete staging area, and a completed run installs one self-consistent artifact. Test this with a disposable output, not valuable release custody. Depends on B05 and D02.

### B07. Test deployment and attestation as one custody path

**P2 · Strengthen.** Preserve the existing exact-run artifact download and no-rebuild design. Exercise the whole path with mismatched commits, altered files, missing reports, partial deployment and stale remote status. Make cancellation during deployment/attestation produce a visible uncertain outcome rather than an implied clean finish.

**Done when:** a tested local bundle, uploaded artifact and observed remote status identify the same allowed revision, or the pipeline reports a precise divergence. Attestation retries remain bounded and explain whether they observed old content, unavailable content or inconsistent content.

### B08. Establish clean-environment reproducibility profiles

**P2 · Strengthen.** Document a supported Python version, locked validation dependencies, Node/browser requirements, Quarto and Lean. Separate lightweight authoring, full evidence replay and platform-specific model work. The review's existing Miniforge rechecks were useful diagnostics, not proof of exact Ubuntu/Python 3.11 CI replay. Reuse explicit setup scripts or profiles rather than install every scientific library for every edit.

**Done when:** a contributor can clone and run the relevant profile using documented commands, identify unavailable capabilities before starting, and reproduce a selected result without relying on the maintainer's ambient environment. Runtime locks and source hashes are recorded where they affect evidence.

### B09. Add interoperable provenance only where a consumer needs it

**P3 · Conditional.** The current custom bundle manifest already provides valuable content identity. If another repository, archive or verifier must consume builds independently, map its builder, inputs, parameters and artifact digest into an established provenance representation. Do not create a new compliance program solely for its label. [SLSA provenance reference](https://slsa.dev/spec/v1.2/provenance).

**Done when:** the named outside consumer verifies the exact artifact and source identity without bespoke manual interpretation, and the record clearly excludes chapter truth or safety claims. If no consumer exists, improve the existing manifest instead.

## C. Validation that tests behavior

Primary owners: [registry](../validation/registry.json), [registry runner](../scripts/run_validation_registry.py), [schema check](../scripts/validate_schemas.py), and domain-specific validators/consumers.

### C01. Validate schemas as schemas

**P2 · Confirmed coverage gap.** `validate_schemas.py` checks JSON parsing and several root keys, but not full schema validity. Use the validator for the declared draft to check each schema, compile references, and expose unsupported or unknown draft identifiers. The separate review found current schemas valid, so this improves future rejection rather than repairs an observed malformed schema.

**Done when:** deliberately invalid schema syntax/keywords fail, valid schemas of supported drafts pass, and the result is not confused with instance validation. Reuse A02's implementation rather than add another schema engine.

### C02. Test rejection by constraint family

**P2 · Strengthen.** Cover numeric bounds and types, arrays and uniqueness, references, required fields, extra fields, patterns, enums and optional formats. Then retain domain mutations for identity, authority, stale epochs and missing effects. Distinguish schema rejection from semantic rejection so tests reveal which boundary failed.

**Done when:** a meaningful malformed specimen for each used constraint is rejected by the intended layer; valid boundary cases survive; and changing an authoritative constraint changes the expected contract consciously. Avoid a test per field when one shared constraint test suffices.

### C03. Generate event sequences, not only isolated mutated records

**P2 · Strengthen.** Use stateful/property-based testing for grant, dispatch, revoke, retry, crash, observe and compensate sequences. Search for unexpected orderings, duplicate actions and minimal counterexamples. Hypothesis can generate chains of actions against a state-machine model; adopt it selectively where order matters. [Primary stateful-testing documentation](https://hypothesis.readthedocs.io/en/latest/stateful.html).

**Done when:** at least one important runtime lifecycle is checked against an independently specified model, failures shrink into replayable sequences, and fixed regression examples are retained. Generated authored tests remain mechanism evidence, not natural-workload performance evidence.

### C04. Keep independent consumers independent of the producer

**P2 · Evidence gap/strengthen.** An independently named script is insufficient if it imports the same acceptance function or reuses the same mistaken state inventory. For load-bearing consumers, document shared libraries, assumptions, input transformations and evaluator dependencies. Share mundane parsing deliberately while separating the semantic oracle where feasible.

**Done when:** a deliberately broken producer can be rejected by the consumer, the tested independence is named precisely, and shared failure modes remain visible. Do not multiply scripts merely to manufacture the appearance of independence.

### C05. Report a valid baseline before evaluating rejecting mutations

**P2 · Confirmed diagnostic defect.** The P6.9 handoff validator subtracts baseline error strings from mutation errors. A stale baseline and a further corrupted digest produce the same message, leading to “negative mutation accepted” even though both records are rejected. Separate invalid-base reporting from mutation-sensitivity testing.

**Done when:** an invalid baseline is reported once and cannot yield misleading mutation-acceptance claims; a valid baseline is accepted; each mutation's acceptance outcome is checked directly. Preserve the substantive stale-digest failure.

### C06. Add an aggregate diagnostic mode without weakening gates

**P2 · Strengthen.** The runner stops at the first failed unit, making a large maintenance audit expensive to iterate. Keep fail-fast for dependent or unsafe stages, but add an explicit read-only diagnostic mode that continues independent units and summarizes all outcomes. Return failure if any required unit fails, skips or remains unresolved.

**Done when:** the report lists selected, started, passed, failed, skipped, timed-out and not-run units separately; dependencies prevent invalid downstream execution; the final exit code remains truthful. This would eliminate custom one-off orchestration like the review needed.

### C07. Declare capabilities and side effects in the registry

**P2 · Confirmed metadata gap.** All 475 units lack explicit runtime/capability and mutation metadata. Only 279 currently have explicit `input_artifacts`. Extend the existing registry with useful executable contracts: prerequisites, exact owned inputs/outputs, whether a unit mutates files, network/platform requirements and historical/current mode. Derive shared defaults instead of copying large boilerplate into every row.

**Done when:** the runner can plan a tier's environment and affected checks, refuse unavailable required capabilities, and identify which units may safely run concurrently. Metadata is consumed by execution rather than added as decorative text.

### C08. Bound subprocess execution and preserve environment identity

**P2 · Strengthen.** The scan found 191 Python scripts using subprocesses, but only 32 containing a `timeout=` argument; this is a review signal, not proof that every remaining subprocess needs a timeout. Classify long-running builds, model jobs and small checks. Use the intended interpreter rather than ambient `python3`, controlled working directories, bounded output, and appropriate termination of child processes.

**Done when:** one stuck subprocess produces a classified timeout and preserved log, children are not left running, and the same validator does not accidentally mix Python environments. Long legitimate builds receive explicit appropriate budgets rather than a universal short timeout.

### C09. Make validator output machine-readable and human-useful

**P2 · Strengthen.** Extend current outputs with stable diagnostic IDs, input identity, unit status, duration, rejected-case counts and residuals. Keep concise human explanations with the affected owner and next action. Clearly separate missing dependency, stale projection, invalid input, behavioral failure and instrument inadequacy.

**Done when:** a maintainer can group fifteen failed units by root cause without hand-parsing tracebacks, and a consumer can verify coverage without inferring pass from one printed phrase. Preserve a raw log for investigation.

### C10. Reduce brittle literal-prose gates

**P2 · Strengthen.** Some checks require exact snapshot sentences or banned phrases. Keep exactness for identities and meaning-critical boundaries, but use structured values and parsed sections for counts and locations. Treat broad editorial heuristics as review signals where they can reject good prose or reward padding.

**Done when:** harmless wording edits do not break a numerical consistency check, meaningful evidence-boundary removal still fails, and the author can improve clarity without gaming a template. Do not remove substantive admission requirements merely because they are inconvenient.

## D. Repository and authoring simplification

Primary owners: [repository map](repository_map.md), [update workflow](living_update_workflow.md), [scaffold generator](../scripts/sync_scaffold.py), [chapter tool](../scripts/add_chapter.py), and existing current-projection builders.

### D01. Make current projections dependencies of their owners

**P2 · Confirmed need.** One chapter change currently propagates into many independently maintained counts, digests, tables and prose packets. Model the dependency edges in the existing registry/build machinery. Rebuild current projections from canonical inputs and invalidate consumers when their actual dependencies change. Keep historical objects out of this automatic current-state refresh.

**Done when:** adding or revising one chapter yields an inspectable list of affected current outputs, and a missed rebuild is detected before main. Unrelated source/prose edits do not rewrite all records. A03 becomes a predictable transaction rather than a recurring repair campaign.

### D02. Make chapter birth atomic and validated

**P2 · Confirmed tool behavior/strengthen.** `add_chapter.py` writes a manifest object before a complete chapter and its required birth artifacts exist. Prepare the candidate in staging, validate the ID, source references, required contract fields and adjacency, then install the complete transaction. Keep a draft/proposal mode for incomplete concepts outside canonical admission.

**Done when:** an invalid source, empty slug, bad ID or missing birth artifact cannot leave a partially admitted canonical owner; a valid candidate produces only the intended diff; interruption leaves the original manifest usable. This directly addresses the recurrence behind A01 and A03.

### D03. Consolidate repeated plumbing, not domain judgments

**P2 · Strengthen.** There are 934 Python scripts in the current scan. Consolidate repeated JSON loading, schema compilation, hashing, subprocess execution, path handling and report formatting into a small reusable layer. Keep named domain consumers and their particular invariants visible. Refactor one family at a time and compare actual acceptance behavior.

**Done when:** a shared parser/schema defect is fixed once, domain failures still name the owner, and the refactor demonstrably reduces duplication without changing accepted/rejected boundaries accidentally. Script count itself is not the success metric.

### D04. Separate stable mechanisms from historical transaction scripts

**P2 · Strengthen.** Identify one-time `integrate_*` scripts and dated closure builders that are execution history. Keep current reusable mechanisms easy to find. Use Git history or the governed archive policy for superseded tooling only after checking named consumers, replay requirements and URL/evidence custody.

**Done when:** a new maintainer can distinguish a command to run now from one preserved to explain a past transaction. No referenced historical evidence or necessary replay script disappears. Retirement is explicit, not a bulk cleanup.

### D05. Create a concise contributor command surface

**P2 · Strengthen.** Provide a small documented entry point for doctor/preflight, targeted check, current-projection check, full HTML validation and historical replay. It can wrap existing scripts rather than replace them. Include examples for one prose edit, one new source, one proof change and one chapter admission.

**Done when:** a contributor can choose the correct command without reading hundreds of filenames, preview possible writes, and understand why a heavyweight or platform-specific unit was selected. Commands preserve the existing authority order and unopened derivative gates.

### D06. Add read-only checks for generators

**P2 · Strengthen.** Standardize `--check` or plan modes for generators that currently write directly and rely on `git diff` afterward. Report planned additions, deletions and semantic changes before mutation. Avoid touching file timestamps and producing noisy diffs when bytes are unchanged.

**Done when:** checking a current scaffold, paper library or reader projection leaves the working tree unchanged; an out-of-date output is reported with its owner and rebuild command. The generated `_quarto.yml` remains generator-owned.

### D07. Distinguish semantic drift from harmless byte drift

**P2 · Strengthen.** Exact hashes remain essential for frozen evidence. Current projections need both byte identity and an explanation of meaningful changes: added owners, altered claim scope, changed sources, different evidence ceiling or a formatting-only edit. Build semantic diff summaries from existing structured records.

**Done when:** reviewers can tell why a digest changed and which acceptance boundary must be rechecked. Semantic summaries do not replace exact hashes where custody requires them, and formatting cannot conceal a meaning change.

### D08. Define retention and cleanup by lifecycle

**P3 · Strengthen.** Preserve source/evidence/release bytes with consumers; keep diagnostics, caches and temporary renders under ignored output; remove them only after the active review no longer needs them. Document disk expectations and safe cleanup scope. The pre-existing untracked P2 attempt needs owner triage, not automatic deletion or admission.

**Done when:** users can reclaim generated space without deleting personal data, frozen results or unopened tasks, and every retained tracked artifact has a durable consumer. Never treat `.gitignore` as a security or privacy guarantee.

## E. Executable architecture and runtime joins

Primary owners: [Integrated Reference Architecture](../chapters/integrated-reference-architecture.qmd), [P5-U1 demonstrator](../scripts/run_p5_u1_governed_repository_change.py), [natural stateful-service campaign](../experiments/governed_operations_argument_exit/preregistration.json), and the relevant authority, context, memory and operations chapters. These items strengthen the existing slices; they do not call for a new framework from scratch.

### E01. Expose the smallest complete executable stack

**P2 · Strengthen.** Present one compact path through intent, authority, canonical state, planning/execution, independent observation, evaluation and residual/rollback handling. Reuse P5-U1 and the stateful-service reference. Show a complete successful run and a denied run, including commands and implementation limits. Keep optional specialist layers out of the first run unless the task actually requires them.

**Done when:** a new implementer can run that path in a disposable workspace and explain every authority and evidence handoff. The result is described at its retrospective/authored/local scope rather than as deployed ASI or demonstrated natural usefulness. Depends on portable setup in B08/D05.

### E02. Publish a concrete trusted-input inventory

**P2 · Evidence gap.** List which assertions the executable slice receives as trusted declarations: grant authenticity, affected-target identity, observer independence, state/effect inventory completeness, evaluator competence, clock behavior and residual ownership. Mark each as enforced, observed, assumed or unresolved, using the existing trace and proof dossiers.

**Done when:** every load-bearing acceptance premise has a named source and consumer, and removing or falsifying an observed premise produces the expected denial. A Boolean field cannot be described as externally established merely because it is required.

### E03. Bind authorization to the actual effect boundary

**P2 · Evidence gap.** Test that operation, target, principal, scope, ceiling and epoch still match immediately before the actual service/OS effect. Include changed aliases, stale approval, delegated authority and a grant revoked after preparation. Use the existing authority-effect consumer as the specification and an independently observable local service as the execution surface.

**Done when:** a prepared action cannot execute after its live grant becomes ineligible, and authorized effects can be joined to the exact approved contract. Denial must preserve the declared state. This is a scoped runtime result, not complete security assurance.

### E04. Define temporal and distributed revocation semantics

**P2 · Evidence gap.** Specify expiry clocks, stale replicas, propagation bounds and the fail-closed/fallback policy when freshness cannot be established. Distinguish a recorded revocation from its enforcement at every declared consumer. Model concurrent dispatch and revocation rather than only sequential finite events.

**Done when:** a controlled race/partition test has a predeclared acceptable outcome and deadline, stale authority cannot silently regain eligibility, and residual consumers outside the bound remain named. Avoid pretending a local timestamp establishes a global order.

### E05. Measure effects independently of self-reported receipts

**P2 · Evidence gap.** Separate the executor's receipt from an observer's measurement of the declared target state. Challenge forged success, missing side effects, delayed effects and an observer that shares the executor's mistaken inventory. Preserve disagreement instead of choosing the reassuring record.

**Done when:** a forged successful receipt fails against observed state, an actual successful effect survives observation, and unknown or unobserved effects remain unresolved. Independence is described by dependencies and access, not just by a script name. Related to C04 and G06.

### E06. Make retry and idempotency behavior explicit

**P2 · Evidence gap.** Bind work identity, intent identity and effect identity so a timeout or lost receipt cannot create a duplicate write or spend. Test crash-before-effect, crash-after-effect-before-receipt, duplicate delivery and compensation retry. Reuse the conventional transactional baseline as a serious comparator.

**Done when:** retries preserve the declared effect cardinality or produce a precise uncertainty/residual disposition; conflicting identities fail; compensation cannot manufacture a clean rollback claim. Keep irreversibility visible where an effect cannot be undone.

### E07. Audit full continuation state in a real implementation

**P2 · Evidence gap.** Move beyond authored finite checkpoint records for one actual training, context or service continuation. Inventory model, optimizer, scheduler, RNG, sampler, caches, pending operations and external state that can affect continuation. Test resumed behavior against an uninterrupted run under declared determinism tolerances.

**Done when:** deliberately omitting a causal state surface changes the independently measured continuation and is detected; a complete declared snapshot meets its bounded replay criterion. The state inventory remains scoped to the actual framework and environment, not all possible systems.

### E08. Separate rollback, compensation and lost-world recovery

**P2 · Strengthen/evidence gap.** Give each effect a restoration class: exact local restoration, compensation, containment, externally retained descendant or unrecoverable change. Track these separately in outcomes and cost. The reflexive-system chapter's warning that model rollback does not restore an altered institution should become an executable accounting distinction where possible.

**Done when:** a local byte rollback cannot erase a retained credential, external copy, delivered message or lost counterfactual from the terminal record. Successful recovery claims name exactly what was restored and what remained owned residual.

### E09. Test joins through faults, not only healthy services

**P2 · Evidence gap.** Extend existing fault work with declared crash points, partitions, contradictory writes, stale read models, dropped receipts and unavailable evaluators. State which component owns the decision at each point and how it preserves the authority ceiling during uncertainty. Tie each fault to a specific claimed benefit of the architecture.

**Done when:** all declared fault paths reach a bounded terminal or explicit unresolved disposition, while unaffected work retains an eligible route. Fault injection actually changes the execution surface rather than just a flag in a record. Preserve the matched baseline's normal reliability mechanisms.

### E10. Make safe degradation useful and measurable

**P2 · Evidence gap.** Test whether narrowing authority, abstaining, selecting fallback or escalating protects the declared invariant while still achieving useful work where possible. Distinguish a system that refuses everything from one that recovers useful eligible service. Include false denials and escalation burden alongside unsafe accepts.

**Done when:** the chosen policy's coverage, accepted useful work, false-denial cost and residuals are reported under a fixed workload and quality threshold. Do not infer safety from zero unsafe releases when useful releases are also zero.

### E11. Exercise one real adaptive commit without self-ratification

**P2 · Evidence gap.** Connect experience, a proposed lesson, placement choice, realization, qualification, authority and descendant retirement in one bounded adaptive path. Keep the proposer from controlling its sole evaluator or promoter. Compare a simple non-adaptive route, external memory and a more durable intervention where the declared task justifies it.

**Done when:** a bad lesson is rejected or retired, a qualifying lesson has independently measured bounded benefit, and revocation reaches the declared realization/descendants or records residuals. This may require a new prospective experiment; do not retrofit it into an already frozen campaign.

## F. Formal methods and proof adequacy

Primary owners: [proof adequacy review](proof_adequacy_review.md), [outline proof targets](book_outline.md), [proof manifest](../proofs/proof_manifest.json), [Lean source](../lean/AsiStackProofs/) and semantic consumer validators.

### F01. Audit transitive proof trust, including native evaluation

**P2 · Confirmed audit gap.** A source scan found 382 lines containing `native_decide` and no `#print axioms` commands. A probe of `complete_authored_run_accepts_bounded_handoff_without_authority` reports a generated native-evaluation axiom dependency. This does not invalidate the result, but it makes “no explicit axiom declarations” an incomplete trust description. Audit load-bearing theorem dependencies and classify standard logical assumptions, incomplete proofs, custom assumptions and native-evaluation dependencies. [Lean's proof-validation reference](https://lean-lang.org/doc/reference/latest/ValidatingProofs/).

**Done when:** the trusted computing base of important theorems is visible under the pinned toolchain, `sorryAx` cannot be silently accepted, and native evaluation is described accurately. Prefer kernel-checkable alternatives for central statements where feasible; do not require removing native evaluation indiscriminately.

### F02. Connect theorem premises to runtime enforcement

**P2 · Evidence gap.** For each load-bearing theorem, attach a compact mapping from formal assumptions to enforcement, observation, trusted declaration and residual. Reuse the existing proof-model dossiers. Start with authority/effect, claim-state transition and record/reality joins, rather than all 3,153 declarations.

**Done when:** an implementer can name the runtime check corresponding to each important premise and explain any abstraction gap. A theorem over an asserted complete inventory cannot be described as discovering complete effects. Related to E02.

### F03. Require reachable positive witnesses alongside rejection

**P2 · Strengthen.** Many models already include witnesses and countermodels. Make that discipline explicit for the selected contribution contracts: a nontrivial accepted run, a rejected run and a relevant restored/terminal state. Check that the predicates are satisfiable under the intended assumptions.

**Done when:** the model cannot be judged successful solely because it rejects everything or because contradictory premises make a theorem vacuous. Retained witnesses are executable by the independent consumer and preserve the same identity/invariant vocabulary.

### F04. Formalize composition where component proofs stop

**P2 · Evidence gap.** Choose a small number of joins: shared authority epoch, handoff identity, effect/receipt reconciliation, residual conservation and child invalidation. Prove how component guarantees combine under explicit assumptions. Include counterexamples demonstrating why a missing join matters.

**Done when:** an arbitrary accepted composition preserves the stated scoped invariant, and a deliberately broken join has a reachable countermodel or rejecting consumer. The claim stays within the modeled services/events and does not imply every stack component composes safely.

### F05. Add timing and concurrency only for a real consumer

**P2 · Conditional on E04/E09.** Current sequential finite models cannot establish a distributed deadline or race behavior without further assumptions. Extend a selected model with ordering, clocks, stale replicas or interleavings only when an actual runtime consumer needs them. Explicitly state fairness and scheduling assumptions for liveness.

**Done when:** the proof's assumptions match the tested execution model and the consumer rejects an out-of-bound schedule. Do not build a universal distributed semantics before a concrete boundary and workload exist.

### F06. Verify implementation refinement rather than parallel resemblance

**P2 · Evidence gap.** A Python simulation and a Lean model may look similar while disagreeing on an edge case. Define the encoding, transition relation and observed state mapping for one consumer. Compare all small states where feasible and generated longer runs where appropriate; keep the semantic oracle separate.

**Done when:** every tested runtime transition corresponds to an allowed modeled transition, invalid transitions preserve the intended state, and encoding/decoding losses are explicit. Test the adapter's behavior, not merely that two matching fixture files have the same digest.

### F07. Route planned targets by usefulness, not completion percentage

**P2 · Strengthen.** Fourteen targets are planned across reflexive systems, cognitive-method qualification, work-surface transitions, learning-compute topology and adjudicated persistence. Some explicitly need executable fixtures before formalization. Prioritize a target when it closes a load-bearing ambiguity or protects a near-term consumer.

**Done when:** each selected target has an exact statement, assumptions, witness/countermodel, consumer and research role; unused targets stay planned or are consciously retired. A higher implemented percentage is not sufficient justification for proof work.

### F08. Present adequacy and depth separately

**P2 · Strengthen.** The current depth snapshot has 1,978 derived/decomposed, 447 direct/projection and 728 unknown/mixed declarations. Preserve those as heuristic proof-shape classifications. Present semantic adequacy, abstraction limits and runtime connection separately, ideally for the contribution-level proof envelope.

**Done when:** a reader can distinguish compiled, deeply derived, adequately modeled and implemented/refined results without interpreting counts as a safety score. Review unknown/mixed load-bearing targets first; do not mechanically downgrade every unclassified declaration.

### F09. Keep formal obligations readable to non-Lean implementers

**P3 · Strengthen.** Beside selected theorem references, provide plain-language preconditions, postconditions, a small accepted trace and a falsifying example. Link to exact source declarations and consumers. Consolidate this into existing chapter/dossier surfaces rather than generate a second proof encyclopedia.

**Done when:** an engineer can implement and challenge the contract without trusting a theorem name or reading thousands of declarations, while the informal explanation faithfully matches the formal statement.

## G. Claims and evidence

Primary owners: [Appendix C](../appendices/C_claim_evidence_matrix.qmd), [claim decisions](../claim_decisions/), [claim identity graph](../evidence_quality/claim_identity_graph.json), [evidence transitions](../evidence_transitions/) and [three defended contributions](three_defended_contributions.md).

### G01. Make the exact scope of each defended result easy to find

**P2 · Strengthen.** Provide a short contribution-level evidence synopsis: exact claim slice, strongest accepted evidence, setting, comparator, limitations and remaining discriminator. Link the existing atoms and transitions. Keep all chapter cores at their actual states while showing that some bounded mechanisms have stronger evidence.

**Done when:** a reader can answer both “what is demonstrated here?” and “what remains an argument?” without conflating a component atom, proxy or chapter core. No aggregate promotion score is created.

### G02. Separate normative obligations from empirical propositions

**P2 · Strengthen.** Many core claims specify what a governed system should preserve; others hypothesize useful efficiency or improved control. Identify the kind of proposition and the evidence capable of challenging it. Normative defensibility, schema coherence, feasibility and measured benefit are distinct questions.

**Done when:** a finite implementation result is not presented as proof of legitimacy, and an institutional recommendation is not presented as a measured performance result. The distinction fits existing claim-kind and atom machinery rather than introducing a competing state ladder.

### G03. Make narrowing, refutation and inconclusive outcomes usable

**P2 · Strengthen.** Preserve the existing negative-result discipline but make the terminal decision readable: which hypothesis failed, which instrument was inadequate, which scope narrowed, what survived and what observation could reopen the case. Tie rehabilitation to prospectively justified changes rather than optimism.

**Done when:** the same failed campaign cannot quietly reappear as positive architecture evidence, while a competent narrow negative does not overgeneralize into refuting unrelated mechanisms. Changes cite the governing transition.

### G04. Explain direct, subclaim and proxy relations with examples

**P2 · Strengthen.** The status resolves 115 accepted transitions into these relation types. Use three concrete existing cases to show what each licenses and forbids. State the denominator and filter behind every public count; the status counter of 14 upward transitions and other surfaces counting 25 non-core/direct relations need a documented definition reconciliation rather than a casual count replacement.

**Done when:** a reader can trace a proxy result without treating it as parent support, and apparently different counters are either explicitly different metrics or corrected through their owner. Avoid summing heterogeneous relations into confidence.

### G05. Define evidence freshness by claim dependency

**P2 · Strengthen.** A result can remain authentic history while becoming inapplicable to a changed consumer, model, source, policy or environment. Mark what changes invalidate current applicability and what remains valid at the old scope. Reuse artifact and consumer identities rather than a universal expiration date.

**Done when:** a dependency change makes the affected current inference ineligible without rewriting historical evidence, and requalification names the exact changed dependency. Source freshness and package age alone do not determine truth.

### G06. Represent observer and evaluator dependence concretely

**P2 · Evidence gap.** Record shared models, prompts, code, data, sources, outcome visibility and control of the scorer. Distinguish independent implementation, independent observation, blind adjudication and independent institutions. Do not collapse them into one Boolean badge.

**Done when:** a load-bearing result exposes its important dependence channels and its maximum inference, and an independence violation can block the declared inference. Related to C04/E05; no new external-human publication gate is implied.

### G07. Preserve full attempt and selection denominators

**P2 · Strengthen.** Make unsuccessful proposals, aborted attempts, excluded tasks, invalid outputs, repairs, retries and selected winners visible in the result's own scope. Preserve the distinction between dev exploration and protected confirmation. Attach costs to the same attempt identities.

**Done when:** a reported success rate can be recomputed from retained attempt records and exclusion rules, and a selected-best run is not presented as typical performance. Traces remain public-safe and do not reveal unopened protected task content.

### G08. Handle reviewer disagreement without manufacturing certainty

**P2 · Strengthen.** Use the current review/claim machinery to preserve dissent, alternative scope judgments, missing evidence and adjudicator dependencies. A fluent synthesis should not erase unresolved disagreement. Make reviewer authority and expertise relevant to the claim type.

**Done when:** a challenge can remain attached to an accepted narrow result, the disposition names the owner and rationale, and future evidence has a clear route to revise it. External postpublication review can contribute through this route when available.

## H. Empirical research

Primary owners: [competence standard](claim_bearing_experiment_competence_standard.md), [measurement foundation](research_measurement_and_reproduction_foundation.md), [active roadmap](post_v2_3_maintenance_transfer_and_publication_roadmap.md), [P5 campaign](../experiments/governed_operations_argument_exit/preregistration.json) and the frozen C2-EL/P2 records. These recommendations do not amend their frozen designs by themselves.

### H01. Execute the next eligible natural task under the existing admission rules

**P2 · Evidence gap and active frontier.** The P5 natural campaign has 15 development and 40 held-out slots, but zero admitted natural tasks at review time. Use the existing external-candidate admission process when an independently necessary eligible task arises before solution investigation. Keep redaction, allocation, custody and requalification intact.

**Done when:** an actual eligible task has a prospective admission receipt and, after required requalification, a terminal outcome under the existing five-arm design. Do not invent natural tasks, reuse known retrospective solutions, borrow sealed P2 tasks or open held-out content to fill a quota.

### H02. Preserve strong conventional baselines

**P2 · Strengthen.** The prospective campaign already includes competent transactional and simple-governance alternatives. Give them their declared retries, backups, idempotency, rollout/rollback and tuning opportunity. Keep the retrospective three-route P5-U1 demonstration separate from the prospective five-arm campaign.

**Done when:** any observed advantage survives comparison with the actual competent baseline at matched opportunity, and baseline weakness is not mistaken for an architectural contribution. If the baseline contract needs a substantive change, use a lawful prospective amendment before protected opening.

### H03. Complete the active C2-EL discriminator before creating another flagship

**P2 · Active frontier.** C2-EL is already a frozen claim-state exit-ladder attempt. Preserve its requirement for a qualifying naturally arising proposal and its direct/record-only/governed contrast, fault paths, outcomes and one-case ceiling. Treat an inadequate instrument as a terminal instrument result when the rules require it.

**Done when:** the current attempt reaches its governed admission and terminal decision or records its actual blocker. It is not repeatedly replaced by a more attractive new proposal after disappointing outcomes. This recommendation neither admits a task nor changes support.

### H04. Resolve P2's resource prerequisite before execution

**P2 · Confirmed blocker.** The active P2 record is resource-blocked and has a defined capacity/Docker preflight. Restore the required environment through separately authorized provisioning, then issue a new immutable preflight under the existing process. Do not infer current capacity from an old receipt or a new unreviewed directory.

**Done when:** exact current storage and runtime measurements satisfy the declared gate and the owner accepts the receipt before any pull or protected materialization. No deletion of unrelated user data or unapproved spending is implied by this proposal.

### H05. Freeze sensitivity, sample structure and uncertainty

**P2 · Strengthen.** For a new or lawfully amendable campaign, identify the minimum effect of interest, task-family structure, repeated measures, analysis unit and missing-data treatment before outcomes. Report uncertainty consistent with correlated tasks, shared models and selection. A seed count is not automatically an independent population sample.

**Done when:** the analysis can distinguish informative absence of benefit from inadequate sensitivity, and its conclusions retain the actual sample/family scope. Do not revise the current protected design post-outcome to obtain a preferred conclusion.

### H06. Put a finite budget on competence rescue

**P2 · Strengthen.** The competence standard correctly rejects weak implementations as evidence against a broad idea. Add or enforce prospective limits on repairs, allowed tuning, alternative implementations, instrument rescue and terminal stopping. Distinguish a legitimate new hypothesis from reopening the same frozen test indefinitely.

**Done when:** a campaign can terminate as negative, narrow, implementation-specific or inconclusive under declared rules, rather than remain unfalsifiable because a better implementation might always exist. Positive and negative claims receive symmetric scrutiny.

### H07. Isolate the mechanism that earns the claimed benefit

**P2 · Strengthen.** Use declared ablations to separate typed authority, additional logging, independent observation, rollback/compensation, evaluator qualification and extra compute. Match the baseline's ordinary reliability engineering. Ask whether the benefit comes from the proposed join or from simply doing more work.

**Done when:** an accepted advantage has a discriminating mechanism comparison and a surviving alternative-explanation analysis. Ablations that erase basic competence cannot fairly demonstrate the full architecture's superiority. Preserve frozen ablation rules.

### H08. Measure total lifecycle cost and useful coverage together

**P2 · Evidence gap.** Include model/tool usage, evaluation, retries, failed attempts, operator intervention, storage, incident handling, fallback and maintenance attributable to the task. Preserve costs as a vector when a scalar conversion would hide tradeoffs. Use accepted useful work at fixed quality as the denominator.

**Done when:** direct and governed routes have comparable total-cost accounting, human step proxies are labeled as proxies, and latency/coverage gains cannot hide quality or authority failures. Report tails and worst relevant failures where the sample permits; do not infer broad economics from the synthetic route illustration.

### H09. Test transfer only after a bounded result survives

**P2 · Conditional on an informative first result.** Select a changed task family, model, implementation or environment that challenges the mechanism. Declare which invariants and outcomes should transport and which are requalified. An independent implementation or external reproduction is especially informative when available after publication.

**Done when:** transfer uses new eligible observations with explicit compatibility assumptions and reports failures, costs and scope limits. Running the same fixture elsewhere is portability evidence, not necessarily task or institutional transfer.

### H10. Define narrowing and sunset conditions for costly ideas

**P2 · Strengthen.** For each defended empirical slice, specify what result would justify simplifying the mechanism, replacing it with a conventional alternative, retaining it only for high-risk contexts or retiring the claim. Include opportunity cost and the regimes where governance rent outweighs benefit.

**Done when:** the program has an honest terminal choice after a competent discriminating result, including an architecture that is useful only in a smaller regime. A result need not support every chapter for the research to be worthwhile.

## I. Contributions and prior art

Primary owners: [three defended contributions](three_defended_contributions.md), [prior-art positioning](defended_contribution_prior_art_positioning.md), [novelty ledger](contribution_novelty_ledger.md) and [contribution focus contract](../products/contribution_focus_contract.json).

### I01. Lead with the three defended contributions everywhere

**P2 · Strengthen.** The program already limits flagship claims to governed-cognition contracts, public claim-state discipline, and record/reality reconciliation with residual honesty. Make those the short entry explanation, research synopsis and principal evaluation structure. Present the 89 chapters as owners supporting that program, not 89 independent discoveries.

**Done when:** the introduction, current product descriptions and contribution summary agree on the portfolio and its evidence ceilings. Older five-track material remains dated subordinate history rather than a competing current flagship list.

### I02. Show the conventional alternative before claiming distinctiveness

**P2 · Strengthen.** For each contribution, compare a competent ordinary architecture: capability security and transactional workflows; provenance/change control and scientific preregistration; observability, incident response and compensation. Identify the precise additional relation or consumer the ASI Stack contributes. Existing prior-art positioning is a starting point, not an absence-of-prior-art certificate.

**Done when:** a technically informed critic can implement the closest alternative and identify what the proposed mechanism adds. The novelty claim narrows if an established mechanism already supplies the same behavior at lower burden.

### I03. Separate architectural synthesis from novel mechanism claims

**P2 · Strengthen.** Integration across disciplines can be valuable even when individual elements are familiar. Identify whether each defended result is a new mechanism, a new composition, a public evidence process or an implementation/evaluation result. Cite the relevant antecedents and articulate the delta without dismissing them.

**Done when:** novelty language matches the demonstrated contribution type, and synthesis is defended by useful joins rather than a new name for an existing pattern. Publication of an author manuscript does not independently establish novelty.

### I04. Perform claim-directed literature refreshes

**P2 · Strengthen.** Refresh the nearest comparator when an experiment is about to freeze, an evidence claim changes or an important new result challenges a load-bearing assumption. Write a small synthesis of methods, actual results, limitations and relevance to the chosen claim. Prefer this to adding loosely related sources to every chapter.

**Done when:** the selected baseline remains competent for the declared setting, reviewed passages support the comparison, and unread material stays a source-review task. Route additions through the existing intake/triage machinery; the technical references in this proposal are planning references, not newly ingested book evidence.

### I05. State a fair case against the stack thesis

**P2 · Strengthen.** Give the strongest alternative explanation: a well-engineered monolith or conventional orchestrator may provide the same accountability, and additional boundaries may increase latency, operator burden and correlated failure. Explain which workload properties would favor each design and which observation would change the author's view.

**Done when:** the criticism survives beyond a perfunctory objection paragraph and constrains the experiment or implementation choice. A competent alternative is allowed to win without being redescribed as secretly belonging to the proposed stack.

## J. Technical manuscript

Primary owners: [book outline](book_outline.md), [canonical manifest](../book_structure.json), [technical chapters](../chapters/), [chapter substance contract](../evidence_quality/chapter_substance_contract.json) and current editorial migration owners.

### J01. Give every owner a concise distinct job

**P2 · Strengthen.** For each chapter, state the decision or failure class it owns, its inputs, outputs, boundary and nearest overlapping owner. Use the outline's chapter jobs and existing substance contract. Resolve confusing overlaps in prose before proposing a structural merge.

**Done when:** readers can explain why adjacent chapters are separate and where a new source or bug belongs. A source influx does not automatically create a chapter; a genuine new responsibility can still justify one under the established admission contract.

### J02. Put the concrete problem before the record vocabulary

**P2 · Strengthen.** Start an owner with a specific failure and explain the invariant it violates. Then introduce the record that makes the failure addressable. Move comprehensive field inventories behind a readable mechanism explanation or into reference subsections.

**Done when:** a reader understands why the contract exists before encountering its long schema, and every field has a role in the mechanism or a clearly named future obligation. Concision must preserve the evidence boundary.

### J03. Separate conceptual explanation from implementation inventory

**P2 · Strengthen.** Resource Economics, Integrated Reference Architecture and Artifact Graphs are especially large technical owners. Give them a short conceptual path, then clearly labeled deeper implementation/evidence subsections. Preserve stable anchors and public custody. The reader edition can summarize rather than reproduce the entire technical inventory.

**Done when:** someone can follow the chapter's argument without reading every fixture, historical reconciliation and implementation detail, while a researcher can still reach those exact records. This is not blanket deletion of useful reference material.

### J04. Consolidate recurring noninheritance explanations

**P2 · Strengthen.** Authority, evidence, implementation and legitimacy repeatedly fail to inherit from one another. Keep concise local caveats where meaning requires them, but teach the common rule once and cross-reference it. Spend additional prose on the chapter-specific counterexample and mechanism.

**Done when:** removing repeated boilerplate does not remove the only caveat near an important claim, and adjacent chapters sound distinct rather than like replacements of nouns in the same template. Use semantic review in addition to repeated-phrase detection.

### J05. Stabilize terminology and distinguish overloaded names

**P2 · Strengthen.** Reconcile contract, lease, receipt, qualification, assurance, authority, observation, evidence, residual, rollback and compensation across owners. Name whether a layer is a logical responsibility, runtime service, artifact interface or institutional role. Keep specialized author terms tied to ordinary concepts.

**Done when:** the same term does not silently switch meaning between chapters, and the glossary directs readers to the canonical owner. A distinctive name is retained where it identifies a substantive mechanism rather than creates novelty by vocabulary.

### J06. Use testable chapter summaries and handoffs

**P3 · Strengthen.** End with what was argued or established, which assumptions remain and what the next owner must preserve. Replace self-referential “this chapter explained” prose with the actual conclusion. Link a decisive test or current artifact where appropriate.

**Done when:** a reader can state the owner contract and evidence ceiling from the summary, and the handoff names the actual adjacent responsibility without promising unimplemented behavior. Update adjacency through the manifest workflow.

### J07. Keep minimum implementation and mature target clearly different

**P2 · Strengthen.** The smallest honest artifact may be a finite guard, a local service or a qualified experimental instrument. The mature target may require independent institutions, external effects and transfer. Say exactly which obligations bridge those stages and which have been fulfilled.

**Done when:** the minimum is runnable or has a concrete blocked dependency, and the mature target cannot be mistaken for a current result. Avoid vague aspirational feature lists and mechanically inserting a disclaimer without clarifying the missing mechanism.

### J08. Consolidate structure only through semantic and URL custody

**P3 · Conditional.** The reader already compresses the 89 technical owners into 26 narrative units. Further technical merges should occur only when responsibilities and invariants genuinely duplicate, or navigation cannot explain their difference. Preserve source assignments, claim identities, proof/test hooks, redirects and history through the existing consolidation process.

**Done when:** a merge reduces reader confusion or maintenance cost without losing a distinct boundary or breaking public lineage. Do not set a target chapter count merely to make the project look smaller.

## K. Human Reader and interface

Primary owners: [26-unit outline](human_reader_26_unit_outline.md), [current reader](../editions/reader_manuscript/current/), [reader builder](../scripts/build_human_reader_current.py), [reading-mode controls](../assets/reading-mode.html), [styles](../assets/styles.scss) and [browser validator](../scripts/validate_live_human_view_browser.js).

### K01. Review narrative completeness rather than minimum word counts

**P2 · Strengthen.** Six reader units are within ten words of their minimum target, and eight within twenty-five. That is not proof of padding or weak prose, but it makes the metric's incentives worth reviewing. Assess whether each unit develops the mechanism, alternative, example, failure and conclusion naturally. Treat length as a pacing constraint, not a completion certificate.

**Done when:** author review identifies substantive gaps or unnecessary passages independent of word count. If a length contract should change, amend its owner deliberately; do not silently disable it or add filler. Author approval remains separate from target length reached.

### K02. Give the running example several contrasting outcomes

**P2 · Strengthen.** The repository-change story is a useful spine. Add, where it teaches a distinct lesson, a successful low-risk direct route, a necessary denial, incomplete compensation, observer disagreement and a governance-cost case. Distinguish illustrative examples from observed experiments.

**Done when:** the example explains why a boundary helps and when it costs too much, rather than always rewarding the same prescribed architecture. Labels keep hypothetical teaching cases separate from P5-U1's actual retrospective result.

### K03. Offer short, intermediate and deep reading routes

**P3 · Strengthen.** Keep the existing quickstart, then identify a coherent route through the three contributions and the full 26-unit narrative. Offer practitioner and research paths through current technical owners. Derive links from the existing route map so paths survive order changes.

**Done when:** each route has a clear audience, time/length expectation expressed conservatively, prerequisites and current evidence boundary. It helps readers choose depth without inventing another independent book source.

### K04. Add selective teaching diagrams to the reader

**P2 · Strengthen.** Twenty-five reader units have no Mermaid block in source; other visual forms may still exist. Prioritize diagrams for distinctions that prose makes costly: proposal/authorization, causal intervention/observed label, canonical state/projection, rollback/compensation and the adaptive commit boundary. Adapt the technical mechanism rather than copy its largest diagram.

**Done when:** each new figure has one teaching purpose, a readable mobile treatment and a prose explanation of its limits. Understanding improves without implying that an unimplemented system has been built.

### K05. Test reflow and enlarged text beyond one phone size

**P2 · Strengthen.** Add 320-pixel and enlarged-text checks to representative current reader and technical pages, including long tables, figures, edition controls and headings. W3C's reflow guidance uses a 320 CSS-pixel width for ordinary vertically scrolling content, with appropriate exceptions for genuinely two-dimensional material. [Primary guidance](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html).

**Done when:** prose and controls remain usable without accidental page-wide horizontal scrolling or hidden information. Necessary diagrams/tables have deliberate local scrolling or alternative explanations. Passing this check alone is not WCAG certification.

### K06. Bring keyboard and assistive-technology evidence to the current edition

**P2 · Strengthen.** Existing accessibility/keyboard records primarily reference frozen reader artifacts such as v1.0. Keep those authentic, but exercise the current 26-unit route separately. Test skip links, focus order, edition switches, search, chapter navigation, hidden scaffold content and sticky-control obstruction.

**Done when:** the current artifact has an accurate dated keyboard result and any actual assistive-technology inspection is labeled separately from DOM/browser automation. Do not transfer old artifact approval to new bytes or claim screen-reader review without performing it.

### K07. Make complex diagrams understandable without their pixels

**P2 · Strengthen.** Provide a short identifying alternative and a longer explanation of the important relationships, sequence or values for load-bearing diagrams. Keep descriptions adjacent or clearly linked. A label such as “architecture diagram” is insufficient when the figure teaches the mechanism. [W3C complex-image guidance](https://www.w3.org/WAI/tutorials/images/complex/).

**Done when:** a reader using text alone can recover the figure's essential teaching point and limitation. Describe the actual figure rather than duplicate generic caption text. Pair this work with M01 to avoid inconsistent explanations.

### K08. Verify edition routes under degraded delivery

**P3 · Strengthen.** The technical control fetches the route map and falls back to the reader index on failure. Test slow/missing route maps, disabled storage, direct deep links and browser back/forward navigation. Confirm that the selected mode and evidence caveats remain coherent when JavaScript or fetching is unavailable.

**Done when:** users retain a working reading/navigation path, no stale mapping takes them to an unrelated unit, and URL state is consistent with the visible mode. This improves graceful reading rather than adding another application framework.

### K09. Improve finding and revisiting a concept

**P3 · Strengthen.** Add glossary backlinks and related-owner links where a reader actually loses the argument. Improve search labels so historical, technical, reader and paper results are distinguishable. Preserve accessible descriptive links and stable anchors; avoid automatically adding every possible related link.

**Done when:** representative tasks such as finding revocation, returning to a running example, or comparing rollback and compensation succeed through current routes. The navigation helps comprehension without overwhelming the page.

## L. Sources and paper library

Primary owners: [source inventory](../sources/source_inventory.json), [source notes](../sources/source_notes/), [source readiness](source_readiness_report.md), [paper manifest](../papers/paper_library.json), [source appendices](../appendices/G_corben_source_corpus.qmd) and existing ingestion records.

### L01. Normalize bibliographic categories without flattening evidence roles

**P3 · Strengthen.** Source-type strings have many overlapping forms. Define a small canonical category/role vocabulary for filtering and routing, while preserving original venue/type descriptions. Do not equate peer-reviewed findings, standards, policy documents, software docs, author proposals and derived syntheses.

**Done when:** grouping works consistently and the stored original attribution remains recoverable. Missing metadata is filled only from directly verified sources, not guessed from a title or URL.

### L02. Deepen passage-to-claim grounding where it matters most

**P2 · Strengthen.** Prioritize the closest comparators and consequential claims. State whether a note reviewed an abstract, selected sections, full text, code or reproduced results. Attach passages to the supported proposition and explain where the inference stops. Quantity of assigned sources should not substitute for this.

**Done when:** a researcher can verify a pivotal attribution against a permitted primary source and distinguish reviewed text from a review task. Preserve private/raw-source boundaries and do not publish restricted source text merely to improve traceability.

### L03. Govern revisions, versions and broken source links

**P2 · Strengthen.** Track meaningful source revisions, corrections, retractions, moved documentation and superseded standards against their dependent claims. Keep canonical IDs stable; distinguish original publication and reviewed version. Use DOI/official identifiers where appropriate, with a lawful access route.

**Done when:** a relevant source change triggers the right current review without rewriting prior evidence, and a broken URL is not mistaken for proof that the source never existed. Date or link checks do not certify the underlying claim.

### L04. Keep paper-library discovery and evidence boundaries consistent

**P2 · Confirmed presentation gap/strengthen.** Describe 53 earlier original manuscripts plus six derived syntheses, 59 total, consistently across current entry points. Let readers filter by original/derived, mechanism and technical owner where useful. Preserve exact downloads, manuscript collaborator credit, author rights statements and digest identity.

**Done when:** readers can identify what is an original source and what reorganizes existing material, reach its owner chapters, and understand that publication is not validation. Do not alter the exact manuscript bytes for cosmetic uniformity.

### L05. Make source reuse and variant relationships explicit

**P2 · Strengthen.** Reconcile variants, overlapping author families, revised papers and derived syntheses through their canonical relationships. Avoid counting multiple versions as independent corroboration. Keep contradictory versions visible where they affect the argument.

**Done when:** a claim's independent evidence sources can be identified without treating every source record as independent, and version-specific findings remain attached to the version reviewed. Source deduplication must preserve lineage, not silently delete it.

### L06. Check public-safe source selection before packaging

**P2 · Strengthen.** The existing ignore/publication policy is valuable but is not a complete boundary. Verify that selected public paper and site assets correspond to approved source identities and that an accidental link/copy cannot import local intake. Reuse existing paper/bundle consumers; B05 is a concrete required fix.

**Done when:** unapproved local source bytes cannot enter a public candidate through the supported build path, while approved exact author manuscripts remain byte-faithful. No new rights grant or raw-source publication is created by a validation result.

## M. Diagrams and derivative media

Primary owners: [visual coverage](../scripts/validate_visual_coverage.py), [visual edition](../visual_edition/), [repository video skill](../skills/asi-stack-manim-videos/SKILL.md) and the existing reader/major-release contracts. This section proposes priorities; it does not open a media-production or publication gate.

### M01. Give each diagram an explicit explanatory contract

**P2 · Strengthen.** Choose whether a figure explains an interface, state transition, evidence flow, causal relation, authority boundary or measured comparison. Remove decorative complexity that does not teach that object. Match arrow meaning, units and uncertainty to the prose; use consistent semantics across figures.

**Done when:** the reader can state the intended relation and a failure case, the caption identifies illustration versus observed result, and the text alternative agrees. Diagrams of proposed architecture stay visibly proposed.

### M02. Show denied paths and residuals as well as success

**P2 · Strengthen.** Architecture figures often make the happy path easy to see. Include one denial, stale-state, requalification, rollback limit or unresolved residual where it explains the mechanism. Avoid arrows that imply automatic promotion or permission propagation.

**Done when:** the figure reveals where the system stops and who owns the unresolved outcome. It does not need to display every failure in one crowded diagram.

### M03. Evaluate teaching value before scaling video production

**P3 · Conditional.** When visual-edition work is selected, choose contribution-level pilots or the hardest concepts, and use the existing authoring/review standards. Test whether the visual adds understanding beyond the reader prose. Preserve current chapter identity and ledger routing instead of producing one generic abstract per chapter merely for coverage.

**Done when:** a reviewed pilot has a specific teaching promise, accurate evidence ceiling and intelligible progression. Its result can justify further production; a render count alone cannot. Follow the actual visual-edition ownership and acceptance process.

### M04. Synchronize narrative, captions, diagrams and claim ceilings

**P2 when media is produced · Strengthen.** Require spoken wording, visible figures, captions and descriptive transcripts to convey the same scope. Especially preserve the difference among authored finite tests, observed natural outcomes and proposed mature systems. Review timing and mobile readability on the exact candidate.

**Done when:** a viewer cannot receive an exaggerated claim from a title, thumbnail, animation or caption even if the written chapter is careful. Acceptance is attached to the exact media identity, not a script or an earlier generation.

### M05. Keep derivative production proportional to the evidence frontier

**P3 · Conditional.** Ordinary work remains HTML-first. Reconcile current media status and chapter counts when its owner requires it, but do not regenerate EPUB, PDF, DOCX, audio or video solely to quiet a dormant release-only check. Open those workflows at their authorized content/acceptance gate.

**Done when:** an approved derivative has exact provenance, format-specific inspection, rights and release custody, and its production did not displace a higher-value active experiment without a deliberate decision. Existing frozen format receipts remain intact.

## N. Execution discipline and ongoing maintenance

Primary owners: [sole active roadmap](post_v2_3_maintenance_transfer_and_publication_roadmap.md), [machine status](../roadmap_records/post_v2_3_maintenance_transfer_and_publication_status.json), [repository map](repository_map.md), [completion and release owners](../release_records/) and the author/maintainer decision process.

### N01. Select a small coherent batch from this proposal

**P2 · Strengthen.** Keep the current work-in-progress limit and select repairs that share a root cause. One batch can restore CI/validation integrity; another can restore current admission/projections. Amend the existing owner when a choice changes priority. Do not activate this document as a second roadmap.

**Done when:** every selected item has an owner, dependencies and terminal condition, and unselected recommendations remain advisory. Completion does not require executing all 114 recommendations.

### N02. Track maintenance health without confusing it with evidence support

**P2 · Strengthen.** Surface current test/build/deployment identities, unresolved failures, stale projections and dependency deadlines in an existing health/status owner. Keep that operational state separate from claim support and experimental outcomes. Update it from actual execution rather than optimistic prose.

**Done when:** green operational health cannot promote a thesis, and a stale live deployment cannot be described as current because source counts are current locally. Avoid another manually maintained status file.

### N03. Measure the cost of the maintenance apparatus

**P2 · Strengthen.** Record check durations, repeated nested invocations, changed-file fan-out, render cost and maintainer intervention for representative edits. Use those measurements to simplify bottlenecks. The 3,238-line active-roadmap validator and large required-artifact registry are audit signals, not evidence that all their checks are unnecessary.

**Done when:** an ordinary prose/source edit has a predictable bounded workflow, full validation remains available, and simplification preserves the rejecting boundaries. Optimize measured burden rather than chasing the smallest script count.

### N04. Make public-current status an observed fact

**P1 before calling a publication current · Confirmed need.** Distinguish source-ready, locally rendered, tested-artifact-ready, deployed and remotely attested. Present the observed deployed commit and its date where readers can find them. Preserve root/latest/history channel distinctions.

**Done when:** the repository and site do not imply that an undeployed 89-chapter state is already live; remote attestation identifies the exact intended artifact, or the lag is honestly stated. This can be fixed through the existing status/product pipeline rather than by manually patching counts.

### N05. Give external feedback a scoped postpublication route

**P3 · Conditional.** Make it easy for a reader to report a claim challenge, source attribution issue, implementation defect or usability problem with a stable owner/anchor. Route feedback through existing intake, review and transition decisions. Seek independent replication or expert challenge when the relevant published artifact and authorization exist.

**Done when:** feedback can change the right owner without silently changing historical receipts, and actual external review/reproduction is credited precisely. This does not require contacting anyone now or imposing independent-human prepublication approval.

### N06. Keep authority and implementation choices explicit

**P2 · Strengthen.** Separate writing/proposal preparation from actions that deploy, open protected outcomes, spend, alter rights, contact third parties or change public platforms. Reversible local implementation can proceed within an authorized task, but downstream authority comes from the existing owner and user instruction, not a recommendation label.

**Done when:** execution packets name permitted actions and stopping conditions without adding needless confirmation to already authorized work. This proposal's existence cannot be used as authority for unrelated external mutations.

### N07. Preserve knowledge without producing a report for every session

**P3 · Strengthen.** Incorporate adopted decisions into canonical owners, retain exact evidence through their lifecycle, and keep transient diagnostics in ignored output. Maintain this single improvement proposal as the recommendation/decision aid until its consumer no longer needs it; do not create dated duplicates for routine updates.

**Done when:** new maintainers can find the decision and its rationale, historical artifacts retain provenance, and current planning has one execution authority. This document's durable role is proposal triage by Corben and maintainers, not machine claim adjudication.

### N08. Stop investing when a recommendation has no useful consumer

**P2 · Strengthen.** Apply the project's own artifact discipline to this list. Before adding a new field, proof, dashboard, diagram, report or framework, identify the decision it enables and why an existing owner cannot serve it. Prefer extending a working consumer over creating another completeness surface.

**Done when:** an improvement reduces a demonstrated ambiguity, failure or cost, or supports a specific discriminating experiment. Recommendations can be declined or retired with a reason; a long plan is not a mandate to build more machinery.

## November 2, 2026 missing-content review

### Scope, baseline, and interpretation

This review uses `6c89bb57d62c9c0ad186217c3cc8c8f837e9a927` as its
tracked baseline, after the fifteen-source integration. It examines the book
as a manuscript: what a reader can understand, reconstruct, question, and use.
The principal diagnosis is **broad coverage with uneven explanatory depth**.
The next substantial improvement should make the architecture easier to work
through, rather than simply expand the source inventory or add more named
layers.

The review inspected the 89-owner architecture/outline, the section structure
of all 26 current reader units, substantial selected reader arguments and
worked examples, selected technical mechanisms and evidence boundaries,
preface, glossary, quickstart, contribution summary, source audit, and current
editorial criteria. This is an assistant editorial assessment. It is **not**
a claim that every paragraph of the complete technical and reader editions,
every linked paper, or every proof was independently reread. No independent
reader-comprehension study was performed. Findings below identify their
actual inspected surface; a proposed addition should first be reconciled
with its technical owner to avoid duplicating an existing explanation.

The current metadata reports 89 technical owners, 26 reader units, 542 source
records, and 1,402 source/chapter assignments. The reader manifest reports
154,492 “visible words.” Finding 30 explains why that last number should be
treated as the **current source-count metric**, not an independently verified
count of displayed words. All units pass the existing range check under that
metric; this does not demonstrate pacing or completeness.

Several easy criticisms would be inaccurate:

- JEPA, H-Net, Platonic representation hypotheses, activation/personality
  steering, new memory architectures, test-time adaptation, and recent agent
  control work now have explanatory chapter homes. Their presence alone does
  not settle whether readers understand their relationships.
- Ordinary scripts, conventional orchestration, and narrower alternatives
  are treated as legitimate competitors. Three defended contributions and
  their bounded evidence are already explicit.
- The reference architecture already has named artifact fixtures, a denied
  path, local executed slices, and a long reader trace. The missing piece is
  a more usable reader-facing presentation, not the invention of a trace.
- Perception already has technical state-estimation mathematics. Assurance
  already has a stale-evidence/defeater example. Runtime already distinguishes
  attempts, effects, observations, recovery, and unresolved exposure.
- Human authority, institutional legitimacy, political conflict, physical
  constraints, open-weight release limits, and governance-plane outages are
  covered. More concrete treatment can be useful without calling them absent.
- All 89 chapter cores remaining at `argument` is not a manuscript defect
  that can be repaired by relabeling them. Completing the book does not
  require demonstrating ASI, reproducing every paper, or running new Docker,
  training, deployment, or scientific campaigns.

The findings use three editorial priorities. **First** means an especially
valuable next manuscript batch. **Next** means a substantive improvement
after the first batch. **Selective** means add it where it earns its space,
usually by replacing weaker material. These are not severity labels for
deployed software, new release gates, or another active roadmap. The finding
numbers are navigation labels, not additions to the A01–N08 catalog.

### Finding 1: Make the ASI horizon an explicit capability argument

**Priority: First. Existing criteria: I01, J02, J07.**

[Reader Unit 1](../editions/reader_manuscript/current/chapters/unit-01-asi-is-a-stack-not-a-model.qmd)
clearly says that ASI is the intended horizon, not an achieved result. It also
explains why cognition includes more than a model. What could be sharper is
the progression from a helpful assistant to a persistent, tool-using,
self-modifying system: which additional demands arise at each step, and which
demands apply just as well to ordinary automation?

Add a short capability-and-obligation progression: bounded answer generation;
multi-step action; persistent memory and goals; coordination across agents;
changes to the learner; and replacement of parts of the governing system.
For each, name the new failure relation and the chapter that addresses it.
Separate acquiring competence from controlling its use. Explain what this
book contributes to the ASI question and what remains an account of advanced
AI governance rather than a demonstrated path to superhuman competence.

**Completion test:** a reader can explain why the stack becomes relevant as
capability and consequence grow, without inferring that having its records or
interfaces produces superintelligence. Reuse the existing contribution
summary; do not introduce a fourth unsupported contribution.

### Finding 2: Supply a small prerequisite bridge

**Priority: First. Existing criteria: J02, J05, K01.**

The audience is technically curious, but later units use embeddings, latent
state, gradients, checkpoints, calibration, objectives, optimization, and
distribution shift at very different levels of explanation. The glossary
does not currently provide entries for several basic terms, including
embedding and gradient. This is a prerequisite problem, not a request for an
introductory ML textbook.

Add a compact optional primer or first-use bridge covering training versus
inference; weights versus temporary state; embeddings versus symbolic
records; objective versus optimizer; confidence versus calibration; and
prediction versus intervention. A single simple model, carried from an input
through an output and one update, would connect the vocabulary. Point to
deeper technical owners rather than repeating the primer everywhere.

**Completion test:** a reader can follow Units 11, 19, and 20 without having
to infer what changes during learning or where a latent representation lives.
Test the explanation with a reader who fits the stated audience; a glossary
entry count is only a discovery aid.

### Finding 3: Separate the logical architecture, deployment, and trust maps

**Priority: First. Existing criteria: J02, J07, M01.**

Unit 1's “Logical Layers, Not a Service Tax” already prevents the worst
interpretation that each chapter requires a microservice. Unit 26 also names
a minimal trusted kernel. Still, following many logical owners can leave a
reader unsure what actually runs together, what stores state, and what must
be trusted.

Provide three aligned views of the same small system: logical responsibilities;
a possible deployment with co-located modules; and the trust boundary, including
humans, credentials, operating system, providers, and observation channels.
Mark a model call, a durable store, a control decision, and an external effect
differently. Show which relationships are required by the proposal and which
placement choices are merely illustrative.

**Completion test:** a reader can sketch a coherent local implementation and
identify a common-mode failure shared by two apparently separate layers.
The diagrams must not imply that a particular deployment has been built or
qualified.

### Finding 4: Turn adoption tiers into practical migration recipes

**Priority: First. Existing criteria: I02, J07, K01.**

The reader already allows low-risk disposable work, ordinary workflows, and
larger governance arrangements. What remains less tangible is the transition
between those levels: what should a small team add first, what can remain a
plain function or file, and what observation would justify the next layer?

Give two or three short recipes. Start with an ordinary script plus tests;
add a restricted adapter when effects exceed the script's authority model;
add persistent claim/evidence relations only when reuse or disputed outcomes
make their absence costly. Include one case where the team stops at the
ordinary workflow because the additional machinery does not pay for itself.
Name the extra maintenance burden at each step.

**Completion test:** the reader can choose a starting configuration and a
trigger for expansion. This is a writing task, not a commitment to ship a
general-purpose ASI runtime.

### Finding 5: Expose the existing artifact spine as one inspectable reader example

**Priority: First. Existing criteria: J02, J06, J07, M01.**

[Integrated Reference Architecture](../chapters/integrated-reference-architecture.qmd#current-fixture-trace)
already carries stable IDs through intent, command, plan, context, route,
work order, audit, evidence, and no-promotion review. Unit 26 follows a
repository change through the system in substantial prose. Neither should
be replaced with another abstract inventory.

Adapt those existing materials into a compact packet-and-transition table:
the same request ID, current authority, selected state, output artifact,
observation, permitted claim, and unresolved residual at each step. Include
one ordinary success, one denial, and one unknown effect. Distinguish the
existing fixture/local observations from any newly invented teaching values.
Link each transition to its actual owner.

**Completion test:** a reader can trace one identifier across the cycle and
explain why a completed job can still leave an unresolved outcome. The table
should clarify existing evidence, not suggest a newly executed integrated run.

### Finding 6: Work through one observation-to-belief update

**Priority: First. Existing criteria: J02, K01, M01.**

[Perception](../chapters/perception-sensor-fusion-and-observation-trust.qmd)
already discusses transition and observation models, priors, correlation,
observability, and state-estimation families. Reader Units 10–11 explain
missingness and trust well. The bridge from those explanations to a changed
belief could be more concrete.

Use a small, explicitly hypothetical example: prior belief about a blocked
gantry; two imperfect observations; their dependence; and a later direct
check. Show why two reports copied from one sensor do not provide the same
update as two suitably independent channels. Preserve a disagreement or
unknown state when the evidence warrants it. Explain how belief can change
without granting permission to move the gantry.

**Completion test:** the reader can reproduce the toy update and identify
which assumption would invalidate it. No natural sensor campaign is required.

### Finding 7: Make the forecast-to-intervention distinction operational

**Priority: Next. Existing criteria: J02, J06, K01.**

[Reader Unit 11](../editions/reader_manuscript/current/chapters/unit-11-governed-world-models-and-reality-grounding.qmd)
already separates prediction, observation, and intervention, and explains why
JEPA-style representation results do not establish physical grounding. The
remaining pedagogical opportunity is to show two models agreeing on a forecast
while implying different consequences for an action.

Extend the physical example with a hidden common cause, an observational
correlation, and an intervention that distinguishes candidate explanations.
State what remains unidentified. Explain why representation similarity,
successful reconstruction, and good held-out prediction answer different
questions from action-effect identification.

**Completion test:** a reader can give a counterexample to “the model predicts
well, therefore this action is justified.” Reuse the chapter's existing causal
sources; do not turn the example into a claim that causal identification is
solved by an interface.

### Finding 8: Show a planner choosing and revising an actual small plan

**Priority: First. Existing criteria: J02, J06, K01.**

Planning already covers DAGs, dependency identity, uncertainty, ordinary
workflow competition, and recent latent-world-model planning. The prose is
stronger on the conditions a valid plan must preserve than on a reader
performing a complete plan-selection step.

Give a small task graph with durations, one scarce reviewer, a prerequisite,
an uncertain observation, and two alternatives. Walk through candidate
construction, feasibility, selection, and one replan after a failed premise.
Compare with a sensible fixed workflow. Label forecasts, hard constraints,
and chosen preferences separately; do not combine them into an unexplained
scalar score.

**Completion test:** a reader can tell why the chosen plan wins, where a
different budget changes that choice, and which decisions remain runtime
admission rather than planning. Keep the arithmetic small enough to inspect.

### Finding 9: Give cognitive compilation a complete before-and-after artifact

**Priority: Next. Existing criteria: J02, J03, K01.**

Unit 13 already has two repairs, equivalence obligations, and an argument
that cognitive compilation is more than prompt wording. Strengthen that
case with one concise literal input, intermediate representation, selected
lowering, and resulting constrained operation.

Annotate which semantics are preserved: target, input purpose, authority,
uncertainty, requested result, and verification obligation. Include a
plausible optimization rejected because it removes a material distinction.
Show what a conventional typed workflow or template can do equally well.

**Completion test:** the reader can inspect a transformation and find a
specific semantic loss. A notation-heavy artifact dump would not satisfy this;
the example should explain the proposed compiler's useful relation and limits.

### Finding 10: Put memory consistency and forgetting in one visible transaction

**Priority: Next. Existing criteria: J02, J06, K01.**

Unit 14 already treats branch isolation, context transactions, semantic memory,
taint, and scoped recall; Unit 21 treats unlearning and persistence. These are
not absent topics. A compact cross-unit transaction would make their
interaction easier to understand.

Start with two branches using a shared fact. Correct that fact while one
branch is in flight. Show a rejected merge, affected derived memories,
permitted metadata retention, and the fate of a cached answer. Distinguish
invalidating a use, deleting an accessible record, retraining a model, and
proving erasure. Carry the authority and purpose constraints through recall
and correction.

**Completion test:** the reader can explain what is actually removed, what
must be recomputed, and which earlier effects cannot be recalled. Link the
existing technical mechanisms instead of inventing a new memory subsystem.

### Finding 11: Compute a constrained routing choice

**Priority: First. Existing criteria: J02, J07, K01.**

Unit 19 already has a useful ten-task denominator example and explains load,
fallback, abstention, readiness, and stateful substrates. What it does not
yet make equally easy is reconstructing the choice among several eligible
routes under a concrete budget.

Add three candidates with explicit quality evidence, uncertainty, cost,
latency, state requirements, and authority limits. First remove ineligible
routes; then compare the remaining choices under a stated consumer preference.
Include a case where no route qualifies and a case where a cheap route's
human-rescue cost changes the ranking. Separate a prediction of adequacy from
an observed result and from a statistical calibration claim.

**Completion test:** a reader can recompute the choice and explain why a
different consequence or queue state changes it. Do not imply that a simple
expected-value calculation makes prohibited harm tradable.

### Finding 12: Teach one learning update before listing optimizer families

**Priority: First. Existing criteria: J02, J03, J05, K01.**

Unit 20 names many optimizers and modern training regimes. That breadth can
outpace a reader who has not seen a concrete loss, gradient, update, and
changed behavior. Governance of a training run is more intelligible once
the reader understands the operation being governed.

Work through one tiny parameter update, then contrast pretraining,
supervised adaptation, reward-based optimization, in-context adaptation,
external-memory updates, and test-time parameter updates. Show what state
changes and what a checkpoint must contain. Keep the optimizer catalog in
the technical owner or a comparison box with a clear selection purpose.

**Completion test:** a reader can distinguish improving a reward score from
improving a protected outcome, and a temporary inference state change from
a persistent weight update. The numerical toy is explanatory, not a training
result or recommendation to adopt a particular optimizer.

### Finding 13: Unify the modern-model comparisons around state and learning

**Priority: Next. Existing criteria: J02, J05, J06.**

Recent additions correctly distinguish JEPA objectives, H-Net granularity,
lookup memory, residual routing, recurrence, and learning topology. They are
distributed across Units 11, 19, 20, and 21, which risks leaving the reader
with names rather than a comparative mental model.

Add one modest cross-reference table organized by prediction target,
representation, persistent state, update locus, runtime state, and applicable
evidence. Explicitly separate learning-process topology from hardware/network
placement and from routing within a forward pass. Include shared mechanisms;
these are overlapping design axes, not necessarily mutually exclusive species.

**Completion test:** a reader can explain how a JEPA objective and a learned
hierarchy might coexist, and why a recurrent inference path is not by itself
recursive self-improvement. Preserve each paper's selected-version scope.

### Finding 14: Resolve an actual persistence-locus choice

**Priority: First. Existing criteria: J02, J07, K01.**

Unit 21 already offers rich choices among context, procedure, tests, tools,
memory, policy, and weights. Its next improvement should be a complete
decision over those choices, not another list of available loci.

Use a recurring failure and compare three repairs: a regression test plus
procedure, an external memory entry, and a parameter update. State the reuse
population, repair cost, verification cost, expected durability, possible
contamination, and recovery burden. Then introduce new evidence that causes
the selected repair to be narrowed or retired.

**Completion test:** a reader can explain why the smallest adequate persistence
locus wins in this case and when a broader update would become justified.
Since Unit 21 is already at the edge of its current length range, replace
repetitive material rather than automatically extending it.

### Finding 15: Explain the statistics of repeated improvement decisions

**Priority: First. Existing criteria: I04, J02, L02.**

The book repeatedly and correctly asks for frozen comparisons, holdouts,
denominators, dependence accounting, and full search cost. The inspected
evaluation material gives less practical guidance on turning many ongoing
comparisons and repeated looks at results into a justified decision. A
single-test success criterion does not, by itself, specify that policy.

Add a worked evaluation plan covering the sampling unit, correlated task
families, uncertainty, missing outcomes, selection among candidates, stopping,
and reuse of a holdout after feedback. Use the Answerability Atlas correction
as an existing example of how the permitted conclusion changes with comparator
scope. Distinguish an illustrative calculation from an actual new analysis.

**Completion test:** a reader can say what claim remains warranted after
several candidate-selection rounds, why ten related successes are not ten
independent confirmations, and what needs a fresh evaluation. Selecting a
particular statistical procedure requires appropriate primary-source
grounding; this review has not established a universal procedure or carried
out a new statistical campaign.

### Finding 16: Draw one complete claim–evidence–argument graph

**Priority: First. Existing criteria: J02, M01, M02.**

Unit 22 already states a narrow top claim, lists subclaims, and explains
defeaters. The technical assurance chapter already walks through a stale
monitor result and unresolved countercase. These are good foundations for a
more inspectable graph rather than evidence that assurance is missing.

Instantiate a small graph with a top claim, strategy, two subclaims, actual
or explicitly hypothetical evidence IDs, an environmental assumption, a
defeater, and a residual owner. Change one evidence version and mark exactly
which nodes become stale. Show why passing case compilation still does not
confer release authority.

**Completion test:** a reader can point to the unsupported edge in a plausible
but invalid case. Reuse the existing stale-evidence example; no new safety
qualification is necessary to teach it.

### Finding 17: Make the proof-to-system bridge inspectable

**Priority: Next. Existing criteria: I03, J02, L02.**

Unit 15 already distinguishes mechanized record properties, model adequacy,
truth, and runtime enforcement. The next step is a small worked bridge from
a theorem to the system assumptions that make it relevant.

Choose one existing bounded theorem. State the modeled objects and predicate
in plain language, identify its input representation, and map each important
premise to an actual control, observation, or unverified assumption. Show a
system failure that leaves the theorem true because a premise or representation
no longer matches reality. Explain what proof maintenance would and would
not repair.

**Completion test:** a reader can distinguish a false theorem, a broken
implementation, and an adequate proof applied to the wrong world. This calls
for explanatory reading of existing artifacts, not a new Lean campaign.

### Finding 18: Bring possible AI welfare into the reader's moral argument

**Priority: First. Existing criteria: J02, J06, L02.**

This is a concrete edition gap. The technical
[Moral Uncertainty chapter](../chapters/moral-uncertainty-and-value-conflict.qmd#possible-artificial-moral-patients)
has substantive coverage of possible artificial moral patients, uncertainty
records, attribution errors, and precautions. Reader Unit 7 does not currently
carry that argument in an explicit, comparably usable form.

Add a bounded reader section distinguishing consciousness, sentience,
valence, agency, welfare, and moral status. Explain uncertainty without
treating either self-report or its absence as decisive. Connect the issue to
personality steering, persistent memory, replication, and identity across
copies, while preserving human safety and actual authority boundaries.

**Completion test:** a reader understands why the architecture might owe
precautionary attention without concluding that present models are conscious
or that an agent may grant itself rights or defeat shutdown. Use the existing
source and technical owner; a new chapter or speculative consciousness
detector is not needed.

### Finding 19: Show a value conflict reaching a contestable decision

**Priority: Next. Existing criteria: J02, J06, K01.**

Unit 7 already distinguishes behavior, objective integrity, legitimate
amendment, and plural values. To make this more than a principled governance
description, follow one conflict to an actual bounded decision.

Use two defensible but incompatible interests, an authority with limited
jurisdiction, a factual uncertainty, and an appeal. Show which constraints
exclude options, which tradeoffs remain, who may choose, what dissent is
preserved, and what later evidence could reopen the decision. Include a
case where no legitimate actor has authority to resolve the whole conflict.

**Completion test:** a reader can explain the difference between learning a
person's preference and authorizing a policy that affects another person.
Avoid implying that preference aggregation or a scalar utility dissolves
political disagreement.

### Finding 20: Make the institutional mechanism small enough to inspect

**Priority: Next. Existing criteria: J02, J07, K01.**

Unit 8 already treats representation, affected nonparticipants, partial
coordination, and a shared-release institution. Its most useful addition
would be a tightly specified decision cycle within that example.

Identify participants and excluded parties; a proposed rule; access to the
evidence; voting or adjudication authority; enforcement limits; appeal; and
a withdrawal or emergency path. Then introduce capture, a dominant participant,
or a noncooperating outside actor. Explain which institutional power is
assumed rather than supplied by technical interoperability.

**Completion test:** a reader can identify who bears a cost, who can contest
it, and what the architecture cannot compel. Treat this as a hypothetical
institutional design, not legal advice or an assertion about current law.

### Finding 21: Add one sustained transfer case outside repository maintenance

**Priority: Next. Existing criteria: I02, J02, K01.**

The book is not exclusively about software: it includes a physical gantry,
institutions, energy, work, and scientific discovery. Nevertheless, the most
continuous example is a repository change. That makes the writing coherent
but leaves transfer to other epistemic environments less demonstrated.

Add one compact scientific-research case: a hypothesis, a measurement or
analysis choice, a rival explanation, a failed result, and an admitted or
rejected memory update. Show how truth uncertainty differs from passing
software tests and how an irreversible experiment differs from reverting a
file. Link only the units where that contrast teaches something.

**Completion test:** the example changes the decision logic, not just the
nouns. Label it hypothetical unless it faithfully adapts an existing scoped
case. Do not launch a new scientific campaign or add a second full narrative
through every chapter merely for symmetry.

### Finding 22: Put numbers on net recursive improvement and control burden

**Priority: Next. Existing criteria: I02, J02, J07.**

Unit 25 already covers portfolio limits, bounded liveness, verification
bandwidth, correlated changes, descendants, and protected recursive depth.
It correctly denies that evidence compounds automatically. A small net-gain
example would make the positive claim easier to evaluate.

Compare two hypothetical generations of an improver. Include useful task
performance, proposal cost, evaluation delay, human review, failures,
recovery, and displaced direct maintenance. Show a locally better component
making the complete improvement loop slower or worse. Then identify a change
that would count as a genuine improvement to the improver.

**Completion test:** a reader can distinguish a larger archive, a better task
solver, and a better improvement process. No forecast of an intelligence
explosion or new self-improvement experiment is required.

### Finding 23: Give the trusted kernel an explicit bootstrap and amendment story

**Priority: Next. Existing criteria: J02, J07, N06.**

Unit 26 names the kernel's dependencies, including hardware, OS, providers,
and human keys; the security and custody owners go deeper. Make the reader
path more explicit about how the first authority is installed and how that
authority can later be changed without self-ratification.

In the same small deployment used for Finding 3, identify initial credentials,
the root policy, trusted clock/state assumptions, who can restore service,
and which emergency amendments require an external actor. Include lost or
compromised credentials and unavailable governance. State where a physical
or institutional trust decision remains unavoidable.

**Completion test:** a reader can identify the assumed trust root and a
credible recovery boundary. Do not present key management or a narrow kernel
as a proof against a more capable adversary.

### Finding 24: Demonstrate useful progress under exhausted review capacity

**Priority: Selective. Existing criteria: J02, J07, K01.**

The reader already discusses scarcity, priority, governance outages, queues,
and bounded liveness. What could be added is one concrete overload case that
joins those explanations: a burst of low-quality requests competes with an
incident and a legitimate routine task.

Show admission limits, protected review capacity, deduplication or rejection,
safe work that can continue, and a terminal response for deferred work. Name
which observations distinguish overload from deliberate flooding. Preserve
the possibility that an ordinary queue plus rate limits is the best design.

**Completion test:** the reader can explain how the system avoids both
uncontrolled effects and indefinite universal quarantine. Add this only if
it supplies a distinct lesson beyond the existing outage and routing cases;
it should not become another infrastructure-testing project.

### Finding 25: Close load-bearing source gaps before growing the bibliography

**Priority: First. Existing criteria: I04, L02, L05.**

The current [source evidence audit](source_evidence_audit.md) records 1,194
exact claim/source mappings and 1,125 passage-reviewed mappings against
1,402 assignments. That leaves 208 assigned pairs without exact mappings
and 69 mapped pairs without passage review. Those categories are not
interchangeable: an unmapped contextual assignment is not automatically an
unsupported public claim, and a recorded review is not an independent
reproduction.

Prioritize important claims with thin grounding. Dangerous Capability has
9 mapped pairs and zero passage-reviewed mappings; Military AI has 4 and
zero; Open-Weight Release has 7 and zero. Learning Theory has 15 mappings
but only 7 passage-reviewed. Inspect the claim and actual source role before
deciding whether to review a passage, narrow the claim, reclassify the source,
or remove a misleading assignment.

Large assignment/mapping gaps also occur in Resource Economics (25), Fast
Generation (23), Replaceable Substrates (11), and Benchmark Atlas (11).
These are triage signals, not a demand to manufacture a mapping for every
background source. For pivotal claims, provide the selected version,
section/table/theorem or other locator, the observation actually supported,
and counterevidence.

**Completion test:** the strongest public assertions can be traced to
appropriate passages and honest scope. A larger inventory, zero warnings,
or converting every chapter core to `source-derived` would not satisfy this.

### Finding 26: Give source evolution a visible reader consequence

**Priority: Next. Existing criteria: L01, L03, L05.**

Recent source integration does a good job pinning versions and distinguishing
selected passage review from reproduction. Preserve that discipline as
prose accumulates, and make its reader-facing effect more concrete.

Choose one source-backed statement and show how a revision, correction,
withdrawn claim, changed benchmark denominator, or derivative report would
affect dependent passages. Distinguish an unchanged URL from unchanged source
content. Consolidate source families so multiple versions or related reports
do not look like independent corroboration. Prefer durable section/table
locators where page numbers shift.

**Completion test:** a reader can find the version that supports a material
claim and understand what the author would change if it no longer did.
This is targeted bibliographic/editorial work, not a requirement to fetch
and reread all 542 sources on every update.

### Finding 27: Build a reader-facing terminology bridge across layers

**Priority: First. Existing criteria: J05, J06, K09.**

The owner map and glossary are substantial. Remaining friction comes from
nearby words that carry different meanings: grant, lease, mandate, permission,
readiness, qualification, accepted evidence, residual, effect, artifact, and
claim. Their distinctions are important, but readers should not have to
reconstruct them from many owners.

Add a short “do not confuse” table with one common example, owner, and
non-example per term pair. Audit first uses in the current reader and make
the glossary point back to those explanations. Distinguish familiar field
terms from author-defined compositions and historical project aliases.
Expand only the acronyms that actually appear in the reader path.

**Completion test:** a reader can explain why a qualified route can lack
authority and why an accepted claim can describe a failed effect. Search
success and glossary completeness do not substitute for an intelligible
first explanation.

### Finding 28: Add a few diagrams where they teach missing relationships

**Priority: First. Existing criteria: K04, K07, M01, M02.**

A source scan of the current reader finds embedded visual blocks in four
units: 1, 15, 17, and 21. This is not proof that the remaining units need a
diagram, and the earlier four-diagram criterion remains verified in its
scope. The technical edition already offers many visual materials to adapt.

The best candidates are the three architecture views in Finding 3; a belief,
observation, and intervention diagram; a plan with a changed dependency; a
state/update-locus comparison; a routing tradeoff; and the small assurance
graph. Choose the few that reduce explanation burden the most. Keep labels
readable, denied paths visible, and a useful text explanation adjacent.

**Completion test:** the figure answers a named question that prose alone
makes hard to follow. Inspect the actual rendered narrow and enlarged-text
view when a figure is added. No video-production expansion is needed.

### Finding 29: Rebalance repeated cautions toward chapter-specific mechanisms

**Priority: First. Existing criteria: J03, J04, K01.**

Failure cases, ordinary baselines, evidence limits, objections, minimum
versions, and changing-the-conclusion sections do useful work. Their repeated
shape can nevertheless make chapters feel interchangeable and displace
mechanistic explanation.

A heading-based diagnostic assigns about 35,392 of the current 154,492
source-counted words, roughly 23%, to these recurring closing-section
families. This is **not a duplicate-word estimate** or proof that those words
are unnecessary. It identifies a good place for semantic editing, especially
where a long closing framework accompanies short central mechanism sections.

Keep local caveats where they change interpretation. Move reusable taxonomy
to its owner and shorten generic repetitions to precise references. Spend
the recovered space on the calculations and artifacts above. Do not merely
replace a familiar template with a different template in all 26 units.

**Completion test:** each unit has a distinctive causal argument and a
specific objection; essential support boundaries remain close to the claims
they qualify. Word-count compliance alone is not the acceptance criterion.

### Finding 30: Correct the “visible word count” before using it to drive editing

**Priority: First; reproducible tooling defect. Existing criteria: K01, N02.**

[`visible_word_count`](../scripts/build_human_reader_current.py) strips some
front matter, comments, fenced blocks, and shortcodes, then counts word-like
tokens in the remaining source. It does not remove Markdown link destinations.
These two source strings display the same one-word label:

```markdown
[route](https://x.test/a)
[route](https://example.org/very/long/path/with/several/words)
```

The current function returns **5** and **10**, respectively. Hidden URL
spelling therefore changes a metric labeled “visible words.” It also removes
all fenced blocks, so any policy about counting visible code/examples needs
to be explicit. Unit 21 currently reports 7,499 against an upper range of
7,500; invisible source details should not determine whether its prose needs
cutting.

Use a Markdown/Quarto-aware text extraction policy or a clearly named
source-token metric. Specify treatment of code, tables, captions, citations,
and generated navigation. Recalculate honestly and retain old observations
as dated measurements under the old policy. Do not retrospectively invent
new word-count results or change targets simply to make a gate pass.

**Completion test:** changing only a link destination leaves the displayed-
prose count unchanged; displayed examples follow the declared policy; all
consumers use the same definition. This review reproduces the defect but
does not modify the counter or regenerate manuscript counts.

### Finding 31: Reconcile the introductory support-state list

**Priority: First; small consistency correction. Existing criteria: J05, L01.**

The [preface](../preface.qmd#claim-labels) introduces explicit support states
with a seven-state list ending at `external-literature-backed`. The maintained
taxonomy also includes `deprecated` and `refuted`. Reader Unit 5 discusses
negative evidence and retirement, but the introductory list reads as exhaustive.

Either list all nine states or explicitly label the seven as the positive/
initial support categories and explain where retirement/refutation fit.
Check that the glossary and Evidence States owner explain the same lifecycle.
Keep claim labels separate from support states.

**Completion test:** a reader encountering a refuted or deprecated record
does not have to infer that the book has introduced an undocumented category.
Correcting the list must not change any actual claim's state.

### Finding 32: Obtain independent reader and adversarial editorial feedback

**Priority: Next. Existing criteria: K01, K06, N05.**

The repository has extensive consistency, rendering, and browser observations.
Those are valuable but do not establish that a technically curious reader
understands the architecture or that a domain expert accepts its comparative
argument. This review has the same limitation.

Prepare a small feedback packet around the early conceptual path, one
mechanism-heavy unit, and the integrated trace. Ask a target reader to explain
the system and make one example decision; ask a relevant expert to identify
the strongest ordinary alternative and an unsupported inferential step.
Collect actual confusion and disagreement, not only ratings or approval.
Distinguish author review, independent comprehension, technical criticism,
and accessibility observations.

**Completion test:** revisions answer observed misunderstandings and preserve
substantive objections. This recommendation does not authorize contacting
anyone or claim that the existing author-review state has been approved.

### Unit-by-unit editorial map

Each row records a useful next review target, not a declaration that the
entire unit has failed or was reread line by line. “Already present” is
included deliberately: a gap review should not erase earlier work.

| Unit | Already present and worth preserving | What would most improve the unit | Relevant findings |
|---|---|---|---|
| [1: ASI as a stack](../editions/reader_manuscript/current/chapters/unit-01-asi-is-a-stack-not-a-model.qmd) | Three defended contributions, ordinary competitors, logical rather than mandatory service layers, minimum stack. | Capability progression; one aligned logical/deployment/trust view; early prerequisite and terminology routes. | 1–4, 27–28 |
| [2: Efficient ASI](../editions/reader_manuscript/current/chapters/unit-02-the-efficient-asi-hypothesis.qmd) | Governance rent, hypothetical complete bill, honest refusal accounting, reuse break-even. | Connect its existing arithmetic to later routing and persistence choices; clarify which costs are measured, assumed, or omitted in a teaching example. | 4, 11, 14, 22 |
| [3: Authority and misuse](../editions/reader_manuscript/current/chapters/unit-03-authority-failure-and-misuse.qmd) | Technical versus legitimate authority, local revocation race, remote-effect limits. | Carry one concrete authority identity into the integrated trace; tighten passage support for important dangerous-capability and military assertions. | 5, 23, 25 |
| [4: Security and custody](../editions/reader_manuscript/current/chapters/unit-04-security-privacy-and-ai-artifact-custody.qmd) | Layered attacks, private data versus authority, custody, selected prompt-injection mechanisms. | Reader-facing trust-root map and attack sequence that identifies which control fails, what remains observable, and what cannot be recalled. | 3, 23, 25 |
| [5: Evidence and oversight](../editions/reader_manuscript/current/chapters/unit-05-evidence-states-and-scalable-oversight.qmd) | Local versus core support, oversight limits, persona/activation steering distinctions, control evaluations. | One claim's full lifecycle including contrary evidence; explain how behavioral steering differs from identifying an objective or moral status. | 17–18, 27, 31 |
| [6: Human intent and control](../editions/reader_manuscript/current/chapters/unit-06-human-intent-control-and-epistemic-security.qmd) | Reviewable mandates, meaningful control, reviewer epistemic target, reuse of current permission. | Connect mandate wording to one plan and effect; a manipulation/confusion case with a contestable repair rather than generic approval requirements. | 5, 8, 19, 27 |
| [7: Constitutions and values](../editions/reader_manuscript/current/chapters/unit-07-constitutions-moral-uncertainty-and-objective-formation.qmd) | Plural values, learned objectives, behavior versus objective integrity, amendment authority. | Explicit AI-welfare bridge from its technical owner; one unresolved value conflict reaching a bounded institutional decision. | 18–19 |
| [8: Institutions and resilience](../editions/reader_manuscript/current/chapters/unit-08-institutions-coordination-and-societal-resilience.qmd) | Affected nonparticipants, partial coordination, shared-release institution. | Fully specified small decision cycle, appeal, capture attempt, and enforcement limit; source depth for pivotal public claims. | 20, 25 |
| [9: Capability fields and replacement](../editions/reader_manuscript/current/chapters/unit-09-stable-capability-fields-and-governed-replacement.qmd) | Capability identity, qualified fallback, replacement transaction, recovery boundaries. | A before/after compatibility table showing a replacement that passes local checks but invalidates one consumer; join it to the artifact spine. | 5, 11, 17 |
| [10: Perception](../editions/reader_manuscript/current/chapters/unit-10-perception-and-observation-trust.qmd) | Calibration, missingness, channel dependence, physical-effect caution. | Small observation-to-belief calculation; explicit unknown state; visual distinction between measured input, belief, and permission. | 6, 28 |
| [11: World models](../editions/reader_manuscript/current/chapters/unit-11-governed-world-models-and-reality-grounding.qmd) | Separate world/observation/prediction/intervention states, JEPA and conditional representation claims. | A causal counterexample and a belief-update bridge; explain model uncertainty at a decision point rather than only as a record obligation. | 6–7, 13 |
| [12: Planning](../editions/reader_manuscript/current/chapters/unit-12-planning-as-a-control-layer.qmd) | Dependency graphs, plan/runtime boundary, latent planning and model exploitation limits. | One small graph with costs, scarce reviewer, rejected alternative, and replan; compare with a competent fixed workflow. | 8, 28 |
| [13: Cognitive compilation](../editions/reader_manuscript/current/chapters/unit-13-cognitive-compilation-and-semantic-ir.qmd) | Semantic equivalence, two repairs, conventional templates as valid competitors. | Literal input/IR/lowering/output example and one rejected optimization; reduce inventory where it hides the transformation. | 9, 29 |
| [14: Context and memory](../editions/reader_manuscript/current/chapters/unit-14-virtual-context-and-durable-semantic-memory.qmd) | Branch isolation, memory provenance, context transactions, scoped graph recall and editing. | Visible conflict/correction/merge sequence; show downstream invalidation and the limits of forgetting across stores and model state. | 10, 13 |
| [15: Verification and proof](../editions/reader_manuscript/current/chapters/unit-15-verification-bandwidth-claim-ledgers-and-proof.qmd) | Verification portfolio, claim continuity, proof/reality distinction, runtime truth, accessible figure. | A small verification-allocation choice with an explicit stopping rule; one proof-to-system assumption bridge. | 15, 17, 24 |
| [16: Work and organizations](../editions/reader_manuscript/current/chapters/unit-16-labor-os-work-surfaces-and-organizations.qmd) | Capacity versus competence, human agency, skills loss, affected nonusers and transition governance. | One work-surface example with an error, worker challenge, authority repair, and meaningful continued participation; avoid equating review clicks with control. | 19–20, 32 |
| [17: Artifacts and operations](../editions/reader_manuscript/current/chapters/unit-17-artifact-graphs-runtime-effects-and-operations.qmd) | Attempt/effect/observation separation, recovery, governance outage, GUI/terminal authority distinction. | Show exact artifact IDs and one unknown remote effect; reuse the existing recovery/outage treatment rather than add another generic incident checklist. | 5, 10, 23–24 |
| [18: Peer exchange and multi-agent risk](../editions/reader_manuscript/current/chapters/unit-18-procedural-memory-inter-stack-exchange-and-multi-agent-risk.qmd) | Protocol versioning, economic exchange, systemic interventions, correlated/transmissible failure. | Small two-party disagreement with protocol downgrade or contested evidence; distinguish identity diversity from genuinely different failure lineages. | 15, 20, 24–26 |
| [19: Routing and substrates](../editions/reader_manuscript/current/chapters/unit-19-routing-and-replaceable-cognitive-substrates.qmd) | Separate route/answer correctness, ten-task denominator toy, load, stateful models, JEPA/H-Net and new architecture mechanisms. | Compute a qualified route choice; add cross-architecture state comparison and a visual boundary between forward-pass routing and agent orchestration. | 11, 13, 28 |
| [20: Training and topology](../editions/reader_manuscript/current/chapters/unit-20-governed-training-and-learning-compute-topology.qmd) | Governed training run, optimizer breadth, causal learning topology, reward hacking and monitor pressure. | One loss/update example; contrast learning topology, model computation, and physical placement; explain one reward-hacking failure through that update. | 12–13, 15 |
| [21: Persistence and unlearning](../editions/reader_manuscript/current/chapters/unit-21-adjudicated-persistence-generalization-feedback-continual-learning-and-unlearning.qmd) | Many persistence loci, generalization, feedback, science, commit-boundary diagram. | Resolve one repair portfolio and retirement; replace repetition to make room; correct the counter before enforcing its 7,500-word ceiling. | 10, 14, 29–30 |
| [22: Evaluation and assurance](../editions/reader_manuscript/current/chapters/unit-22-evaluation-readiness-thresholds-and-structured-assurance.qmd) | Denominators, calibration, readiness, explicit safety-case top claim, hazards before evidence shopping. | Complete small assurance graph; repeated-selection evaluation policy; worked stale-evidence propagation and remaining release boundary. | 15–16, 25 |
| [23: Generation and resource economics](../editions/reader_manuscript/current/chapters/unit-23-generative-compression-and-cognitive-resource-economics.qmd) | Hypothetical multistage budget, full-cost scope, allocation leases, compression and test-time scientific guidance. | Join the existing budget to one actual choice among methods; separate representation/storage/generation compression; trim repeated closing framework before adding mechanisms. | 11, 14, 21, 25, 29 |
| [24: Physical infrastructure](../editions/reader_manuscript/current/chapters/unit-24-physical-compute-energy-and-infrastructure.qmd) | Demand versus useful capacity, eight-worker toy, water/materials, measurement versus impact models. | Connect its capacity arithmetic to the router's operating envelope; identify accounting boundary and uncertainty rather than add unsupported precision. | 3, 11, 25 |
| [25: Recursive improvement](../editions/reader_manuscript/current/chapters/unit-25-recursive-improvement-replication-and-containment.qmd) | Portfolio controls, bounded liveness, change velocity, depth boundaries, distinct replication authority. | Net improvement-loop calculation; explicit dependency on evaluator quality; connect possible moral-patient uncertainty without treating it as operational self-authorization. | 18, 22, 24 |
| [26: Integrated architecture and research method](../editions/reader_manuscript/current/chapters/unit-26-integrated-reference-architecture-project-theseus-and-the-living-research-method.qmd) | Long end-to-end narrative, kernel, interface contracts, profiles, existing quickstart and reference slices. | The inspectable packet spine, aligned deployment/trust maps, practical adoption routes, and a clear final division between finished exposition and open research. | 1, 3–5, 23, 32 |

### Recommended book-completion batches

**Batch 1: repair definitions and the reading contract.** Correct the word
counter's policy/implementation and the preface taxonomy; supply the small
prerequisite and terminology bridges; clarify the capability horizon.
Preserve historical measurements under their original definitions. This
batch has high reader value without a new research experiment.

**Batch 2: make the whole architecture inspectable.** Adapt the existing
reference trace into one stable-ID reader table. Pair it with logical,
deployment, and trust views and a minimal migration recipe. Reuse existing
fixtures and quickstart evidence at their actual scope. Avoid creating a
second architecture schema just for the diagram.

**Batch 3: teach decisions.** Add the observation update, small plan, routing
choice, learning update, persistence decision, and assurance graph. Spread
these through the appropriate existing units. Replace generic repetition to
make space. Each example needs an input, assumptions, a choice, the rejected
alternative, and the consequence of new evidence.

**Batch 4: close edition and evidence gaps.** Bring AI-welfare uncertainty
into Unit 7 from its existing owner. Deepen passage grounding for the most
important thinly reviewed claims. Add repeated-evaluation reasoning and the
proof-to-system bridge. Keep new statistical or other external technical
claims source-grounded; a review recommendation is not itself a source.

**Batch 5: strengthen transfer and reader judgment.** Select the most useful
institutional, nonsoftware, and recursive-net-gain cases. Obtain author and
independent feedback when authorized. Revise the actual confusing passages;
do not make a larger validator or report inventory the measure of success.

These batches are an editorial recommendation, not a resumed persistent goal
or a newly admitted roadmap amendment. They do not automatically reopen the
30 verified catalog items or claim completion of the remaining 84. Specific
accepted work should use the existing I/J/K/L/M/N owners and their actual
criteria.

### What “completed book” should mean after this review

A completed edition can still present an ambitious, unproved architecture.
It should have a clear audience and prerequisite contract; a cumulative
argument; enough worked mechanisms to reconstruct consequential choices;
consistent terminology and support labels; inspectable sources at the
strength of the claims; usable diagrams where they help; and a conclusion
that separates existing results, proposed composition, and open questions.

Research targets should remain open where the evidence is open. A local
fixture should remain a local fixture. Possible AI welfare should remain an
uncertainty argument. A literature comparison should not become independent
replication. Conversely, those limits should not be used to postpone writing
a clear explanation indefinitely.

The most valuable next step is therefore **a mechanism-and-integration
editorial pass**, supported by targeted source work. More chapters, more
papers, more validation units, and more disclaimers are not substitutes for
the reader being able to follow and question the architecture.

## Recommended execution sequence

These are suggested batches for the existing roadmap, not a newly activated execution plan. Dependencies matter more than calendar estimates. Keep current work-in-progress limits, protected-task rules and derivative/publication gates.

| Batch | Intended outcome | Candidate recommendations | Exit condition |
|---|---|---|---|
| 1. Restore a truthful validation environment | Required checks can actually run and reject invalid input | A02; B01–B03; C01–C02 | Clean runner provisions its declared tier; malformed records reject; browser availability is mandatory for publication. |
| 2. Restore admission and current custody | The new source graph has complete current projections and intact historical evidence | A01, A03–A04; C05; D01–D02 | Current validators pass; historical receipts validate against historical identity; no padding or hash laundering. |
| 3. Harden the publication transaction | Candidate selection, packaging and observed deployment preserve identity | B04–B07; N04 | Out-of-order completion cannot silently deploy an ineligible old candidate; source links cannot cross the bundle boundary; failed staging preserves prior valid output. |
| 4. Repair reader entry and freshness | One understandable current narrative route with accurate metadata | A05–A07; K05–K08 | Current routes agree, dates have one owner, mobile controls and current-edition accessibility checks meet their scoped criteria. |
| 5. Simplify maintenance | Routine edits trigger the right bounded work | C06–C10; D03–D08; N02–N03 | Prerequisites, affected inputs, mutation and diagnostics are executable contracts; measured burden falls without reduced required coverage. |
| 6. Advance the active evidence frontier | A discriminating terminal result, including negative or inconclusive results | H01–H08; selected E/F/G items | Existing lawful admission/qualification occurs and the frozen campaign reaches its actual terminal decision. P2 runs only after its resource gate. |
| 7. Refine the explanation around the results | Clear defended contribution, readable narrative and faithful sources/media | I/J/K/L; selected M items | Reader and technical explanation reflect the actual outcome; exact source and historical custody remain intact. |

The October 8 dependency review in A08 should be scheduled by its owner regardless of batch order. If this proposal is executed later, recheck the date and current inventory instead of treating the original deadline as newly current.

For the first implementation slice, I would choose **B01–B03 plus A02/C01–C02** as one integrity batch, and **A01/A03/A04 plus C05** as the second. These repair the ability to evaluate work before optimizing the larger system. B05 is a small, concrete boundary repair that should also precede the next bundle publication. The first full clean gate should occur after these and their dependent current projections are ready.

Do not run every heavy historical, model, derivative and render task after every small edit. Use targeted checks during development, then one complete appropriate gate at the batch boundary. A full publication gate must still verify the actual final candidate and deployed identity.

## Completion measures and things to avoid

### Measures that would demonstrate progress

- A fresh declared environment can execute each required CI tier and reports unavailable capabilities truthfully.
- Every remaining current-validator failure has a corrected owner or an explicit governed disposition; no required gate is merely skipped.
- Frozen evidence remains verifiable as history while current projections change without false historical failure.
- One canonical input edit has a known, reviewed set of dependent current updates.
- The publication candidate, tested bundle and remotely observed site identify the same eligible revision.
- Invalid schema cases, broken joins and meaningful fault sequences reject at their intended boundary.
- Load-bearing proof assumptions have visible runtime/trust mappings and transitive proof dependencies.
- A natural eligible task reaches a preregistered discriminating terminal result with full cost, failure and selection accounting.
- Readers can find the current narrative, explain a boundary and reach its exact technical/evidence owner.
- Maintenance duration and intervention decrease without losing required behavior or claim discipline.

### Measures that would not demonstrate progress by themselves

More chapter files, sources, theorem declarations, passed schema fixtures, validator scripts, generated reports, rendered videos, target-length units, artifact digests or green dashboards. Each can be useful, but each needs a meaningful consumer and appropriate evidence scope.

Avoid automatically promoting all chapter cores because their components pass; requiring every idea to become a flagship; describing synthesized author material as independent corroboration; proving record completeness as if it established real-world truth; counting a self-report as an independent observation; deleting failed attempts; endlessly renegotiating competence after outcomes; replacing historical hashes with current ones; adding filler to pass word thresholds; and adding approval steps the active policy does not require.

No language/framework migration, new universal orchestration platform, wholesale chapter rewrite, bulk archive deletion or full media campaign is justified solely by this review. Prefer the smallest change that repairs a real boundary or improves a discriminating test. A competent simpler alternative winning is a useful outcome.

## Evidence and reference index

### Dated review baseline

| Surface | Observed at the October 2 review |
|---|---|
| Canonical graph | 89 chapters in four parts, 11 appendices, 501 source records |
| Chapter cores | 89 `Design rationale` labels and 89 `argument` states |
| Current Human Reader | 26 units, 89 owner routes, 136,415 visible words; ready-for-author-review unit states |
| Paper library | 53 earlier original manuscripts and six derived syntheses, 59 total |
| Proof manifest | 344 targets: 330 implemented and 14 planned |
| Lean | Successful 133-job build; depth snapshot 135 modules and 3,153 declarations |
| Registry | 475 units; normalized results 460 pass and 15 fail after targeted rechecks |
| Local publication | Technical, reader and paper HTML renders pass; 234 strict page/viewport pairs pass |
| Public live status | 87 chapters, 491 sources, commit `59ee8c12ccdf91171f28e8682e05a235440262bb`, August 14 build timestamp |
| Added investigation | Source-symlink copy bypass reproduced with a temporary sentinel; native-evaluation dependency printed for one compiled theorem; no change to canonical experiment or claim records |

The review diagnostics and full HTML report are retained locally under ignored `build/project_review_2026_10_02/`. They are convenient investigation material, not durable canonical evidence transitions. This Markdown preserves the actionable conclusions and points to the actual source owners, so it does not require those generated diagnostics to be present on every clone.

### All fifteen remaining validator failures from the baseline

| Unit | Root cause / proposed route |
|---|---|
| `validate_human_reading_paths.py` | New chapter admission: A01 |
| `audit_reader_continuity.py --check` | Current projection: A03/D01 |
| `validate_reader_audio_script_reading_flow.py` | Release-only derivative staleness: A03/M05; do not open a dormant audio workflow |
| `validate_reader_audio_script_probe_manifest.py` | Release-only derivative staleness: A03/M05 |
| `validate_v1_status_snapshot.py` | Current slots in a historical-status surface: A03/A04 |
| `validate_chapter_dod.py` | New chapter admission: A01 |
| `validate_repeated_prose.py` | New chapter prose: A01/C10 |
| `validate_proof_depth_surface.py` | Current proof summary: A03/F08 |
| `validate_claim_revision_records.py` | Current core-claim count: A03 |
| `validate_core_claim_decisions.py` | Current coverage projection: A03 |
| `validate_chapter_review_burndown.py` | Missing current chapter rows: A03 |
| `validate_residual_ledger_trace.py` | Historical/current recomputation decision: A04 |
| `build_post_v2_3_handoff_reader_formats_evidence_renewal_terminal_record.py` | Historical receipt against mutable files: A04 |
| `validate_p6_9_proof_evidence_handoff.py` | Current source-contract digest and mutation diagnostic: A03/C05 |
| `validate_p7_1c_reader_prose_quality.py` | Current integrated-reference prose digest: A03 |

These are the baseline failures, not a claim that the final improvement-document edit has re-executed the complete 475-unit suite. The plan itself does not fix them.

### New concrete probes and inspection signals

**Bundle boundary probe.** In a temporary directory, a source site contained a symlink to a benign outside-site sentinel. The builder's copy sequence dereferenced the link; the copied file was no longer a symlink and `build_manifest(..., allow_local=True)` accepted it. The accepted file paths included the copied sentinel. All temporary probe files were removed. The recommendation concerns the same copying sequence used before the production integrity check; it does not claim a past production disclosure.

**Formal trust probe.** Under the pinned Lean toolchain, importing `AsiStackProofs.GovernedModelTraining` and printing the axioms of `complete_authored_run_accepts_bounded_handoff_without_authority` reported its generated `_native.native_decide` dependency. Native evaluation is an explicit trust dependency, not evidence that the theorem is false. The source scan found 382 `native_decide` lines and zero `#print axioms` commands; line counts are not theorem counts.

**Registry/tooling signals.** The scan found 934 Python scripts, 191 containing subprocess usage, 32 containing a `timeout=` argument, 279 registry units with explicit input artifacts, and no unit-level environment/capability or mutation fields. These counts identify where to inspect and simplify; they do not establish that every script is redundant or every subprocess is unbounded.

**Reader signal.** Six units lie within ten words of their declared minimum and eight within twenty-five. This motivates a substantive author-review criterion, not an accusation of padding. The existing 26-unit conclusion/claim routing remains a useful foundation.

### Current owners and prior work consulted

- [Master project instructions](../prompts/MASTER_CODEX_PROMPT.md), [repository map](repository_map.md), [living update workflow](living_update_workflow.md).
- [Active roadmap](post_v2_3_maintenance_transfer_and_publication_roadmap.md) and [machine status](../roadmap_records/post_v2_3_maintenance_transfer_and_publication_status.json).
- [Three defended contributions](three_defended_contributions.md), [prior-art positioning](defended_contribution_prior_art_positioning.md), [novelty ledger](contribution_novelty_ledger.md), [measurement foundation](research_measurement_and_reproduction_foundation.md).
- [Proof adequacy review](proof_adequacy_review.md), [chapter/source outline](book_outline.md), [claim/evidence matrix](../appendices/C_claim_evidence_matrix.qmd), [source inventory](../sources/source_inventory.json).
- [Architecture red-team review](architecture_red_team_review.md), [competence standard](claim_bearing_experiment_competence_standard.md), [external review status](external_review_status.md).
- [Current reader outline](human_reader_26_unit_outline.md), [reader manifest](../editions/reader_manuscript/current/manifest.json), [existing keyboard review](reader_keyboard_navigation_review.md), [existing accessibility review](reader_accessibility_navigation_review.md).
- [Validation registry](../validation/registry.json), [workflow sources](../.github/workflows/), [schema and protocol validators](../scripts/validate_protocol_examples.py), [bundle builder](../scripts/build_tested_site_bundle.py).

### Primary technical guidance checked for this proposal

- [Python jsonschema validation](https://python-jsonschema.readthedocs.io/en/stable/validate/): full schema/instance checking, draft selection and deliberate format policy; A02/C01.
- [Playwright continuous integration](https://playwright.dev/docs/ci): provision browser tooling rather than accept a skipped publication check; B03.
- [GitHub workflow concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency): concurrency control informs, but does not replace, explicit candidate ordering; B04.
- [Hypothesis stateful tests](https://hypothesis.readthedocs.io/en/latest/stateful.html): generated action sequences for selected lifecycle consumers; C03.
- [Lean proof validation](https://lean-lang.org/doc/reference/latest/ValidatingProofs/): transitive axiom/trust inspection rather than relying on a source-token scan; F01.
- [W3C reflow guidance](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html) and [complex-image alternatives](https://www.w3.org/WAI/tutorials/images/complex/): bounded current-edition usability checks and faithful figure descriptions; K05/K07.
- [Quarto execution management](https://quarto.org/docs/projects/code-execution.html): incremental rendering/cache controls are development tools; external-input freshness must still be handled deliberately at a final gate. Consider only for a measured execution bottleneck, not as a blanket freshness bypass.
- [SLSA provenance](https://slsa.dev/spec/v1.2/provenance): optional interoperability for a named artifact consumer; B09.

External guidance was checked on October 2, 2026. Versioned behavior should be verified again when implementing a recommendation. These references support engineering choices in this proposal; they have not been added to the book source inventory, treated as independent results about the ASI Stack, or used to promote a chapter claim.
