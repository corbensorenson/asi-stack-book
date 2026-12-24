# The ASI Stack

[Read the free public book](https://corbensorenson.github.io/asi-stack-book/) without an account. GitHub Pages is the permanent address for links and citations. See the [publication work order](docs/free-pages-work-order.md) for the transfer and offline edition.

**An AI says the job is done. Would you let it ship?** This book is for people and agents building and checking AI systems. We use **artificial superintelligence (ASI)** for a hypothetical system that far exceeds human experts across many kinds of cognitive work. At high speed, one shared mistake can spread before anyone can intervene.

[Read a case](https://corbensorenson.github.io/asi-stack-book/chapters/reflexive-model-world-systems.html) · [Learn training](https://corbensorenson.github.io/asi-stack-book/training/guide.html#ticket-bridge) and [inference](https://corbensorenson.github.io/asi-stack-book/inference/guide.html) · [Build a scoped writer](https://corbensorenson.github.io/asi-stack-book/reader/quickstart.html#scoped-writer) · [Current research](https://corbensorenson.github.io/asi-stack-book/explore/research/) · [Comparison CSV](research/results.csv) · [Inspect results](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/research-studies.json) · [Start as an agent](https://corbensorenson.github.io/asi-stack-book/llms.txt)

Can all 27 tickets look right while 22 passengers go to the wrong stop? Check the destination before trusting the receipt. In a [known repair](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-scoped-git.html#run-git-retrospective), scoped Git matched the authorized decisions and saved 14 receipt files. [See why we withdrew a different claim](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/claim-citations.html#governed-usefulness.held-out-local-policy-effect) when a study read its own answer key.

Two programs get all 48 bookings right. One never reads the booked train number. **What single change exposes it?**

[Try the puzzle](https://corbensorenson.github.io/asi-stack-book/reader/first-lesson.html#train-puzzle) · [Run the experiment](https://corbensorenson.github.io/asi-stack-book/reader/first-lesson.html#run-booking) · [Inspect the evidence](https://corbensorenson.github.io/asi-stack-book/reader/first-lesson.html#booking-result)

After the timetable changes, can another person still find the error and keep the promise?

**The ASI Stack: A Governed Systems Architecture for Advanced AI, with ASI as the Stress Case** is Corben Sorenson's living technical book about how advanced AI systems can preserve authority, verification, effect observation, and recovery across consequential handoffs.

- [Make the two-file repair decision](https://corbensorenson.github.io/asi-stack-book/reader/first-lesson.html#first-sitting)
- [Learn how models train](https://corbensorenson.github.io/asi-stack-book/training/guide.html) and [how they serve requests](https://corbensorenson.github.io/asi-stack-book/inference/guide.html)
- [Read the living book](https://corbensorenson.github.io/asi-stack-book/)
- [Choose which return notice to check first](experiments/last_shift/learning.md#did-the-first-purchase-change-tomorrow) or [compare two models at the same cache budget](assets/architecture/chapter.md#3-gemma-spends-depth-differently)
- [Mine this for your project](https://corbensorenson.github.io/asi-stack-book/agent/project-mining.json)
- [Browse the public repository](https://github.com/corbensorenson/asi-stack-book)

This repository contains the canonical Quarto manuscript, its dynamic structure, public-safe source and evidence metadata, executable validation, and Lean proof workspace.

The book develops three proposed contributions: **governed-cognition interface
contracts**, **public claim-state transition discipline**, and **record/reality
reconciliation with residual honesty**. Its 89 chapters support those targets;
they are not 89 independent discoveries. The proposals join established
practices, with bounded local implementation evidence and no chapter-core
promotion. See the [contribution summary](docs/three_defended_contributions.md)
and [competent conventional alternatives](docs/defended_contribution_prior_art_positioning.md).

## Try one result before you rely on the book

Would adding this book to the project documentation help an AI agent
write a program that passes every check? Make a prediction before you
[inspect the study](https://github.com/corbensorenson/asi-stack-book/blob/3ab9a054a7ba90c007285874927f44f4b3571f37/experiments/public_project_transfer/README.md).

<details>
<summary>Compare your prediction with the result</summary>

**Four of six programs passed in each condition.** Each group also passed
16 of 18 individual checks. The difference is the unit you count. Every
program faced three inputs. Two programs per group missed one decision
each, so both failed the whole task.

All four misses concerned the same Boolean evaluation problem. The programs
noticed a conflict with a reference answer and recommended the baseline.
The scorer required them to withhold the recommendation. The wording left
room for either reading. This tie on three projects leaves open whether
other agents or human researchers benefit from the book.

**Recount the scores and check which decision failed.**

Run this in the repository root with Python 3. It reads the
[published score file](https://raw.githubusercontent.com/corbensorenson/asi-stack-book/3ab9a054a7ba90c007285874927f44f4b3571f37/experiments/public_project_transfer/scores.json)
from the checkout and checks its digest before counting. The calculation
uses retained outputs. For a fresh replay of the submitted programs, see
the [study instructions](https://github.com/corbensorenson/asi-stack-book/blob/3ab9a054a7ba90c007285874927f44f4b3571f37/experiments/public_project_transfer/README.md#reproduce-the-program-scores).

```bash
python3 - <<'PY'
import hashlib, json
from pathlib import Path

data = Path("experiments/public_project_transfer/scores.json").read_bytes()
if hashlib.sha256(data).hexdigest() != "65a3966261de855ac84796bf82f548bf948d2de0fdf8b1307f40d8eb59b0958f":
    raise SystemExit("The scores differ from the linked study edition.")
rows = json.loads(data)
for arm in ("ordinary", "book"):
    programs = [row["tests"] for row in rows if row["arm"] == arm]
    checks = [test for tests in programs for test in tests]
    passed = sum(all(t["expected"] == t["actual"] for t in tests) for tests in programs)
    correct = sum(t["expected"] == t["actual"] for t in checks)
    print(arm, f"{passed}/{len(programs)} programs", f"{correct}/{len(checks)} checks")
    for test in checks:
        if test["expected"] != test["actual"]:
            print(test["input"], test["expected"]["decision"], test["actual"]["decision"])
PY
```

Each group prints two lines reading `control hold baseline`. The last two
words give the required decision and the program’s decision. Before
reading the [follow-up](https://corbensorenson.github.io/asi-stack-book/#public-project-transfer),
predict what would happen if the brief stated the disagreement rule
explicitly.

</details>

## Choose the product you need

| Product | Best for | Open |
|---|---|---|
| Narrative book | A separately written 26-unit Human Reader, with editorial review open. | [Human Reader](https://corbensorenson.github.io/asi-stack-book/reader/) |
| Architecture reference | Interfaces, invariants, protocols, tests, proofs, and implementation horizons. | [Architecture index](https://corbensorenson.github.io/asi-stack-book/products/architecture-reference/) |
| Evidence registry | Claims, support states, sources, tests, proofs, releases, and residuals. | [Evidence registry](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/) |
| Knowledge graph | Search concepts and follow their links to the book, its claims, and bounded evidence. | [Knowledge graph](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/knowledge-graph/) |
| Paper library | Filter original manuscripts, derived syntheses and a project working paper by mechanism or chapter. | [Find a paper](https://corbensorenson.github.io/asi-stack-book/papers/) |

For a specific research question, start with the [three short decisions](https://corbensorenson.github.io/asi-stack-book/reader/quickstart.html#short-decisions). Agents can use the [portable reader skill](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/reader-skill.html). To revisit an earlier result, [compare a saved citation](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/citation-history.html).

Try [one repair with two different permissions](docs/first_repair.md).
Can the worker fix a broken link if it can edit the generator but cannot
update the generated file? From a Unix checkout or source archive with
Python 3.12 and Git 2.28 or newer, run the following command.

```sh
python3 -I -B scripts/inspect_governed_change.py --archived --brief
```

The exercise replays a known defect in temporary local repositories.
[Check your explanation](docs/p5_effect_complete_reference_report.md#read-the-two-decisions-first)
or [package the offline exercise](docs/p5_effect_complete_reference_report.md#give-a-new-implementer-the-exercise)
for a new contributor.

The [agent reading regression check](experiments/knowledge_graph_navigation/agent-regression/README.md) measures answer quality and reading cost across matched book editions. Its first run includes the questions, answers, grades, and an offline replay.

Projection boundaries are defined in [`docs/product_contracts.md`](docs/product_contracts.md).

This checkout describes an **89-chapter** book. The deployed edition can lag
behind it. Read the [build identity](https://corbensorenson.github.io/asi-stack-book/#living-status)
and compare the [served record](https://corbensorenson.github.io/asi-stack-book/status/canonical-public-status.json)
with the revision you intend to cite. The [August 13 receipt](release_records/2026-08-13-human-reader-html-cutover-d85a1b14f.json)
records an earlier deployment. It cannot establish what is served today.
Use AI view for the full reference and Human view for its prose projection.
This reading aid is not a reviewed reader-release manuscript.
The [local comparison](docs/living_update_workflow.md#is-that-local-pass-still-useful)
checks a saved result against your files.

The mutable root site and `/latest/` are the canonical current publication
surfaces. A build from this manifest should contain all 89 manifest chapters. Versioned tags and GitHub Release assets are immutable historical snapshots. `v2.3.0` remains the latest
completed immutable HTML release. The
[`Post-v2.3 Evidence Competence, Transfer, and Publication Roadmap`](docs/post_v2_3_maintenance_transfer_and_publication_roadmap.md)
is the sole active roadmap, with machine authority in
[`roadmap_records/post_v2_3_maintenance_transfer_and_publication_status.json`](roadmap_records/post_v2_3_maintenance_transfer_and_publication_status.json).
## 60-Second Trust Surface

<!-- canonical-status:generated-begin -->
_Current canonical metrics (generated from machine records): **89 manifest chapters; 701 public-safe records; 89 chapter-core claims; 89/89 at `argument`; 89/89 chapters externally positioned; 0 promoted core claims; 115/115 accepted transitions identity-resolved (25 direct, 61 subclaim, 29 proxy; 0 parent movements).**_
<!-- canonical-status:generated-end -->

**What this is:** a public living-book research program and evidence system for governed advanced-AI systems, using ASI as the extreme stress case.

**What this is not:** not a validated ASI implementation, not a deployed safety system, and not a benchmark-proven architecture.

The inventory has 701 public-safe records; 89/89 chapters are externally positioned with 0 explicit external-baseline exceptions. External positioning is not exhaustive literature synthesis. The [core-claim disposition ledger](docs/core_claim_disposition_ledger.md) records 89 per-chapter core-claim dispositions, 22 accepted no-change transition dispositions, 67 accepted no-promotion dispositions, and 0 promoted core claims. The 25 accepted non-core upward evidence transitions are recorded in [the non-core evidence ledger](docs/non_core_evidence_ledger.md), alongside 61 accepted `blocks_promotion` decisions and no chapter-core promotion.

[Appendix C](appendices/C_claim_evidence_matrix.qmd) is the claim/support-state ledger. [Appendix G](appendices/G_corben_source_corpus.qmd) separates Corben-authored and local-project sources from [Appendix H](appendices/H_external_sources.qmd), which records external literature. Browse the [paper library](papers/index.qmd). <!-- library:begin -->The library contains 68 entries. It includes 53 original manuscripts, 6 derived syntheses and 9 project working papers.<!-- library:end --> Each entry links to its exact source through the reading page. Publication establishes provenance and leaves support unchanged. [docs/chapter_external_grounding_status.md](docs/chapter_external_grounding_status.md) reports current per-chapter coverage. [Novelty positioning](docs/contribution_novelty_ledger.md) is not proof of novelty. No independent external review is claimed; see [the review ledger](docs/external_review_status.md).

Contribution-level prior-art positioning is recorded in
[docs/defended_contribution_prior_art_positioning.md](docs/defended_contribution_prior_art_positioning.md)
and checked by
[`scripts/validate_defended_contribution_prior_art.py`](scripts/validate_defended_contribution_prior_art.py);
positioning is not proof of novelty.

Evidence-laundering failure cases and their non-promotion boundaries are
recorded in
[docs/evidence_laundering_prevention_case_studies.md](docs/evidence_laundering_prevention_case_studies.md)
and checked by
[`scripts/validate_evidence_laundering_case_studies.py`](scripts/validate_evidence_laundering_case_studies.py).

Historical chapter merges, redirects, and retained URL lineage are summarized
in [docs/chapter_consolidation_sequence.md](docs/chapter_consolidation_sequence.md)
and [docs/chapter_consolidation_url_history_policy.md](docs/chapter_consolidation_url_history_policy.md);
the full history is checked by
[`scripts/validate_chapter_consolidation_sequence.py`](scripts/validate_chapter_consolidation_sequence.py).
The current 89-owner publication-consolidation plan is the `P7.1-EM` section
of the [active roadmap](docs/post_v2_3_maintenance_transfer_and_publication_roadmap.md),
with its exact machine contract in
[`roadmap_records/post_v2_3_maintenance_transfer_and_publication_status.json`](roadmap_records/post_v2_3_maintenance_transfer_and_publication_status.json).
The independent human-reader edition is specified by the
[canonical 26-unit writing outline](docs/human_reader_26_unit_outline.md); the
older 22-unit product spine remains historical candidate custody. The current
narrative is available at [/reader/](https://corbensorenson.github.io/asi-stack-book/reader/)
with 26 units and 89 technical-owner routes; author review remains distinct
from HTML availability and derivative-format approval.

The compact public contract is checked by [`scripts/validate_trust_surface.py`](scripts/validate_trust_surface.py).

## Start Here

| Need | Canonical owner |
|---|---|
| Read the book | [Living book](https://corbensorenson.github.io/asi-stack-book/) |
| Change parts or chapter order | [`book_structure.json`](book_structure.json) |
| Draft chapters or plan proofs | [`docs/book_outline.md`](docs/book_outline.md) |
| Execute current work | [`docs/post_v2_3_maintenance_transfer_and_publication_roadmap.md`](docs/post_v2_3_maintenance_transfer_and_publication_roadmap.md) and its [machine status](roadmap_records/post_v2_3_maintenance_transfer_and_publication_status.json) |
| Audit claims and evidence | [Appendix C](appendices/C_claim_evidence_matrix.qmd) and [`proofs/proof_manifest.json`](proofs/proof_manifest.json) |
| Read Corben's original papers | [`papers/index.qmd`](papers/index.qmd) and the paper links in Appendix G |
| Understand repository ownership | [`docs/repository_map.md`](docs/repository_map.md) |
| Ingest or update the book | [`docs/living_update_workflow.md`](docs/living_update_workflow.md) |

Earlier roadmaps, review packets, probes, and release receipts are historical records, not competing instructions.

## Work Locally

For the [publication checks](.github/workflows/build-pages-artifact.yml),
use Python 3.11 with the [pinned dependencies](ci/publication_requirements.txt).
Check which interpreter `python3 --version` selects before starting. You’ll
also need Quarto for rendering, Node.js for browser checks and Lean/Lake
for proofs.

Preview the checks for a proposed edit before regenerating files. For
example, to inspect the requirements for changing the glossary, run

```bash
python3 scripts/book.py doctor --tier pr
python3 scripts/book.py plan --changed appendices/B_glossary.qmd
```

The first command reports available tools and gaps in the review of individual checks. The second lists affected
checks and dependencies. Neither runs the checks. See the
[contributor workflow](docs/living_update_workflow.md) for targeted
validation, historical replay and full HTML checks.

The following commands regenerate the scaffold and proof manifest,
validate the manuscript and render HTML. The sync steps can change
tracked files. Review the resulting diff.

```bash
python3 scripts/sync_scaffold.py
python3 scripts/sync_proof_manifest.py
python3 scripts/validate_book.py
quarto render --to html
quarto render papers --to html
```

`book_structure.json` is the only ordering authority. Add, move, merge, or remove chapters there, then regenerate the scaffold; chapter numbering and navigation update automatically. Do not hand-edit `_quarto.yml`.

Do not report a theorem as proven unless `lake build` passed, a test as passing unless it ran, or a source claim unless the source was actually reviewed. Proof artifacts, citations, and implementation code do not silently promote chapter-core support states.

The registered Phase 5 harness set is defined in
[`experiments/phase5_harness_registry.json`](experiments/phase5_harness_registry.json),
summarized in
[`docs/test_harness_status_ledger.md`](docs/test_harness_status_ledger.md),
checked by
[`scripts/validate_phase5_harness_registry.py`](scripts/validate_phase5_harness_registry.py),
and executed through
[`scripts/run_phase5_harnesses.py`](scripts/run_phase5_harnesses.py).

## Artifact Discipline

The normal loop is HTML-first and content-first. EPUB, PDF, DOCX, and audio generation are major-version release work only, after the manuscript is approved for that gate. Audience and strip policy lives in [`editions/release_profiles.json`](editions/release_profiles.json).

Avoid disposable tracked files. Update the canonical owner for a fact or decision; use ignored `build/` or `/tmp` output for diagnostics; batch expensive validation; and remove regenerated local artifacts when their review is complete. A standalone report belongs in Git only when it is a durable evidence, governance, or release record with a named consumer.

External intake is closed. If the author opens it after publication,
[route a report](CONTRIBUTING.md#routing-a-report-after-publication)
using the affected edition, heading and build identity.

See [CONTRIBUTING.md](CONTRIBUTING.md) for the internal change gate and [the repository map](docs/repository_map.md) for storage classes.

## Rights

At exact tag `v2.3.0`, rights are routed per file: cleared author-owned prose
and figures are CC BY 4.0, cleared software-like artifacts are Apache 2.0, and
excluded paths receive no grant. From [research-2026-12](licensing/research-2026-12.csv) onward on main,
a separate grant covers the author's listed original text and figures
(CC BY 4.0) and code, data and results (Apache 2.0). Outside and private
material stays excluded. [Cite a result](research/README.md). The manuscript is not an
invitation for unsolicited contributions. See [LICENSE.md](LICENSE.md),
[NOTICE.md](NOTICE.md), and [CONTRIBUTING.md](CONTRIBUTING.md).
