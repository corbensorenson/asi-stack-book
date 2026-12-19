# Which Reader am I editing?

The [current Human Reader](current/index.qmd) is the manuscript for
`/reader/`. Edit a [unit](current/chapters/) or the
[first lesson](current/first-lesson.qmd) there. The
[outline](../../docs/human_reader_26_unit_outline.md) sets the jobs of
the 26 units. Trace a conclusion through the
[owner crosswalk](current/conclusion_claim_crosswalk.json) to the
technical reference before changing its scope. Sources, support
decisions, proofs and implementation limits stay with their owners.

From the repository root, check the derivatives and current manuscript
without writing either.

```sh
python3 scripts/build_human_reader_current.py
python3 scripts/validate_human_reader_current.py
```

If a generated page falls behind, use the
[Reader change plan](../../docs/living_update_workflow.md#where-does-a-reader-edit-show-up).
It identifies the outputs affected by a unit, lesson or outline change.
A render in `current/_book/` can still be needed to check or package
the assembled site. Retain it with the review that used it.

## Why are there two chapter counts?

The separate [reference-derived draft](../../scripts/build_reader_edition.py)
currently derives all 89 chapters from the technical book with overlays.
Its default destination is `build/reader_edition/`. A change there
does not update the authored units. Use that draft to inspect a
transformation of the technical source. Use `current/` to change the
story a Reader visitor sees.

## How do I check an older decision?

The dated and versioned directories preserve earlier inputs, reviews,
format trials and release records. Inspect the named artifact at its
recorded revision. Retain unresolved warnings and the exact bytes that
a decision covered. No earlier approval transfers to a new format,
version or release. The [historical tools guide](../../docs/repository_map.md#historical-tools)
explains how to handle missing inputs. Keep these directories out of
routine Reader regeneration.

### Check the v2.0 successor and its HTML record

The HTML inspection uses Beautiful Soup. In an isolated Python
environment, install the parser version pinned in
[the full replay profile](../../ci/post_v2_requirements.txt) if missing.

```sh
python3 -m pip install "$(grep '^beautifulsoup4==' ci/post_v2_requirements.txt)"
```

```bash
python3 scripts/validate_post_v2_3_reader_successor.py
python3 scripts/validate_post_v2_3_reader_html_artifact.py
python3 scripts/build_post_v2_3_reader_html_release_record.py
```

All three commands above inspect the retained record with their
default arguments. Leave writing options off.

### Reconstruct the v1.0 draft review

The [v1.0 manifest](v1_0/manifest.json) freezes 44 chapters at the
blocked candidate. The record marks their meaning as reconciled while the
manuscript remained in `drafting`. The handoff covers one thesis, four
part arcs, ten recurring ideas, ten key figures, twelve optional prompts
and the stakes and payoff of each chapter. It grants no release approval.

The [format trial](v1_0/curated_format_probe_manifest.json) records
structural checks of HTML, EPUB and DOCX. EPUB and DOCX approval remained
blocked. The DOCX render recorded ten SVG conversion warnings.
[Companion routing](v1_0/companion_note_routing.json) records how the
notes support reading and listening.

The [figure check](../../scripts/validate_reader_key_figures.py) requires
Git history including `98483b1cf0e0d830b7fbbcc12094e687edd757ce`. That
October 25 revision preserves the same draft manifest and predates the
two November diagram changes. The check reads the ten earlier diagrams
and their placements at that revision, then checks today's illustrations
and text separately. The claim review and action sequence diagrams carry
their own scope limits. Keep both historical and current descriptions
available. A missing Git object leaves the comparison open.

Inspect the retained manifest and review decisions with these checks.

```bash
python3 scripts/validate_reader_manuscript_manifest.py
python3 scripts/validate_curated_reader_format_probe_manifest.py
python3 scripts/validate_reader_key_figures.py
python3 scripts/sync_reader_chapter_review_matrix.py --check
```

The [v1.0 review matrix](v1_0/chapter_review_matrix.json) and
[author enrichment queue](v1_0/author_enrichment_queue.json) preserve
questions for Corben. A prompt for a personal example supplies no
testimony or endorsement. Leave those records intact. The historical
chapter initializer and matrix writer belong to that earlier workflow.
They are unnecessary for editing a current unit.
