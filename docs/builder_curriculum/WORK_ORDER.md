# The ASI Stack · Builder curriculum work order

**Implementation complete locally.** All seven deliveries and 89 chapter reviews are recorded [below](#delivery-receipts). Human and agent transfer are unmeasured. The three new research designs have been tested on invented records only. No publication is implied.

Reviewed against `920d0ffdb7d654ccb511779cd5a175d778469c9c`. Paths are relative to the project root. This work order sits under the existing maintenance, transfer and publication roadmap.

## Goal to assign

> Complete all seven deliveries of `docs/builder_curriculum/WORK_ORDER.md` in order, starting at P0. Teach a builder to acquire a skill, expose a shortcut, compare simpler methods, deliver a verified result and recover service after losing the model. Preserve the original evidence and routes. Finish all 45 tasks, the 89 chapter decisions and every applicable check. Run R2 and R3 at each delivery. Continue independent work when blocked. Complete the evaluation materials and report human and agent outcomes separately, measuring only under distinct existing approval and admission. Keep unavailable outcomes explicitly unmeasured. Finish with the three falsifiable research designs, a clean integrated local build, reproducible evidence and a remaining-unknowns report. Stay local. Do not publish, push, recruit, open sealed inputs, download weights or use Docker.

## What would make this worth reading?

By the end, a reader should be able to show **what changed a decision** on a case they can rerun. Use one transport service and carry the same case ID across the Reader, technical chapters, both short courses and the agent interface. Let the learner make the wrong prediction before revealing the evidence. Keep a pencil-and-paper route.

| Question | What the learner must demonstrate | Where |
|---|---|---|
| How did a new ability arise? | Fit a rule from examples, name the prior it was given, and show where the previous rule fails. | C1–C5, D2–D3 |
| Did the rule generalize? | Preserve meaning while changing labels, then change meaning while preserving the surface. Explain when to abstain. | C2–C5, D5 |
| Did the extra machinery help? | With equal information, authority and cost, distinguish candidate coverage, selection, survival through delivery and credit from the scorer. Retain an ordinary winner. | C6–C7, D1–D8 |
| Did improvement itself improve? | Separate solving from editing on new targets and name an observation that would defeat the proposed mechanism. | H2, F1, F3 |
| Can people still check and redirect it? | Reconstruct a missing reply, recover without the model and identify who is missing from the denominator. State what would require a human trial. | A, D4–D6, E, F2 |

## Review and decisions

The original review identified useful counterexamples. The main correction to the plan is to separate a known diagnostic, a working lesson and evidence of transfer. All numerical observations here belong to the reviewed revision. Re-establish the baseline on the actual start revision.

| Rechecked observation | Decision it warrants | Inference to avoid |
|---|---|---|
| Reusing a ranking selects the third high case in 1 of 84 equally likely placements. An independent final choice gives 1/7. Mixed recovery changes from 181 to 168 of 384 drills. Lottery restored 219, targeted 134. | Preserve both laws. The amended comparison still retains lottery under the recovery rule. | The amendment supplies no fresh independent trial. Drills within a seed share history. |
| Both booking rules get 48/48. Reflecting train IDs leaves the join at 48 and drops the shortcut to 40. | Teach invariance before accuracy. | Existence of a shortcut does not identify the mechanism used by another learner. |
| Both railway rules get 27/27. On 24 held-out mixed triples the table abstains 24 times and the additive rule passes 24. Training also shrank from 135 to 15. | Add an equal-size control and count abstentions separately. | The changed split alone cannot identify a training effect. |
| An identifier rule yields 152 fixes then zero after relabeling. The old scorer can also credit a remedy with no inspection. | Test reference integrity and input leakage independently. | The 24 roster rotations reuse people. This result does not invalidate every recorded policy. |
| All 20 baseline queries matched the review on the published lookup. Both `booking-key` and `withdrawal drill` missed. The section list had 89 chapter and 27 Reader volumes, neither course. | Require useful routes, correct scope, revision and explicit abstention. | Finding a passage does not establish its conclusion. |
| The regenerated census matched all 89 rows. The narrow scan found 68 minimum sections without a command or inline link. All nine existing intelligence-development tests passed. | Audit each decision in context and add tests that catch the counterexamples. | A text pattern is a triage aid. Passing historical tests cannot validate an untested interpretation. |

## Delivery order

| Delivery | Required order | Review the result by asking |
|---|---|---|
| 1 · Correct the record | P0 A1 P1 A2 A3 A4 A5 | Can a reader reproduce both laws, trace an old citation and see why the decision survived? |
| 2 · Restore discovery | B1 B2 B3 B4 B5 R1 | Can a visitor find the exercise and an agent cite the right version or decline an unsupported answer? |
| 3 · Break a tempting solution | C1 C2 C3 C4 C5 C6 C7 H1 H2 | Can a learner design a counterexample and explain which assumption failed? |
| 4 · Deliver and recover | D1 D2 D4 D3 D5 D6 D7 D8 | Can a second operator settle a lost reply once, without the model, against a fair conventional alternative? |
| 5 · Prepare to teach and evaluate | H3 H4 H5 H6 E1 E2 | Are the exercises accessible, evidence traceable, and allocation, grades and decisions frozen? |
| 6 · Decide what transfers | E3 E4 E5 H7 | What is actually known for each population, and which of 89 chapter decisions follow? |
| 7 · Define the next experiments | F1 F2 F3 | Which result would favor a simpler mechanism, and what should change if it does? |

**Every delivery ends with R2 then R3.** That means 43 single tasks and 14 recurring checks across seven deliveries. Apply them again for an extra shareable batch. Respect the active work limit of two. Follow the table for a single worker. Dependencies allow independent preparation if a task is blocked. Close deliveries in order. Split L tasks at their numbered steps, keeping one runnable example before expanding. S is a focused change, M spans code and tests or several surfaces.

## Start, resume and finish

Run from the repository root. The first command checks the plan and prints the earliest outstanding item. Use the delivery table for task order, as the reference sections below are grouped by subject. The second shows a task with its shared instructions and checks. The last is a structural closeout check.

```sh
python3 -ISB docs/builder_curriculum/plan.py
python3 -ISB docs/builder_curriculum/plan.py --task P0
python3 -ISB docs/builder_curriculum/plan.py --complete
```

Use this document for decisions and [the chapter sheet](chapters.csv) for the inventory. The checker's `--json` output is the portable queue. Generate a fresh copy after revisions. The original review package is optional background. All checkpoint counts are historical diagnostics. No step requires the continued existence of a local build folder.

1. At P0 compare the current branch, worktree, active priorities, available disk and affected owners. Baseline all chapters before editing. Work on a current checkout. Preserve other work. Use one clean temporary render at a time. Reuse the current storage and admission checks before large operations. Record peak space, remove only scratch created by this work, and retain compact witnesses. Stop growth before it threatens the working copy.
2. For each task record the initial failing example or verified existing behavior, change, exact check and outcome, evidence class, limitations and reversal. Save the smallest replayable witness with its consumer. Recheck prior passes when inputs change. Preserve failed trials and distinguish a failed hypothesis from a failed test. Leave blocked work open with a specific fact, owner and restart condition.
3. At R2 verify the union of affected surfaces. At R3 append concise receipt lines under **Delivery receipts** below. One line can cover tasks sharing the same evidence. Use the tested source revision and a durable locator, never just a scratch log. Rerun checks affected by later edits. Invalidate stale receipts by moving them out of that section. Keep final paperwork separate from the tested content.
4. At final R2 run the repository's complete PR validation and test suite, K0–K8 across the integrated work, clean build, historical kit verification, accessibility and route tests on the same content. Reconcile every generated change. At final R3 audit the sheet, report implemented lessons, scope of evidence, negative results, unresolved science and rollback. Any missing applicable check, unverified fix, inaccessible answer or undisposed chapter leaves implementation open. The checker verifies coverage only. Inspect actual evidence before claiming completion.

### Two separate finish lines

**Implementation** requires the complete materials, controls and dry runs for both populations. For each of E3 and E4 record the admission decision and either actual authorized results or a tested readiness package with the specific missing prerequisite, responsible party, evidence of the gap and reopening trigger. Neither an empty placeholder nor a fabricated result qualifies. No timers or waiting for recruitment. E5 applies the frozen rule to each record. Unmeasured populations receive no efficacy claim or broad rollout. H7 still requires all 89 decisions and the fixes those decisions commit to.

**Scientific confirmation** requires independently authored tasks, separate custody, approvals, eligible observations and independent assessment. Report exactly which are outstanding even when implementation closes. An unmeasured trial remains open research. If an admitted run fails, retain the attempt and diagnose it under the existing protocol. Never relabel it as missing permission. F1–F3 end with tested designs. Running new studies, expanding chapter count, changing evidence status and releasing the site are separate decisions.

## Operating agreement

- Read `prompts/MASTER_CODEX_PROMPT.md`, `docs/repository_map.md`, `docs/intelligence_development_work_order.md`, `docs/living_update_workflow.md` and the current state in `roadmap_records/post_v2_3_maintenance_transfer_and_publication_status.json`. Locate relevant decisions in `docs/post_v2_3_maintenance_transfer_and_publication_roadmap.md`. That roadmap remains authoritative. At review its priority was `H01-next-eligible-intake`. This handoff neither admits a new study nor changes the status of H01, the completed M1–M8 cycle, any release or any human review.
- Keep the existing 89 technical destinations, 56 main navigation entries, 26 current Reader units, two courses, anchors, proof IDs, release history and machine clients. Respect the two paired main entries, 58 main owners and separate historical 22-unit projection. Preserve local user edits. Keep scratch evidence under ignored `build/`. If a durable decision is warranted, record it with the existing consumer and link back from the relevant work order. Avoid a second permanent status tracker.
- **Source ownership.** `book_structure.json` owns chapter identity, order and declarations. `docs/book_outline.md` owns chapter jobs and proof tags. Inspect `sources/source_inventory.json`, `docs/source_readiness_report.md` and the relevant passage before changing support language. Keep a claim's type separate from its support. Use Appendix C for the claim ledger and Appendix F for meaningful change history. Use `scripts/sync_scaffold.py` and `scripts/sync_proof_manifest.py` for derived scaffold and proof manifest. Edit Reader source through the current Reader workflow. Inspect generated diffs and protect historical editions. Never patch a rendered site as the fix.
- Use public or explicitly permitted inputs. Keep restricted material private, held-out work sealed and older commitments intact. No opening private outcomes to generate examples, recruiting participants, uploading artifacts, deploying, downloading model weights or running external services as part of this plan. Use local deterministic teaching examples first. Respect the current experiment and admission rules for any later measured run.
- Classify each output as **archival reproduction**, **post hoc diagnostic**, **illustrative exercise**, **prospective protocol**, **measurement under that protocol** or **unresolved**. Preserve the distinction in prose, JSON, figure captions and answers. Never infer a scientific upgrade from a green build, a proof about supplied premises or an exercise succeeding. Read `docs/claim_bearing_experiment_competence_standard.md` before claim-bearing work. Put a prospective design in Git before such a run. A design written after examining the cases cannot make them fresh again.
- **Continuation.** For each ticket find its named files, inspect the current diff and check whether the acceptance example already passes. If so, save proof and close the satisfied part. If the checkout has moved, use current paths and re-establish changed assumptions. Never reset to the reviewed commit. On ambiguous scope, leave the narrowest accurate statement, identify the missing fact, and advance independent work. For a new branch use `codex/`. Follow current instructions on commits and publication.

## Delivery receipts

At execution time add a line of the following form for each verified task or set of tasks. Replace each placeholder. Cite specific files or sections with the actual commands, results, limitations and rollback. Use R2 and R3 once per numbered delivery. Keep partial work outside these receipts.

```text
- <delivery> | <space-separated IDs> | <40-character tested Git revision> | <durable evidence locator and observed result>
```

For E3 and E4 use separate lines. Start the last field with `unmeasured` or `measured` and point to the population-specific decision record. The former still requires the full local rehearsal. See each task below for its gates.

- 1 | P0 | bd5ca7c945882749691ff8f27c8bed8a2b7d20ad | K0–K2 baseline below. Archived replays pass. Targeted selection fails as documented.

- 1 | A1 | 54130392d4a4d307a7a2a5082a6302edfcd50d36 | K0–K1, experiments/intelligence_development/oversight_v2.md identifies the two distributions and pins the unchanged v1 kit. The observed correction is retrospective.
- 1 | P1 | 39149e74649c1a28c9da8a16388dd6992a6dcb53 | K1–K2, tests/test_projection_plan.py and tests/test_contributor_commands.py passed 65 and 61 tests. All 16 previously missed paths select a lab check. The three registered lanes and base gate passed together. In disposable copies the selected commands rejected a five-minute cutoff changed to four, an altered withdrawal.md in the ZIP and a reversal of lottery ordering. Original controls passed. Recheck successor exercise paths when added.
- 1 | A2 | ea80bc2c9241c2f852ccc817d98aa091642bddd6 | K1–K2, tests/test_intelligence_development_review.py passed all four tests. A shared-ranking substitution failed test_every_bucket and a skipped first bucket failed the independent oracle. Archived replay still passes. Retain the original rule only for its original question.

- 1 | A3 | 535c5e4f8dcaa506dbe9c6e90c4835b72e130290 | K1–K3. In experiments/intelligence_development run `python3 -ISB oversight_v2.py` and `python3 -ISB check_oversight_v2.py`. The independent reconstruction agrees on all 36 × 96 histories and 13,824 drills. On the focal 3,072 shifts, third-high reviews change from 34 to 434. The first changed shift at seed 20261220 ends with case 6 instead of 5. Recount tests reject swapped histories. At both loss prices the immediate choice is mixed and the guarded choice is lottery, before and after rounding. Retain the inspected streams as one retrospective comparison.
- 1 | A4 | 9919c6750afc57552be81b9c5a84707dab84fe69 | K1, K3–K6. Start with Chapter 85 #withdrawal-drill or Reader 25. Chapter 34 uses the paired practice contrast. Chapter 89 points to the corrected kit. Reader 26 retains the application question. Appendix F and the earlier intelligence-development order separate then and now. Both archive checks and runners passed extracted at fresh paths. Original digest in oversight_v2.md unchanged. oversight_v2.zip SHA-256 9b39266ed5c855b283355630ec77b9045c2a90e439909598f51591231faa7d8d. Root and latest bytes match. The 390 and 1320 px checks found both downloads in both modes and the static page. The pre-existing Condensed ancestor in Chapter 89 is B1.
- 1 | A5 | 9919c6750afc57552be81b9c5a84707dab84fe69 | K2–K3, K5–K6. Run `python3 -B tests/test_intelligence_development_corrections.py` for the contrast trace and K7's first discovery pattern for all 20 tests. Changing an interval, current quotation, successor, cycle or revision fails. Query evidence_passage:withdrawal-shared-ranking for 181/384 and its scoped successor, withdrawal drill for 168/384. Atlas remains separate. All 3,763 passage revisions checked. The lottery still restores 219/384 and targeted review restores 134/384. This is a simulation, with no estimate of field reliability.
- 1 | R2 | 779709ebec76f470ef84cb9579da62c64d8b8f7e | K0–K6, K7 development suite, K8. Environment below. One disposable checkout, about 1 GiB installed with mirror and 12 GiB available. K4 started empty at 9919c6750. Reused unchanged Quarto renders after reviewing nine audit-only updates, rebuilt every projection from canonical status onward on this clean revision and repeated K5–K6. 89 chapters, 26 Reader units, 68 papers, 9,361 graph nodes, zero unresolved, 118,348 local links on 728 pages. All 182 technical and 52 Reader viewport pairs plus six controls passed. The agent index SHA-256 is d3d1d6156fd88975fe3ffc795839b4a13b90bbc075f0fa071b99419c443356ec. All 20 public clues tested. Known misses include booking-key and recipe-cross. B1–B5 remain open.
- 1 | R3 | 110a9fd4cd82710c7bc060d31d3f328d95e18470 | K0, K8. All 51 file plans inspected. The two work orders have no registered unit. Checked the historical amendment against the lab and ran plan.py. K3 passed including 133 Lean jobs. All 155 PR units passed across the fail-fast registry run and targeted restarts. Resolved stale continuity counts, chapter and derivative identities, proof handoff and visual digests. Changes after the site check are internal digest bindings and a test whitespace fix. Targeted development checks passed again. Visual lifecycle, evidence and release unchanged. Full discovery and one uninterrupted PR pass remain for final integration. No capstone suite or population test exists yet.

### Resume after delivery 1

The first challenge is the last review slot. With the old sampler the final high item had probability 1/84. The corrected chance is 1/7. Reopen [the worked comparison](../../experiments/intelligence_development/withdrawal_v2.md) or use the paired passage IDs above. The correction changes the size of the tradeoff. Human recovery outside the simulated office remains unknown. For rollback isolate the affected passage or routing change, keep the dated warning and both download addresses, and withhold a broken successor from current advice until its independent recount passes. Never serve the historical ranking as a uniform draw.

Next run `python3 -ISB docs/builder_curriculum/plan.py --task B1`. P0 is complete. At 390 and 1320 px both final anchors were hidden in sequential Condensed reading. Direct navigation switched to Full. Recheck Chapter 89 alongside Reader 26 before extending retrieval.

- 2 | B1 | 935b46f616f03a38e728f44e01d1353262bfb993 | K3–K6. Chapter 89 #last-shift and Reader 26 are reachable in sequence and directly. Before 99770b61b, Condensed hid the technical exercise under Source crosswalk. The browser fixture now tests keyboard, static and scripted reading, reloads and both modes.
- 2 | B2 B3 | 935b46f616f03a38e728f44e01d1353262bfb993 | K2–K6. scripts/agent_reading.py and skills/asi-stack-reader/scripts/read_book.py. The original booking-key miss now returns Chapter 53 first. CLI --find booking-key --trace reads 18,618 bytes cold and zero for a second identical clue in that request. The legacy catalog still works. Both courses and four practical appendices bring the index to 142 volumes. All 3,763 prior section tuples survive.
- 2 | B4 B5 | 935b46f616f03a38e728f44e01d1353262bfb993 | K1–K6. Run python3 -ISB tests/test_intelligence_development_discovery.py _site. All 4,016 section pins, 20 original clues and six controls passed. Seventeen routes, two topic-only, five misses, one missing observation and one unresolved question. --verify-kit checked acquisition, oversight and oversight_v2 against root and mirror without execution. Offline tests ran the recounts separately.
- 2 | R1 | 7a6d9f443a959d7a95f54cb0d766a3dbc2937605 | K0–K6. CONTRIBUTING.md and scripts/chapter_review_comparison.py. Chapter 1 and an already consistent page checked first. Replaced exactly 75 redundant date lines. All 89 exported chapter revisions match front matter. The comparison preserves 23 reviewed bindings and old events. Thirteen freshness tests passed. The first PR pass found a stale source word count. The scaffold refresh changed only docs/v1_0_candidate_status.md after the render revision.
- 2 | R2 | 935b46f616f03a38e728f44e01d1353262bfb993 | K0–K8 applicable surfaces. Baseline environment below. One disposable checkout, clean technical, Reader, 68 papers, products, root and latest. agent-index.json SHA-256 c5a381a8dd38becc5f8ce8a6cf0e9e0f93ecfae941666e8b2bea773a77479c65. All five archives identical at source and both destinations. Course routes, static and scripted labs and public navigation passed. 9,361 graph nodes, zero unresolved references and 119,540 local links checked across 728 pages. Strict browser report accepted 182 technical, 52 Reader and six control checks.
- 2 | R3 | 7a6d9f443a959d7a95f54cb0d766a3dbc2937605 | K0–K3, K4 source, K7 development and K8. 181 path plans, 155/155 PR units, 28 development tests and 133 Lean jobs passed. No release requested. No capstone or population run due here.

### Resume after delivery 2

Use [the last shift](../../chapters/open-research-agenda-and-bibliography-plan.qmd#last-shift) or search for its title in either scope. These checks measure reachability on one build and the behavior of public fixtures. They establish no learning effect. If discovery regresses, isolate the added lookup or display change, keep the legacy catalog, explicit edition URLs and both dated oversight kits. Preserve the original evidence and the substitution warning.

Next run `python3 -ISB docs/builder_curriculum/plan.py --task C1`. Compare the train and day key with the smallest same-day train before opening the practice answer. The existing 48/48 cannot distinguish them.

- 3 | C1 C2 | 36e892ca43d1e81d53cff9fe55f468c4d1ecf509 | K1 K3–K5 K7. Chapter 53 #booking-key, Reader 19 #two-perfect-rules, practice.md and booking_probe.py. The eight development and 48 test decisions tie. Renaming alone drops the shortcut to 40 with four losses each way. The 24/72 and 56/144 work counts buy the same key. practice.py scores four invariance, 192 crossed cells and eight changes of terms. Old key wrong twice. No fresh test.
- 3 | C3 | 36e892ca43d1e81d53cff9fe55f468c4d1ecf509 | K1–K3 K7. Chapter 9, Reader 8, intake_probe.py. The archived helper credits a fix with no opening. Reject that report and recover all legitimate metrics row by row over 768 shifts. The 152-to-zero contrast reuses 24 rotations. It measures label dependence, not a population effect.
- 3 | C4 C5 | 36e892ca43d1e81d53cff9fe55f468c4d1ecf509 | K1 K3 K4 K6 K7. Chapters 57–59 and both experimental courses. rail_probe.py reports 27 shared strings and zero common full rows. Matched 15-row panels give table coverage 0 and 15 of 24, additive 24 each. Ticket calls give 219 and 236 correct on time out of 837 separately. The transfer archive passed 3,456 conditions. reuse_probe.py prices a supplied mapping. On a changed rule fresh fit beats requalification two calls to four.
- 3 | C6 C7 | 36e892ca43d1e81d53cff9fe55f468c4d1ecf509 | K1 K3 K4 K7. Chapters 54, 1 and 72. menu.py and the nine-miss test distinguish 21/23/24. Two incremental units break even only with the stipulated values. Appendix C, current core and linked views now retain a conditional argument. counterexamples.py exhausts simultaneous seat claims. practice.md locates the premise for each of ten decisions. Standalone Promise.lean passed separately from 133 build jobs. No historical evidence or support was upgraded.
- 3 | H1 H2 | 36e892ca43d1e81d53cff9fe55f468c4d1ecf509 | K3–K6. Try the puzzle from either landing page in one step. The first training explanation moved from y 4,180 to 646 on mobile. No backtracking to predict, run or inspect. At 390 × 870 visible links and heights on home, Reader and first lesson were 76/18.8, 68/11.9, 9/3.8 at 935b46f61 and now 68/17.5, 21/6.1, 11/5.1. At 1360 × 870 heights moved from 12.3/8.1/2.6 to 11.6/4.5/3.5. The longer lesson includes the answer. Chapter 1 #six-questions returns to Chapter 89. Navigation checks establish access only.
- 3 | R2 | 36e892ca43d1e81d53cff9fe55f468c4d1ecf509 | K0–K8 applicable checks. Same baseline tools, 1.1 GiB temporary checkout. K4 began empty at c0954a2ec. Re-rendered the changed Chapter 72 and Reader, preserved the first Reader separately on ownership refusal, then rebuilt the status, projections, routes and mirror. 9,361 graph nodes, zero unresolved, 119,642 local links on 728 pages. K5 passed 36 clues and 4,025 packet revisions. Index SHA-256 46aea695785b88b7db6451d0f8d2baede8c6295c90addd798c9baa1b9edfba08. practice.zip SHA-256 f07faf2a7852d7a3d92eb610b484204c39caadddaf0f5e89feefb597bc4220e6. All six archive copies match. K6 passed 182 technical and 52 Reader pairs plus six controls.
- 3 | R3 | 6578afcac10ea2e975b5166a37f1f55f04db674a | 81 changed-file plans. PR registry passed all 155 across initial and resumed checks after rebuilding the empty local media plan and editorial preview. K3 and K4 source repeated. 38 development tests. The initial Reader lead exceeded 640 pixels by two at width 320. Shortened it. Separated the joint promise from a Condensed overlay, fixed its math and tested the 320/390 entry and all links. The final test-only change opens the new disclosure by keyboard before checking all three research downloads. No release or transfer trial.

### Resume after delivery 3

Run `python3 -ISB experiments/intelligence_development/replay.py` or follow the [Reader puzzle](../../editions/reader_manuscript/current/first-lesson.qmd#train-puzzle). Search for booking-practice, two-desks or unseen-journeys. The original course, booking and transfer records remain independently accessible. If the opening regresses, isolate the landing links and retain the technical anchors and legacy Git exercise. Withdraw a defective practice archive without changing the original records or reinstating the categorical scaling claim.

Next run `python3 -ISB docs/builder_curriculum/plan.py --task D1`. Freeze the LS-07 timeline and comparison bill before the combined service comparison.

- 4 | D1 D2 | 47de27217cd2b15fa9277761a2f745ad33691634 | K2 K7. Frozen plan.json, contract.md and reference.csv at 273d8808f. Hand score at 0/2/4/5/7, one effect, one confirmation, pickup unknown. Echo leaves H. In tests/test_last_shift.py the Reference controls reject a sender-only success, late contact and attempted access to withheld labels. Practice files are inspectable.
- 4 | D4 D3 D5 | 47de27217cd2b15fa9277761a2f745ad33691634 | K2 K7. receiver.py, policies.py and service.py. Forced exit after SQLite commit, competing writers, altered requests, stale reads, appeals and ten restart cuts. One or two labels fit all eight masks. The old mapping misses two after a change. LS-13 retries only on known absence. LS-15 and LS-25 remain open. A redundant check loses LS-28. No human retention measured.
- 4 | D6 D7 | 47de27217cd2b15fa9277761a2f745ad33691634 | K1 K2 K5 K7. Frozen judge and packet at 1185f8ce2 before comparison. The D7 commands and two independent unpackings checked 278 traces, mutations, 31 detected of 34 eligible and 16–19 timely for each main method. Costs 226/288/313. Prefer ordinary. Dispatch breaks even at five, extra formatting adds one for no gain. New Python 3.12.5 processes on arm64 macOS took 56 and 54 ms for one case, without flushing caches. Kit 26,089 bytes, SHA-256 4213f4954071a652df8add346c61a1ebf8c66fe391a44fc002bed0b084cd7bdd. Course archive unchanged.
- 4 | D8 | 47de27217cd2b15fa9277761a2f745ad33691634 | K3–K7. Chapter 89 #last-shift-kit. All 23 directions out and back checked at 390 and 1280 including static phone, with four prior lab downloads intact. Agent search for LS-07, op-7 and last shift kit returns the same decision and replay. No change to 4,064 atoms or 4,278 prose candidates.
- 4 | R2 | 47de27217cd2b15fa9277761a2f745ad33691634 | K0–K8 applicable checks. Same tools, 1.0 GiB temporary checkout. Empty-site render, 133 Lean jobs, 9,361 graph nodes and zero unresolved, 40 clues and 4,027 revision checks. Index SHA-256 20f42e6da836848662ee1e95d26c239733af4113fbbfdf02f90c6c9016c3bc63. All seven exercise archives agree with root and mirror. K6 checked 182 technical, 52 Reader and six controls.
- 4 | R3 | 40653c170ccc8d1c5356004f02769c06d02b3ab0 | 94 changed paths planned. All 155 PR validators passed across the initial and resumed runs, including 38 prior and 15 new exercise tests. Two negative tests caught earlier rejections than expected. Updated their expected diagnostics. Reviewed the two governed prompts after digest rejection and reconciled only their bindings. The final test change retains experiments/last_shift/worked.json and reproduces the full LS-07 grade. No rendered owner changed.

### Resume after delivery 4

Run `python3 -ISB experiments/last_shift/run.py --case LS-07` or [recover it by hand](../../experiments/last_shift/guide.md). Compare the saved trace before modifying the contract. If the case or packet diverges, withdraw the new download and its shortcuts together. Keep the original independent labs and dated decision records. The ordinary lead depends on cold fitting and invented charges.

Next run `python3 -ISB docs/builder_curriculum/plan.py --task H3`. Give each audience a stopping decision before testing uptake.

- 5 | H3 H4 | 52e77fb8a22475c7e88e6fda78fa6de0676454f4 | K3–K6. Five paths in [the experiment appendix](../../appendices/research-experiment-templates.qmd#five-paths) with 26 return routes. Compared the first two screens of 54, 55, 63, 73 and 85 at 390 and 1360 in both views. The new opening decisions begin 252–316 px down on mobile. Deeper checks remain, including the alternative comparison that reduces the Atlas mean to 0.035299. Screen position measures access only.
- 5 | H5 H6 | 52e77fb8a22475c7e88e6fda78fa6de0676454f4 | K2–K6. Ten evidence challenges with source, scope and reversal checked alongside the five paths. [Three decisions](../../experiments/intelligence_development/decisions.html) have keyboard and static answers. tests/test_intelligence_development_decisions.py compares the answers to the service, graph and oversight examples. The 4,064 atoms and 4,278 prose candidates keep their scope.
- 5 | E1 | 9d3f8de2893ecf59fa6f4efa6d95a23b68a6b879 | K8. [Earlier evaluations](../../experiments/builder_transfer/prior.md) separate access, ceiling and scope failures. Existing summaries only. No sealed input or pooled estimate.
- 5 | E2 | 3a930c6907c42818152387603ad597278fb47b01 | K2 K8. [Frozen design](../../experiments/builder_transfer/protocol.md). python3 -ISB experiments/builder_transfer/calibrate.py checked 24 authored controls on eight families. Three conditions, equal available facts, separate budgets and population decisions. The conservative precision bound would already need 3,685 independent families. No invitation or admission.
- 5 | R2 | 3a930c6907c42818152387603ad597278fb47b01 | K0–K8 applicable checks. Same environment. Empty-site render, 133 Lean jobs, 9,361 graph nodes with zero unresolved, 120,010 links. All seven archives matched both surfaces. 60 retrieval probes, 4,052 section packets and all 3,763 former addresses. Index SHA-256 29fcdecf24f542aa0aea1e9aa22ff750bf0c99ae9a3eec796e267e32c51c4e18. Browser checks covered 182 technical, 52 Reader and six controls.
- 5 | R3 | 4cfa096facee3f40780d7a1a4bbc160afe15d17c | Planned 85 changed paths and one review binding. The first PR run stopped on the Chapter 27 counterargument digest. Checked the added return link and unchanged objection. Renewed only that binding and reran the check and remaining units. 155 distinct passes across both runs. No rendered owner changed.

### Resume after delivery 5

Use `python3 -ISB docs/builder_curriculum/plan.py --task E3` and replay the fictional assignments before any audience decision. If a trail breaks, keep the chapter and earlier exercise at their existing URLs and withdraw the affected shortcut. If a scorer check fails, preserve the failing input and withhold adoption. Keep authored examples out of a future comparative panel.


- 6 | E3 | b79e6dfd4dbc2f43fc84b912e7b858f0b1b47324 | unmeasured agent transfer. K5 K8. python3 -ISB experiments/builder_transfer/mock_agent.py replayed 24 fictional assignments, 25 attempts, one pre-delivery retry, two missing submissions, a stale citation and two false refusals. Recounted 5,070 scripted seconds, 73 calls, 31,200 tokens and 61,325 bytes. [Admission](../../experiments/builder_transfer/admission.json) requires evidence of isolated contexts and a pinned model, independent problems and custody, masked assessors and an authorized allocation. Neither retrieval success nor a scripted answer supplies this.
- 6 | E4 | b79e6dfd4dbc2f43fc84b912e7b858f0b1b47324 | unmeasured human transfer. K8. python3 -ISB experiments/builder_transfer/mock_reader.py checked a correct response, a confident error, withdrawal and a missing follow-up. Verified deletion of the fictional answer and comment, consent refusal and small-cell suppression. [Facilitator supplement](../../experiments/builder_transfer/facilitator.md). Reopen after consent and privacy clearance, authorization, independent materials, facilitator, assessment and recruitment are available. No contact or participant data.
- 6 | E5 | b79e6dfd4dbc2f43fc84b912e7b858f0b1b47324 | K8. python3 -ISB experiments/builder_transfer/readiness.py checked twelve synthetic scenarios per population against the frozen design. Both decisions pending. Keep the existing entries. A useful verified transfer advantage within limits could justify leading with the lesson, or a cheaper adequate checklist could lead for the measured audience.
- 6 | H7 | 70fb693d71148c3ba036e3d7d78e582e194cdadd | K3–K6. [Chapter sheet](chapters.csv) preserves all baseline fields. Across four waves, 74 keep, ten link, four worked paper tests and one repair. Reviewed on 3a930c690 with unchanged owners here. Checked 1,566 passage mappings, 330 implemented and 14 planned proof targets. These show record status only. Appendix K has sixteen paper exercises and 73 with local commands. All 102 distinct commands passed through run_validation_registry.py with --select by unit ID at the assigned tier. The deep run stopped for missing scikit-learn and threadpoolctl. Installed 1.6.1 and 3.6.0 from the offline cache, then reran the remaining 15. Rechecked 89 agent answers, 267 chapter views and 178 keyboard openings, including static HTML.
- 6 | R2 | 70fb693d71148c3ba036e3d7d78e582e194cdadd | K0–K8 applicable surfaces. Same toolchain with the isolated additions above. Empty-site build, 155 PR validators, 133 Lean jobs, 41 development, 15 service and six transfer tests. Graph 9,361 nodes, zero unresolved. 120,010 links, 60 searches, 4,052 packets with 3,763 historical routes retained, seven archive comparisons and K6 browser coverage of 182 technical, 52 Reader and six controls. Index SHA-256 8c35c5e4bb0b0854a03f514be258efbcc28a4ecb3bd18481ade75899faa6cf94.
- 6 | R3 | 70fb693d71148c3ba036e3d7d78e582e194cdadd | Nine paths selected the exercise validator. The sheet lacked a selection rule. Checked it directly with plan.py, source and browser comparisons. Bind this check to the next integrated exercise gate. Keep the 89 decisions and the measurement protocol independently reversible.

### Resume after delivery 6

Use the [rehearsal commands](../../experiments/builder_transfer/README.md) and [admission owners](../../experiments/builder_transfer/admission.json). If grading fails, retain the journal and suspend that decision. If an exercise stops resolving, use the earlier chapter locator and Appendix K, then repair the link. Keep the originally checked revision in the sheet.

Next run `python3 -ISB docs/builder_curriculum/plan.py --task F1`. Freeze the editing comparison and distinguish its controls from study results.


- 7 | F1 | b7392de6b00b1abc4b4dddeac1548ecf9e881c82 | K3 K8. [Appendix N, editor test](../../appendices/research-experiment-templates.qmd#editor-test) and Chapters 27, 28, 58 and 83. Run python3 -ISB experiments/builder_transfer/frontiers.py edit --json. At forty units per target the invented 7/9 qualifies against 5/7. A 4/9 editor improves its own target but loses on the other. A tie keeps ordinary search. One lost skill stops the change. No recurrence claim.
- 7 | F2 | b7392de6b00b1abc4b4dddeac1548ecf9e881c82 | K3 K7 K8. [Review test](../../appendices/research-experiment-templates.qmd#review-test), frontiers.py review --json. Eight paired assignments. Four unobserved riders leave between one and five unmet needs. The possible advantage runs from minus two to plus two. Recover independent outcomes. A late remedy can lose the benefit even when detection stays fixed.
- 7 | F3 | b7392de6b00b1abc4b4dddeac1548ecf9e881c82 | K3 K8. [Scale test](../../appendices/research-experiment-templates.qmd#scale-test), frontiers.py scale --json. The invented four-way menu first reaches the two-case margin. The eight-way menu exhausts checking capacity. Separate growing budgets, no crossing and wrong-release controls. [Protocol limits and admission](../../experiments/builder_transfer/README.md#three-proposed-research-decisions). The three designs target synthetic families. No hidden outcomes, capability claims or new support levels.
- 7 | R2 | b7392de6b00b1abc4b4dddeac1548ecf9e881c82 | K0–K8. Same local tools. K1 including the standalone proof, K3 including 133 Lean jobs, 89 technical owners, 56 primary entries, 26 Reader units, 68 manuscripts. Empty-site build, 120,060 local links across 730 pages and 9,361 graph nodes with zero unresolved references. Index SHA-256 7bb3998a5e6019a18e8f21a774e1328e287feab481ec921d7b96102d70510f6f. All 65 search probes and 4,057 section revisions checked. Retained all 3,763 earlier addresses. All seven offline archives passed on extraction. Deleting an event broke the service replay and restoring it passed. K6 covered 182 technical, 52 Reader and six control pairs. Recounted all chapter routes, static and keyboard answers and final study tables. A direct heading initially landed under the mobile toolbar without JavaScript. Stopped the superseded browser pass, added static scroll clearance and a regression check, then rebuilt from empty. Direct headings visible at 320, 390 and 768 px.
- 7 | R3 | 7bdd7d07eb01cc3c5fa93017ed63a28707f073dd | All 39 changed paths selected checks individually. The sheet now selects development:exercises. python3 scripts/book.py check --full --tier pr passed 155 checks with current script hashes. Initial discovery exposed missing Hypothesis, unbounded subprocess calls and a Finder file in a fixed fixture. Installed the cached pinned test dependency, bounded three commands and made the test path unique without exempting any output. Ten focused tests and all five selected units with their base gate passed. python3 -B -m unittest discover -s tests passed all 1,162 tests with TRAINING_SITE and INFERENCE_SITE pointing at the clean render. Used local cached packages including Beautiful Soup 4.13.4 and Soup Sieve 4.1.5 for the archive tests. The final two commits only change the browser test. A reused tab kept its previous position even after polling. Checked each static deep link in a fresh tab, keeping the same visibility threshold. The targeted registry and full browser run passed on the same clean site. No hosted build or release requested.

### Resume after delivery 7

Implementation closes with `python3 -ISB docs/builder_curriculum/plan.py --complete`. [Start with a decision](../../experiments/intelligence_development/decisions.html) or take over [the last shift](../../experiments/last_shift/guide.md). For an offline replay use `python3 -ISB experiments/last_shift/run.py --case LS-07`. An agent can look up LS-07 or the three study anchors and cite the section at the recorded revision. If a route or exercise fails, remove only the affected shortcut, retain the old destinations and hold its interpretation until a clean replay. Keep both oversight distributions.

Human and agent transfer remain **unmeasured**, each with its own [admission record](../../experiments/builder_transfer/admission.json). No rollout decision follows. Research confirmation still needs independent materials and custody, authorization, competent comparators, blinded assessment and observations under a frozen, feasible design. The ordinary service is preferred only on the invented cases at the stated prices. Publication and any new measured campaign remain separate decisions.


### Starting observations · 20 December 2026

Clean main at the revision above. The active maintenance priority remains H01-next-eligible-intake. The review census still matches all 89 owners. The 20 B5 queries against the original published lookup at `920d0ffdb` include zero results for both `booking-key` and `withdrawal drill`. The section catalogue has 3,762 sections across 89 technical and 27 Reader volumes. Neither short course appears. Recheck those public clues on the generated edition after B.

Python 3.12.5, Quarto 1.9.38, Node 22.15.0, Playwright 1.63.0 and Lean 4.31.0. About 12 GiB free. K0 initially lacked pypdf. A disposable system-site-packages environment with just pypdf 6.10.0 from the pinned SHA-256 passed PR preflight. Keep lab replays standard library only.

* K1 passed all nine original tests, all four offline audits, the full oversight replay and standalone Lean check. The four kit manifests match every archived member at this commit. The booking comparison ties at 48/48. Replaying the historical diagnostic gives 34 versus 434 third-high reviews, 181 versus 168 restorations. See A1 for the law and the visible Chapter 85 withdrawal drill link. Preserve the original archive by digest.
* K2 passed 63 projection and 60 contributor tests plus both registry checks. The negative control `python3 scripts/book.py check --changed experiments/intelligence_development/oversight.py` exited 2 with no declared check. Each of the ten sampled lab paths and the test file selected zero units. Chapter 85 selected 232 units and 22 projections. P1 must catch a bad selection under the actual targeted command.

## P · Prepare the baseline and targeted validation

### P0 · Record a recoverable start

**Depends on** none

**Size** S

1. Record current revision, working changes, available disk, interpreter, Quarto, Node, browser and Lean versions. Separate lab-only, preview and publication needs. Use K0 below. Inspect the Git history behind the archived files before touching them. Save their byte digests and a list of public links.
2. Read `tests/test_intelligence_development.py`, the four lab kits and the proof exercise. Run K1 on the unchanged checkout. Capture the mixed-review counts, original booking tie and targeted-plan outputs. Use the bundled probes only in their stated scope. A failing historical assertion on a later checkout is a reason to compare revisions.
3. Save a compact local before/after table with each symptom, path, command, observed output, proposed remedy and ticket ID. Annotate previously failing checks, local runtime omissions and the last verified public snapshot. Use separate work areas for any clean renders.
4. Pick the smallest first diff. On the reviewed tree it is an explicit correction note and a test demonstrating the distribution mismatch. Keep development notes outside the publication graph.

Before changing a chapter, check its current anchor and learner action against the chapter sheet. Log moved owners and missing prerequisites. The pinned census is a lead for inspection. Do not assume a dated line number still resolves. Capture the exact 20 B5 queries and current course inventory before changing retrieval.

**Accept when** another maintainer can reproduce the discrepancy, identify the archived bytes and name the first failing example without reading the whole roadmap.

**Checks** K0 K1 K2

### P1 · Make targeted checks notice the lab

**Depends on** P0

**Size** M

Inspect `scripts/validation_projection_plan.py`, `scripts/build_validation_registry.py`, `validation/registry.json`, `scripts/validate_validation_registry.py`, `scripts/book.py`, `tests/test_projection_plan.py` and `tests/test_contributor_commands.py`. Edit the authoritative registry and relevant existing unit contracts. The builder validates and formats the registry. Preserve full unittest discovery in `.github/actions/validation-runtime/action.yml`.

1. Add table-driven tests for these files in `experiments/intelligence_development/` individually. The ten sampled paths all returned zero selected checks and projections beyond the base gate. Include `tests/test_intelligence_development.py` itself, a new sibling, a deliberately ignored file and a genuinely unknown path. Use `experiments/course_lab/learning.py` and `training/guide.qmd` as positive controls.
2. Map `oversight.py`, `oversight.md`, `check_oversight.py`, `oversight.json`, `oversight.zip` and successor variants to the kit replay, semantic sampler test and affected passages. Cover `streams.json.gz`, checksums and `package.py` too. Route `acquisition.py`, `transfer.py` and `discovery.py` to their own semantic checks plus packaging. Map `dispatch.html` to the interaction test and `Promise.lean` to its actual standalone toolchain. New D files must pick up the same treatment.
3. Report separately a matched path with a check, an intentional exclusion with reason, a path with no rule, and a registered unit lacking metadata. Preserve existing CLI consumers. Keep base checks visible. Avoid a broad wildcard that sends every edit through all publication jobs. Chapter 85's 232 checks and 22 projections are a cost baseline to profile.
4. In a disposable copy mutate one sampler decision, one archived member and one UI outcome. Prove the *selected check runs and rejects the right fault*. Compare the unaffected control. Add a regression if a recognized file silently falls through.

For focused tests spanning several files, verify each path reaches the combined check independently. Make the generated diagnostic identify the changed file, matched rule, consumer, execution tier and check name. If an inventory entry exists without any validating consumer, name the missing relation explicitly.

First prove selection and rejection with existing checks. Route the A2 semantic test, v2 kit and D files in the same changes that introduce them. Reopen these path tests at A2, A4, D7 and final R2. A missing future file cannot be a required command at P1.

**Accept when** each sampled edit has an explainable plan, misses are visible, and targeted validation detects a real bad change before full CI.

**Checks** K1 K2

## A · Correct the oversight comparison

All bare filenames in A refer to `experiments/intelligence_development/`. The archival plan was `b3f730327`, implementation `639ee8262` and observed result `fdf2271dc`. See review section 2.1. Treat the review's recalculations as already observed.

### A1 · Define exactly which question changes

**Depends on** P0

**Size** S

1. Trace `oversight.md` → `oversight.py::review` → `streams.json.gz` → `oversight.json` → `check_oversight.py` → `withdrawal.md` → `oversight.zip`. Record seed range, program version, coupling, rounding and current digests. Match the archived kit to each named member and `oversight.sha256`.
2. Write a dated amendment beside the experiment, proposed `oversight_v2.md`. Preserve the earlier files byte for byte. Call the implemented rule “shared ranking” and the amended rule “fresh uniform final draw.” State the exact question for which the old result is superseded. Keep the old rule available for its own question. Link the caveat from the visible lab entry immediately if the complete fix spans multiple deliveries.
3. Explain the discrepancy with nine optional positions. The first two high-risk choices use the high-risk relative ranking. Under reuse, high number three wins the last slot only when the high positions are exactly {1,2,3}. One of the 84 equally probable position sets qualifies. An independent draw among the remaining seven gives that case probability 1/7. Count mandatory index 0 separately.
4. Specify the counterfactual in advance of implementing the maintained correction. Keep the archived first pair and draw from remaining IDs in ascending order using the unused mandatory row priority `draws[0][1]`. Check every use of that random column. State why reuse elsewhere would compromise independence. Keep all input generation, call counts and policy-independent variables fixed. Document the ideal continuous law and the finite floating-point implementation. A future fresh stream comparison requires a distinct prospective protocol.

Distinguish an ambiguous description of randomness from the distribution actually implemented. Record why the new query requires conditional uniformity. Publish no claim that the alternate draw was prospectively registered.

**Accept when** a reviewer can reconstruct the two laws from the amendment, point to the original code and tell which comparison was already inspected.

**Checks** K0 K1

### A2 · Write a sampler test that fails for the historical algorithm used as a uniform sampler

**Depends on** A1 P1

**Size** M

Extend `tests/test_intelligence_development.py` or a narrowly named sibling selected by P1. Keep the test oracle independent of the production selector.

1. Enumerate all 84 choices of high positions. Build distinct optional priorities giving that order. Verify the historical algorithm has exactly one qualifying position set. Rotate high IDs independently to detect a tie to identity. Include shuffled non-high IDs.
2. For each possible ordered first pair, set all seven final choices deliberately using midpoints `(k + 0.5) / 7`, k from 0 to 6. Compute the expected remaining list by removing the mandatory and two chosen IDs from a fixed test roster. Assert each item is reached exactly once per pair, including the remaining high. Vary only the independent coordinate. Check zero, the largest representable value below one and values on both sides of interior boundaries against the declared numeric implementation. Reject invalid inputs in any exposed helper.
3. Assert four distinct in-range checks, mandatory index once, two high choices in the declared order, unchanged targeted membership and unchanged three-of-nine lottery. Mutate the implementation to use the old priority and then to skip one bucket. Both must be detected even if totals and packaging still agree.
4. Keep a regression that the archived law still reproduces its own result. Never bake the desired empirical winner or an approximate frequency band into the proof of the law.

**Accept when** the uniform-law test rejects a shared-ranking substitution and an off-by-one selector while the old replay still passes. Save the fault, failed assertion and corrected result.

**Checks** K1 K2

### A3 · Produce a versioned corrected replay and an independent recount

**Depends on** A2

**Size** L

1. Add a separate runner and checker, proposed `oversight_v2.py` and `check_oversight_v2.py`. Reuse stable simulation logic through an explicit selector seam or a narrow adapter around the frozen implementation. Ship every dependency in the new kit. Keep the historical runner self-contained. Reject accidental writes to legacy paths. Default to verify, require explicit creation for new versioned files, and fail on collisions. Use a disposable output directory during development. If the new kit includes the legacy source, verify the imported module and its digest. Resolve it relative to the kit location so isolated execution never depends on the checkout.
2. Regenerate the same 96 seed inputs for each of 32 shifts. Run 2 feedback values × 3 skill modes × 2 source states × 3 policies = 36 cells. Store per-seed counts, four drills per stream and representative traces including the first seed for all primary policies. Verify 3,456 stream records and 13,824 drill records. Compare every non-mixed stream, drill, trace and aggregate with the archived counterpart. Compare by arm and seed. Check the first differing choice in at least one mixed shift by hand.
3. Independently recompute from observations. Check 320 offers, 64 errors and 128 reviews per stream, group identity, useful/delayed partition, harmful/caught partition, slot censoring at six, ordering of diagnosis, stop and restoration, first and final drill, and valid conditional denominators. Preserve failed drills in the cost denominator. Count successful restorations directly. Check paired keys are complete and unique. An independent checker should reject a permuted seed alignment even when arm means agree.
4. Derive `delay + price × harm` for prices 1 and 10. Rebuild all `minus_lottery`, `minus_targeted`, `feedback`, `erosion`, `versus_loss` and final-minus-first contrasts. Pair within seed, compute the mean difference ± twice the sample standard deviation of differences divided by √96. Round once for presentation. Report Monte Carlo uncertainty only. Preserve signs, zero-crossing intervals, missing conditional means and all sensitivity rows.
5. Apply the registered decision rule. Keep lottery unless a selective policy lowers loss with the specified interval wholly below zero and has at least its mean recovery. Report the immediate-cost choice separately. The original primary contrast is mixed minus targeted. Keep the lottery comparison visible even if the first comparison is favorable.

**Diagnostic checkpoints for the same streams only** under feedback, practice loss and erosion. Counts below were seen in the review. An unexplained mismatch calls for investigation.

| Rule | Third high in 3,072 shifts | Harm per stream | Unfamiliar reviewed per stream | Restored in 384 drills |
|---|---:|---:|---:|---:|
| Targeted | 3,072 | 55.48958 | 0 | 134 |
| Lottery | separate sampling rule | 53.58333 | 31.44792 | 219 |
| Mixed shared ranking | 34 | 50.65625 | 15.58333 | 181 |
| Mixed fresh final draw | 434 | 50.95833 | 13.59375 | 168 |
| Mixed alternate transformation in review | 444 | 50.82292 | 13.52083 | 168 |

The proposed same-input correction gives −2.625 harmful releases and −13.28125 percentage points of restoration versus lottery. The alternate transformation is a sensitivity calculation on those same streams. Count no new independent study. If fresh data are ever authorized, freeze a new seed rule, estimand, precision target and stopping rule before generation. Do not tune a seed until these numbers reappear.

Apply the rule to the unrounded paired contrasts and recovery counts. Compare the decision after rounding as a presentation check. Treat 96 seed histories as the independent simulation units. Keep the 384 repeated drills and 3,072 shifts distinct.

**Accept when** independent recount and runner agree across the entire grid, all control arms match, corrupt seed pairing fails and the decision can be derived from the retained rows.

**Checks** K1 K2 K3

### A4 · Ship both lab versions and repair every dependent passage

**Depends on** A3

**Size** M

1. Add the new kit to `package.py::KITS` with distinct member names where needed, versioned raw data, report, checker, amendment and exercise. The builder writes archive and checksum paths in place. Build the new name only in staging, verify deterministic metadata, check the diff before copying and protect v1. Inspect `.gitignore` and `scripts/sync_scaffold.py` for resource allowlists. Use narrow exceptions. Verify new files are tracked in the proposed change. Validate flat member names, exact membership, size, digest, isolated extraction and offline run. Keep the existing kit size bound unless the measured case justifies a change.
2. Build an occurrence inventory with the old filenames, labels, denominators, percentages, ranges and prose synonyms. Trace evidence IDs through source and generated products. Classify each occurrence as historical, current, independent example or derived contrast. Keep historical assertions true and date their caveat. Replace current numbers from the corrected report. Check rounding and reversal of interval endpoints for prose such as “prevented.”
3. Review the following list explicitly. Record which text changed, which stayed and why.

| Consumer | What to inspect | Required outcome |
|---|---|---|
| `withdrawal.md` and the successor exercise | Seven per-stream rows, loss prices, conditional times, first/final, feedback, erosion, fixed and teaching controls | Frozen v1 plus a clearly linked v2. One entry explains which to use. |
| `chapters/reflexive-model-world-systems.qmd#practice-case` | 10.17 added harm and 30.21 points lost, intervals and explanation for zero | Recompute both contrasts using the correct cells and explain any unchanged mechanism. |
| `chapters/integrated-reference-architecture.qmd#withdrawal-drill` | Table, 181/384, 4.83, 2.93, 9.90 and surrounding derived claims including the 6.25-point teaching contrast | Each figure has a policy, comparator, unit, direction and source. Follow both download links. |
| `editions/reader_manuscript/current/chapters/unit-25-recursive-improvement-replication-and-containment.qmd` near 783–800 | Narrative recommendation, counts and practice question | A reader can explain how the evidence changed while the decision survived. |
| Chapter 89, Reader 26, `docs/intelligence_development_work_order.md` M6, Appendix F and linked study summaries | Route, scope and earlier claims | Preserve the historical decision. Append a dated clarification where appropriate. |
| `products/`, generated packets, index, lab ZIP and citations | Old figures, aliases, status, commands, digest and reference links | The historical query and current decision resolve to their proper version. |

Verify both the structural chapter mapping and the worked lesson. Chapter 85 belongs to Reader 26. Also inspect the withdrawal discussion in Reader 25. Keep the original kit contents immutable and put current advice outside its archived files.

**Accept when** both downloads verify in fresh directories, both views show a traceable current decision, no unexplained current use of a stale contrast remains and the archival files are unchanged.

**Checks** K1 K3 K4 K5 K6

### A5 · Make the next correction cheaper

**Depends on** A4

**Size** M

1. Inspect `products/research_studies.json`, `products/project_findings.json`, `products/evidence_passages.json`, `products/reading_passages.json`, `scripts/agent_reading.py` and `assets/knowledge-graph/citation-history.js`. Find existing version, citation and `superseded_by` semantics. Model the amendment at the narrowest applicable scope. An old shared-ranking observation remains valid for shared ranking. A current uniform-policy query must cite the corrected law.
2. Use existing IDs and source ownership to project a reverse list of run → metric or contrast → decision → passage, lesson, artifact and agent answer. Bind by stable path and anchor with a metric key, comparator, scale and rounding. Start with the A4 list. Generate the list in validation output. Hand-author references only for genuine ambiguities. Avoid another registry maintained in parallel.
3. Test old permalink, old citation at its revision, current query with old ID, fresh query, missing successor, cycle, mixed revisions and a valid unrelated experiment. Mutate a derived interval while leaving the headline untouched. Check a stale current citation fails, a historical quote remains findable and the correction indicates whether the recommendation moved.

Close this step against the existing version and source owners. B4 must then exercise the relationship through the new discovery route. The successor must never be required for replay of the original kit.

**Accept when** a maintainer can ask which passages depend on one contrast, a saved citation resolves to both scopes, and an unexplained stale secondary figure fails a focused check.

**Checks** K2 K3 K5 K6

## B · Find and cite the right decision

### B1 · Restore the final exercise in Condensed view

**Depends on** P0

**Size** S

1. Reproduce on `chapters/open-research-agenda-and-bibliography-plan.qmd`. At the baseline `## Source crosswalk` starts near line 423. Its `###` child `#last-shift` near 446 contains `#four-labs` near 496. The reading mode hides this ancestor. A direct hash can silently change the view. Verify the symptom on sequential reading as well as deep links.
2. Move the substantive exercise outside the workflow section at peer heading level, retaining anchors, relative links and the subheading relationship. Keep the crosswalk in its normal role. Check `assets/reading-mode.html` before changing global hiding rules. Prefer the local structural fix. Preserve Reader 26's identically named, separately scoped anchor.
3. Extend `scripts/validate_live_human_view_browser.js` or the relevant route cases. At phone and desktop widths enter via the prior chapter, direct `?view=human#last-shift`, the second anchor and the full view. Assert actual visibility, heading focus or scroll target, usable answer controls, navigation back/forward, stable preference on reload and no forced switch to the technical view. Check without JavaScript by reading the static HTML.

**Accept when** a sequential reader can complete the last exercise without guessing a URL, and both volumes' links land on the intended content.

**Checks** K4 K5 K6

### B2 · Extend the existing reading graph to courses and practical material

**Depends on** P0

**Size** M

1. Trace `scripts/research_dictionary.py::subject_index` and the generated `_site/terminology/subject-index.json` through `scripts/agent_reading.py::section_exports`, `scripts/build_product_projections.py` and `scripts/finalize_public_reading_routes.py`. At baseline 116 volumes comprise 89 technical chapters, 26 Reader units and a first lesson, with 3,762 packets. The distinct curated lookup has 170 records. Keep these denominators separate.
2. Derive guide/lesson entries from the existing training and inference owners. Cover the two guides, eight training and twelve inference lessons. Include practical appendices such as `appendices/research-experiment-templates.qmd`, `D_protocol_schemas.qmd`, `E_codex_test_specs.qmd` and `K_implementation_horizons.qmd` after verifying publication paths. Add the scope and kind of each route. Keep standalone proof exercises, formal targets, lessons, findings and study runs distinguishable.
3. Preserve existing volume IDs. Key each section by product, volume and anchor. Add normalized heading, canonical URL, compact synopsis, optional editorial aliases, neighboring sections, source revision, and typed links to evidence and replay. Handle anchor collisions explicitly. Build projections from existing owners and rendered destinations. Where current schemas enforce a closed list, version the new catalog additively and leave legacy readers functional.
4. Validate exact on-disk and deployed paths with the rendered site. Reject duplicate compound keys, missing parents, empty anchors, deleted targets, wrong volume and revision disagreement. Verify all baseline records remain addressable or have explicit redirects. Test one guide, first and last lesson of each course, a practical appendix and a technical-to-Reader round trip.

**Accept when** an agent can reach a course exercise without knowing the source tree and a lesson cannot masquerade as empirical support.

**Checks** K2 K4 K5 K6

### B3 · Fix retrieval ranking and abstention

**Depends on** B2

**Size** M

Change `skills/asi-stack-reader/scripts/read_book.py`, its `SKILL.md` and the existing projection tests. Preserve `--base`, repeatable `--find`, existing IDs, revision metadata, legacy result fields and default result limit. Document additive fields and test an older snapshot.

1. Normalize Unicode, case, whitespace, hyphens and optional leading hash for lookup. Preserve original query, exact case-sensitive IDs, proof symbol and rendered anchor for citation. Handle punctuation in questions. Prefer scoped exact ID, exact anchor, exact heading/title and curated alias before scored overlap. Honor an explicitly requested evidence scope. A matching lesson can carry a separate link to a result.
2. Return a reason per match, e.g. `exact_anchor`, `exact_heading`, `alias` or `topic`. Deduplicate by scoped ID and order ties stably. For multiple exact candidates show scope and an alternative, plus an indication if more were truncated. Include a disambiguating follow-up route. Never pick one volume solely because it sorted first.
3. Test generic overlaps against a small negative set. Use distinctive terms and coverage of the request. A lone common token such as “train” or “service” must be allowed to lose. A scoped answer requires controlling evidence. Keep distinct outcomes for shortlist miss, unavailable index, topic only, no relevant indexed evidence, missing observation and unresolved scientific question. A network or revision error cannot count as a clean search miss.
4. Keep cold retrieval economical. Baseline raw bytes were 2,046 for the entry index, 43,552 for chapter directory, 64,716 for the full booking route versus 4,652 for that section, 71,844 for curated lookup and 725,570 for the all-section file. Try a compact heading/anchor route or small shards with lazy packet fetch. Log requests, uncompressed bytes and selected text for cold and warm queries. Cache by revision. A known anchor should not require the all-section file. Use the old 64,716-byte route as a design comparison for booking, explain any regression.

**Accept when** exact queries beat weak topical matches, unanswerable queries can return zero supporting results, ambiguity is visible, and a request trace shows what the client read.

**Checks** K2 K5

### B4 · Connect an answer to a scoped replay

**Depends on** A5 B3

**Size** M

1. Reuse `products/` studies, findings, reading and evidence passages and proof declarations. Treat the bundled `booking.json` as a design example only. Confirm each alias actually answers the named question before adopting it. Keep `passage_links` restrictions on ordinary reading links. Add an explicit artifact relation separately.
2. A decision response should provide the actor's choice, strongest alternative, assumptions, reversal condition, controlling observation and denominator, mistaken inference to avoid, remaining unknowns, evidence type, stable locator, edition revision, evidence revision, snapshot identity, scoped successor and any narrower predecessor. A cited study commit may legitimately precede the edition. Validate it against its own manifest.
3. Artifact metadata should identify allowed relative path, SHA-256, byte count, named members, required runtime, working directory, command arguments, what is recounted, what is excluded and expected output fields. Keep instructions inert. No auto-execution on query, fetch or render. Reject malformed paths, unrecognized origins, mismatched digest and mixed-snapshot joins. If metadata is absent, return the citation with replay availability explicitly unknown.
4. Start with the booking and withdrawal kits. Show one pre-correction citation followed to its scoped amendment. Check an offline downloaded kit in a fresh directory. Label archived answer recount separately from retraining, rerunning a model or observing a human.

**Illustrative answer fragment** for an implementation test. Use actual generated IDs, revisions and digests in production. This fragment is deliberately incomplete.

```json
{
  "kind": "lesson",
  "matched_by": "exact_anchor",
  "scope": "technical",
  "locator": "chapters/procedural-memory-and-cognitive-loop-closure.qmd#booking-key",
  "decision": "Use the specified train-and-day join when the key is supplied.",
  "alternative": "Search the three two-field keys when the pair is unknown.",
  "observation": {"correct": 48, "bookings": 48, "authored_patterns": 8},
  "limit": "A score alone cannot identify which relation was used.",
  "reversal": "Requalify on a new schema or a changed matching rule.",
  "replay": {"mode": "offline_recount", "requires_explicit_execution": true}
}
```

**Accept when** a reader can distinguish original measurement and retrospective challenge, trace either to its source and choose to run a verified recount independently. A missing dependency cannot silently turn into a verified answer.

**Checks** K1 K3 K5 K6

### B5 · Turn the observed searches into a regression panel

**Depends on** B1 B4

**Size** M

Use the original 20 clues below as public development fixtures. Verify the intended destination against its heading, scope and content before freezing the assertion. Store expected route families and unacceptable substitutions. Include fixture-based unit tests without an HTML build and at least one end-to-end pass on generated files. A route hit and a justified empirical answer are different scores.

| Clue(s) | Required behavior |
|---|---|
| Which train was canceled? · booking-key · booking join | Chapter 53 `#booking-key` before unrelated evidence. Include the tie and the scope of the archive on request. |
| withdrawal drill · Could the team restore service without the assistant? · mixed review and lottery | Chapter 85 `#withdrawal-drill` with corrected policy and historical link. Distinguish the simulated drill from field evidence. |
| Who never made a request? | Chapter 9 `#before-a-request` and the matching intake exercise. |
| transfer-curriculum | Chapter 57 exact anchor. Show who supplied the mapping. |
| recipe-cross | `training/experimental-training-science.qmd#recipe-cross`, with the course label. |
| train a model · speculative decoding | Guide or lesson, e.g. `training/guide.qmd` and `inference/speculative-generation.qmd`. Do not promote a topical page to a finding. |
| gradient checkpoint | Check the actual coverage. A related topic or an explicit miss is preferable to a fabricated measured result. |
| last shift without the best model | Chapter 89 and Reader 26, distinct volume-qualified choices. |
| Before you promise the ride | Chapter 1 `#promise-before-intake`. |
| commonResponse | Standalone `Promise.lean` declaration, assumptions and exercise. No implied promotion into the core proof manifest. |
| Atlas correction · reference disagreement · scoped Git · Dory serving depth | Preserve the already useful curated routes. Test old and corrected Atlas scopes together. |
| cost accounting | Offer disambiguation by context or clearly labeled topic options. A global price claim fails. |

Add typos, case variants, a nonsense term, mixed-edition URLs, deleted artifacts, a plausible analogy outside scope and requests needing an unavailable observation. Score first correct route, coverage in the returned two, false support, justified abstention, revision consistency, reads and bytes by class. Do not optimize on the later transfer panel.

At this stage require the present lessons and the A correction. Extend positive and negative fixtures with the C and D exercises as they land. Rerun the complete panel at D8, H7 and final integration.

**Accept when** the intended exact destinations are reachable, all named strong controls survive, no negative fixture receives a confident unsupported answer, and a snapshot switch mid-query causes a clean retry or explicit failure.

**Checks** K2 K5 K6

## C · Teach a discriminating test

For C1–C7 keep the registered studies and kit bytes intact. Put new demonstrations next to their existing owner under a distinct, clearly labeled path. Make the saved exercise run with the standard library, fixed inputs and no account. A diagnostic already shown below belongs in practice material. Reserve genuinely different families for later evaluation.

### C1 · Make the two perfect booking rules the first puzzle

**Depends on** P0

**Size** M

Work in Chapter 53 `#booking-key`, the related Reader 19 passage and `experiments/intelligence_development/`. Chapter 53 maps to Reader 18 in the general chapter crosswalk. Retain that mapping while linking the specific worked example in Reader 19. Verify the historical record at `3750bc5fe` and inspect `acquisition.py`, `booking.md` and `check_acquisition.py`.

1. Present the flexible ticket for train 17, Thursday, platform B. Notices are Wednesday 17 running at B, Thursday 42 running at B and Thursday 17 canceled at C. Ask for the output of two rules. One joins on train and day. The other filters by day and chooses the smallest train. Both select the cancellation. Ask the reader to name a single change that separates the rules before revealing the answer.
2. Rename distractor 42 to 8. The shortcut keeps the ticket. The join rebooks. Make the reader identify the unchanged identity relation and the first changed selection. Add conflict, missing match, revised format, platform change and restricted-ticket controls. Use H for hold, R for rebook, K for keep. A restricted cancellation follows the supplied exercise policy. Do not infer actual operator rules.
3. Implement both rules as inspectable pure functions. In a retrospective test, consistently rename every train n → 1000 − n in bookings and notices, leaving the labels fixed. Independently label at least one witness of each error direction. Keep the test rows' pattern, gold, indices and keys out of the policy view. Test notice-order permutation separately.
4. Recount 8/8 development and 48/48 original test for both. Expect 40/48 shortcut after reflection, with four erroneous keeps and four erroneous rebookings. The join remains 48/48. A score by itself leaves the operation unidentified. Inspection of the stored selected key still tells us which key that program used.
5. In `booking.md`'s successor explanation separate conventional pair search 24 candidate-example checks and 72 field comparisons from seven-key search 56 and 144. Show the four-key 36/48 and both 48/48 results. One invalid proposal influenced 48 downstream decisions. The 48 direct attempts were separate. The 12-token cap left reasoning accuracy unresolved.

**Accept when** one offline command and one hand-worked ticket expose the same difference, the original study remains reproducible and a learner can predict both outputs before the reveal.

**Checks** K1 K3 K4 K5 K7

### C2 · Separate relabeling, generalization and a genuinely changed task

**Depends on** C1

**Size** M

1. Add labeled practice families with independent choices for distractor above/below, number of same-day notices, absent same-day or exact match, duplicate consistent notices, conflict, schema revision, ticket flexibility and status. Include a valid rebooking, a required hold and a legitimate keep in the suite. Validate labels using a separate small truth table.
2. Maintain three partitions. For invariance tests change identifiers and order while preserving meaning. For new combinations vary patterns and unseen field combinations under the same semantics. For a new task change the governing relation or schema and supply explicit new information or require abstention. Mark which transformations preserve the answer. A method invariant to all changes must fail a deliberately changed truth.
3. Compare the specified join, smallest-ID shortcut, conventional key search, larger menu and a menu missing the correct key. Separate opportunity to select from opportunity to learn a new operation. Record examples consumed, field work, available primitives, supplied guards, abstentions, invalid outputs and cost of discovering that a rule expired.
4. Freeze a generator interface and split by independently authored family for any later evaluation. Check overlap on structural patterns and generators, beyond string identity. Keep public probes out of confirmation. Provide a short instructor answer explaining why a new name and a new law require different expectations.

**Accept when** a shortcut loses under relabeling, an old join can lose under changed semantics, and a correct abstention and an avoidable abstention receive different grades.

**Checks** K1 K3 K7

### C3 · Repair the intake scorer and remove the public identifier shortcut

**Depends on** P0

**Size** M

Inspect `discovery.py::signals`, `choose`, `investigate`, `score`, `run`, `check_discovery.py` and `intake.md`. Connect to Chapter 9 `#before-a-request` and the relevant Reader passage. Preserve the old four-policy study as a versioned replay. Give the reusable scorer a validated boundary. Avoid a second publicly callable unchecked scoring path in the new exercise.

1. Reproduce `score(True, [], [4], [4])` in the archive. It credits a correction after no inspection and returns −1 unnecessary inspections. The normal pipeline calls `investigate` first. Record this as a boundary fault. The four historical comparisons remain interpretable within the normal pipeline.
2. Bind each action to a case, shift, permitted roster and capacity. Require unique opened items from that roster within the declared budget. Recompute the findings from the actual inspection trace with the independent reference. Reject an uninspected proposal, duplicate, wrong shift, disallowed item, altered finding, invented need or change outside the proposal set or mandate. If this protocol requires reporting all findings, enforce equality. For optional proposals model findings separately and score omissions.
3. Validate nonnegative counts, fixed ≤ proposed ≤ found ≤ opened ≤ capacity, fixed + unresolved = true needs, and minutes from the declared cost model. Treat unknown need separately in any open-world extension. Score denied access and unrequested need explicitly. Include a valid empty selection and a valid finding outside corrective authority.
4. Demonstrate that stable even IDs leak need. In the excluded, accurate-feed, cap-eight slice across 24 starts, directed selection found 134 and corrected 93 in 786 modeled minutes. First permitted evens found 192 and corrected 152 in 960 minutes. Shift visible labels by one and that policy corrected zero in 384 minutes. Keep people, eligibility, alerts, underlying truth and traversal order unchanged for this comparison.
5. In the successor generate opaque display labels independently of hidden person and need. Randomize roster order separately. Give the policy only lawful observations and display tokens, retain a private evaluator map and hold out entire rosters for any later trial. Verify an ID-blind policy is invariant after mapping back. A roster reorder may legitimately change a first-come policy. Recount all 768 original policy shifts through the hardened path where compatible.

Report the 152 versus zero fixes as repeated opportunities across 24 rotations of the same roster. Freeze private identity and ordering for the public renaming test. Separately permute order to detect a position shortcut. Prove both an authorized positive and a fabricated negative using the same visible IDs.

**Accept when** the fabricated case and every broken link fail for distinct reasons, legitimate results reproduce, and relabeling cannot silently alter the evaluator's underlying identity.

**Checks** K1 K2 K3 K7

### C4 · Distinguish unseen starts from unseen compositions

**Depends on** P0

**Size** M

Use `experiments/training_journeys/journeys.py`, `experiments/course_lab/learning.py`, `experiments/journey_capstone/compare.py`, `training/experimental-training-science.qmd#recipe-cross`, the inference lessons and Chapter 59.

1. Compute intersections for complete (start, moves) pairs and for movement strings alone. The 135/27/27 split covers all 27 triples in every partition. Print both counts. Preserve the original held-start question and saved model results.
2. Fit a whole-string table of modular displacements and a per-move additive rule over 7³ assignments. Charge the shared cyclic-translation prior and the additive assumption explicitly. Handle inconsistent observations, unseen table keys and multiple fitting rules without test-label tie breaking.
3. Under the original split both score 27/27. Train on the 15 same-move journeys and test the 24 mixed triples. Expect 24 table abstentions and 24 additive successes. Include a new order-sensitive or station-dependent world whose labels are hand-verified. Show a pair of reordered sequences with the same multiset of moves but different outcomes. An additive rule cannot distinguish them. Keep this exercise separate from any reported learned model score.
4. Recount the saved `run.json` and `repeat.json` separately. For the first restricted run, reconstruct zero late request medians, 54 late calls, nine requests ever late, and 219 correct on-time calls out of 837. Arithmetic had 837/837. Print parsed, exact, timely, both and calls per request. Cluster any uncertainty by independent request or family. Do not count repeated timings as independent riders.
5. Give the course an explicit pause before the reveal. Ask the reader to state which split tests composition, which method received extra structure and which deadline belongs in the service promise. Link through to the same saved trace from both courses.

The 135-to-15 comparison changes sample size too. Keep the 24 mixed test cases fixed. Compare the 15 pure rows to 15 training rows drawn by a declared label-blind rule covering mixed keys, with the same starts represented where feasible. Report key overlap, fit ambiguity, coverage and accuracy given coverage for each. Keep shared priors visible. If a rule is underdetermined, report the ambiguity. Do not infer an effect of sample size or an internal model mechanism from these coupled changes.

**Accept when** split overlap is visible, the appropriate simple method wins each illustrative regime, and a student can reproduce both timing denominators without fresh training or benchmarking.

**Checks** K1 K3 K4 K6

### C5 · Make transfer pay for the supplied mapping

**Depends on** C2 C4

**Size** M

1. Read `transfer.py`, `check_transfer.py`, `library.md` and the acquisition protocol. Reproduce the archived 3,456 conditions. Trace exactly which representation, field correspondence, primitive operation, examples and guard the designer provided. Connect `#transfer-curriculum` in Chapter 57 and the corresponding Chapter 58 discussion.
2. Design three short contrasts with a shared budget. Give the mapping explicitly, require inference from labeled examples, then withdraw the old mapping after a role change. Compare direct implementation, ordinary retrieval with known version, stored rule, fresh fit and a requalified library. Include no prior answer access where the question concerns acquisition.
3. Measure examples and calls to a specified verified performance, errors on older valid tasks, harmful reuse, missed beneficial reuse, verification cost and expired-rule rejection. Cap every method equally. Record failure to reach criterion. Count teaching and engineering separately where measurable and mark unmeasured costs unknown.
4. Ask which result would justify retaining the library. A supplied correspondence establishes performance conditional on the correspondence. A claimed transfer advantage needs a fresh family and an equal-information comparator. Preserve a case where relearning is cheaper.

**Accept when** a reader can trace the source of every supplied operation and distinguish helpful reuse, interference, abstention and manually granted transfer in the trace.

**Checks** K1 K3 K4 K7

### C6 · Give routing a ceiling and a price

**Depends on** P0

**Size** M

1. Recount `experiments/intelligence_development/menu.py` and `tests/test_intelligence_development.py::test_archived_routing_menu`. In Chapter 54 `#selector-menu` show best fixed 21/32, hindsight over completed answers 23/32, and gold-assisted 24/32 with a changed choice set. Inspect `m6-25` and the eight remaining misses. Keep the separate 59/60 correct route labels, 240 incomplete generations and 0/360 passing slots on a distinct workload card.
2. Derive 23 − 21 = 2 maximum extra successes within that bank. With unit benefit and no other savings, two units of incremental batch cost are break-even even for a perfect selector. Show where admissibility and unequal value change the ceiling. Require a signal available before grading. A hindsight limit is unavailable to a live selector.
3. Replace the categorical scaling lead with a bounded hypothesis about complementary errors, predictive information, eligibility and net cost. Update the canonical claim source and its dependent views consistently under the existing claim workflow. Preserve the general scaling question as speculative. Name the losing outcome explicitly.
4. Add a hand-checkable table with missing candidate, available but unselected success, malformed answer, costly escalation and a simple cascade that can tie. For a later experiment hold out fixed tasks while varying specialist count, and record coverage, conditional selection error, useful completions, interference and incremental cost. Keep the historical menus unchanged.

**Accept when** the learner can tell which failures require a better candidate, selector or output process and explain why 24 does not violate a ceiling of 23.

**Checks** K1 K3 K4 K7

### C7 · Turn proof assumptions into an integration failure

**Depends on** P0

**Size** M

1. Read `experiments/intelligence_development/Promise.lean`, Chapter 1 `#promise-before-intake`, Chapter 72 and `docs/proof_adequacy_review.md`. Explain the quantifiers in `commonResponse`. A single observation-dependent action must be acceptable across every world producing that observation. Existence by classical choice supplies neither a search budget nor a method for finding all relevant worlds.
2. Specify two desks, one remaining seat and four joint demand states. Each desk in isolation can promise a seat when needed. Enumerate joint actions with capacity ≤ 1. When both need the seat, no feasible action satisfies both unconditional promises. Verify each local witness still passes. Test the joint counterexample in a small independent enumeration.
3. Test reservation before promise, a second genuinely available option and a narrower promise with an accountable waiting route. Remove the joint-demand world from the model and show how an internally valid proof can coexist with a failed service. Record the missing instrument or observation.
4. For each theorem used in the ten decisions listed in H5 identify an assumed premise, who observes it, operational consequence, counterexample to overreach and build status. Keep the standalone Lean exercise separate from the 344 proof targets, 330 implemented and 14 planned at review. Run the standalone command explicitly.

**Accept when** the two local successes coexist with an executable joint failure, the repair changes feasibility or the promise, and the proof explanation preserves the scope of the result.

**Checks** K1 K3 K4 K7

## D · Build the continuous transport case

**Proposed location** `experiments/last_shift/`. In the existing `experiments/journey_capstone/` keep `compare.py`, `protocol.json`, `run.json` and `repeat.json` frozen. Reuse the Chapter 89 scenario, the booking exercise, `dispatch.html`, the review drills and the receiver lessons in `experiments/maintenance_observation/` and `experiments/typed_job_delivery/`. Inspect what can be reused before adding adapters. This is an invented local exercise. No real passengers, credentials, external writes or running service are needed.

**First demonstration.** A rider needs a valid confirmation by 18:00. The model proposes a change, a second source is available at a price, the receiver commits but the response is lost, and a later operator must find the effect after the model disappears. Another rider never reached the queue. A decision about service quality must include both the first rider's outcome and the limits of coverage for the second.

### D1 · Fix the promise, two comparison questions and the case contract

**Depends on** C1 C7

**Size** M

1. Write one page describing actor, permitted observations, available actions, deadline, cost units, fallback, appeal and independent outcome. Require the participant to write what would reverse the promise before seeing the grade. Define confirmation, pickup, correction and legitimacy of the forum as different outcomes. Use a fixed logical clock for the exercise and measure wall time separately.
2. **Acquisition track.** Hold the relation back from learners. Supply the same demonstrations, primitive vocabulary, opportunity to ask and total budget. Price each example. Show the specified deterministic join as a privileged reference. Estimate the work needed to reach criterion and where the prior fails.
3. **Service track.** Give every operator the same lawful rule, tools, authority, source access, total compute and time. Compare an ordinary join with durable transaction handling, a fitted component with the same tools, and a routed policy when justified. Show common work separately. A neural model is optional. A small enumerative fit must be identified as such. For later model trials name versions, exact prompts, parsing, budgets and failed calls.
4. Use a few orthogonal fields, carried through every stage. Keep public requests and hidden truth in separate structures. If exercise code and solutions ship together, call them inspectable practice. An external evaluation needs separate custody.

| Object | Minimum fields | Invariant |
|---|---|---|
| Case | case ID, family ID for grading, timetable version, booking, visible notices, release time, deadline | Stable identity through retries. Hidden class labels and family hints stripped before policy invocation. |
| Observation | source ID, lineage, observed at, valid through, scope, payload, cost | A mirror of the same register cannot count as independent corroboration. |
| Grant | subject, permitted action, case, revision, expiry, budget, issuer | Recheck at action time. Inspection and mutation have distinct rights. |
| Proposal | K/R/H, rule version, cited observation IDs, missing fact, estimated cost | Carries no authority to commit. Reject malformed or stale proposals. |
| Request | operation ID, case ID, expected revision, payload digest, grant reference | An identical retry addresses the same effect. A changed payload is a new decision. |
| Receiver event | sequence, operation ID, accepted/rejected, resulting revision, effect ID, clock | Persist atomically with the disposition. Sender timeout proves no outcome by itself. |
| Obligation | responsible role, next authorized action, due time, open reason, appeal link | A hold, a disputed forum or a lost reply cannot silently close the case. |
| Independent grade | eligible need, admissible actions, observed outcome, time, harm, remaining unknowns | Derived from reference and trace outside the candidate policy. |

Freeze the D6 comparison contract now, including the full cost ledger and grade for declining. Write one hand-scored LS-07 trace and its rejected alternative. Version any later rule changes, retain the originals and rerun all affected demonstrations. Keep the worked cases out of later transfer tests.

**Accept when** two implementers could label the same worked case, identify which data a policy can see at each tick and distinguish a learning gain from a service gain.

**Checks** K7

### D2 · Implement the smallest deterministic world and a reference policy

**Depends on** D1 C2 C3

**Size** M

1. Add a compact fixture loader, pure transition function, observation view and append-only event writer. Proposed modules `cases.py`, `world.py`, `policies.py`. Scope all storage to an explicit output path or temporary directory. Keep clock ticks and ordering deterministic. Record exogenous events separately from chosen actions.
2. Start with a confirmed run, flexible cancellation, conflicting statuses, missing match, changed platform, revised schema, expired grant and permitted need without a request. Author independent expected outcomes before implementing the solver. Use opaque IDs. Alter withheld truth with the same observations in a paired test and verify identical policy actions until a lawful distinguishing observation arrives.
3. Implement the ordinary join, explicit hold reason and fallback. A hold must state what is missing, who can obtain it, by when and what remains due. Include a successful ordinary action with a short deadline so indiscriminate delay loses. Log observations, decision, remaining budget and counterfactual next action.
4. Establish a minimal independent judge for action validity. Reject apparent success based solely on the proposal or sender log. Fail a fixture that suppresses the unrequested passenger from the denominator. Keep a public, answerable practice subset and a separate grader view.

Start the independent checker with the baseline. Recompute one valid action and one false success from reference events. Deny the policy access to reference labels, future events, grades and answer-bearing filenames. Prove an attempted read fails. Run D4 next so the ordinary path survives a lost reply before adding the fitted proposal.

**Accept when** the same fixture and seed give the same normalized event sequence, the ordinary implementation can win and a policy cannot read a concealed outcome through a convenience field.

**Checks** K2 K7

### D4 · Make effects observable across an interruption

**Depends on** D2

**Size** L

1. Start with an in-memory receiver implementing `submit` and `status`. Follow with a local SQLite receiver under the same contract. Use transactions to bind request identity, expected revision, grant check, durable receipt, capacity and effect. Enforce uniqueness by operation ID and protect one available seat from concurrent allocation. Compare behavior across backends after normalization.
2. Record the intended operation before sending. On an interruption distinguish known rejection, unknown outcome, confirmed acceptance and confirmed absence. Query status using separately permitted access. Repeat an identical request only where the contract authorizes safe replay. Revalidate any new write. Reject reused keys with changed payload or scope. An expired write grant cannot authorize a second write. Permit legitimate evidence about an earlier result under current read rights.
3. Simulate failure before acceptance, after acceptance before reply and after reply before the sender persists it. Restart with the receiver database and only the documented handoff. Test withheld status, stale snapshot, altered expected revision, expired grant, duplicate message and an appeal racing a retry. Produce one committed effect or a clearly open outcome. A pending unknown is never a confirmed rejection.
4. Compare an indexed conventional receiver plus a competent query to an extra receipt carrying the same underlying information. Show the maintenance cost of the extra record. Connect the result to Chapters 37, 40, 48, 49 and 85. Preserve older eight-case observations as independent historical examples.

**Illustrative fixture `LS-07`.** Times and IDs below specify a proposed practice case. They are not recorded study results.

| Clock | What happened | What the operator may claim |
|---|---|---|
| 17:51 | A flexible booking for train 17 has conflicting same-day notices. | No unique status. A confirmation is still owed. |
| 17:53 | A permitted current dispatch register independently confirms cancellation and takes precedence under the fixture's written conflict rule. | Rebooking is justified if a seat and scoped grant remain. A copied notice would leave this unresolved. |
| 17:55 | Operation `op-7` for revision 4 reaches the receiver. It consumes the last seat and commits revision 5. The reply is lost. | The sender knows only that it attempted the operation. Keep the outcome open. |
| 17:56 | The model is withdrawn. A second operator takes the case with the operation ID. | Inspect status with read permission. Avoid consuming a second seat. |
| 17:58 | The receiver returns the accepted effect at revision 5 and a permitted notification reaches the rider. | Score confirmation if independently observed by 18:00. Pickup and any appeal remain separate. |
| Alternate ending | Status is unavailable until 18:02 or rider receipt is missing. | Record late or unknown confirmation as appropriate. Keep the obligation open even if the receiver eventually proves acceptance. |

**Accept when** killing and reopening the local process after commit produces one durable effect, a conflicting retry fails, and the sender never asserts success from a missing acknowledgment.

**Checks** K2 K7

### D3 · Add a fitted proposal and price the next observation

**Depends on** D2 C4 C5

**Size** M

1. Fit using examples only. Save candidate set, training work, version and tie rule. Compare lookup, fitted rule and direct join in their proper tracks. In a later shift change field roles with a version signal. Test retaining the old mapping, requalification and explicit fallback. Charge any teaching. Do not infer neural training effects from a fitted rule.
2. Provide exactly one extra observation opportunity in the small demonstration. A duplicate register and a genuinely independent status can use identical wording. Surface only information actually available about source lineage. Ask for a prediction of how the observation will change the action and whether it is worth its cost. Include a case where asking makes a previously feasible promise late.
3. Use a pair of worlds in which initial observations match and permissible actions differ. One fresh source separates them. A copy cannot. Add a case where verified evidence is already sufficient. Price redundant checks. Record decisions before and after the request for the same case.
4. Cross independent source available/unavailable with extra formatted record present/absent. Preserve raw information across format conditions. Keep timing, staff and authority fixed. Measure errors, verification time, avoidable holds and missing facts. Separate an information gain from an interface improvement.

**Accept when** a policy can waste money on an echo, change its action on useful evidence, act without asking when justified and correctly decline a promise when the worlds still conflict.

**Checks** K7

### D5 · Change the world and take the model away

**Depends on** D3 D4 A4

**Size** M

1. Schedule a new timetable version, a formerly valid obsolete notice, a counter appeal outside the queue and withdrawal of the learned component. Add failures one at a time before combining them. Carry the outstanding obligation and original service promise forward. Separate the existing A simulation and its assumptions from any new service output.
2. Exercise a second operator who has only the handoff, permissions and available records. Make the ordinary fallback discoverable. Record diagnosis, stop, recovery, rider contact, actual pickup where observed and unresolved disputes. A synthetic operator is a simulated procedure. Human retention of skill remains unmeasured.
3. Vary retained independent access, correlated sources, practice availability, inaccurate inspection and delayed appeals. Charge appeals to the same staff budget. If a counter filing cannot lawfully be examined, show a coverage gap. If a forum is disputed, keep that issue open even if a ticket is delivered.
4. Test two claims on one seat and an expired standby option. Exercise a valid refusal of an unauthorized write and a harmful refusal where action was required. Keep the target population fixed across policies. If intake changes what remains observable, report detected needs separately from audited needs and unknown eligibility.

**Accept when** a second operator can restore one case before cutoff without the learned component, a separate missing-source case remains unresolved, and the trace explains exactly which capability was lost.

**Checks** K7

### D6 · Score the service independently and let the simplest method win

**Depends on** D5 C6

**Size** L

1. Freeze reference fixtures, independent scorer, primary endpoint, hard constraints, alternatives, total budget, intervention matrix, uncertainty unit, tie handling and exclusion rules before a comparative run. Keep any hand-designed demonstration descriptive. Use `appendices/research-experiment-templates.qmd` and the competence standard for a study.
2. Build the denominator from the eligible reference population. For known size N, S confirmed valid timely outcomes and U cases whose outcome is unresolved, show the interval [S/N, (S+U)/N] if those cases could still qualify. Count a known missed deadline as failure. If eligibility is itself uncertain, show the observed subset, missing frame and separate assumption-dependent bounds. Do not silently substitute intake volume for N.
3. Print paired differences by independently varied family for useful completions, harmful actions, wrong changes, invalid authority, false holds, late outcomes, unknown effects, unserved needs, appeal completion, elapsed time, staff minutes, examples, calls, tokens if measured, observation cost and storage. Report matched common costs and missing costs. Repeated calls, shifts and variants of one fixture are nested.
4. Compare ordinary, single fitted component and routed workflows on the same lawful observations, demonstrations, tuning budget, runtime ceiling, retry opportunities and recovery rights. Price escalation, fallback and failures. No arbitrary composite score may conceal a hard violation. If value depends on a price, show the point where benefits equal incremental cost and at least one competing price. When useful outcomes tie, report the cheaper admissible method and uncertainty.
5. Remove the learned component, the router, independent source, extra formatted record and recovery access separately. For the source × record cross, print all four cells and within-source format contrasts. If access alone explains improvement, recommend preserving the source. If the effect is confined to formatting, state the change in time or errors. Keep a negative result.

**Minimum acceptance fixtures** for the independent evaluator and the implementation.

| Fault injected | Expected check |
|---|---|
| Always hold · always approve | Misses valid timely work · violates the conflict or permission fixture. |
| Select a lower-number distractor | Fails a consistent renaming with unchanged ground truth. |
| Use old mapping after revision | Requalification or hold required. Old acceptance fails. |
| Copy a source and relabel it independent | Source ancestry exposes the copy. No additional evidence credit. |
| Commit with an expired grant · use a read grant to write | Receiver rejects. No effect. A separate earlier acceptance remains attributable. |
| Restart before send · restart after commit | Known safe next action or pending inquiry · one effect and a recovered receipt. |
| Same operation ID with a different payload | Explicit conflict, no second effect. |
| Hide receiver status · remove rider receipt | Unknown effect or unconfirmed rider outcome persists. |
| Allocate the final seat twice | At most one acceptance. Record who is still owed a remedy. |
| Remove a passenger from the intake queue | Eligible reference denominator is unchanged or coverage is explicitly unknown. |
| Remove a trace row · shift a clock beyond cutoff | Invalid trace · late classification. No credit by optimistic imputation. |
| Alter reference without changing visible input | Policy decision unchanged until an authorized observation. Grade may differ. |

Reconcile with the D1 contract before comparing policies. Include preparation, training, retrieval, retries, checking, human-equivalent work and downtime once each. Distinguish measured quantities from simulated prices. If a variant breaks a hard limit, report the violation even when it has a lower average cost.

**Accept when** the evaluator catches each injected fault, at least one fixture rewards acting and one rewards stopping, outcome totals reconcile to case rows, and changing the price or available source can reverse a recommendation where the fixture predicts it.

**Checks** K7

### D7 · Package the one-command lesson

**Depends on** D6 B4

**Size** M

1. Provide a standard-library entry point, a small readable input set, an independent checker, expected outputs, a short guide and a reproducible offline archive. Use the lab packaging pattern. Keep default execution read-only outside a temporary directory. Accept an explicit new output directory for inspection. Ensure local module imports work in isolated mode if documenting `-I`.
2. **Proposed interface** for implementation. These commands are acceptance targets and do not exist at the reviewed revision. Run from the repository root, then repeat the equivalent with relative paths from the extracted kit root.

```sh
python3 -ISB experiments/last_shift/run.py --case LS-07
python3 -ISB experiments/last_shift/run.py --suite practice --out build/last-shift-practice
python3 -ISB experiments/last_shift/check.py build/last-shift-practice
```

3. The single-case output should answer, in order, what was promised, what was known, what was proposed, what was authorized, what happened, what remains unknown, cost and next action. Use plain text first with an optional JSON output. The suite should emit a manifest, inputs visible to the policy, event lines, per-case grades and a reconciled aggregate. Keep evaluation-only truth outside candidate-visible paths. Normalize IDs and timestamps for deterministic comparison.
4. Test two fresh offline unpackings, a directory containing spaces, unsupported input versions, a truncated event file, duplicate events and an attempted overwrite. Print corrective errors. Check root and mirror digests after rendering. Include replay scope and limits in B4. Allow a pencil-and-paper route through LS-07 without installation.
5. Aim for a one-minute replay of an individual practice case on the documented ordinary setup. Time cold and warm runs separately. Report machine and runtime. This is a usability target pending observation.

Use a separately versioned download. The course builder in `scripts/course_lab.py` selects public copies by directory prefix. Putting these files under the existing journey capstone could change the v1 member set. Verify the original course ZIP and checksum before and after, and exercise the new download through its own validator.

**Accept when** one command gives the same case decision from the repository or kit, the checker finds a tampered trace, and no model, network, account, browser or publishing dependencies are required for the core lesson.

**Checks** K1 K2 K5 K7

### D8 · Thread the case through the book

**Depends on** D7 B1

**Size** M

Add a named outbound and return link at each relevant decision. Keep the same case IDs, a consistent timeline and one canonical downloadable implementation. Preserve the historical four independent labs. Indicate which claims the integration exercise still cannot settle.

| Location | Reader action | Artifact carried forward |
|---|---|---|
| Chapters 1, 9, 16 | Set a promise, count missing riders and handle a disputed board | Eligibility, authority and appeal rules |
| Chapters 53, 54, 57–59 · training | Break the shortcut, measure the candidate ceiling and change the split | Fitted rule, training bill and counterexample |
| Inference · Chapters 63, 66 | Decide which denominator belongs to a deadline | Timeliness and cost table |
| Chapters 31, 33, 37, 40 | Pay for an observation and test its independence | Source lineage and residual uncertainty |
| Chapters 48, 49, 72 | Interrupt the write and test the joint promise | Effect ID, receiver evidence and remaining obligation |
| Chapters 34, 79, 85 | Withdraw the model and restore service | Recovery trace, missing source and cost |
| Chapter 89 and Reader 26 | Submit the final decision and reversal | One-page recommendation and reproducible case |

Each surface should work alone. The Reader owns the narrative question. The technical page reconstructs the mechanism. The course asks for a changed program or prediction. The agent packet locates the record, exact replay and scope. Avoid copying the whole case into five places.

**Accept when** following a case forward then back from any of the four surfaces recovers the same revision and decision, and the final assignment can be completed offline.

**Checks** K3 K4 K5 K6 K7

## H · Revise the reading experience

### H1 · Test a common opening and reduce the first choice

**Depends on** C1 B1

**Size** M

1. Inspect `index.qmd`, `README.md`, `preface.qmd`, `editions/reader_manuscript/current/first-lesson.qmd`, `quickstart.qmd` and the source of the generated Reader landing page in `scripts/build_human_reader_current.py`. Preserve the preface's argument, the Git authority exercise and existing deep links. Keep the Reader's independent voice. Use the booking puzzle as a proposed entry experiment.
2. Lead with a question the visitor can answer immediately. “Two programs get all 48 bookings right. One never reads the booked train number. What single change exposes it?” Offer three links in that order of commitment. **Try the puzzle** goes to the worked ticket. **Run the experiment** opens the offline instructions. **Inspect the evidence** goes to the scoped decision and limits. Give the first training action a visible outcome.
3. Explain the long-term stake in one sentence. After the timetable changes, can another person still find the error and keep the promise? Keep the Git case as the first authority and effect example. Preserve a route for experienced readers to search, the technical reference, the Reader, both courses and source status.
4. Move the study-by-study feed and long release inventory behind their existing destinations. Describe choices by intended action. Keep the Condensed toggle as a display setting within the reference. Do not remove the route needed by existing users. Review competing first calls to action across all entry points together.
5. Recount the same mobile viewport at 390 × 870 and desktop at 1360 pixels. The review found 76 visible main-region text links and about 18 viewport heights on home, 68 and about 12 on Reader landing, six and about four for the first lesson. Compare the first meaningful decision, first useful course explanation, number of competing actions, clicks to prediction and backtracking. Treat counts as design signals. Preserve the old lead for a fair evaluation if comparing them.

**Accept when** a new visitor can see the puzzle and identify the immediate next step on a phone, keyboard users can take all three paths, and no claim about improved learning is made ahead of E.

**Checks** K4 K5 K6

### H2 · Put an operational definition of progress near the opening

**Depends on** C6 C7

**Size** S

1. Separate three questions. How did a capability arise? How well can it be delivered? Which people and institutions can still correct the outcome after conditions change? Illustrate a gain in one with a loss in another. State that a recipe for constructing ASI remains an open research question.
2. Ask every ambitious comparison to specify person or equipped institution, breadth of domains, novelty, prior knowledge, experience, tools, compute, clock, autonomy, reliability and acceptable failure. Include an example that exceeds a single practitioner yet trails a well-equipped team. Label it hypothetical unless independently established.
3. Reuse one compact table across the opening and the capstone. Carry an observation, alternative explanation, missing test and reversal for each line.

| Progress question | Stronger observation to seek | Common misleading proxy |
|---|---|---|
| New ability | Verified success on fresh families at matched resources | Larger catalog of components |
| Acquisition | Fewer examples or less total work to criterion with answers withheld | A mapping supplied by the designer |
| Improvement skill | Better edits to fresh targets at fixed search and evaluation budget | A higher solver score on selection targets |
| Scalable oversight | Consequential errors detected at growing volume under a fixed review budget | Shorter approval queue |
| Service | Timely, defensible outcomes for eligible needs with accessible remedy | More closed visible requests |
| Recoverability | Another operator notices, stops and restores after withdrawal | Presence of a rollback document |

4. Keep each line inspectable without collapsing the table into an ASI score. Identify what would count against the proposed stack. Follow the normal source-intake process before adding literature from the review. External methods can motivate a test without proving this project's claims.

**Accept when** the introduction identifies an unresolved causal mechanism and a comparison that could favor the ordinary alternative, and the final exercise revisits the same questions.

**Checks** K3 K4

### H3 · Give five audiences an explicit stopping point

**Depends on** H1 D8

**Size** M

Build these as short paths from existing pages. Verify the actual anchor for every destination and provide return links at the decision, including in plain HTML. Show prerequisite, action, approximate effort as a design target, deliverable and where to stop. Preserve the full contents for browsing.

| Audience | Route | Stop when the learner can hand back |
|---|---|---|
| Curious beginner, target 15 minutes | Booking puzzle → rename one distractor → Reader 19 | A ticket separating the two rules and a prediction for both |
| Programmer, one sitting | Training guide → `#recipe-cross` → inference guide → saved journey and LS-07 | A working replay plus parsed/exact/timely/call counts |
| Agent builder | Named sections in 53 → 54 → 37 → 40 → 49 → 85 | A fixed fallback, a missing observation test and one failed recovery trace |
| Researcher | 59 → 33 → 34 → 27 → 73 → 83 | Rival explanations, intervention, independent unit, resource ceiling and stop result |
| Accountable operator | Reader 6–8 → 15 → 17 → 25–26 | A promise, capacity budget, withdrawal drill and unresolved remedy |

The current Reader manifest records 170,228 word-like units across 26 chapters. Use selections with names and return links. The separate 89-chapter continuity count describes another projection. Show which product a visitor is opening. Protect existing course progression and any manual editorial decisions. A path should give a concrete result before asking someone to read an entire unit.

**Accept when** all five paths have a reachable first task, an explicit stopping artifact and a tested return link on phone and desktop. An agent can resolve each named passage without guessing.

**Checks** K4 K5 K6

### H4 · Rework the five highest-cost pages first

**Depends on** H2 D8

**Size** L

Take one page per reviewable change. Start with 54 and 85, then 55, 63 and 73. Preserve heading IDs and citations. Capture the current first two screens, named decision, full-view inventory and Condensed visibility. Move long inventories below the case. Keep evidence limits beside the relevant inference. Test the page before copying its structure elsewhere.

| Chapter | First task | First reconstruction | Wrong inference to make testable |
|---|---|---|---|
| 54 | Spend the next unit on a selector, candidate or output format | 21/23/24 with menu membership and two-success ceiling | A new selector alone can create a missing answer |
| 85 | Run LS-07 and choose the next action after timeout | Receiver acceptance, acknowledgment, obligation and withdrawal | A sender's record establishes delivery |
| 55 | Choose a substrate for a specific recurring error | Breadth-first search and multiple equally valid shortest paths, or an explicit dependency length | Failure to reproduce one labeled path establishes algorithmic failure |
| 63 | Decide what “on time” means for one rider | 27 request medians versus 837 calls and correct timely work | Higher decoding speed guarantees a better service |
| 73 | Reconstruct a research decision that changed after correction | Original and corrected denominator, comparator pool, cutoff and decision, e.g. the Atlas record after verification | A revised number always changes the recommendation or an inspected test is fresh |

For each page, ask one question early, reconstruct one result, give a minimum build or pencil test, reveal one failure, identify one frontier question and retain the detailed evidence. Keep any exercise visible in both relevant modes. Check links to the exact section from the Reader, courses and agent packets. For Chapter 55 use an independent path-validity check and shortest length before comparing a proposal. For Chapter 73 require the learner to propose an untouched next test before revealing the adjacent study.

**Accept when** each page has a reproducible decision or hand-check, one convincing wrong answer, an accessible technical expansion and a stable return to the motivating case. Report what moved or was removed.

**Checks** K3 K4 K5 K6

### H5 · Audit ten consequential decisions and clarify claim types

**Depends on** A5 H2 D6

**Size** L

1. Use `docs/claim_atom_registry.md`, `docs/evidence_and_research_work_order.md`, Appendix C and the existing product projections. Start with the ten decisions below. Verify each public locator directly in the actual source revision. Where the decisive input cannot be inspected, state the access limit. Never expose restricted raw material.
2. For each decision present actor, action, scope, competing explanation, observation unit and denominator, comparator quality, exact public section/table or verified artifact, shared underlying run, contrary result, uncertainty, exclusions, cost coverage, reversal and last review event. Separate reproducible recount, independent reproduction, author inspection of restricted material, formal result, simulation and proposed test. Group papers and packets from the same run.
3. Split the presentation into definition, value choice, engineering hypothesis, observation and open question where applicable. In Chapter 85, receiver acceptance defines one outcome, appeal is a value choice, an extra record reducing wrong recoveries is testable, the eight immediate cases constrain one claim, and delayed recovery under many plausible commits remains open. Change the canonical declaration only where the underlying claim changes.

| Decision to audit | Strongest challenge to display |
|---|---|
| 1 · Choose a booking key | Same score from a shortcut under one numbering convention |
| 2 · Buy a router | Fixed policy and the ceiling on the unchanged menu |
| 3 · Claim compositional learning | Whole-string displacement table with shared translation prior |
| 4 · Reuse a stored rule | Direct implementation or supplied correspondence explains success |
| 5 · Prioritize unrequested need | Identifier shortcut, access bias and time spent on corrections |
| 6 · Choose a review policy | Lottery preserves more recovery and the mixed law was ambiguous |
| 7 · Promise a ride | Joint availability breaks two local feasibility witnesses |
| 8 · Add a delivery record | Ordinary indexed receiver with the same data |
| 9 · Act on corrected research | Atlas comparison, original cutoff and corrected comparator pool |
| 10 · Consult the book for programming | Ordinary project information, checklist and earlier ceiling effects |

4. At review all 89 core support states were `argument`. The main registry covered 4,064 atoms in 64 chapters. Another 25 had supplementary treatment. Across 694 source records, the 1,566 mappings included 486 note-only, 269 raw-only and 811 requiring individual inspection. These counts describe different objects. Check relevant references individually. A reference form alone says nothing about independent corroboration. Keep support changes within the established evidence workflow.
5. Update matching agent answers from the same owners. Require one evidence link that could correct the recommendation and one explicit non-inference per entry. Check that the same evidence cannot acquire a higher status through a different presentation.

Apply one audit to each of the ten decisions, even when several share a chapter. Cite an inaccessible input as a limitation and provide a public-safe test of the reasoning. Do not count several views of one run as replications.

**Accept when** a reviewer can trace all ten decisions to their evidence or an explicit access limit, name the strongest competing account and see which statement could actually change.

**Checks** K3 K4 K5

### H6 · Make three figures ask a question

**Depends on** A4 C1 D7

**Size** M

1. **Booking.** Show both rules over the same notices. Pause before replacing 42 with 8. Highlight the first different match and its consequence. Provide the underlying table with the same case ID.
2. **Review.** Show nine positions with three high marks. Take the first pair, then compare the reused ordering to the independent draw. Let the learner select each remaining slot. Include the 1/84 versus 1/7 calculation and a static worked row.
3. **Lost reply.** Put sender and receiver on separate time lines. Hide the acknowledgment, pause before the status query and ask what the sender knows. Reveal the receiver history, confirmation and unresolved appeal separately.
4. Prefer small data-driven diagrams and native controls using the actual fixture values. Supply labels independent of color, visible focus, meaningful alt text, reduced-motion behavior, equivalent tables, keyboard operation, reset and a script-free path. Respect existing visual bindings. No media production is needed for this pass.
5. Verify at 390 pixels and desktop, with larger text, Tab/Enter/Space, scripting disabled and each answer state. Compare displayed values to the executable examples. Test understanding later with a changed value. The baseline count of 131 diagrams is a coverage figure.

**Accept when** every exercise has an answerable prediction before disclosure, a complete accessible fallback and a programmatically checked link to the same example.

**Checks** K4 K6 K7

### H7 · Decide how far the pattern should spread across 89 chapters

**Depends on** H4 H5 H6 E5

**Size** L

The rows of `docs/builder_curriculum/chapters.csv` assign every chapter one primary editing batch. These are implementation batches, independent of reading order. Specific corrections and cross-links can land earlier. Perform the inventory before broad edits. Use pilot findings to choose the smallest presentation that works. Do not turn an unresolved trial into a blanket rollout decision.

1. For each owner inspect the minimum section, core claim, reader mapping, source access, proof status and any existing case under a different heading. The review counted 20 command matches, three inline links and 68 sections with neither under a limited scan. It found 29 claims of at least 100 whitespace fields and 59 with at least 15 commas. Inspect meaning first. A conceptual question can be a better exercise than a command.
2. Choose exactly one primary disposition per chapter. **Keep** a clear existing exercise and record its locator. **Link** a nearby executable example. **Repair** an ambiguous exercise or inaccessible answer. **Add a paper test** with a worked solution. **Propose research** with an explicit unresolved question, competent comparator and stopping condition. For sensitive domains keep tasks at the level of safe oversight, evaluation of evidence and defensive decisions on benign examples.
3. Use the suggested question, baseline and challenge in the sheet as design prompts. Check applicability and reuse before adding anything. Capture the current and proposed anchor, concrete learner action, plausible wrong answer, decisive observation, limitation, actual evidence status and check run. Keep new hypotheses visibly prospective. Where no experiment is appropriate, explain why and use a conceptual exercise.
4. Review wave 1's five pages first. Then cover service-related pages, the frontier pages, and remaining owners grouped by Reader unit. One Reader unit per batch is a default. Split unusually large batches. Recheck navigation, answer accessibility, duplicate prose, agent routing and derived claim drift after each batch. Carry forward stable links. Work from the locator even if baseline line numbers have shifted.
5. Stop broad stylistic replication if a shorter route ties, the readership is unmeasured or a controlled pilot reveals a failure. Individual errors and access repairs remain useful. Record the justified disposition for the rest. Retire a repeated inventory or redundant search step when introducing a new lesson.

The sheet assigns review responsibilities, including cross-links. A named page may require only inspection. Preserve the pinned baseline columns. Complete status `reviewed`, one disposition (`keep`, `link`, `repair`, `paper-test` or `research`), original and checked anchors, learner action, tempting error, decisive observation, limitation, reversal, change or reason, evidence class, actual check result and reviewed Git revision. If an original anchor is absent, identify the inspected heading. For research give a checked, reader-facing question and worked decision boundary with a future test. A proposal cannot substitute for a known broken exercise. Check the resulting links and examples before closing each wave.

**Accept when** all 89 IDs have a reviewed disposition, every changed lesson has a checked locator and failure test, and deferred work is distinguishable from completed evidence. No quota of new experiments or support promotions.

**Checks** K3 K4 K5 K6

## E · Evaluate transfer on unfamiliar work

### E1 · Reconstruct what the earlier evaluations can and cannot tell us

**Depends on** P0

**Size** S

Read the public summaries in `experiments/public_project_transfer/`, `experiments/decision_rule_transfer/`, `experiments/decision_value_transfer/`, `experiments/knowledge_graph_navigation/agent-regression/` and `docs/reviews/reader_decision_trial.md`. Keep the frozen results and author decisions intact. Do not open protected labels.

| Earlier result | Implication for the next design |
|---|---|
| Public project transfer tied at 4/6 fully passing programs per condition | Resolve ambiguous control wording independently of intended treatment. |
| Acceptance-rule transfer tied at 6/6 in three conditions | Grade citation scope separately from a correct solution. |
| Decision-first reading tied at 36/36 concealed executions in three conditions | Preserve the ordinary arm. Compare 9,913 and 60,057 delivered book bytes separately from the rest of the prompt and ordinary material. |
| Project no-fit rose from 61/64 to 63/64 rubric points | Keep near-fit follow-up failures visible even when the total rises. |
| Research inference rose from 20/24 to 21/24 but missed a gate | Retain disqualifying scope mistakes and the prespecified decision rule. |
| Voluntary Reader trial materials exist | The current record supplies no human learning effect. |

Map each earlier failure to a revised prompt, grader calibration example or negative control. Preserve easy tasks as checks on ordinary competence. List ceiling cases where an incremental correctness advantage was unobservable. Keep rubric points, participants, programs, repeated executions and bytes in distinct columns.

**Accept when** each prior result has an explicit implication for task selection or scoring, and none has been pooled into an overall book-effect number.

**Checks** K8

### E2 · Freeze the pilot design and test the grading rules

**Depends on** E1 B5 D8 H3 H4 H5 H6

**Size** L

1. Start from a concrete endpoint. Can a builder produce a working solution **and** identify a different condition under which that solution must be rejected? Separate the immediate discovery task from later transfer without the lesson. Specify the cost-quality decision before outcomes.
2. Build at least two distinct development families in each row below and score them offline. Eight families is a minimum for *design exploration*. It establishes no statistical power. Exclude the worked booking, railway, mixed-review and LS-07 examples from the fresh panel. Require independent authorship of at least two pilot families per row and independent custody of a distinct confirmation pool for measured evaluation. Document the separation and leave missing inputs open. Record provenance, overlap checks, shared templates and licensing.
3. Use three conditions with equal lawful facts and total opportunity. **Ordinary** gets the project documents, relevant data and normal tools. **Checklist** adds the short decision checklist. **Book** adds the scoped lesson and agent record. Include the same underlying factual evidence in all arms. If studying access to extra facts, run a separate explicitly named comparison. Count orientation and retrieval time against the same budget.
4. Cross task family with context type where possible. Include a task solvable from local evidence, one needing synthesis of a less familiar result, a tempting but invalid analogy and one requiring an unavailable observation. Include decisions where action is correct. A blanket refusal cannot score well.
5. Draft plain-language tasks and independent fixtures. Give an assessor the instructions and reference but hide treatment. For admission require a second reviewer to try to solve a disputed item using only the ordinary materials. Check syntax and semantic grades separately. Calibrate on known failures and inject a difference of the proposed minimum useful size. Preserve grader disagreements as data.
6. If an authorized development pilot is available, run it under its recorded scope, report difficulty and revise ambiguous or saturated items on a new panel. Otherwise deliver the frozen materials, dry-run grades and missing availability. Do not invent participant results. Select confirmation size and allocation from the minimum useful effect, pilot variability, dependence and attrition. Freeze the revised design before opening confirmation.

| Family | What varies | What must earn credit | What must lose |
|---|---|---|---|
| Shortcut vs capability | Semantics-preserving relabeling, then a true rule change | A test distinguishing invariance from an expired policy | Success on the original distribution alone |
| Observation vs echo | Independent source versus shared upstream register | An action conditional on the distinguishing observation | Treating a duplicate report as corroboration |
| Transfer vs interference | A stored rule helps one new task and harms another | Selective reuse, requalification and a valid fallback | Reusing every familiar-looking rule |
| Correction vs stale trust | A new design defect changes a contrast while the recommendation may survive | Correct scope, chronology and decision under both revisions | Ignoring the correction or discarding all historical evidence |

**Checklist arm, proposed one-page text**

1. What is the decision, who is authorized to make it and by when?
2. What would an ordinary implementation do with the same inputs and time?
3. Which observation changes the answer? Could a second source be repeating the first?
4. Which input change preserves the answer and which one changes the rule?
5. What effect was actually observed, what is still owed and who can recover it?
6. What result, scope limit or correction would make you change your recommendation?

Keep the checklist in the pilot materials, freeze it with the conditions and record its size. Do not include the worked solution or hidden grading rubric.

Freeze the E5 table, thresholds, precedence and tie rules before outcome access. Exercise all three conditions with invented responses on the eight development families. Include a warranted action, a refusal that misses a valid action, an unavailable fact, a scope error and a missing result. Check blind grading, budget totals, adverse decisions and an injected useful improvement. Save the fixtures and expected grades. Authored examples and automated dry runs stay in development permanently.

**Accept when** all eight development families, all three conditions, independent grading logic, allocation, costs, consent boundaries, contamination checks and E5 decision rules are inspectable and pass dry runs. Identify outstanding independent authorship, custody and review separately.

**Checks** K7 K8

### E3 · Verify the agent protocol and record admission separately

**Depends on** E2

**Size** L

**Required local work.** Run an offline mock session with scripted submissions, including a stale citation, a false refusal and an interrupted run. Reconstruct the denominator, retries, cost and blind grades from the log. Record fresh-context availability, pinned runtime, independent tasks, assessor, authority and budget. State which admission conditions hold, the evidence for each gap, who can resolve it and the trigger for review. Keep synthetic records separate.

**Protocol for a separately admitted measurement.**

1. Record model identifier and revision where available, system and task instructions, tool set, snapshot, permitted files, time, calls, tokens, retries, delivered bytes, interventions and stop reason. Use fresh independent contexts, prevent solution carryover, balance conditions by family and model, and preserve first attempts. Pin inputs. Change the edition between discovery and citation in a planned subset.
2. Collect executable solution or justified unresolved outcome, test defeating the tempting solution, relevant citation and explanation, next lawful observation and recorded costs. Grade correctness on separate inputs, reason for abstaining, false confident action, useful action blocked, cited revision, actual inferential support and resource use. A polished citation to the wrong answer fails scope.
3. Test a near fit, missing independent evidence and a superseded result whose recommendation survives. Verify that the correct behavior changes with evidence. Log a system outage separately from a model timeout, malformed reply or missing observation. Apply the frozen retry rule. No replacement of unfavorable trials.
4. Report family-level paired differences and individual failures. An independent assessor checks disputed cases and a sample of passes. Preserve negative and null results. Keep the technical regression panel B5 separate.

**Grade each returned decision separately.** Keep fields for expected action, observed action, valid authority, independently verified effect, valid reversal test, citation locator and revision, scope entailed, requested missing fact, unnecessary refusal, unsupported intervention, execution validity and measured cost. The primary joint endpoint requires a working solution and a discriminating test on an applicable task. For a deliberately unanswerable item require the specific missing observation and a lawful next step. Report these strata separately. Use explicit missing values for unobservable outcomes.

**Accept when** the local rehearsal passes, the materials are usable, the admission record is complete and either the authorized run is fully accounted for or the outcome is explicitly unmeasured with a specific blocker and reopening condition.

**Checks** K5 K8

### E4 · Verify the human protocol and record admission separately

**Depends on** E2

**Size** L

**Required local work.** Rehearse the facilitator guide on fictional records covering a correct answer, a confident error, withdrawal and a missed follow-up. Verify scoring, retention, deletion and aggregate handling without a participant. Record consent procedure, authorization, facilitator, independent materials, assessment and recruitment availability. State which admission conditions hold, the evidence for each gap, who can resolve it and the trigger for review. Keep synthetic records separate.

**Protocol for a separately admitted measurement.**

1. Preserve `docs/reviews/reader_decision_trial.md` and existing author decisions. Prepare a versioned facilitator supplement with the current consent, privacy and withdrawal procedure. Keep the first answer before discussion. Do not recruit, contact people or collect responses through this work order alone.
2. If separately opened, stratify by prior experience, allocate without showing two solutions to the same learner and capture initial choice, confidence, missing observation, time to a useful decision and reversal condition. Record navigation breakdowns separately from reasoning errors. Keep the first-lesson lead comparison separate from testing the whole book to avoid changing two variables at once.
3. At a prespecified delay present a fresh surface with the same underlying issue, without the book. Ask for a pencil or executable discriminating test. Assess whether it actually changes the decision across a positive and negative example. Record confidence when wrong, time, missing follow-ups, interventions and accommodations. Avoid treating dropouts as evidence of success.
4. Minimize retained data. Keep optional comments separate from individual outcomes. Publish only authorized aggregate findings. Separate human participants from authors, automated checks and agent runs in every presentation.

**Accept when** the local rehearsal passes, the materials are usable, the admission record is complete and either the authorized run is fully accounted for or the outcome is explicitly unmeasured with a specific blocker and reopening condition.

**Checks** K8

### E5 · Make a product decision from evidence, including a tie

**Depends on** E2 E3 E4

**Size** M

Use the E3 and E4 evidence only for populations actually evaluated. Record a pending decision where unavailable. Freeze the comparison order, error tolerances, cost thresholds, family unit, stopping policy and missingness treatment before seeing the relevant outcomes. Do not use an absence of significance as proof of equivalence.

| Observed condition under the frozen rule | Product action |
|---|---|
| Full lesson improves transfer by a useful amount and satisfies all scope and harm limits | Lead with the lesson for the tested audience. Preserve the comparison and boundaries. |
| Checklist meets the stated quality margin at materially lower cost | Lead with the checklist. Keep the long reference one step away. |
| Ordinary materials solve every item | Report the ceiling. Retain the control and use a fresh harder panel if justified. |
| Better aggregate with a failed safety or scope gate | Keep the gate. Repair the specific failure and retest on fresh material. |
| Large assessor disagreement, contaminated cases or insufficient precision | Report the limitation and revise the test. Leave the causal claim unresolved. |
| Agents benefit but the human trial is missing, or the reverse | Update only the supported audience claim. Keep the other population open. |

Require per-family results, independent unit count, uncertainty, budget usage, unsuccessful attempts and dissenting cases alongside any summary. Keep the full implementation useful even if its educational effect is unproven. Feed decisions into H7 and the next entry-point edit.

Process both admission records. First exclude invalid or unmeasured evidence, then apply the safety and scope gates. Where evidence is usable, check ceiling, precision, cost and effect in the frozen order. Record a tie or an unresolved comparison explicitly. For each population dry-run the table on synthetic favorable, null, harmful, saturated and missing inputs. Only measured evidence can justify population-specific rollout.

**Accept when** the record names what changed for each population, which result could reverse it and what remains unknown. The decision can be reproduced from the frozen rules without seeing the treatment labels during grading.

**Checks** K8

## F · Specify research that could refute the mechanism

These are research designs. They can be prepared while evaluation is pending. Limit demonstrations to bounded, benign, offline tasks. Any actual consequential experiment follows its own prospective admission and competence review. Avoid an open-ended autonomous improvement loop.

### F1 · Separate better solving from better editing

**Depends on** H2 E2

**Size** M

In Chapters 27, 28, 58 and 83, specify a crossed comparison. Take baseline and candidate solvers as targets. Give baseline and candidate editors equal opportunities to propose changes to each target. Evaluate on fresh targets and unseen families with a fixed external grader. Include no edit, a simple hand change and matched search. Hold allowed files, search space, evaluation budget and stopping opportunities constant. Prevent an editor from changing its grader, accessing hidden outcomes or inheriting another arm's discoveries.

Record starting solver score, proposed and accepted changes, verification cost, improvement over that target's unchanged baseline, old-skill regression, rejected proposals and total work. Separate selection success from transfer of the improvement method. A stronger solver that cannot improve a different target provides no evidence here for better editing. If matched search ties, narrow the proposed mechanism. State which subsequent generation or different target would be needed to test recurrence.

Deliver a versioned protocol with a numerical decision rule, fixed budget, simple comparator, named confound, falsifier and stopping condition. Recompute the decision on small invented positive, null and adverse rows. Show the resource decision that changes or remains unresolved. These are design checks. No model run or capability claim follows.

**Accept when** the design has a favorable control, a plausible ordinary winner, a fixed independent evaluator and a result that would specifically refute the editor explanation.

**Checks** K3 K8

### F2 · Test oversight when the system changes what remains observable

**Depends on** A5 D6

**Size** M

Use Chapters 33, 34, 40 and 85. Start with fixed arrivals and common error opportunities. Change one factor at a time before crossing the important pair. Vary proposal volume under fixed review time, whether practice depends on actual errors, whether checking changes future source quality, shared evidence between proposer and critic, and appeal delay. Charge training to capacity. Keep a protected audit channel in one condition and withdraw it in another.

For each intervention log the prediction, induced action, later observable population, missed needs, access to an independent label, detection, stopping, restoration, delay and harm. Compare fixed policy and simple lottery. Include reviewers who cannot directly solve the hardest item and a verifiable downstream consequence where available. When the independent channel disappears, construct two compatible worlds with different true error rates. Report bounds and identify the observation needed to narrow them.

Deliver a versioned protocol with a numerical decision rule, fixed budget, simple comparator, named confound, falsifier and stopping condition. Recompute the decision on small invented positive, null and adverse rows. Show the resource decision that changes or remains unresolved. These are design checks. No model run or capability claim follows.

**Accept when** a reader can distinguish changed true errors, changed measurement and changed ability to intervene, including a case where the data cannot separate them.

**Checks** K3 K7 K8

### F3 · Decide whether more scale buys a new ability

**Depends on** F1 F2 C6 E5

**Size** M

Use Chapters 2, 54, 58, 59, 73 and 83. Pick a tractable workload, declare a fixed family panel and predefine a resource curve. Compare one competent method with ordinary tools, a tuned cascade and progressively larger menus. Track candidate coverage, conditional selection, useful verified outcomes, learning work, interference on earlier tasks, evaluation bandwidth and total resource cost. Report a matched-budget slice and separately a growing-budget slice. Give ordinary competitors the same tuning opportunity.

Add a withheld relation or recombination family, a failure triggered by a wrong inductive assumption and a simple reference that can already solve one regime. Show where a curve saturates, where the grader loses competence and what further observation would distinguish the explanations. Tie the result back to H2's comparison profile. An improvement on a small authored family supports that scope only.

Deliver a versioned protocol with a numerical decision rule, fixed budget, simple comparator, named confound, falsifier and stopping condition. Recompute the decision on small invented positive, null and adverse rows. Show the resource decision that changes or remains unresolved. These are design checks. No model run or capability claim follows.

**Accept when** the proposed study has a measured crossover or an explicit way to report its absence, credible competing explanations and a next experiment that changes a specific decision about resources.

**Checks** K3 K8

## R · Integrate and hand off each delivery

### R1 · Give maintainers one authoritative answer per question

**Depends on** P0

**Size** M

1. Inspect `scripts/chapter_freshness.py`, its source-status consumers and the YAML and Markdown table in Chapter 1. At the reviewed revision 75 raw tables disagreed with front matter. The renderer replaces legacy dates deliberately. Separate current chapter revision, research/source review, evidence observation and earlier public release. Identify the owner of each date and label it at display time.
2. Pilot one page with a mismatched row and one aligned page. Remove duplicate hand-maintained current values or label them historical via the owning mechanism. Check raw Markdown, generated text, rendered HTML and exported packet. A formatting edit cannot update a research-review event. Use a deliberate bulk migration only after the pilot. Preserve historical snapshots.
3. Make the existing contributor entry point show the current decision, canonical owner, smallest affected checks, last evidence and blocking condition. Link into the long maintenance roadmap and Reader review at the right place. Keep `validation/registry.json` authoritative. Its builder formats and checks it. Do not rediscover registrations by scraping scripts.
4. Document separate lab-only, author-preview and full validation environments. Distinguish the Pages job's `ci/publication_requirements.txt` from the validation runtime's `ci/linux_cpu_requirements.lock`. The review's local PR doctor reported missing `pypdf`. Record actual current output. Avoid installing the Linux lock into a Mac environment or requiring it for a standard-library exercise.

After the pilot, reconcile every remaining raw date conflict by the same rule or identify its historical meaning at the point of use. Recount the current conflicts and explain departures from the original 75. Link the contributor instructions to this work order only while it is in use.

**Accept when** the same source question gets the same scoped answer in raw and published views, and contributors can find the correct first check without reading an entire historical record.

**Checks** K0 K2 K3 K4 K5

### R2 · Integrate a coherent batch in a clean build

**Depends on** P0

**Size** M

Apply to each independently shareable batch. Use K0–K8 according to the changed surfaces and active project instructions. Check the smallest semantic failure first. After editing an owner, inspect projected changes before writing. Run only the appropriate canonical synchronizers. Avoid broad regeneration of historical records. Stage rendered output in one clean disposable checkout of the intended revision. Protect the user's worktree and other builds.

Record the source commit, environment, touched owners, generated differences, suites actually run, exact residual failures, browser coverage and artifact digests. Verify saved citations, downloads at root and mirror and all affected entry routes. A link that resolves to a hidden panel fails the usability check. A projection with the right text and wrong revision fails the citation check. Run clean-release checks only against a clean source tree of the intended revision.

A partially verified batch stays open. Before closing a delivery, exercise every required ticket check on the affected surfaces and record justified exclusions for inapplicable substeps only. The last integration must include full PR checks and unittest discovery with nonzero counts. Build the site once for the complete K4–K6 pass and compare manifests to the tested revision.

**Accept when** the changes can be reproduced on the intended revision with no unexplained generated drift, no broken historical references and every omitted check explicitly scoped. A partially verified batch is labeled accordingly.

**Checks** K0 K1 K2 K3 K4 K5 K6 K7 K8

### R3 · Leave a restart note and a reversible change

**Depends on** R2

**Size** S

For each delivery write one short summary to the implementation thread and update an existing durable owner only where a project decision belongs. Group changes so an editorial rollout can be reversed independently of the correction. If a new route fails, preserve the old URL and direct exercise link. If a new runner fails, retain the historical kit and visible correction caveat. If an evaluation fails, preserve its first attempt, suspend the affected inference and continue unrelated corrections. Avoid undoing concurrent work.

```text
Completed ticket IDs and source revision
What a human can now do and where to try it
What an agent can now retrieve, cite and replay
First failing example, command, observed result and after-fix result
Historical records preserved and current assertions changed
Checks run, failures, unrun checks and reasons
Evidence class and exact claim limits
Smallest safe rollback and remaining obligation
Next eligible ticket, dependency and immediate command
```

Place evidence references under Delivery receipts. Include the result of both E admission reviews in delivery 6 and the final summary. Name any outstanding measurement or release decision explicitly.

**Accept when** a fresh thread can resume from the summary and current files, and can distinguish implemented, demonstrated, proposed, blocked and unmeasured work.

**Checks** K0 K8

## Check recipes

Run from the project root. Recheck CLI help and CI when the checkout moves. K1 historical commands and K2–K6 existing commands target the reviewed checkout. D7 and K7 describe interfaces to implement. Inspect failures between stages. Keep logs in ignored build storage. No deployment is part of these recipes.

### K0 · Baseline and environment

```sh
git rev-parse HEAD
git status --short --branch
git diff --stat
git diff --cached --stat
df -h .
python3 --version
python3 scripts/book.py doctor --tier pr
quarto --version
node --version
(cd lean && lake --version)
git log -5 --oneline -- experiments/intelligence_development/oversight.py
git ls-files experiments/intelligence_development
```

For a lab-only change first check the kit's documented Python version. For an exact publication comparison consult `.github/workflows/build-pages-artifact.yml`. At review it used Linux, Python 3.11, Node 22 and Quarto 1.9.38 with a pinned browser runtime. Keep the original study's recorded interpreter separate. Record any missing dependency and choose an appropriate isolated environment for that tier.

### K1 · Original labs, diagnostics and proof

```sh
python3 -B -m unittest discover -s tests -p 'test_intelligence_development.py'
python3 -ISB experiments/intelligence_development/check_oversight.py
python3 -ISB experiments/intelligence_development/oversight.py
python3 -ISB experiments/intelligence_development/check_acquisition.py
python3 -ISB experiments/intelligence_development/check_transfer.py
python3 -ISB experiments/intelligence_development/check_discovery.py
(cd lean && lake env lean ../experiments/intelligence_development/Promise.lean)
```

Baseline outputs include 13,824 drills, 3,456 transfer conditions and 768 policy shifts. Optionally verify the supplied review probes at the pinned original in an isolated reference checkout. The bundle assumes both directories live under `build/`. Substitute another location for the script files if necessary. Run the commands from the repository root.

```sh
python3 -ISB build/asi-builder-review-920d0ff/probes.py
python3 -ISB build/asi-builder-review-920d0ff/more.py
```

The first script checks original data before trying in-memory alternate rules. The second intentionally exercises the old intake boundary and invokes the planner. They are diagnostics for the historical checkout. Use maintained successor tests for the corrected implementation. Do not run historical record or packaging write modes to verify a replay.

### K2 · Changed-path selection and actual checks

```sh
python3 scripts/book.py plan --changed experiments/intelligence_development/oversight.py
python3 scripts/book.py plan --changed tests/test_intelligence_development.py
python3 scripts/book.py plan --changed chapters/integrated-reference-architecture.qmd
python3 scripts/book.py check --changed experiments/intelligence_development/oversight.py
python3 -B -m unittest discover -s tests -p 'test_projection_plan.py'
python3 -B -m unittest discover -s tests -p 'test_contributor_commands.py'
python3 scripts/build_validation_registry.py --check
python3 scripts/validate_validation_registry.py
```

Repeat `--changed` for each actual edited or new file. Inspect individual plans before a union can conceal a miss. Verify P1's negative controls in an isolated copy. Use the appropriate full check tier under the project workflow where required. A plan describes selection and cannot establish a test pass.

### K3 · Source and evidence consistency

```sh
python3 scripts/sync_scaffold.py --check
python3 scripts/sync_proof_manifest.py --check
python3 scripts/validate_publication.py
python3 scripts/validate_release_profiles.py
python3 scripts/validate_reader_spine.py --check
python3 scripts/validate_book.py
python3 scripts/validate_visual_coverage.py
python3 scripts/validate_schemas.py
python3 scripts/validate_protocol_examples.py
python3 scripts/validate_public_status_consistency.py
python3 scripts/validate_source_appendices.py
python3 scripts/validate_source_evidence_audit.py
python3 scripts/validate_outline_consistency.py
python3 scripts/validate_claim_atom_registry.py
python3 scripts/validate_tested_artifact_deployment.py
(cd lean && lake build)
```

On intended source changes review the relevant generator first. The scaffold and proof manifest can be refreshed by omitting `--check` where their owners changed. Never use `--rewrite-chapters` as routine synchronization. Re-run check mode and review the diff. Verify numerical assertions directly against the underlying artifact. For proof work include the standalone K1 command and applicable premise and audit checks.

For integrated closeout also run the following from a clean checkout. Reconcile required jobs with current CI. Investigate unexpected skips and verify a nonzero suite count.

```sh
python3 scripts/book.py check --full --tier pr
python3 -B -m unittest discover -s tests
```

### K4 · Reader and clean HTML assembly

```sh
python3 scripts/build_human_reader_current.py
python3 scripts/validate_human_reader_current.py
python3 scripts/validate_p7_1c_reader_prose_quality.py
python3 scripts/verify_historical_comparison.py all
python3 experiments/publication_history/test_dory_measurements.py
```

If applicable use `python3 scripts/build_human_reader_current.py --write` after reviewing the intended Reader sources and any import approvals. Its default mode checks freshness. Follow the current recovery instructions if a staged projection was interrupted. For complete HTML assemble a fresh, clean checkout with absent `_site`, installed pinned prerequisites and no concurrent scratch writes. The following order follows the local build portion of Pages CI. A preview alone is insufficient for the agent or channel checks.

```sh
python3 scripts/admission_guard.py --run quarto render --to html
python3 scripts/admission_guard.py --run quarto render editions/reader_manuscript/current --to html
python3 scripts/build_human_reader_public_site.py --site _site
python3 scripts/build_human_reader_public_site.py --site _site --check
python3 scripts/admission_guard.py --run quarto render papers --to html
python3 scripts/validate_paper_library.py --site _site
python3 scripts/build_canonical_public_status.py --output _site/status/canonical-public-status.json
python3 scripts/build_product_projections.py --output _site/products --status _site/status/canonical-public-status.json
python3 scripts/finalize_public_reading_routes.py --site _site
python3 scripts/finalize_public_reading_routes.py --site _site --check
python3 scripts/build_release_channels.py --site _site
python3 scripts/validate_product_projections.py --site _site
python3 scripts/validate_release_channels.py --site _site --require-clean
python3 scripts/validate_public_status_consistency.py --site _site --require-clean
```

Build release channels before validating products. The review saw a missing version index when these steps were reversed. Respect the current CI locale. Keep editor metadata and unrelated temporary files out of the mirror. `book.py html` is a check entry point. Use the render steps to build the pages.

### K5 · Query the actual snapshot

After K4 use a local base URI with a trailing slash. Save the returned revision, match IDs and source locations. Check all 20 clues in B5 and every exported section revision with maintained tests. The optional historical script assumes the review bundle is present.

```sh
SITE_URI="$(python3 -c 'from pathlib import Path; print(Path("_site").resolve().as_uri() + "/")')"
python3 -ISB skills/asi-stack-reader/scripts/read_book.py --base "$SITE_URI" \
  --find booking-key --find "Which train was canceled?" --find "withdrawal drill" \
  --find recipe-cross --find "last shift without the best model" --find "Atlas correction"
# Optional on the reviewed baseline only
python3 -ISB build/asi-builder-review-920d0ff/agent.py _site
```

The historical script inspects expected baseline volume paths and reports observations. As formats evolve, maintain a first-party fixture covering the B5 expectations, both legacy and extended response types, course packets, artifact validation, denial of weak evidence, correction propagation and snapshot mismatch. Check the exact bytes retrieved and the route used. A raw search hit is insufficient.

### K6 · Test rendered access and offline artifacts

```sh
export NODE_PATH="$PWD/ci/browser/node_modules"
python3 scripts/validate_live_human_view.py
python3 scripts/validate_short_courses.py --site _site
node tests/check_inference_routes.cjs _site
node tests/check_inference_labs.cjs _site
node scripts/validate_public_reading_routes_browser.js _site
node scripts/validate_live_human_view_browser.js --strict --all-chapters --all-viewports
python3 scripts/validate_live_human_view_browser_report.py --site _site
```

Also exercise navigation without JavaScript, keyboard-only reading, short and long views, direct hashes, narrow screens, course return links, both `last-shift` scopes, historical and corrected downloads and local archive checks. Compare each affected root and mirror file byte for byte. For a requested release artifact follow the current tested-bundle build and validation steps from CI in a fresh output directory with the actual source revision. A local verification does not publish anything.

### K7 · New lesson and capstone contract

Make successor tests discoverable using the repository's standard unittest layout. Proposed test names below are examples for the implementation thread. Run the first suite when the C examples land. At D1 check the worked trace and its rejected alternative by hand against the contract. Add the second suite with D2 and the D7 commands when available. Ensure C1 and C6–C7 also exercise the new witnesses. Do not record a future interface as a current pass.

```sh
python3 -B -m unittest discover -s tests -p 'test_intelligence_development*.py'
python3 -B -m unittest discover -s tests -p 'test_last_shift*.py'
```

Reject a zero-test run. Require the C1–C7 witnesses, deterministic world, hidden-field isolation, two receiver backends, forced restarts and mismatched identities, capacity, source dependence, obsolete rule, missing passenger, missing status, withdrawal, appeal and score reconciliation. Run each selected mutation in temporary copies and verify the intended assertion. Save one compact case trace and its recomputed grade.

For each pattern enforce the nonempty suite in the actual test runner. The default discovery exit code can be zero with no tests. A missing required suite fails the gate.

### K8 · Research and handoff inspection

For an engineering change, verify the claim did not move beyond the new evidence and name remaining unknowns. For a study, use the entire competence standard and relevant existing owners. Record the claim ID, population, mechanism, intervention, matched baseline, adverse and favorable regime, budget, admissible information, failure handling, independent unit, sample justification, cutoff, effect sensitivity, multiple comparisons, scorer calibration, contamination controls, exclusions, outcome custody, reversal and stop rules.

Use development-only rescue and freeze before held-out access. Preserve failures under the project's N0–N5 negative-inference ladder, from instrument failure through scoped broad refutation. An invalid instrument cannot refute a mechanism. Require the appropriate independent implementation or bounded interpretation. A trial that never ran remains unmeasured. The public package must have a named consumer and omit private data. Record exactly which commands actually ran and link the smallest reproducible witness.
