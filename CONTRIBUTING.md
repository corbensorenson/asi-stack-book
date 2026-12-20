# Contributing

This repository is the canonical source for a living technical book. The manuscript is in an author-only prepublication phase: external contributions, review requests, unsolicited patches, and manuscript submissions are not being accepted before the author declares the book complete.

Issues and pull requests may be closed without incorporation during this phase. Public visibility is not an invitation to contribute and does not grant reuse rights. The technical rules below document the repository's internal discipline and the standard a future contribution policy would inherit; they are not current contribution acceptance terms.

## Routing a report after publication

The [author's review policy](docs/external_review_status.md#current-policy)
applies. This is a routing guide for later use if the author opens intake.
It does not open submissions or request review.

A useful report names the **edition, revision or date and a link to the
exact section**. Include the short claim or step at issue, what you
observed, what you expected, and the smallest public example that
distinguishes them. A page link and heading are enough to start.
Leave private notes, unpublished material and personal details out.
The maintainer can recover the stable owner.

| Report | Existing form and where to put the location | Maintainer's next decision |
|---|---|---|
| A conclusion exceeds its evidence | [Evidence update](.github/ISSUE_TEMPLATE/evidence-update.yml). Put the link, objection and counterexample in Evidence basis. Leave unknown ratings blank. | Find the chapter and claim in [Appendix C](appendices/C_claim_evidence_matrix.qmd). Decide whether wording, evidence or support is at issue. A rating proposal changes nothing by itself. |
| A source is misquoted or outdated | [Source ingestion](.github/ISSUE_TEMPLATE/source-ingestion.yml). Include the source edition, exact passage and affected section in Scope. | Check the source note, assignment and claim mapping. [Preserve the old reference](docs/living_update_workflow.md#replace-a-citation-without-erasing-its-history) and inspect other uses. |
| A replay, proof or implementation disagrees with the text | [Proof or code](.github/ISSUE_TEMPLATE/proof-code.yml). Include the link, command, environment and expected and observed results in Purpose. | Compare the original revision and current checkout separately. Retain the old result. Route an implementation error to the code owner and an interpretation error to the chapter. |
| A reader cannot reach or understand a decision | [Site quality](.github/ISSUE_TEMPLATE/site-quality.yml). Include the start link, action and first confusing step. Add viewport or input method if relevant. | Reproduce the route in the named edition. Trace a Reader unit through the [crosswalk](editions/reader_manuscript/current/conclusion_claim_crosswalk.json). Fix navigation or prose and repeat the original task. |

For example, a report that a replay disagrees with the book may identify
a revised chapter digest while the command output still matches. Compare
both against the saved revision, as in the [service walkthrough](docs/reader_manuscript_review.md#when-can-a-delivery-be-closed).
Keep the receipt and explain which comparison failed. Revisit the
substantive claim only if the result or its interpretation warrants it.

Record the disposition, reason, affected owner, check and replacement
link in the existing change record. If the report cannot be reproduced,
preserve the disagreement and name the missing observation. A correction
goes through the [ordinary change gate](#internal-change-gate). An accepted
independent review additionally needs the scope, reviewer expertise and
attribution boundary in [review intake](scripts/validate_external_review_intake.py).
Credit only the work actually checked. A report, a review and an
independent reproduction are separate records. A change to support
requires its own evidence decision.

## Ground Rules

- Treat `book_structure.json` as the source of truth for parts, chapters, source assignments, and appendices.
- Do not hand-edit `_quarto.yml`; run `python3 scripts/sync_scaffold.py`.
- Treat `docs/book_outline.md` as the source of truth for full-book drafting and Lean proof scope.
- Treat `docs/post_v2_3_maintenance_transfer_and_publication_roadmap.md` as the sole active execution roadmap and `docs/repository_map.md` as the repository authority/storage map; historical roadmaps remain lineage, not competing work queues.
- Keep book work on `main`. Put new artifacts under their governed directory rather than the repository root, and do not track `build/`, `_site/`, `.quarto/`, private intake, or local caches.
- Do not create one-off progress reports, review notes, validator receipts, or per-run summaries when an existing roadmap, ledger, changelog, or machine record owns the state. New tracked files require a durable role, a named consumer, and a lifecycle class from `docs/repository_map.md`.
- Keep transient diagnostics in ignored `build/` or `/tmp`, batch expensive checks, and delete generated output after its active review is complete. This is both repository hygiene and a deliberate reduction in local write amplification.
- Keep ordinary work HTML-first. Do not render EPUB, PDF, DOCX, e-reader, or audio derivatives until an explicitly approved major-version release gate is open.
- Do not publish private raw source exports.
- Do not fabricate source content, citations, proof results, benchmark results, or test results.
- Keep speculative claims explicitly labeled.
- Update `appendices/F_changelog.qmd` for meaningful structural, source, evidence, proof, or publication changes.

## Internal change gate

Start with the [current maintenance record](roadmap_records/post_v2_3_maintenance_transfer_and_publication_status.json).
Read `current_priority` and `execution_readiness` together. The
[H01 intake decision](docs/post_v2_3_maintenance_transfer_and_publication_roadmap.md#current-phase-3-plan)
keeps the five holds on record. There was no post-write recovery comparison.
Another independently needed task must pass admission before collecting new
evidence. For book work, use the [reader review](docs/reader_manuscript_review.md)
and the [active builder work order](docs/builder_curriculum/WORK_ORDER.md).

| Change | First local check | Environment |
|---|---|---|
| Recount a lesson | In the extracted booking kit run `python3 -ISB check_acquisition.py` | Python 3.12 standard library, offline |
| Edit a chapter | `python3 scripts/book.py plan --changed chapters/asi-is-a-stack-not-a-model.qmd` with the actual path, then use `check` with the same arguments | Author Python environment and Quarto for the preview |
| Verify the full candidate | `python3 scripts/book.py doctor --tier pr`, then `python3 scripts/book.py check --full --tier pr` | Use the target platform's validation environment. [Linux validation](ci/linux_cpu_requirements.lock) and [Pages assembly](ci/publication_requirements.txt) have different dependencies. |

The [registry](validation/registry.json) owns check selection.
`python3 scripts/build_validation_registry.py --check` verifies its format.
The December 20 Mac preflight identified a missing PDF reader dependency.
An isolated environment with the pinned pypdf 6.10.0 passed preflight.
This dependency is unnecessary for the standalone lab.

For chapter dates, edit `last_updated` only for a chapter revision.
Use `source_reviewed_on` with `source_review_scope` for a dated review.
Leave either date unchanged when formatting a status table. The
[render filter](assets/filters/chapter-freshness.lua) supplies the current
rows from front matter. Observation dates belong to the study records.
Earlier public releases keep their own [history](appendices/F_changelog.qmd).

For integration, check generated changes before installing them.

```bash
python3 scripts/sync_scaffold.py
python3 scripts/sync_proof_manifest.py
python3 scripts/validate_publication.py
python3 scripts/validate_post_v2_3_maintenance_transfer_and_publication_roadmap.py
python3 scripts/validate_book.py
python3 scripts/validate_schemas.py
quarto render --to html
```

If you changed Lean files, also run:

```bash
cd lean
lake build
```

## Source Changes

When adding or updating a source:

- Add metadata to `sources/source_inventory.json`.
- Keep raw files local unless publication is explicitly approved.
- Create `sources/source_notes/<source-id>.md` only after actually reading the source.
- Update chapter source assignments in `book_structure.json` when appropriate.
- Update Appendix C only when a claim's support state changes.

## Proof Changes

When adding or updating Lean proof scope:

- Edit the `Lean proof targets` table in `docs/book_outline.md`.
- Run `python3 scripts/sync_proof_manifest.py`.
- Implement executable proofs under `lean/` only when the formal target is operationally precise.
- Do not call a target proven unless `lake build` passes.

## Public Site Changes

The GitHub Pages workflow renders the Quarto book from `main`. Site-facing changes should preserve:

- readable navigation,
- stable chapter IDs,
- generated appendices,
- no raw/private source publication,
- no unverified evidence-state promotion.
