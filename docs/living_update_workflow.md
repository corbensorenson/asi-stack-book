# Living Update Workflow

The book order is manifest-driven.

## Source of Truth

- `book_structure.json` controls front matter, parts, chapter order, chapter IDs, chapter file paths, and appendix order.
- `_quarto.yml` is generated. Do not edit it by hand.
- Chapter filenames use stable slugs, not numbers.
- Quarto generates displayed chapter numbers during render.

## Contributor entry point and current projection previews

`scripts/book.py` wraps the existing registry and its named consumers. The
registry records the current projection owners and their dependency edges.
A plan lists changed inputs, affected outputs, rebuild commands, review
boundaries and registered checks. It also exposes units without declared input
coverage; targeted checks do not replace the complete HTML publication gate.
Every selected check names the projection or input that selected it and shows
its capabilities, side effects, review state, prerequisites and wall-time
ceiling. An unreviewed default remains unknown; a time budget is not an estimate
of how long a check will take.

```bash
python3 scripts/book.py doctor --tier pr
python3 scripts/book.py plan --changed chapters/executable-specifications-and-lean-proof-envelope.qmd
python3 scripts/book.py plan --base HEAD
python3 scripts/book.py check --changed chapters/executable-specifications-and-lean-proof-envelope.qmd
python3 scripts/book.py check --full --tier deep
python3 scripts/book.py projections
python3 scripts/book.py history
python3 scripts/book.py html --site build/project_improvements_site --local --plan
python3 scripts/book.py html --site build/project_improvements_site --local
```

Use `--changed` for a proposed or untracked path; `--base` inspects tracked index
and working-tree changes. A new source can be planned with both its inventory
and note paths; a proof change with its `lean/AsiStackProofs/` path; a chapter
admission with its manifest and chapter paths. Inspect the plan before running
the checks. Review-required entries preserve claim-census, prose, maturity and
synopsis decisions; the entry point does not approve their hashes or execute
their rebuild commands. Historical terminal records are excluded from the
current rebuild graph. `history --select <unit-id>` runs a reviewed read-only
retained-history consumer rather than replacing its receipt.

For repeated HTML checks, use [one disposable rehearsal](repository_map.md#repeat-a-local-html-check).
Keep a separate site only when a review needs to inspect it again.

### What should change after a source correction?

Start with the [selective question answering note](../sources/source_notes/ext_selective_qa_shift_2020.md).
The comparison fixes accuracy on answered questions. The quantity that
changes is the fraction answered. Check the linked passage, then follow
the chapter link and ask which routing decision depends on that distinction.

```sh
python3 -B scripts/book.py plan --changed sources/source_notes/ext_selective_qa_shift_2020.md
python3 -B scripts/validate_source_notes.py
python3 -B scripts/validate_source_evidence_audit.py
```

The first validator checks the identity and populated sections of each
note once, including notes outside the assigned set. The audit checks
the assignment and the recorded passage references. Neither can tell
whether the authors measured accuracy or coverage. Preserve the version
and passage you read and explain what the chapter can infer from it.

When the correction concerns a proof, follow the owner’s `proof_edges`
in the [Reader crosswalk](../editions/reader_manuscript/current/conclusion_claim_crosswalk.json).
For an implemented target, convert the module name to its path under
`lean/` and match the digest in that owner’s `artifact_refs`. A chapter
can use several modules. A planned target can have a name before a source
file exists. A file digest establishes identity only. Check the
[evidence link](validation_registry_and_ci_tiers.md#when-should-reading-a-file-change-a-proof-assessment)
before inferring anything about runtime behavior.

### Which chapter text did the earlier reviewer see?

These two historical builders now compare without writing. Each command
prints a JSON report and exits unsuccessfully when the current projection
differs. Keep the original file. A failed comparison is a reason for review.

```sh
python3 scripts/build_post_activation_six_chapter_claim_atom_addendum.py --compare-retained
python3 scripts/build_round22_concept_linked_claim_atom_addendum.py --compare-retained
```

Read `compare_from` and `chapter` together. For example, recover the
difference for the world models chapter with this command.

```sh
git diff 5fc3ddd7ec4e424ecfe8a454d3845b3c99742790 -- chapters/governed-world-models-and-reality-grounding.qmd
```

The comparison checks the packet against the retained Git object, then
recomputes each recorded chapter digest using the normal manuscript rule.
It reports claim differences separately. A matching version locates the
reviewed text. It cannot establish when a person read it or approve new
wording. Keep the six author-attributed decisions separate from current
editorial reviews.

On December 13, all 19 earlier digests could be reproduced. None matched
the current text. All 30 R16-A claim rows matched. Of the 104 Round 22
rows, 100 matched. The [December 13 editorial comparison](../evidence_quality/chapter_review_comparison_2026_12_13.json)
records the four decisions below. Revisit them if the passage changes.

| Concept | Decision to revisit |
|---|---|
| `knowledge-versus-completion` | Does the comparison isolate a model change or measure the offered assistance package as a whole? |
| `actor-cohorts-and-counterfactuals` | If learning lasts beyond a break, use independently assigned groups for the main comparison. |
| `behavioral-equivalence-interventions` | Check what a disagreement on the new delivery slots can distinguish and which rules still fit. |
| `three-arm-complementarity` | Recheck the source explanation against outcomes that a person, a model and the pair can each produce. |

The [current concept review](reader_manuscript_review.md#what-counts-as-a-reviewed-claim)
checks section content and references. It does not issue replacements
for either historical packet or alter their acceptance rules.

### What happens if manifest generation stops?

Suppose you edit a proof table in the outline. Run
`python3 scripts/book.py plan --changed docs/book_outline.md` and find
`proof-manifest`. The outline comes from the scaffold. Check the deciding
input there first. Inspect the proposed order before rebuilding dependent
chapter and Reader views. A changed module also selects this step because
each implemented target must name a file that exists. The manifest check
does not compile Lean.

| Owner | Check the existing file | Deliberately rebuild |
|---|---|---|
| `proofs/proof_manifest.json` | `python3 scripts/sync_proof_manifest.py --check` | `python3 scripts/sync_proof_manifest.py` |
| `visual_edition/manifest.json` | `python3 scripts/build_visual_edition_manifest.py --check` | `python3 scripts/build_visual_edition_manifest.py` |
| `visual_edition/youtube_ledger.json` | `python3 scripts/build_youtube_ledger.py --check` | `python3 scripts/build_youtube_ledger.py` |

Check first. For a deliberate update, each command announces the path
before writing a changed file. It stages a sibling named
`.<filename>.<random>.incomplete`, flushes it, rebuilds from the sources,
checks the staged bytes and rechecks the destination before one rename.
Changes in generation time alone are harmless. A changed source revision
between the two visual builds still stops installation.

If a process dies, keep the prior owner and inspect any incomplete sibling.
Run the check again. Never promote an abandoned file by hand. A second
build uses a fresh path. Check the visual manifest before the ledger and
reconcile each linked review separately. No rebuild grants publication
permission or renews an earlier review.

The guarantee covers one file on a filesystem with atomic replacement.
The two visual files have separate commits to disk. Keep writers serialized.
The byte comparison can detect an intervening edit up to the final check.
It cannot prevent another writer racing the rename or certify persistence
after power loss.

For common changes, preview the owners with explicit inputs:

```bash
python3 scripts/book.py plan --changed chapters/planning-as-a-control-layer.qmd
python3 scripts/book.py plan --changed sources/source_inventory.json --changed sources/source_notes/new-source.md
python3 scripts/book.py plan --changed lean/AsiStackProofs/StackBoundaries.lean
python3 scripts/book.py plan --changed book_structure.json --changed chapters/new-ai-topic.qmd
```

### How do I recover a refresh that changes several files?

Start with the check in the middle column. Inspect the proposed changes
before running a writer, especially when it updates part of an authored file.

| Group | Check | Last file installed if changed | Staging directory under `build/` |
|---|---|---|---|
| Scaffold and source crosswalks | `python3 scripts/sync_scaffold.py --check` | `_quarto.yml` | `.scaffold-incomplete` |
| Claim registry, queue, report and dossiers | `python3 scripts/build_claim_atom_registry.py --check` | `evidence_quality/claim_atom_registry.json` | `.claim-census-incomplete` |
| Proof and evidence handoff | `python3 scripts/validate_p6_9_proof_evidence_handoff.py` | `evidence_quality/p6_9_proof_evidence_handoff.json` | `.proof-handoff-incomplete` |
| Current Reader pages and crosswalk | `python3 scripts/validate_human_reader_current.py` | `editions/reader_manuscript/current/manifest.json` | `.human-reader-incomplete` |
| Chapter crosswalks and outline queues | `python3 scripts/sync_chapter_source_crosswalks.py` and `python3 scripts/sync_outline_source_queues.py` | Only the affected chapters or outline change | `.scaffold-incomplete` |
| Public counts | `python3 scripts/sync_public_trust_metrics.py --check` | The scaffold also refreshes this group | `.scaffold-incomplete` |
| Source report | `python3 scripts/validate_source_evidence_audit.py` | `docs/source_evidence_audit.md` | `.source-evidence-incomplete` |
| Language audit | `python3 scripts/build_negative_inference_surface_audit.py --check` | `evidence_quality/negative_inference_surface_audit.json` | `.language-audit-incomplete` |
| Human view and other compact status rows | `python3 scripts/validate_live_human_view_status_ledger.py` and `python3 scripts/validate_v1_status_snapshot.py` | `docs/v1_0_candidate_status.md` | `.status-incomplete` |

The standalone crosswalk and queue commands report how many edits they
would make. Add `--write` to apply them. The scaffold check fails on
pending edits. Preserve unexpected text inside generated rows for review.
Omit `--check` to apply a scaffold, public counts or claim refresh. Reserve
`--rewrite-chapters` for deliberate replacement of authored text.
Use `--write` for the source audit or the calculated status cells.
For Human view, release surfaces, the measured slice and Project Theseus,
use `--write` for the ledger and `--write-status-row`
for the compact row. Pass both together to update them as a pair.
The shared status writers also stop for an older
`.human-view-ledger-incomplete` directory. Each text group allows 16 MiB of proposed output.
The claim group allows 80 MiB including the existing 53 MiB registry.

Each writer prepares the group before installing changed files. If a
replacement fails, it restores previous files when their identities still
match. A conflict or a hard stop can leave a staging directory. Keep it
and compare the numbered files and destinations with `staging.json`.
Preserve any intervening edits. Resume only after resolving the incomplete
group and running its check. A claim refresh cannot approve a review.

For the following three groups, first check that the writer has stopped.
Inspect the journal and the affected files. Use only the matching command
for the interrupted group. If more than one group stopped, start with the
earliest affected row and run its check before moving on.

| Interrupted group | Finish the verified changes |
|---|---|
| Claim registry | `python3 scripts/build_claim_atom_registry.py --resume` |
| Proof and evidence handoff | `python3 scripts/build_p6_9_proof_evidence_handoff.py --resume` |
| Current Reader | `python3 scripts/build_human_reader_current.py --resume` |

Each command regenerates its own list of destinations and proposed text.
It compares them with the journal, including the identities of both
versions of a replaced file. Only unfinished replacements run. A changed
source, a different destination or an unexpected file stops recovery.
Keep the stage and any editor's changes together for inspection. A missing
journal requires manual reconciliation. Never edit the journal to force a
match. These commands cannot install a chapter.

For an interrupted language audit, inspect the journal and both the
Markdown report and JSON first. The check refuses an incomplete pair.
Run `python3 scripts/build_negative_inference_surface_audit.py` to resume
an intact transaction. It recomputes the proposed contents using the
original audit date and stops on a changed destination or unexpected
staged file. Run the check again after recovery. Unchanged inputs keep
the existing audit date.

### Where does a Reader edit show up?

Suppose a correction changes the interpretation of a cached summary.
Before editing, run the plan with the unit path. Use one of these
examples, substituting the path you actually changed.

```bash
python3 scripts/book.py plan --changed editions/reader_manuscript/current/chapters/unit-14-virtual-context-and-durable-semantic-memory.qmd
python3 scripts/book.py plan --changed editions/reader_manuscript/current/generated/unit-14-status.qmd
python3 scripts/book.py plan --changed docs/human_reader_26_unit_outline.md
```

Read `changed_inputs`, `changed_outputs` and `affected_upstream_owners`
to see why each check was selected. `expanded_outputs` lists what the
builder owns. Even a one-word change can select 34 Reader outputs.
The builder compares the actual text before writing. Check what changed
on disk as a separate step.

| If you changed | Check next |
|---|---|
| A unit or the first lesson | Run `python3 scripts/build_human_reader_current.py` and inspect any stale outputs. Use its `--write` option for those derivatives. Run `python3 scripts/validate_human_reader_current.py`. This includes the five lesson destinations used by the guide and study pages. Render the Reader before checking public routes. |
| A status panel or search navigation | Restore the generated copy from the Reader builder. A missing panel remains visible to the planner through the registered Reader inputs. |
| One of the two study excerpts | Check the study records with `python3 scripts/research_studies.py`. Its `--write` option validates the pair together and installs only stale copies. See the [replay ZIP instructions](product_projection_artifacts.md#refresh-the-study-excerpts) for a combined export. |
| Paper metadata, study links or search labels | Run `python3 scripts/sync_paper_library.py --check`. To refresh generated pages, omit `--check`. Review [download protection and recovery](repository_map.md#refresh-the-paper-library) before changing a public copy. |
| The outline or book structure | Check `python3 scripts/build_editorial_migration_preview.py`. Use `--write` to update the preview after owner review. Avoid metadata initialization for a refresh. Run `python3 scripts/validate_editorial_migration.py` to exercise the placement and ownership controls. |

**Where the plan stops.** Look under `review_fields` for live counts
in a record that also holds past decisions. Check the Reader total
against its current manifest. For a prose change, reconcile the claim
queue and registry before changing the live count in the P1 record.
The plan names the fields to inspect. It gives no authority to refresh
a historical decision, accept a claim or rewrite a release.

In the five-unit revision, 599 files changed per local channel. In 573
JSON payloads only the top-level snapshot ID changed. One product
manifest carried that ID too. The graph comparison found no changes
to nodes, relationships or unresolved references. The five exported
lesson sections did change. Review those passages even if the graph
comparison reports unchanged navigation.

### Is this script still a current command?

A missing historical record needs its original bytes. See the
[historical tool guide](repository_map.md#historical-tools) for the
difference between checking a dated decision and regenerating a current
page. Check [local storage](repository_map.md#local-storage) before
discarding any intermediate outputs.

### Can I rewrite that sentence?

Suppose a chapter says a replay “does not prove” that another lab can
repeat the result. Keep the caveat if it helps. The repetition check
prints those words for editorial review. It still stops when a long
paragraph repeats. Compare the two passages and explain the particular
failure each reader should look for. Changing a few synonyms leaves
the problem in place.

For the support count, edit the owner. Each manifest chapter supplies an
evidence level. The generated summary reports the share at `argument`
beside the count of promoted claims. A narrower finding can change
without moving the thesis. Keep the summary in the current section of
the README, home page and publication guide. The candidate snapshot
also receives it. The deployment contract states the agreed ratio in
its own section. Old releases and quoted examples cannot supply
missing current data.

Run `python3 -m unittest discover -s tests -p test_projection_plan.py -k PublicClaim`
and `python3 scripts/validate_public_status_consistency.py`. The first
check exercises editorial changes, a mixed distribution, hidden or
misplaced counts, lost support and a false promotion. The second checks
the generated text against the records. The wording around the summary
can change. Keep the reader's warning about the status of chapter
theses and the exact identities of quoted releases.

### Why did the checks stop?

Read the overall result and the individual records together. Try a
small selection that includes both current and historical checks.

```bash
python3 scripts/run_validation_registry.py --tier deep --diagnostic \
  --select sync_scaffold.py --select validate_validation_registry.py \
  --select validate_ci_supply_chain_pins.py \
  --select validate_manim_v2_production_ledger.py \
  --report build/diagnosis.json
python3 -m unittest discover -s tests -p test_validation_runner.py
```

The [December 14 review](ci_supply_chain_pinning.md#december-14-local-review)
renewed the pins. The media discrepancies remain open.

The local December 12 run failed. Of five selections including the
base gate, four started. Three passed. The fourth reported nine
expired reviews in `ci/dependency_pin_inventory.json`. The video
validator had no reviewed read-only contract. It never started in
this run. The separate ordinary gate for that validator rejected
107 controls as intended and still reported seven differences across
four treatments. Resolve the [treatment discrepancies](#did-the-old-video-plan-ever-match-the-book)
before reusing those plans.

| Question | What to inspect in the JSON report |
|---|---|
| Was the intended set checked? | Compare the requested IDs and base gate with `units[].unit_id`, `selected`, `started` and the sum of all `counts`. Treat every incomplete status as unresolved. Check the registry identity before and after. A final registry change can fail the whole run even with no failed unit. |
| Which checks share a reason to stop? | `failure_groups` lists incomplete unit IDs by diagnostic, owner and next action. Check `missing_capabilities` and `blocked_by` separately. A common symptom can have more than one cause. |
| Which version failed? | Compare `script_sha256`, `input_sha256` and the loaded registry digest. The input map covers declared files found before each check. It cannot certify an entire directory, missing file or undeclared dependency. |
| Did the test reject the wrong examples? | Inspect `detail.rejected` and `detail.residuals` when reported. A missing count is unknown. An invalid baseline can prevent controls from running. A control that should have failed but passed calls the instrument into question. |
| What should I investigate? | Use the recorded command, duration, status, exit code and bounded raw log for a started unit. Check log truncation. Read the recorded reason for an unstarted unit. |

The scaffold reports stale generated files. The graph checker reports
an invariant failure. The registry distinguishes invalid input from a
failed control. Pin expiry has a separate category. The video check
identifies mismatches confined to current treatment inputs. Other
rejections can still require inspection of the raw log. A missing,
malformed, repeated, conflicting or truncated detail record cannot turn
a failed process into a pass. The runner tests combine fifteen rejected
processes, three missing prerequisites and a successful independent
check. They also exercise a child that announces success before
exiting with an error.

### When the original check already fails

A chapter edit can leave an old digest in a review packet. Replace the
digest there with zeros and the same validator can reject both copies
with the same message. Subtracting those two messages once produced a
false report that the changed copy passed. Keep the original failure.
Run the rejecting controls only once the required inputs, independent
checks and any deterministic rebuild agree. Then try each change on
a separate copy and ask whether the validator accepted it. A skipped
control supplies no evidence of rejection.

The recovery example has two valid starting points. The authored
incident must stay on hold. A separate positive control changes the
observations and expects recovery. Each must pass its own check before
further changes can test rejection. The positive control cannot replace
the original fixture.

### When an exercise disappears from chapter staging

The exercise guide reads the validation registry to obtain each command.
Declare both the registry and its rendering helper as scaffold inputs.
A new helper also needs an explicit entry in `required_artifacts` so
a disposable workspace includes it before the first commit. Preserve
the staging boundary around unregistered files.

```bash
python3 scripts/book.py plan --changed scripts/implementation_readings.py
python3 scripts/validate_validation_registry.py
python3 -m unittest discover -s tests -p 'test_chapter_admission_staging.py'
python3 -m unittest discover -s tests -p 'test_validation_infrastructure.py'
python3 scripts/validate_dynamic_spine.py
```

Look for `scaffold` and Appendix K in the plan. The last command uses a
temporary copy, inserts a chapter, checks the Reader boundary and removes
the chapter. The generated pages must return to their original bytes.
Never refresh a historical result to force a rehearsal to pass.

### What does a local check cost?

The temporary chapter test above prepares the same declared files for
each rehearsal. On December 12 the working copy contained 10,537
declared files covering 438,293,162 bytes. The original macOS path
tried a separate clone process for each. At 128 KiB and above it still
does. For the other 10,265 files the staging code now uses Python's
metadata-preserving copy directly. Other platforms keep the existing
copy path.

| Staging the same source on one Mac | Two local runs in seconds | Mean in seconds |
|---|---|---|
| Previous copy path | 106.9, 109.3 | 108.1 |
| Direct copies below 128 KiB | 58.8, 69.6 | 64.2 |

The new path ran first and last. Time covered
`validate_dynamic_spine.copy_source_tree`, including its source and
destination checks. Every run matched file names, digests, sizes and
permission bits. No staged file shared an inode with its source.
The digest of the ordered source inventory for this comparison was
`7f18a5a1c803c2e092809865119cdad0ca394054927ffc92f051654351bbec70`. To reproduce the comparison on a new checkout,
time only the call to that function with a fresh temporary destination.
Use the same checkout for both policies, change only the size condition
in the copy helper for the comparison, and keep the identity checks.

The direct copies account for about 92 MB of source data. Reserve space
for the entire stage when cloning is unavailable. System load and
filesystem caching varied. Two runs per path on one machine do not give a
portable speed estimate. These runs did not install a chapter.

**Why a prose correction can change a thousand files.** In three local
comparisons, a source table edit, a prose repair and the diagram revision
changed the snapshot identifier in 256 node files and 288 relationship
files per channel. All 9,164 nodes and 51,472 relationships matched
exactly in each pair. Both channels together account for 1,088 changed
files just from that identifier. Review the changed inputs even if
the navigation records agree.

| Local revision | Changed working files | New or changed site files across both channels | Seconds for the ten post-render checks |
|---|---:|---:|---:|
| Source table and links | 177 | 1,650 | 393.6 |
| Two prose corrections and their review records | 46 | 1,180 | 546.7 |
| Selection cost and instrument exercises | 8 | 16 | 476.7 |
| Diagram revision and controls | 40 | 1,428 | 610.3 |

The last revision also retired two stylesheet names. The time column
excludes rendering, manual review and the separate source tests. It sums
the ten durations in each local HTML report. A small file count can
still require both browser checks. Preserve the full workflow when
assessing a release.

**Where did the time go?** In the December 12 homepage and changelog
repair, a local Quarto render of 105 pages took about 260 seconds
from creation of the render log to its final write. That excludes
staging, the separately installed paper pages, Reader assembly,
packaging and HTML checks. Five of six historical publication checks
failed on the first draft. The maintainer had to recover the links to
the earlier release records and distinguish the review baseline from
the build in hand. After correction all six passed. Rebuilding the
site also let us test whether search returned the two most recent
entries in both channels. Counting search destinations alone missed
the original failure.

The active roadmap check had a different cost. It made a deep copy of
all book records for each of 178 deliberate errors and held every copy
until checking began. The [validator](../scripts/validate_post_v2_3_maintenance_transfer_and_publication_roadmap.py)
now checks one example at a time. An edit gets its own copy of each
record it accesses by key. The checker reads the remaining records
without modifying them.

| Same loaded inputs on one Mac | Seconds including copying | Seconds inside the checker | Peak Python memory, decimal MB |
|---|---:|---:|---:|
| Selective copies, first run | 27.6 | 27.4 | 405 |
| Original | 139.5 | 37.1 | 4,056 |
| Selective copies, repeat | 36.0 | 35.7 | 400 |

The unchanged input passed in all three runs. The 178 edits produced
the same 304 diagnostics in the same order and the same work order
summary. Each run still called `git show` 179 times and `git merge-base`
179 times. Avoid caching those answers across changed revisions.
Concurrent work and caching varied. One comparison cannot predict
full CI time.

To repeat this measurement, use a separate Python process for each
variant with `PYTHONHASHSEED=3` and the same checkout. Load `inputs()`
once and time `main()` with `--work-order` using that value. Sum the
time inside `errors()`, count child commands and record the process
high water mark with `resource.getrusage`. Compare the ordered edits,
every diagnostic and the printed summary. Hash the loaded records
before and after. Reject a speedup if an example contaminates the
next one. Keep edits on keyed access and keep the checker read-only.
Run the ordinary command as well to cover input loading. Use the
[change plan](#contributor-entry-point-and-current-projection-previews)
to select checks for a small correction.

**Which command checks the graph?** The registered product check
(`validate_product_projections:236`) already runs the whole graph
validator before inspecting the products. The December 12 coverage
failure came from counting only standalone commands. The coverage
check now looks for the declared graph input and a direct call in
the product entry point. Importing a helper alone cannot satisfy it.
The [ownership tests](../tests/test_graph_claim_ownership.py) exercise
a graph failure with and without a site and require the product
command to propagate it. Run the standalone check for diagnosis.
Keep the graph in the product run if the entry point changes.

### When a byline changes a download

Correcting a name in the metadata used to select only the credit
check. A contributor could have fixed the appendix while leaving
the wrong name in a researcher's download. Compare the plans for an
author correction, a new locator and a change to the exporter.

```bash
python3 scripts/book.py plan --changed sources/bibliographic_metadata.json
python3 scripts/book.py plan --changed products/worked_source_locators.json
python3 scripts/book.py plan --changed scripts/research_bibliographies.py
python3 -m unittest discover -s tests -p 'test_projection_plan.py'
python3 -m unittest discover -s tests -p 'test_contributor_commands.py'
```

Each plan should name `public-products` and
`validate_product_projections:236`. The credit edit also needs
`validate_source_appendices:064`. After rebuilding the affected
products, open the entry in both BibTeX and CSL-JSON and check
the author order and cited edition against the original. Check
the affected chapter downloads too. A plan lists work to perform.
It does not regenerate files or accept the change.

The planner now reads the study manifest, replay file lists, graph
inputs and cited proof and evidence paths. It selects a check without
running a study or rewriting its results. A test asks the builder for
its full file list, including optional routes, and verifies that
each path can invalidate the products. When changing that list, update
the owning manifest or the explicit input in `validation/registry.json`.
Avoid selecting every file in an experiment directory.

**Cost of checking a small edit.** A December 12 local comparison
used the same checkout and rendered pages. Adding one space to the
metadata in memory left the earlier HTML input comparison unchanged.
The expanded comparison identified the metadata file. Across five
alternating pairs the median time to collect one inventory increased
from 0.145 to 1.296 seconds. The two inventories covered 1,006 and 1,242
files respectively. Each run takes two snapshots. This measures local
input collection under concurrent load. It excludes rendering, browser
checks and any estimate of time saved by catching a stale export.

### When a source note changes a video review

Try a note-only change without editing a chapter.

```bash
python3 scripts/book.py plan --changed sources/source_notes/ext_pagedattention_vllm_2023.md
python3 -m unittest discover -s tests -p 'test_projection_plan.py'
```

Look for `manim-production-identities` and its named check
`validate_manim_v2_production_ledger.py:444`. The ledger builder reads
the inventory entry and note for each chapter assignment. It uses
`source_ids`, so a missing claim mapping does not remove the dependency.
The plan reads those assignments from the current book structure. The
shared note remains an input until its last assignment goes away.
Changing the assignment itself also selects the owner through
`book_structure.json`.

In the December 11 comparison, the original plan missed this owner.
The corrected plan selected 11 owners and 63 checks, adding just the
ledger and its check to the earlier ten owners and 62 checks. Changing
the PagedAttention note in memory changed the source digest for Virtual
Context, Fast Generation and Resource Economics. The other 86 entries
were identical. Restoring the note recovered the original ledger.

The local comparison recorded 992 distinct file reads by the production
builder. The previous selectors missed 627 assigned notes, the source
inventory, the top-level authoring guide and six visual dependencies.
The updated plan accounted for those reads and the 176 and 87 files
read by the visual manifest and video index builders respectively.
These counts include overlapping files. They cover this checkout and
the executed branches. Optional future inputs still require review.

### Did the old video plan ever match the book?

A chapter edit makes yesterday's plan stale. It does not tell you
whether the plan described yesterday's book accurately. Recover
the chapter path and the ordered source assignments from the plan's
own commit. Compare the original chapter, inventory rows and notes
with the two digests in the treatment. Separately compare the
treatment with the ledger built from today's files.

```bash
python3 -m unittest discover -s tests -p 'test_projection_plan.py' -k TreatmentSourceTests
python3 scripts/validate_manim_v2_production_ledger.py
```

The second command still failed on December 14 after all 107 rejecting controls.
All four treatments reproduce their original chapter and source
context. Each differs from the current chapter. Three also differ
in their assigned material. The table identifies where to start
the editorial comparison.

| Treatment | Original revision | Source changes since then |
|---|---|---|
| ASI is a stack | `a3680be481` | All eight assignments, notes and inventory rows match. Review the changed chapter. |
| Efficient ASI | `a3680be481` | Inspect the two notes on emergence and three inventory changes involving the scaling and emergence papers. |
| System boundaries | `a3680be481` | Compare the CaMeL note across revisions. |
| Stable capability fields | `6fc36d3af9` | Compare the deterministic capability compilation note across revisions. |

An inventory change can be bibliographic. These comparisons identify
records to inspect. They do not establish a change in meaning. The
tests also change the order of two assignments, a note and an inventory
entry independently. Simply copying today's digests into a treatment
fails the comparison with its original revision.

Of 89 entries, 65 were planned, 20 had narration drafts and four had
beat plans. None had an accepted generation-two video. There were
72 local predecessors, 12 withdrawn private predecessors and five
chapters without a predecessor. Keep the earlier records. A new
script or render would not resolve a missing historical reference.

Leave the four treatments and downstream reviews open. At the next
authorized media review, compare the disputed inference in the chapter
and its diagram with the exact words, frames, captions and description.
Test one changed case against the written lesson before scaling up.
An unchanged file cannot establish teaching value. The production
check's execution contract still needs review.

### Which script do the captions describe?

Run these read-only checks from a checkout with full Git history.

```sh
python3 -B -m unittest discover -s tests -p test_visual_narration_comparison.py
python3 -B scripts/compare_visual_narration.py
```

The comparison now also rebuilds the chapter and source hashes at each
treatment's recorded commit and in the current checkout. It checks scene
file identity without importing Manim. It exits unsuccessfully on stale
words or sources. A matching file hash establishes which file we have.
To find out whether the words belong to this script, concatenate the
numbered WebVTT cues in order and compare whitespace-separated words
including punctuation. Check the planned beats against the same script.
The reader accepts the plain numbered cue format of these drafts only.

On December 13 the 55 beats across four drafts reproduced the current
scripts. All 244 cues together belong to earlier scripts. For each
chapter the revision below contains the earlier narration at the same
path, plus byte-identical copies of the current caption file, transcript
and thumbnail. The current drafts have only reached beat planning.

| Plan | Beats | Cues | Words in captions / current narration | Earlier revision |
|---|---:|---:|---:|---|
| ASI is a stack | 21 | 56 | 491 / 398 | `e29074e6e5f17a5fda82e8359791dac6b163075a` |
| Stable capability fields | 6 | 58 | 510 / 496 | `cb341267090b1bb103095ab34368bb32e46101c9` |
| System boundaries | 14 | 67 | 603 / 439 | `0331e3a8e571c38af7271b912d0f8cb4b225fae5` |
| Efficient ASI | 14 | 63 | 525 / 435 | `42a5e419582300c1a4c34f8cbe0bc240949b10c8` |

**Which decision could the pictures get wrong?** Use these four
comparisons before authorizing a new script. Beat numbers refer to the
written plan and its screen labels. No rendered frames were assessed.

- [ASI is a stack](../visual_edition/chapters/asi-is-a-stack-not-a-model/generation-2/beat_plan.json),
  beat 19. The old captions open on duplicate files. The script now asks
  about a database. Keeping permission distinct from observation is
  useful in either case. The final claim that a distinct question earns
  a boundary leaves out the [cost comparison](../chapters/asi-is-a-stack-not-a-model.qmd).
  Ordinary Git preserved the same repairs in four matched paths with
  zero extra receipt files against fourteen. Show both options handling
  the same discrepancy. Ask which one recovers the missing fact. Keep
  the simpler workflow on a tie. One process can answer several questions.
- [Stable capability fields](../visual_edition/chapters/stable-capability-fields/generation-2/beat_plan.json),
  beats 3–4. A rejected Spanish request and attempted publication
  violate different requirements. The proposed private trial needs a
  separately enforced block on publication and a fallback for excluded
  cases. If the block fails, withhold the trial. The [corrected source
  note](../sources/source_notes/deterministic_capability_compilation.md)
  places hazards and invariants in the coverage check. Test cancellation
  by checking whether the draft changed. An interface match alone leaves
  that question open. The chapter's tested fixture concerns context
  adequacy. Harbor Line is an invented example.
- [System boundaries](../visual_edition/chapters/system-boundaries-and-authority/generation-2/beat_plan.json),
  beats 7 and 9. The diagram spends the one available use and refuses
  replay. Now lose the observation of the $240 debit. Keep the grant
  consumed and reconcile the balance before anyone proposes a retry.
  Refusing a second request cannot establish whether the first debit
  occurred. The [CaMeL comparison](../sources/source_notes/ext_camel_prompt_injection_2025.md)
  assumes a trusted user prompt. Its two paper versions cannot establish
  the fictional bank's enforcement or supply two independent replications.
- [Efficient ASI](../visual_edition/chapters/the-efficient-asi-hypothesis/generation-2/beat_plan.json),
  beats 4–5. The parser costs 1 + 8 + 3 after repair and review.
  For the nine-unit route to win, its remaining costs must total less
  than three units, assuming both pass and the parser has no further
  costs. At three the totals tie. Label what the nine includes before
  showing a winner. Neither the updated scaling citation nor the two
  emergence papers measure invoice costs. Use the [ordinary cascade](../chapters/the-efficient-asi-hypothesis.qmd)
  as a comparator and retain the finite-list limit in beat 13.

These are proposed editorial decisions. Keep the old companions with
their earlier wording. Revisit after the script and sources are settled,
then check speech, image, transcript, captions and thumbnail against
one another. A word comparison cannot establish timing or comprehension.

### Which pilot could teach more than the prose?

**December 15 decision. Hold production.** All four treatments match
their original chapter and source hashes. All four chapter texts have
since changed. The assigned source lists are identical. The stack
chapter's source context still matches. The capability and authority
chapters each have one changed note, identified above. Efficient ASI
has two changed emergence notes and three changed inventory entries
(the two emergence papers and the scaling paper). These are reasons to
check specific claims. They do not by themselves show an error.

A second pass through scene code found four decisions worth testing.
This pass did not review rendered frames, sound or audience responses.

| Scene | What the source already shows | What a reviewer should challenge |
|---|---|---|
| [Stack, beats 10–13 and 19–20](../visual_edition/chapters/asi-is-a-stack-not-a-model/generation-2/scene.py#L378) | Twelve rows disappear. A tool reports 12, a separate counter reveals 13, and the difference is marked unexplained. The closing image includes burden. | Ask which row was lost. Neither count identifies it. Preserve both accounts until the row identities can be compared. What evidence could ordinary database logging supply at lower cost? |
| [Capability, beat 4](../visual_edition/chapters/stable-capability-fields/generation-2/scene.py#L295) | The lease already says private only, expiry and publication blocked. The old cartridge is marked as fallback. | Give the new cartridge a live publishing credential. A label cannot contain it. Can the learner say why to stop the trial even if every translation succeeds? |
| [Authority, beats 7–9](../visual_edition/chapters/system-boundaries-and-authority/generation-2/scene.py#L516) | The adapter's first card says “REFUND RAN.” The next calls it an adapter report. The bank delta has a separate path. | Label the report by its source from the first appearance. Remove the observation and keep the use consumed. A missing observation proves neither success nor failure. |
| [Efficiency, beats 2–5](../visual_edition/chapters/the-efficient-asi-hypothesis/generation-2/scene.py#L115) | The invoice group puts tax at index 6 and total at 7. The beam from 6 ends at TOTAL. The [treatment](../visual_edition/chapters/the-efficient-asi-hypothesis/generation-2/treatment.json) requires both fields, vendor and privacy. | Connect total to total and test tax separately. Show a correct total with a wrong tax. The balance rotates clockwise with 9 on the right and 12 on the left. If weight means cost, the wrong end drops. Use one plus sign per addition. |

**December 15 · One pilot authorized for coordination.** The
[offline invoice storyboard](invoice-pilot/storyboard.html) lets a
reviewer move the reporting cutoff while keeping the complete bill
visible. Use Next to advance, then the arrow keys on the slider. Stop
at the price change and predict a winner before selecting Reveal. The
[written comparison](invoice-pilot/written.html) uses the same facts and
prediction. Readers can open the answer with the keyboard. The prose
displays all three cutoffs together. The storyboard lets the viewer move
between them. Pacing and interaction also differ, so a future difference
would compare the two explanations as delivered. It could not isolate
motion alone.
The page records no responses. Keep the changed invoices below away
from both teaching versions.

An independent source review found that the old sequence discarded the
invoice when the reporting window moved. Later frames appeared to
accept comparisons that had never been measured. The draft keeps four
checks, the correction from 84 to 91, the incomplete nine-unit tie and
the full bill together. The same reviewer then examined the first
storyboard. We added the price prediction, separated repair from review,
made the routes alternatives, and retained unresolved cases and equal
fallback access in the proposed comparison. A final comparison found
that readers could skip the answer and
continue to the service decision. Both versions now reveal the answer
before that decision. Both passed local keyboard and width checks
at 320, 390 and 1,040 pixels. This was an informed critique followed by implementation checks. No new viewer
has been tested.

The [draft narration and comparison](invoice-pilot/comparison.md) now
specify what must stay visible, a new transfer item about the cutoff,
masked scoring and a proposed stopping rule. The public worked cases
are for scorer practice. Reserve a fresh parallel form for readers.

**Handoff to the visual owner.** Reconcile the treatment with the
[current chapter](../chapters/the-efficient-asi-hypothesis.qmd#L94)
and [Reader](../editions/reader_manuscript/current/chapters/unit-02-the-efficient-asi-hypothesis.qmd#L349).
Keep the cutoff and prediction, show a conventional escalation route,
and leave the service winner unknown. Check the four acceptance fields
separately. Replace the prior captions and transcript after the new
script and timing review. The old captions end at 244.420 seconds
while the beat plan ends at 174.480. Keep the ledger at `beat_planned`.
The storyboard supplies no audio, production approval, cold viewing
or measured comprehension.

**First pilot to return to the visual owner.** Choose the invoice
because the reader can make a specific mistake even after getting
the arithmetic right. The teaching promise is to keep each failed
attempt on its route's bill and refuse a cheaper result that violates
one required field. The [written investigation](../editions/reader_manuscript/current/chapters/unit-02-the-efficient-asi-hypothesis.qmd#L358)
already prices repair and review. Its reuse example ties at 4/7.
An animation that only adds three numbers has little to contribute.

In the current treatment the nine units **include** the required checks.
The following are changes to that example for a transfer test. Restrict
the choice to two routes explicitly. The specialist and human options
on the opening menu have no complete bills. Assume identical other
costs and permitted handling unless a row changes that fact.

| New invoice | Parser, repair and review | Other route, including checks | Decision |
|---|---:|---:|---|
| Both pass | 1 + 8 + 3 = 12 | 9 | The other route saves 3. |
| Extra check costs 3 on the other route | 12 | 9 + 3 = 12 | Tie. There is no demonstrated saving. |
| Review costs 0.2 and the extra check costs 1 | 9.2 | 10 | The repaired parser saves 0.8. |
| Same prices, parser still reports the wrong tax | 9.2 | 10 | Reject the parser even if the total matches. |
| Same tax failure, other route forbidden to see the data | 9.2 | 10 | Neither is eligible. Stop and seek an authorized alternative. |

**How to test the added value.** After the owner resolves the script
and source gates, give one group the written investigation plus a
plain worked invoice and another the same investigation plus the
reviewed pilot. Match the facts, examples, available time and access
to replay or rereading. Keep the transfer questions and answers out
of both versions. Use fresh participants and the same unseen changed
invoices. Before collecting responses, fix the allocation, sample,
scoring and stopping rule. Have a reviewer unaware of the assignment
score the choice and explanation together. Count failures to reject
an ineligible route separately, along with omissions and time used.
An arithmetic gain cannot offset more forbidden choices. A tie or
uncertain result leaves expansion on hold. Keep production review,
a cold viewing and measured reader understanding separate. None of
those three results is available for this proposal.

### Checking the assembled site

The `html` command consumes the post-render check interfaces in the canonical
Pages workflow. It begins immediately after the main Quarto HTML render,
including the checks later in that step. The ten checks cover installed
Reader integrity, the paper library, finalized public routes, product
projections, release channels, public status, static Human view, browser
navigation, all strict browser page/viewport pairs and the resulting report.
The navigation check takes the site path positionally. Use the pinned
Playwright installation in `ci/browser`. If its bundled browser is unavailable,
`PLAYWRIGHT_CHROMIUM_EXECUTABLE` can point to a local Chrome executable for
the navigation check. CI checks Reader integrity before public search is
installed. The contributor command adds `--finalized` to that read-only
check. It compares the original install manifest, recomputes dictionary
links and search files from the rendered Reader, and checks the entire
installed payload including the added shards.
`--plan` previews their budgets and side effects without writing or executing.
Run it after the existing HTML render/install/build pipeline has produced the
site. By default the channel/status checks require a clean tested-commit
record. Explicit `--local` permits a dirty-worktree diagnostic and relaxes only
those two clean-commit requirements. Browser reports/screenshots and bounded
logs are ignored outputs under `build/`; other selected consumers are read-only.
Missing or changed workflow interfaces fail until the adapter is reviewed.
Missing capabilities, check failures and changes to the site or declared
inputs fail the aggregate result. An HTML check neither runs the full source
CI tier nor supplies clean render provenance or publication approval.

If the ten checks pass individually but the overall result fails, inspect
`site_unchanged` and `changed_inputs` in the reported JSON file. For
example, an edit to `sources/bibliographic_metadata.json` after the export
check can leave the rendered pages unchanged while invalidating the run.
The checker compares the product builder's repository inputs, including
the bylines, worked passage locators, exporter and study records, at the
start and end of the run. It also compares the manuscripts, installed
Reader inputs and rendered files. If it cannot reconstruct the final
inventory, `changed_inputs` is null and `input_recheck_error` gives the
reason. Restore the required inputs, regenerate the affected views and
repeat the checks. A file changed and restored between the two snapshots
can escape this comparison.

When changing the homepage or preface, render the changed input and
check the resulting site. Run `python3 scripts/validate_external_review_status.py`
as well if the review policy or its public references change. The
December 11 correction restored a missing homepage reference. The link
names the exact Git revision of the policy. Check the linked heading
and compare the pinned file with the current policy on each revision.
The [reporting guide](../CONTRIBUTING.md#routing-a-report-after-publication)
is conditional on the author opening intake.

The HTML command now records the homepage, preface and review policy.
In three separate changes during a simulated check, the earlier command
missed all three changes when the rendered bytes stayed fixed. The
[contributor tests](../tests/test_contributor_commands.py) now require
a failure for each. Stable hashes across a check still cannot show
whether a site was stale **before** the check began.

`sync_scaffold.py --check`, `sync_paper_library.py --check` and the default
`build_human_reader_current.py` check generated outputs without rewriting them.
The scaffold reports exact changed paths and before/after identities. A normal
scaffold sync preserves timestamps when bytes are unchanged and installs each
changed file through a complete temporary file. This is individual-file
replacement; whole chapter birth and multi-file publication remain separately
governed transactions. The full HTML pipeline remains owned by
`.github/workflows/build-pages-artifact.yml`, including reader installation,
paper routes, canonical status, product/channel checks and the mandatory
browser gate. The command surface does not create another publication owner.

The HTML publication workflow installs the pinned Python publication/schema
dependencies, Node/browser runtime and Quarto. Its source gate checks the book,
public-safe publication surface, canonical public-status consistency, source appendices/mappings, outline, current
reader, editorial packets, claim census and executable deployment contract.
It then renders the technical book, reader and paper library and runs the
existing status, product, channel, browser and artifact-integrity checks.
Research runtime installation, the full deep registry and Lean work remain
owned by the scheduled/manual deep-validation and research workflows. HTML
publication does not rerun those campaigns or renew their dated evidence.
This separation prevents an expired research-installer review from blocking
publication of an otherwise checked manuscript. The deploy workflow still
accepts only the successful build's exact commit-bound artifact, rechecks
current-main eligibility, and attests the deployed status.

The public reader installer builds its replacement in a sibling staging
container outside the publishable site, validates the complete payload,
current crosswalk, route map and surrounding-site links, then swaps the
`reader/` directory in one namespace operation. It shares the rendered-site
lock with channel generation. `--check` compares installed bytes and metadata
without writing; the Pages workflow runs that check after installation.
`reader-install-manifest.json` is generated integrity metadata, not approval
or an evidence transition. Unknown added files or damaged receipts block
replacement. A legacy reader is adopted only when all bytes exactly match
the known current payload; otherwise preserve the existing site and build a
fresh output. If directory fsync fails after exchange, the command reports
failure and retains the prior tree plus an uncertainty receipt outside the
site. Process interruption evidence does not establish physical power-loss
behavior or certify all filesystems.

### Is that local pass still useful?

A site can sit untouched on disk while the source text changes. Start
with the path printed by the HTML checker. Supply the site explicitly.
For example, if the saved report is at `build/book-html-check-example/report.json`
and the tested site is still in `_site`, run

```bash
python3 scripts/book.py doctor --tier pr --site _site \
  --html-report build/book-html-check-example/report.json
```

Read the `html` object alongside the existing capability preflight.
The command reads the files and the current workflow. It neither
executes the commands in a saved report nor reruns browser checks.

| What you see | What to do |
|---|---|
| Failed, cancelled, timed out or unrun check | Read the diagnostic for the first incomplete check. Restore its prerequisites before rerunning it. An unrun check provides no result. |
| An input changed during the run or its final inventory is missing | Use the recorded paths or recheck error to locate the break. Rerun after the inputs are stable. |
| A previous pass with changed inputs, site files, plan or checkout | Inspect the differences. Rebuild affected outputs, then check the assembled site again. |
| Matching local pass and expired dependencies | Retain the local result. The separate [dependency review](ci_supply_chain_pinning.md) remains overdue. Deadlines here use today's UTC date even during a historical replay. |
| Local build and an earlier deployment receipt | Cite the earlier release by its recorded revision. Leave the currently served revision unknown until independently observed. |

In a December 12 rehearsal the same saved site and report matched before
a manuscript edit. Afterward the site had zero file differences, yet
35 declared inputs had changed, including 29 chapters. The comparison
exited unsuccessfully while preserving the original ten passes. It
also reported all nine October 8 deadlines as expired.

A matching result applies only to the named run and the listed inputs.
It cannot prove that the site was built from them, that the report is
authentic, that every source test passed or that the live site matches.
Use the [tested artifact contract](tested_artifact_deployment_contract.md)
for publication. Neither a current pass nor a release changes a claim's
support.

### Follow a claim back to its chapter

Start with a claim whose record gives the chapter name once for the
whole file. From the project root, run the current compiler and ask for
one direct relationship.

```sh
chapter=replaceable-cognitive-substrates-beyond-transformer-monoculture
python3 scripts/book_knowledge_graph.py --path "chapter:$chapter" \
  "claim:$chapter.abi-proposal-effect-separation" --predicate owns_claim --depth 1
```

Expect a single step with `authority` set to `navigation_only` in the
result. Its origin points at `/atoms/1`, the second entry in the
[substrate file](../evidence_quality/replaceable_cognitive_substrates_claim_atom_addendum.json).
Open **Owning chapter** in the graph and follow **Claims** back to the
same statement. Use **Show more links** to see the whole list.

A shared identifier has a different path. The chapter owns the current
core claim. A retained version points to that same identity through
`retained_record_for`. Check the exact wording, scope and support on
the version you plan to cite. Adding a navigation link leaves that
judgment unchanged.

```sh
python3 -m unittest discover -s tests -p 'test_graph_claim_ownership.py'
python3 scripts/validate_book_knowledge_graph.py
python3 scripts/build_claim_atom_registry.py --check
```

If a record loses its owner, check the explicit declaration in the row
or its enclosing file. Preserve the earlier record. When the owner is
missing or the two declarations disagree, investigate the source before
rebuilding. A name that resembles a chapter ID is insufficient.

### Correct a claim review

Start with a proposition in the [claim index](claim_atom_registry.md).
Follow the dossier to the chapter and review. Check the passage and the
strongest contrary evidence. A change in support goes through the
evidence transition process. A correction to a rationale can leave the
disposition and the proposition intact.

```bash
python3 scripts/book.py plan --changed evidence_quality/claim_reviews/compact-generative-systems-and-residual-honesty.json
python3 scripts/book.py projections
python3 scripts/build_claim_atom_registry.py --check
python3 -m unittest discover -s tests -p 'test_projection*.py'
```

The plan reads the [review index](../evidence_quality/claim_atom_reviews.json)
and uses the builder’s own chapter selection for the Markdown dossiers.
A named packet or a missing generated dossier triggers the same review.
If the correction is justified, run the builder without `--check`,
inspect the diff and run `python3 scripts/validate_claim_atom_registry.py`.
Check the downstream owners in order. A changed explanation may affect
only the queue. A changed proposition may require a new argument,
evidence or a narrower conclusion in every affected edition.

On December 11 the review above selected six owners and 14 checks.
The old plan selected zero owners and two checks. The supplemental
[substrate dossier](../evidence_quality/claim_dossiers/replaceable-cognitive-substrates-beyond-transformer-monoculture.md)
has a separate owner. An unlisted review file cannot stand in for an
indexed one. The counts describe selection, not a completed review.

#### Keep an objection with a result

A receipt can pass every test and still leave a useful question open.
In the [Circle dossier](../evidence_quality/claim_dossiers/circle-calculus-and-proof-carrying-ai-contracts.md#open-scope-questions)
one consumer rejected four altered receipts. Would a manifest with the
same version information, hashes and tests have cost less to use?

1. Find the exact proposition and accepted decision. Compare
   [the named target](../evidence_transitions/post_v2_3/p5_circle_named_target_receipt_prototype_backed.json)
   with [the earlier example](../evidence_transitions/v1_0_measured/circle_external_rope_receipt_prototype_backed.json).
   Only the first decision identifies `mechanism.003` directly. The
   earlier example bears on a narrower part of the chapter thesis.
2. In the owning [review](../evidence_quality/claim_reviews/circle-calculus-and-proof-carrying-ai-contracts.json),
   add an entry to `scope_challenges`. Use a distinct ID. Record the
   SHA-256 of the proposition's UTF-8 bytes and of the decision file,
   the decision ID and the date. Give both readings in terms a reader
   could test. State who supplied the objection, who can judge which
   part and whether they shared the cases, tools or scoring.
3. The chapter maintainer records what to keep, why and what would
   change that judgment. A proof specialist can assess a theorem's
   assumptions. A second consumer can report integration failures and
   cost. Neither role alone can establish both. Keep the disagreement
   visible when one perspective is missing.
4. If a reader later supplies a correction, follow the
   [postpublication policy](external_review_status.md#current-policy)
   and [intake rules](../scripts/validate_external_review_intake.py).
   Cite an accepted review by its public record and respect attribution
   limits. A request or a blocker supplies no review. Preserve private
   notes outside this book. The present example is an editorial
   objection, with no outside reviewer.
5. Retain the prior objection and rationale in the version history.
   Add a dated response that names the new evidence and identifies
   the earlier objection. Recheck the exact wording and decision before
   carrying an objection to a revision. When evidence warrants a change
   in support, use the existing transition process. An objection always
   has `support_state_effect` set to `none`.

Rebuild the dossiers as above. Compare the rendered account with both
readings and check the decision and its source by hand.

```bash
python3 -m unittest discover -s tests -p 'test_claim_scope_challenges.py'
python3 -m unittest discover -s tests -p 'test_prose_review_links.py'
python3 scripts/validate_claim_atom_registry.py
python3 scripts/validate_external_review_intake.py
```

When a prose link changes, read the full sentence at the recorded line.
The scan keeps visible link text. A linked title can contain a word
like “improves” without reporting any improvement in this book. Check
the surrounding assertion. If the sentence changes identity, save
the prior decision and its successor in `prose_review_lineage`.

#### Check the other two edit paths

For a source revision, start with the [locations needing review](source_evidence_audit.md#locations-needing-review).
In the working copy a change to `sources/source_notes/ext_pluralistic_moral_gap_2026.md`
selected ten owners and 62 checks. A change to
`chapters/compact-generative-systems-and-residual-honesty.qmd`
selected 18 owners and 80 checks. Both put the source audit and
Human-view ledger before the current status. The plan includes all six
consumers of the note, appendices, non-core ledger and reading paths
added in this pass. The check forms use no network. Five read the
working copy and one generates a temporary Reader. Each has a
180-second ceiling. The separate rebuild commands can change files.

The review, source and chapter examples still selected 12, 49 and 63
checks with unreviewed execution contracts respectively. Another 185
registry units lack input declarations. The planned lists can miss
dependencies. Run the full applicable gates before any release.

The source test removes the chapter assignment from an in-memory
copy of the note. It checks for the missing pair, preserves the last
report and repeats with the original input. The status tests reject
an invalid overlay and an inadequate opening before installing any
replacement. These tests cover individual failures. They cannot show
that every consumer draws the correct conclusion from a changed paper.

#### Recover the version behind a note reference

The first December 11 [location review](source_evidence_audit.md#replaced-note-references)
found 54 out-of-range references to 40 distinct notes across 17 chapters.
For 53, the start still exists and the end falls outside the current
file. One starts beyond the end. All 40 current files match their
bytes at `77cf530f8`.

For each path, list changes with
`git log --full-history --format=%H 77cf530f8 -- <path>`.
Read each available revision using `git show <revision>:<path>`.
Decode as UTF-8, count lines with `splitlines()` and require
`1 <= start <= end <= line_count`. Check previous names using
`git log --follow --name-only --format= 77cf530f8 -- <path>`.
Across the 40 paths there were 74 distinct note blobs and no earlier
names identified. No version found at the cited path contained the
entire corresponding range. This search covers committed history
reachable from that revision. It cannot recover an uncommitted draft
or establish what an author intended to cite.

For each unresolved assignment, compare the mapped claim and its
limits with the original work. Record the edition, section or table,
what the comparison actually shows and a reason the conclusion might
fail. Preserve the earlier location and explain any replacement. If
the source remains unavailable, mark that dependency unresolved and
narrow the dependent claim. A line-count check alone cannot clear it.

#### Check the display credit against the bibliography

Compare the publisher's byline with the inventory label, source note
and [bibliography records](../sources/bibliographic_metadata.json).
If they differ, use the byline for the cited edition. Keep older
editions and their dates distinct. After regenerating Appendix H,
run `python3 scripts/validate_source_appendices.py`. For a shortened
credit using “et al.”, supply the ordered names from the cited
edition. If authorship remains unresolved, cite the work by title
and record the gap. For a committee, distinguish the committee,
its chair and the order printed in the manual.

**Check the edition behind the link.** A catalog entry may identify
the conference paper while a figure comes from an earlier preprint.
Keep the catalog URL. Supply the corresponding `arxiv_id` only after
matching the title and authors. If the URL leads to another site,
Appendix H displays the original source and the arXiv address
separately. A versioned arXiv URL keeps its version. The validator
checks the identifier and original link within each row. Two entries
for one work still need two correct rows.

Match `version_used` in the export metadata to the edition read.
A DOI for a later journal revision can belong in the edition history
even when the reference manager should cite the preprint. To carry
a locator and its limit into the chapter bibliography, link the
exact reviewed URL in the chapter, including its page or fragment.
An assignment or a link inside a code example is insufficient.
Check the human bibliography, CSL-JSON and BibTeX after regeneration.
The automatic checks cannot establish that two versions make the
same claim.

```sh
python3 scripts/sync_scaffold.py --check
python3 scripts/validate_source_appendices.py
python3 -m unittest discover -s tests -p test_preprint_links.py
python3 -m unittest discover -s tests -p test_research_bibliographies.py
```

The check flags duplicate bibliography IDs, an abbreviated credit
without at least two usable names and a credit whose name tokens
are absent from the first listed name. It ignores accent marks and
word order. It cannot verify identity, detect an omitted coauthor
from a plausible list or establish who led the research. Inspect
the byline in both the source and the exported citation. A metadata
repair alone leaves passage review open.

#### Add the first reading for an external assignment

Check the chapter's existing mapping and the work's inventory entry.
If a claim already has a citation, preserve its history using the
[correction procedure](#replace-a-citation-without-erasing-its-history).
For an unmapped use, see the [first readings](source_evidence_audit.md#first-external-readings).

1. Open the edition that readers can inspect. For a package or manual
   with a rolling catalog URL, keep the original URL and add the
   versioned page as `edition_url` in the inventory. For an arXiv paper
   use the catalog identifier and a versioned link with the PDF page.
   For a publisher PDF, pair a link ending in `#page=12` with a locator
   such as `PDF p. 12, Figure 10`. Count from the start of the file.
   For a GitHub manual, pin the file to the commit and pair `#L57-L60`
   with `lines 57-60` or `#L57` with `line 57`. Store the edition URL
   without the fragment so each chapter can cite a different passage.
2. Add the chapter mapping. Use `external_reading` to record the review
   date, basis, locator and finding. Put the precise public link in
   `passage_refs`. Keep the claim-specific interpretation, limit and
   proposed check separate. Omit correction history when none exists.
3. Follow the claim row to Appendix H and use the link under this
   chapter to return. Compare the finding with the original passage.
   When a source appears in several chapters, confirm the proposed
   check and return destination for each. In the graph, inspect the
   corresponding `maps_source_passage` edge.

The [cache example](../chapters/virtual-context-abi.qmd#cache-block-trace)
uses one paper figure and two software manuals. The automated checks
can reject a wrong edition link, a page or line mismatch, or a missing
return path. Open the link as well. The check compares records locally.
It cannot tell whether a publisher changed the file or whether the
passage supports the interpretation.

#### When a link leaves the edition

A link can work in the reference and lead nowhere after a section
or chapter is omitted. In the generated technical edition, keep
the destination local if it survives. Route a removed heading
to its original chapter only when the heading exists there.
Preserve fragments and queries. Keep a typo visible for repair.
The 26-unit Reader has a separate build and separate links.

Run `python3 -m unittest discover -s tests -p test_projection_preview.py -k ReaderReferenceLinks`
and `python3 scripts/validate_reader_spine.py --check`.
Test both a retained and an omitted target. Check the actual
paths and fragment IDs against the candidate site before release.
An absolute link to an unpublished change still depends on
publication. Files outside the site need a portable address.
For a retained result use the source revision that contains it
and compare the file bytes before linking.

#### Compare editions before subtracting scores

Keep the first figure with its original edition. In the
[CaMeL example](../sources/source_notes/ext_camel_prompt_injection_2025.md)
the second abstract reports a different percentage. Check
the task identities, exclusions, budget, model and scoring
rule before describing an improvement. When the question is
who lost service, compare the individual outcomes too.

Even if every mapping has a recorded review, check the
[local note list](source_evidence_audit.md#reviews-that-cite-only-local-notes).
Select the decision most likely to change. Review each use
of the source separately. Keep the local reference in its
history when adding a direct passage. If only an abstract is
available, bound the inference to what it says.

#### Separate a study from the institution that commissioned it

Check the author line, commissioning body, document number and
edition. For [PE 776.426](../sources/source_notes/ext_eu_ai_civil_liability_2025.md),
the original catalog named the European Parliamentary Research
Service. The publication record credits Andrea Bertolini. Read
the abstract for the proposed model, then check the applicable
primary text before making a claim about a rule in force.
Treat a project page’s consultation date separately from the
publication date of a versioned standard.

#### Compare the byline with the note

Read the work’s title and byline together. Match the DOI and
the edition before attributing a result. For [Shadows of quantum
machine learning](https://pubmed.ncbi.nlm.nih.gov/38971826/), the
catalog and the source note originally named different people.
Neither credit matched the publication. The five names in the
bibliography did. Keep the correction in the note and changelog.

Run `python3 scripts/validate_source_appendices.py` after reconciling
the three records. It compares abbreviated credits and explicit
lists joined by “and” with the ordered byline when available.
A matching initial is only a consistency check. Compare group
credits, titles, initials and incomplete names with the original
publication. Keep a working paper used for a passage distinct
from the published article used for attribution.

#### Check a passage from the chapter

After rendering, open **Source crosswalk** in the technical view.
The HTML build puts a **Check the evidence for this chapter** list
above the table when the chapter has a selected reading. Look up
the work by author or title. Follow the link to the location,
finding and limits, then follow **Claim and limits** back to the
matching claim. One paper may appear in several chapters.

The list uses `passage_correction`, `external_reading` and
`author_reading` records. It excludes pending assignments. The
table and Appendix A still cover sources outside this selection.
Keep the original intake in the note. If its description no longer
fits the evidence used today, update the shared catalog, chapter
and generated appendices together. Run the HTML checks to catch
stale routes and missing returns.

#### Keep an abstract when another chapter reads the paper

A conference catalog can link to a distinct proceedings PDF.
For [HippoRAG](../appendices/H_external_sources.qmd#reading-ext_hipporag_2024),
the original abstract stays in the source inventory’s `url`.
The PDF goes in `edition_url`. Each reviewed use keeps its own basis
and exact link. Keep an abstract-level reading bound to the abstract.
For a paper reading cite the PDF page, even if the abstract already
states the headline result. A previous unversioned arXiv HTML link
can identify the earlier work in the history only.

Compare the chapter downloads after a change. In the HippoRAG case,
the research agenda should still name the abstract while the memory
chapter gives the paper page and its limit. Verify both against the
chapter mappings. The shared catalog can list the full paper as an
edition used by the book.

#### Check a public project note

Use the [note readings](source_evidence_audit.md#first-readings-of-public-project-notes)
when the available source is the author’s summary of a proposal.
For an unmapped assignment, read the mechanisms and limitations
together. If a public paper is available, review the original first.
Never substitute a project note for a reading of an external work.

1. In the chapter’s mapping, cite ordered, nonoverlapping line ranges
   in `passage_refs`. For example, `sources/source_notes/orcp_moecot.md:13-25`
   and `sources/source_notes/orcp_moecot.md:29-31` include the design
   and the evidence boundary.
2. In `author_reading`, record `basis` as `author_note`, the date as
   `checked_on`, the source’s statement as `finding` and the ranges
   as `location`, here `Public note, lines 13–25, 29–31`. Set
   `note_sha256` to the SHA-256 of the complete public note read in
   UTF-8 with newlines normalized to LF. A text change requires
   rereading each use. Keep prior locations when correcting a citation.
3. Record the chapter’s inference in `mapped_support`, the boundary
   in `limits` and a proposed check in `passage_review_note`.
   Follow the claim to Appendix G and back. The audit checks the
   digest and lines. A reviewer still has to judge the inference.
   Count all uses of one proposal as dependent. Keep private exports
   out of the book, graph and downloads.

#### Replace a citation without erasing its history

The replacements keep the earlier revision and all previous references
in the corresponding `claim_source_mappings` entry in `book_structure.json`.
The old ranges remain historical. The current evidence starts with the
new reading. Each record has three distinct parts.

1. Set `passage_refs` to the exact public edition or the bounded lines
   of a public author note. For arXiv, include the version. For a PDF,
   use its page in the file. Distinguish a full paper passage, abstract,
   standard, documentation, publisher summary and author note.
   For a non-arXiv work, check the actual reading against the
   catalog URL. If a different edition or repository copy is
   necessary, verify its identity and record the precise link
   without the fragment as `edition_url`. Keep the catalog URL.
   Review every use before changing a shared edition. The same
   edition checks apply to a first reading and a replacement.
   For a previous whole-note reference, retain that exact path
   without inventing line numbers. If a previous citation named
   an arXiv paper and a section, keep that label, including any
   missing version. For an earlier versioned arXiv URL, preserve
   the exact PDF page or abstract URL. Neither an old section
   label nor a whole-note reference can stand in for the new
   paper reading.
2. In `passage_correction`, preserve `previous_revision` and `previous_refs`.
   Include `checked_on`, `basis`, `location` and `finding`. Check the earlier
   entry using `git show <revision>:book_structure.json`. A second correction
   should point to a committed version containing the preceding correction.
   Compare the source identity, scope, version, conflicting findings and
   possible author overlap before attributing a result.
3. Use `passage_review_note` for the specific implication or proposed check
   in this chapter. Keep the finding separate. Repeated uses of ALCE,
   for example, distinguish document selection, unsupported clauses
   and dependence on a single observation.

The [audit](source_evidence_audit.md#replaced-note-references) lists the
previous ranges. The [author notes](../appendices/G_corben_source_corpus.qmd#read-author-notes)
and [outside readings](../appendices/H_external_sources.qmd#check-a-source)
show the live interpretation. In the downloadable graph use the
`maps_source_passage` edge and its `reading_url`, `review_basis`, `location`,
`finding` and `proposed_check` fields on corrected mappings. The graph
retains `evidence_effect` as `none`.

Preview with `python3 scripts/book.py plan --changed book_structure.json`.
After reviewing the source and completing the ordinary editorial gates,
refresh the scaffold and check the source report. Check every dependent
chapter even when the review record is shared. The audit compares the
arXiv identifier, version and page label, and the graph check follows
the current records. Neither certifies that a paper is correct. The
[remaining assignments](source_evidence_audit.md#assignments-without-completed-passage-review)
have a separate disposition queue.

#### Check whether a new assignment is really reviewed

Start in the chapter's evidence disclosure. Its coverage link leads to
the [review by chapter](../appendices/A_source_matrix.qmd#chapter-coverage).
The inventory describes a work. A mapping connects a particular claim
to that work. An accepted review also needs at least one usable reference.
An intake decision for the work cannot close a different chapter's review.

1. Inspect `source_ids` and `claim_source_mappings` in `book_structure.json`.
   Chapter front matter may name a smaller selection of primary works.
   Keep a dated subset in narrative text only if its scope is clear.
2. For each new use, record what it can support, what it leaves open
   and the exact passage inspected. A review that cites only a note
   stays visible in that subset. Inspect the underlying work before
   claiming corroboration or reproduction.
3. Run `python3 scripts/book.py plan --changed book_structure.json`.
   Preview the scaffold, inspect the source audit and run the base book
   check. Review any mismatch in the status table, chapter front matter
   and other body text. A reference to an original set can stay valid
   even as the complete list grows.
4. After rendering, follow one open assignment to its inventory entry.
   Return to its coverage section and open the exact claim in Appendix C.
   The HTML check compares the lists and counts for every chapter. Try
   the same trip with scripts disabled.

The chapter freshness, contributor command and projection preview
tests exercise different failure cases. They check an incorrect
chapter link, swapped inventory links, a review with a blank reference
and an assignment added and removed in a fixture. These tests leave the
real assignments untouched.

#### Check a contribution before citing it

Start with [the decision](../index.qmd#what-did-the-extra-check-buy)
and [recompute one comparison](reader_manuscript_review.md#did-the-two-reviewers-agree).
Check the proposition, the support change and the earlier state on
the same revision. A related check can leave the claim unchanged.
If the claim ID differs, explain the relationship before reusing
the result. Record the measurement and the policy choice separately.

~~~sh
python3 scripts/validate_contribution_focus_contract.py
python3 scripts/validate_evidence_transitions.py
python3 scripts/validate_evidence_quality_vectors.py
python3 -m unittest discover -s tests -p test_evidence_quality_dates.py
~~~

A date on the decision set identifies that record. It cannot renew
evidence. For a claim about a current system, compare the versions
of the observations, rule, target, inputs and comparator. Preserve
the old decision when opening a new check.

#### Trace a shared source

Try the [four-citation exercise](reader_manuscript_review.md#do-four-citations-give-four-independent-results).
This command rehearses a correction. It does not report a real notice.

~~~sh
python3 scripts/book.py semantic-diff --base 77cf530f8 --source ext_emergence_mirage_2023 --notice correction
~~~

Check the directly assigned chapter first. Under **Other records to
inspect**, follow the second ID into Learning Theory and compare the
cited passage. Apply a correction only where the disputed version and
finding were used. Keep the earlier finding, even when it conflicts
with the later one. Trace changes to summaries through their chapter
owners. A shared policy URL may point at more than one version.

In the **Sources** index, open the matching entries. Compare each
recorded edition and locate the sample, benchmark split or experiment
that produced the finding. In a private research note record shared
inputs, confirmed differences and unresolved dependencies. For a
synthesis, cite the input that recorded the observation. A repeated
byline prompts inspection of author identity and data reuse. Neither
a common name nor a match through a third paper establishes identity.

When an author variant enters the inventory, compare the relevant
notes and update the explicit relationships in
[the bibliography builder](../scripts/research_bibliographies.py).
Check both directions, keep the original records and rerun the
source index and source review tests. Refresh the passage review
separately if the conclusion changes.

#### Review a source change

Use the same external source ID across revisions. Start from the
[worked comparison](reader_manuscript_review.md#which-version-supports-this-sentence).
These commands read the local inventory, bibliography and chapter
assignments. The second command illustrates a hypothetical report.

~~~sh
python3 scripts/book.py semantic-diff --base 77cf530f8 --source ext_emergence_mirage_2023
python3 scripts/book.py semantic-diff --base 77cf530f8 --source ext_deepseek_r1_2025 --notice broken-link --format json
~~~

Use `--head` for a second committed revision. Inspect the earlier and
current edition records, source locations and both lists of dependencies.
The inventory publication field, the bibliography date and the version
actually read can differ. A missing index makes the comparison incomplete.

| Trigger | First decision | Record to retain |
|---|---|---|
| Broken link or relocation | Check the official identifier and lawful access path. Match the edition and passage before reusing the citation. If that fails, mark access unresolved. | Old URL, date checked, outcome and replacement path if verified. |
| Revision or supersession | Compare the relevant passage, table or standard clause. Identify which version applies to each chapter. | Both versions, dates, section pointers, affected mappings and unchanged exceptions. |
| Correction or retraction | Verify the notice with its issuer. Pause reliance on the disputed result. Trace the conclusion through dependent summaries and tests. | Notice, scope, old finding, new decision, reviewer, remaining uncertainty and next check. |

Use `--notice` with `broken-link`, `relocation`, `revision`, `correction`,
`retraction` or `supersession` to rehearse the relevant check. It records
a reported event only in the comparison output. Keep the verified event
in the existing source note. Update the inventory, exact citation metadata
and affected chapter mappings where warranted, then use `--chapter`
to compare each affected owner and one unaffected control. A catalog date
change alone does not reopen a finding. A locator change still requires
an identity check. Preserve the old citation in its revision and use
the normal claim review before changing support.

~~~sh
python3 -m unittest discover -s tests -p test_source_index.py
python3 -m unittest discover -s tests -p test_source_review.py
python3 scripts/validate_source_evidence_audit.py
~~~

#### Check the paper library

From [the library](../papers/index.qmd), search for *compression*,
then narrow the results by chapter. Clear the filters with the keyboard.
For the [resource example](reader_manuscript_review.md#does-a-chapter-have-seventeen-independent-sources),
compare the original papers with the derived synthesis and the three
project drafts. Search for *Circle Math* to narrow the 19 entries to two.
Check both the chapter link and the publication panel.
The owner list combines chapter assignments with explicit manifest routes.

~~~sh
python3 scripts/sync_paper_library.py --check
python3 -m unittest discover -s tests -p test_paper_library_discovery.py
python3 scripts/validate_source_evidence_audit.py
~~~

After rendering the book and papers in the local site and building
the public reading routes, run the paper and browser checks.

~~~sh
python3 scripts/validate_paper_library.py --site _site
node scripts/validate_public_reading_routes_browser.js _site
~~~

When the manifest changes, reconcile the visible roles and counts
across the landing page, README, index, sidebar and search labels.
Preserve exact copies and project credits. Where a publication date is
missing, keep the inventory update separate. A changed wrapper requires
another check of cited passages, even if the downloaded manuscript has
the same digest. Keep the earlier citation and describe any substantive
correction in the review record.

#### Cite a numbered section in the public paper library

Check that the paper is already listed in `papers/paper_library.json`.
Read the relevant section of the published manuscript and compare the
dependent sentence in the chapter. Inspect the source note separately.
For example, the [capability field example](../chapters/stable-capability-fields.qmd#capability-fields-as-compilation-units)
changed when the list in §4.3 was compared with the tests in §7.2.

For a numbered author manuscript, use the existing mapping fields for
the narrow finding, its limit and the proposed check. Add a `paper_review`
with the actual `checked_on` date, the SHA-256 of the public QMD file in
`paper_sha256` and ordered `sections` such as `["4.3", "7.2"]`. Use
the corresponding `papers/<source_id>.qmd#<section-anchor>` references
in the same order. Retain earlier note references. This route expects
numbered second- or third-level headings with unique section anchors.
Other manuscripts may need a different locator.

The [audit](source_evidence_audit.md#readings-of-public-author-manuscripts)
checks the manuscript version, headings and references. The rendered
check follows links from each claim row to the exact numbered headings.
If the manuscript changes, compare its old and new sections before updating
the digest. A changed question can require a chapter correction even if
the support state stays fixed. Recheck all uses of the paper together.

#### Distinguish drafts in a single public manuscript

When a heading is plain text or reused in another draft, read the
specific version in the public library. Keep the public file digest
and date in `paper_review`. Use `passages` in place of `sections`.
Each passage records a short search phrase and an inclusive range
in the public QMD file. Count from the first line of front matter.
For example, the [fourth TokenMana tab](../papers/tokenmana.qmd#L1083-L1089)
and the [fifth tab](../papers/tokenmana.qmd#L1296-L1301) discuss
different limitations.

```json
"passages": [
  {"lines": "1083-1089", "find": "Deadline-driven bursts can remain"},
  {"lines": "1296-1301", "find": "Confounding deadlines"}
]
```

Use ordered, disjoint ranges within the original manuscript. Choose
phrases a reader can find once in the source and once in the rendered
paper. Use short groups of words without markup. Cite the public
`papers/<source_id>.qmd#original-manuscript` once in `passage_refs`
and retain previous note references. Link the chapter to the HTML
manuscript at the same anchor. Name the relevant draft. The matrix
and chapter downloads include both locators. When a paper changes,
inspect the surrounding argument again before accepting a matching
phrase or recording a new digest.

#### Cost of a one-sentence correction

In separate temporary copies of the same working inputs, initialize each
builder once. Append “This comparison leaves deployment cost open.” to the
first prose disposition rationale in the packet above. Rebuild, restore the
input, rebuild, then repeat unchanged. Compare modification times, SHA-256
and final file sizes for all 67 outputs after each step. Run one Python
process per step, including startup. The old builder came from `77cf530f8`.
All six runs produced the same pattern of content changes. Only the queue
changed on edit and undo. No content changed on repeat.

| Action | Prior builder, files written and seconds | Revised builder, files written and seconds |
|---|---|---|
| Add sentence | 67 in 1.986 s | 1 in 1.774 s |
| Restore input | 67 in 1.860 s | 1 in 1.844 s |
| Repeat unchanged | 67 in 1.890 s | 0 in 2.133 s |

The first edit rewrote 60,888,861 versus 3,991,088 bytes of output.
These sizes exclude temporary storage and filesystem overhead. One local
run per condition cannot establish a speed difference. The comparison
excludes editorial work, full validation and rendering. Each changed file
is replaced atomically. A failed replacement preserves that file and the
check still reports it as stale. After an interrupted batch, rerun the
builder and the checks before consuming the set. Files already replaced
can be newer than the rest.

## Sequence-level generated-directory custody checks

`tests/test_generated_directory_stateful.py` checks the actual shared installer
used by product and immutable-archive owners against an independently specified
namespace/ownership model. It generates proposal changes, publication attempts,
read-only checks, source-guard refusal, preparation failure, exceptions after
namespace installation, lost receipts and external file/directory/link edits.
Guided starting states cover absent, receipted, legacy, changed-input,
different-family and foreign-object cases. Fixed regression sequences retain
important joins independently of the generated search.

The model predicts eligibility before calling the producer. It observes node
types and bytes without the producer's inventory/ownership functions, derives
receipt expectations directly from the documented wire format, and checks
both returned and installed receipts with JSON type-sensitive comparisons.
Refusals, checks and no-ops preserve the prior namespace and modification
metadata. An exception after namespace installation must retain a complete new
generation, the displaced prior tree and an uncertainty journal; that outcome
is not reported as successful publication or proven durability.

The broad search uses a deterministic 60-example/50-step budget, with no
example database and no per-example wall-time deadline. Local suite verification
uses a separate 300-second process-group budget; CI job timing remains owned
by its workflows. Targeted sensitivity machines use a 20-example/10-step budget
against deliberately broken ownership and source-guard behavior. They start
from a known custody prefix and shrink the generated continuation. The fixed
prefix is not itself shrunk, and no globally minimal sequence is claimed.
The resulting full continuations are replayed against the real installer.

The first broad search missed the ownership mutant because a synthetic reset
action dominated exploration; that action was removed. A later refactor changed
the deterministic search and it missed the mutant again. Targeted sensitivity
checks and fixed regressions therefore enforce the named boundary independently
of broad search coverage. The initial replay parser also stopped at construction;
it now requires and replays every action through teardown. Those inadequate
observations are retained and excluded from current acceptance. Bounded generated
search does not guarantee all lifecycle joins or schedules are covered. Reader,
channel and bundle owners share lower-level exchange/inventory primitives but
retain their separate consumers and observations.

JSON/SHA-256, the receipt wire specification, the OS, Python and Hypothesis are
shared dependencies. This separates the custody decision and filesystem oracle
from the producer; it does not establish independent institutions, cryptographic
correctness, natural workload performance, concurrent scheduling, hardware
power-loss behavior, source truth or claim support. Family-specific authority,
archive identity and publication decisions remain with their existing owners.

The publication/schema profile pins Hypothesis 6.168.3 and its required
SortedContainers 2.4.0 dependency. The new tests fail rather than skip when the
runtime is absent. The shared CI action is configured to install this profile and run
all infrastructure tests in every tier once its prerequisites pass. For a fresh local stateful-test profile:

```bash
python3.11 -m venv build/stateful-validation-env
build/stateful-validation-env/bin/python -m pip install -r ci/publication_requirements.txt
build/stateful-validation-env/bin/python -m unittest discover -s tests -p test_generated_directory_stateful.py -v
```

The full infrastructure suite additionally requires the documented Node CLI.
The [Hypothesis stateful-testing documentation](https://hypothesis.readthedocs.io/en/latest/stateful.html)
explains the generation/shrinking mechanism; [the pinned release](https://pypi.org/project/hypothesis/6.168.3/)
names its supported Python versions. The observed macOS wheel identities do not
qualify Linux/hosted tiers or renew the separate action/Elan review deadline.

## Chapter revision and source-review dates

Chapter front matter owns `last_updated`: the author-declared date of the last
substantive prose or source-integration revision. Update that one field when
making such a revision. Formatting, generator runs, Git timestamps and renders
do not establish a new revision event. Existing dates remain declarations;
this implementation does not independently reconstruct or verify their history.

The generated Quarto configuration applies `assets/filters/chapter-freshness.lua`
to canonical chapters. It projects **Chapter revision** into the Chapter status
table and replaces legacy literal **Last updated** rows. Older manuscript tables
remain intact as historical presentation inputs; changing their literal date
has no effect on the rendered date. New chapter scaffolds omit that duplicate
row. A newly created draft records its actual UTC scaffold-creation date; this
is not a source review or proof of manuscript quality. Normal syncs keep
existing declarations. An explicit template rewrite preserves the recorded
revision and scoped review events; the author must deliberately update the
front-matter revision when making a substantive change. Non-chapter pages do
not acquire chapter metadata.

**Manuscript maturity** describes editorial development. It carries no weight
in judging a claim. The filter takes the wording from `draft_maturity` and
replaces any legacy maturity row. All 89 chapters declare a value, including
18 with no comparable table row at the December 11 baseline. A future chapter
without a declaration displays no maturity label. A blank declaration fails
validation. Prose in the status section stays in place.

Five legacy rows had an older version number. Perception, embodied agency
and multi-agent dynamics showed v0.1, while learning theory and physical
compute showed v0.2. All five declared v0.3. Dangerous capability, learning–
compute topology and adjudicated persistence used unversioned summaries.
The same rule covers both groups without inferring a new revision date or
an additional source review.

A separately conducted source review may be recorded with both of these fields:

```yaml
last_updated: "2026-07-16"
source_reviewed_on: "2026-08-09"
source_review_scope: "Only the two assigned mechanism passages"
```

**Source review** and **Source review scope** appear separately. Without a
recorded review event, the table says **Not recorded in chapter metadata; see
source records**. This does not assert that nobody has reviewed the sources.
Keep review custody, source readiness and evidence reconciliation in their
existing owners; neither date promotes support, proves a claim or establishes
comprehensive/current source coverage. Do not bulk-stamp chapters or substitute
the latest unrelated commit date.

`validate_chapter_dod.py` rejects duplicate front-matter keys, malformed,
non-calendar or future UTC dates and incomplete review/date pairs.
`validate_live_human_view.py` independently reads canonical front matter and
checks the rendered status table: exactly one revision and review value, the
matching scope when declared, and no surviving legacy date row. Contradictory,
duplicate, missing or explicitly hidden values fail. This is static HTML
structure/text validation; browser visibility and accessibility retain their
separate consumer. The Quarto filter also aborts rendering on invalid dates,
incomplete review pairs, a missing/ambiguous status section or multiple metadata
tables. HTML places the table and status prose inside a native disclosure
under the original chapter heading. Its summary shows the revision.
The link to `#chapter-status` opens the disclosure in the scripted view.
Without scripting, use Enter or Space on the summary. The browser check
requires the table to open, close and retain keyboard focus on each page
and viewport. In the HTML configuration the overlay must occur once before
the reading-mode script. The search include can precede both.
For prose-only status sections the filter inserts a date table without changing
the original prose. Dates are not
render-time freshness assertions.

## Roadmap Continuity

Current projection checks and historical replay have different owners.
`build_visual_edition_manifest.py --check`, `build_youtube_ledger.py --check`
and `sync_manim_v2_production_ledger.py --check` verify current chapter/media
bindings without producing media or renewing a review. A source change keeps
an old derivative stale until its actual gates are completed. The October 2
reconciliation changed three current chapter hashes and their parent-manifest
bindings only; generation-two stages and every publication state stayed the
same.

The W3 inheritance and P6.9 raw-scaffold builders now default to non-writing
replay against their retained commit inputs. They refuse terminal replacement.
Current W3 regression checks run separately from its original token totals.
Use these commands to inspect history; do not regenerate a closure merely
because today's chapter bytes changed.

- A living-book roadmap may close only in the same transaction that activates
  one exact successor roadmap and reconciles its prose roadmap, machine status,
  schema, validator, outline authority, public pointers, and changelog entry.
- The active successor must contain unfinished work only. Completed roadmaps
  remain immutable execution history and do not reacquire the active marker.
- If no immediate experiment or publication campaign remains, activate a
  maintenance and evidence-renewal successor with explicit source, benchmark,
  dependency, artifact, claim, and release revalidation triggers.
- Zero active successors discards current planning context; multiple active
  successors create ambiguous authority. Both states are invalid at closure.
- Roadmap activation or continuity is planning authority only. It does not
  create evidence, support movement, a release, a deployment, or a rights
  grant.

## Maintained X Article Synopsis

- Treat `docs/x_article_synopsis_contract.md` as the durable contract for the
  public synopsis of at most 9,999 words and exact 5:2 header derivative.
- Generate or refresh the synopsis only from an evidence-reconciled book state.
  The first visible body line must be the canonical live-book URL, and every
  substantive article claim must map to a chapter atom, support state, evidence
  lane, artifact, and book anchor.
- Every public book release must either refresh and validate the synopsis or
  record an exact `not_refreshed` disposition. Claim promotion, narrowing,
  refutation, deprecation, chapter/URL changes, decisive evidence changes, and
  relevant X composer changes also make the derivative stale.
- Re-check X's current official Article guidance and the live composer at each
  refresh. Repository readiness does not authorize publishing, editing,
  unpublishing, or deleting content on X; those external mutations require
  Corben's explicit authorization.
- Preserve the canonical Markdown, claim crosswalk, exact word count, header
  dimensions/digest/provenance/alt text, composer-preview receipt, and
  publication or `ready_not_published` record.

### A result changed under the same name

Start with the two read-only comparisons below. Both run locally.

```sh
python3 -B scripts/build_x_article_manifest.py --check
python3 -B scripts/build_negative_inference_surface_audit.py --check
```

The synopsis planner reads the [claim crosswalk](../editions/x_article/claim_crosswalk.json).
It follows the chapter anchor and each listed artifact. For example, two
different experiments can each call their output `2026-07-15-local.json`.
The manifest compares their complete paths and file digests separately.
If one changes, inspect the corresponding passage and its limits before
regenerating anything. XA-20 counts individual claims in the frozen review
and chapter theses in the current book. Recheck both units even when
the totals still add up.

After that review, omit `--check` on the affected command to install
the local output. The synopsis builder checks its inputs again before
replacing the manifest. A current local manifest leaves the earlier
composer receipt attached to its original draft.

The negative-inference audit checks its Markdown report as well as the
JSON. It installs the report first. A failed final exchange restores the
old report if it still owns the changed bytes. A hard stop can leave
the new report, the previous JSON and a sibling `.incomplete` file.
Compare the staged JSON with the current inputs and inspect any
intervening edits. Repeating the same reviewed build can finish an
interrupted installation. Preserve unexplained differences for review.
Run both commands below before relying on the results.

```sh
python3 -B scripts/validate_x_article_synopsis.py
python3 -B scripts/validate_negative_inference_surface_audit.py
```

The [synopsis tests](../tests/test_synopsis_evidence.py) and
[report recovery tests](../tests/test_audit_installation.py) exercise
replacement and failure in disposable directories. There is an interval
between the two report writes. Readers that need a consistent pair
should use the validation result for the exact files they read.

## Add a Part

```bash
python3 scripts/add_part.py --title "Part IV - New Research Track"
python3 scripts/sync_scaffold.py
python3 scripts/validate_source_evidence_audit.py
python3 scripts/validate_book.py
```

The sync step creates only a generated starting point for a missing chapter. To regenerate the v0.2 manuscript baseline from the manifest, run:

```bash
python3 scripts/draft_v02_from_manifest.py
```

Use that command intentionally; it rewrites all chapter files from `book_structure.json`.

## Add a Chapter

```bash
python3 scripts/add_chapter.py \
  --part planning-memory-reasoning-execution \
  --title "New AI Topic" \
  --after planning-as-a-control-layer \
  --proposal-output build/chapter-proposals/new-ai-topic.json
```

This command now prepares a **non-admitted proposal** by default. It rejects
invalid/colliding IDs, unknown sources and invalid adjacency; it never writes
`book_structure.json` or a chapter. `--dry-run` remains a compatibility alias
for the same proposal behavior. Printed handoff notes describe the proposed
slot. Optional proposal JSON belongs below ignored `build/`; existing unknown
content and linked paths are preserved by refusal.

Author the complete candidate in a separate patch directory below `build/`.
Source-root and ancestor patches are refused before enumeration. Choose a
separate, fresh stage outside the candidate tree; nested staging is refused.
Include the complete candidate `book_structure.json`, substantive chapter,
adjacent handoff repairs, claim-at-birth ownership, required concept/source
artifacts, the intended Human Reader route and all affected current projections.
Retain every existing manifest owner, order and support state; the candidate
manifest introduces only the proposed insertion. Inspect the dependency plan
for the manifest and chapter paths before preparing the candidate. Do not run
the full-manuscript drafting generator to manufacture admission completeness.

#### Try a chapter without keeping a workspace

For repeated checks during drafting, run the selected birth checks on
a disposable copy. The authored patch stays in place.

```bash
python3 scripts/prepare_chapter_admission.py \
  --proposal build/chapter-proposals/new-ai-topic.json \
  --candidate build/chapter-candidates/new-ai-topic \
  --rehearse
```

This shares the [HTML rehearsal's storage limits](repository_map.md#repeat-a-local-html-check).
It prints a short result and removes the working copy on success,
rejection and ordinary interruption. A rejected check prints the tail
of its log when available. A hard stop leaves a recognizable directory
that blocks a second run. The command cannot install the chapter or
stand in for the deep gate.

The December 14 local trial restored the existing Efficient ASI chapter
to an isolated copy with that chapter removed. The original schema had
refused two legitimate appendix citations, `A.8` and `A.10`. The structural
gate and admission now use the same schema, which accepts numbered
appendices and rejects malformed or duplicate identifiers. All nine birth
checks and the base gate passed. The chapter, manifest and registry matched
the originals byte for byte. This exercises the real validators with
existing reviewed material. A new chapter still needs full validation.

Use a fresh explicit stage instead when a reviewer needs the full logs,
the workspace or a durable receipt.

```bash
python3 scripts/prepare_chapter_admission.py \
  --proposal build/chapter-proposals/new-ai-topic.json \
  --candidate build/chapter-candidates/new-ai-topic \
  --stage build/chapter-admission/new-ai-topic-review \
  --validate
```

Each retained stage gets a 2 GiB working allowance and requires 4 GiB
of free space in reserve. The command counts the final contents once,
uses local Git objects and places validation temporary files in the stage.
It checks space before copying, periodically during validation and before
reserving rollback copies. A check can detect growth after it happens.
The selected checks get 30 minutes and the full tier gets two hours.
Inspect the receipt and logs if validation stops. A failed or interrupted
stage can remain incomplete. Before a retained run, the command also
measures earlier stages below `build/` that contain `admission.json` and
a `workspace/` directory, including rejected attempts and custom stage
names. If those already exceed 2 GiB, no further retained copy starts.
One retained run at a time can reserve its own 2 GiB. The receipt records
the measured `prior_retained_bytes`. Use `--rehearse` for routine checks.
Keep failed receipts and their supporting files for diagnosis.
Use `--rehearse` for repeated checks that need no retained workspace.

The staging command copies dirty tracked source and explicitly registered new
files into an independent workspace, with local Git history for retained-byte
checks. Unknown untracked directories and private caches are excluded. The
patch cannot replace validators, tests, schemas, CI, Lean or
skill/prompt owners. It also cannot change experiments, source inventory or
notes, evidence transitions, release/review records, authority/status or
roadmap records, archived custody, or retained reader snapshots. Only the
`editions/reader_manuscript/current/` reader subtree belongs to this admission
payload. Paths containing `raw`, `results`, `attempts` or `protected` are
refused. Update any required source, evidence, authority or checking owner
through its separate workflow before creating a fresh proposal; a chapter
birth is not authority to rewrite those records. A narrow exception allows
`validation/registry.json` to add candidate data files to `required_artifacts`
and update only its matching artifact count. Existing entries and their order,
all validator units, arguments, tiers, contracts and other fields must survive
unchanged. Every newly installed file must be registered; new entries must
refer to ordinary candidate data files. The staged candidate is bound to inspected source/patch bytes,
and registered birth checks run with bounded logs and process groups. `--full`
runs the complete deep tier, including PR checks. Omitting both flags only
prepares an unvalidated workspace. Source or patch drift, incomplete runner
reports and validators that rewrite staged source cannot produce acceptance.

These three staging modes remain **not admitted**. `admission.json` distinguishes
prepared, rejected and interrupted candidates; preparation preserves canonical
source and recognizable diagnostics. Choose a fresh stage for another attempt;
the command never deletes previous diagnostics. Passing checks cannot substitute
for the authored semantic and reader-route decisions.

The explicit `--install` mode runs the entire deep gate itself, then installs
only the inspected candidate patch. It does not adopt a previously saved stage
or receipt. It holds an exclusive lease on the existing repository directory
through preparation, validation and installation, without changing Git HEAD
or the index. Source bytes, modes, HEAD/index identity and full-report identity
are checked before installation. The manifest is replaced last, after the
other birth files. The stage retains displaced files. Each new file moves
into place only if its destination is still empty. The retained copy in
`transaction/after/` is independent, so editing it cannot change the chapter.

```bash
python3 scripts/prepare_chapter_admission.py \
  --proposal build/chapter-proposals/new-ai-topic.json \
  --candidate build/chapter-candidates/new-ai-topic \
  --stage build/chapter-admission/new-ai-topic-install \
  --install
```

This is a recoverable multi-file transaction. Before its first canonical write,
it creates `build/chapter-admission-active.json`. Cooperating book, registry,
scaffold, product and browser-report commands refuse a pending transaction.
CI holds a shared directory lease through each Quarto render. For manual
rendering, use `python3 scripts/admission_guard.py --run quarto render`; the
generated Quarto pre-render check detects pending admission at startup, but
does not itself hold a lease throughout an unwrapped manual render.

The command wrapper uses an independent supervisor. It inherits the directory
lease, watches a private cancellation pipe, and stops the owned command group
before releasing the lease, including after wrapper death or leader exit.
Commands do not inherit the lease/control descriptors. If cleanup cannot be
confirmed, the supervisor retains the lease and reports the problem; inspect
that owned process group before further canonical work. The lease is not a
security sandbox: a command escaping its process group, killing the supervisor
itself, manual source edits and physical power loss remain outside this check.

An interrupted installation keeps its marker, journal, payloads and displaced
objects. Inspect it with `python3 scripts/recover_chapter_admission.py`;
explicitly restore with `python3 scripts/recover_chapter_admission.py --rollback`.
Rollback compares the proposed changes in the receipt with the journal and
checks every target before restoring any. It restores the original manifest
first and refuses to overwrite later edits to installed files. Recovery also
recognizes older stages that retained a hard link to each new file.
It preserves concurrent edits to displaced original objects. Unknown/nonempty
directories and unrecognized control objects are retained for inspection.
Do not delete the marker or force-copy files around the recovery mechanism.

Twenty authored transaction/lease controls pass locally, including an abrupt
process exit after the manifest swap. Their full-runner observations are
synthetic; an actual incomplete candidate also rejected without admission.
A real valid birth through all actual consumers, Linux behavior and physical
power-loss qualification remain unobserved. D02 stays open. The directory lease
coordinates participating commands; manual editors do not acquire it, and
byte/object checks detect observed changes rather than preventing all outside
writes. Installation grants no publication or support-state promotion.

## Reorder, Merge, or Remove Chapters

Edit `book_structure.json` only.

- Reorder: move the chapter object inside the desired part.
- Move to another part: move the chapter object between part arrays.
- Merge: move useful source IDs and claims into the surviving chapter, run `python3 scripts/chapter_adjacency_report.py --if-removing <chapter-id>` to identify the predecessor Handoff repair, then remove the obsolete chapter object.
- Remove: remove the chapter object, then decide whether to keep or delete the old `.qmd` file as archival material.

After edits:

```bash
python3 scripts/chapter_adjacency_report.py --chapter <changed-chapter-id>
python3 scripts/sync_scaffold.py
python3 scripts/validate_source_evidence_audit.py
python3 scripts/validate_chapter_handoffs.py
python3 scripts/validate_book.py
quarto render --to html
```

## Bring in a New AI Paper

1. Decide the source storage and public-safety policy before adding text:
   - `repo_public_note_only` for public-safe notes without raw source publication.
   - `repo_public_source_allowed` only when publication is explicitly allowed.
   - `connector_only`, `local_private_cache`, `external_url_only`, or `blocked` when raw text should not enter the public repo.
2. Add or update the paper metadata in `sources/source_inventory.json` with a stable source ID.
3. Create or update a `research_backlog_record` when the source changes chapter boundaries, evidence state, proof/test backlog, or publication risk.
4. Use the `new_paper_triage_scenario` decision surface before prose changes:
   - update an existing chapter when the source strengthens an existing boundary,
   - propose a new chapter only when it owns a distinct interface, invariant, artifact type, or failure mode,
   - route to appendix/backlog when it is useful but not chapter-owning,
   - defer unread external literature,
   - reject duplicate or superseded variants.
5. Create `sources/source_notes/<source-id>.md` only after actually reading the source or a permitted connector/export.
6. Update `book_structure.json` only after the chapter decision is clear:
   - add the source ID to an existing chapter's `source_ids`, or
   - prepare a non-admitted chapter proposal with `scripts/add_chapter.py`, then
     author and check its complete candidate through the staged workflow above.
7. Record required pre-drafting work, chapter-decision refs, deduplication state, evidence-transition preconditions, promotion blockers, and non-claims before strengthening chapter prose.
8. Update Appendix C only through `scripts/sync_scaffold.py` unless a claim's support state changes after source ingestion, proof, or testing. When assignments or passage reviews change, refresh the source audit before writing the status snapshot. A previous audit can carry yesterday's totals even after the matrix has changed. Both status writers count a review only when it has a reference and an accepted review state. The snapshot writer stops if the audit totals disagree with the chapter records. Matching totals alone cannot detect a citation moved to the wrong chapter.

   ```bash
   python3 scripts/sync_scaffold.py
   python3 scripts/validate_source_evidence_audit.py --write
   python3 scripts/validate_v1_status_snapshot.py --write
   ```

9. Check the generated views and the underlying records. The source audit also compares the detailed report when run without `--write`.

```bash
python3 scripts/sync_scaffold.py --check
python3 scripts/validate_schemas.py
python3 scripts/validate_protocol_examples.py
python3 scripts/validate_source_evidence_audit.py
python3 scripts/validate_source_appendices.py
python3 scripts/validate_v1_status_snapshot.py
python3 scripts/validate_outline_consistency.py
python3 scripts/validate_implementation_horizons.py
python3 scripts/validate_book.py
quarto render --to html
```

10. Update `appendices/F_changelog.qmd`.

Do not mark claims as source-derived or test-backed until the source has actually been ingested, mapped to the claim, passage-reviewed or accepted through an evidence transition, and any claimed test has actually run.

### Publish a Corben paper in the live library

Start with the [public copy exercise](reader_manuscript_review.md#what-goes-into-the-public-copy).
Before adding a paper, record the owner’s publication decision,
exact manuscript identity, credit and scope in the source note and
the [paper manifest](../papers/paper_library.json). A source review
alone gives no permission to publish. Retain contributor credit,
the rights statement, the original download and the distinction
between a manuscript and a later synthesis.

1. For the manuscript use the existing receipt or the manifest’s byte
   count and SHA-256. Name each separately authorized supplement in
   `published_assets` on the same record. Include the repository path,
   byte count and SHA-256 from the approved material. Verify a figure
   against its citation in the manuscript. The Atlas entry shows how
   to identify a supplied PDF and claim index separately.
2. Check the public tree first. Its ordinary files under
   `papers/source/` and `papers/assets/` must match that selection.
   An unlisted file stops the check. Keep the file for the owner to
   review outside the publication inputs. Finder’s local `.DS_Store`
   metadata stays out of the resource list. It also fails the check
   if it appears in the rendered paper folders.
3. Use the first two commands below for an authorized source change.
   The writer can fill missing manuscript and cited figure copies
   from matching authoring inputs. Supply separately authorized PDF
   and index copies explicitly. A mismatch stops synchronization.
   Preserve the earlier version and reconcile its identity before
   changing the selected copy. Never infer approval from the contents
   of a directory.

~~~sh
python3 scripts/sync_paper_library.py
python3 scripts/sync_scaffold.py
python3 scripts/sync_paper_library.py --check
python3 scripts/validate_paper_library.py
quarto render --to html
quarto render papers --to html
python3 scripts/validate_paper_library.py --site _site
~~~

The read-only library checks use the public copies and need no
private authoring tree. The second Quarto command builds an
unnumbered sibling site at `_site/papers/`. Verify Appendix G,
the owner links, the exact downloads and the chapter count from
the book structure. Finish the Reader, product, reading route and
release channel builds before packaging. Keep the initial Reader
render available for the final comparison.

The [bundle builder](../scripts/build_tested_site_bundle.py) checks the
selected resources before creating a staging area. Compare copied
book assets with `PUBLIC_COPIES`, generated exports with their
producers, and the complete moving edition with the root. For an
unrecognized path, establish which public source or generator owns it.
A local link can cause Quarto to copy an extra file. Review that link
and the output in a clean render. Never add a whole directory to
make the check pass. Run the tests in
[test_public_selection.py](../tests/test_public_selection.py) and
the existing bundle transaction tests after a change. A successful
local bundle makes no publication decision and changes no claim.

### Does an old chapter address still work?

Try `chapters/planforge-dags-and-intelligence-arbitrage.html`.
It should open the current planning chapter. A visitor who disables
automatic navigation must have a link to the same destination. Repeat
under `latest/`. Check any promised section anchors separately.

The ten historical pages were present in Git and declared in the
Quarto configuration. The December 13 diagnostic render still omitted
all ten. The [route finalizer](../scripts/finalize_public_reading_routes.py)
now installs just the redirects named by the
[consolidation check](../scripts/validate_chapter_consolidation_sequence.py)
before building the mirror. It checks the automatic destination, canonical
link, ordinary link and active chapter. A file next to them gains no
publication permission. The source check and rendered check answer
different questions.

From the root, after assembly, run the following read-only checks.

```sh
python3 scripts/validate_chapter_consolidation_sequence.py
python3 scripts/finalize_public_reading_routes.py --site _site --check
python3 scripts/build_release_channels.py --site _site --allow-local --check
python3 -m unittest discover -s tests -p test_contributor_commands.py -k RetiredChapterTests
```

The local option is for a diagnostic site. Keep the ordinary clean
requirements for publication. On a discrepancy, verify the old path and
its successor before rebuilding the affected site and mirror. Never copy
an entire chapter directory into the output. The HTML report includes
the redirect inputs. Keep a new report after any correction. Verifying
a local render establishes no remote outcome.

### Did I receive the same render?

A commit can produce more than one site. A changed timestamp or an
updated download can change the output without changing the commit.
Keep the **full** tree digest with the build record and give the
reviewer the expected commit and digest separately from the files.
The repository's two consumers are the Pages handoff and the immutable
archive builder. Both already read the same manifest. No external
attestation format is required by either.

To rehearse locally, finish the preceding steps and keep the original
Reader render available at `editions/reader_manuscript/current/_book`.
Choose a fresh directory so that no prior candidate is replaced.

```sh
demo=$(mktemp -d)
python3 scripts/build_tested_site_bundle.py --site _site --output "$demo/book" --allow-local
python3 scripts/validate_tested_site_bundle.py --bundle "$demo/book" --allow-local
```

For a tested artifact use the checkout that assembled it. Set
`EXPECTED_COMMIT` and `EXPECTED_SITE_TREE` from the separate build record.
Supply the full lowercase commit and SHA-256 strings. A value read from
the candidate itself cannot establish which candidate was requested.

```sh
python3 scripts/validate_tested_site_bundle.py --bundle build/pages-tested \
  --expected-commit "${EXPECTED_COMMIT:?missing source revision}" \
  --expected-tree-sha256 "${EXPECTED_SITE_TREE:?missing tree digest}"
```

The [v1 manifest](../schemas/tested_site_bundle.schema.json) records
the assembly script path, script hash and local option together with
the canonical status and file inventory. The [tree calculation](../scripts/build_tested_site_bundle.py)
sorts relative paths component by component. Each UTF-8 row is a
path, NUL, decimal byte count, NUL, lowercase file digest and LF.
The manifest sits outside the tree. The [validator](../scripts/validate_tested_site_bundle.py)
recomputes both the inventory and the assembly script digest. The
optional tree comparison uses the independently supplied value.
It does not infer which tools rendered the pages.

A local build stays diagnostic even when the input status identifies a
clean tested commit. The [archive consumer](../scripts/build_immutable_site_archive.py)
keeps that distinction. Passing `--allow-local` to the **validator**
permits inspection of either kind without changing the recorded mode.
Keep earlier bundles intact. For v0, use the original revision's
validator. To create a v1 candidate, assemble into a fresh destination.
Do not relabel an old manifest.

These records are unsigned. Someone replacing both the bytes and the
record can create a consistent pair. Build identity depends on the
separate trusted handoff. Neither the manifest nor a matching digest
establishes deployment, chapter truth, model performance or safety.

### Did the reader get the tested chapter?

Imagine a new status file next to an older planning chapter. The title
and sidebar still match. A check that counts headings will accept
both conclusions. In a December 12 local replay of all 89 chapters,
adding a sentence to the planning chapter passed the older check.
Comparing bytes identified just that page. The unchanged set passed.

The [build](../.github/workflows/build-pages-artifact.yml) requires the
complete browser report before packaging. The `--with-reader` step checks
the original Quarto selection, builds the public interface from that verified
copy and runs browser tests at the GitHub project prefix. The final inventory
binds the reader and original canonical status to the same commit. See the
[free publication work order](free-pages-work-order.md). The [publication job](../.github/workflows/publish.yml)
selects a successful run still at the head of main. It downloads from
that run, verifies the commit and the entire inventory, then uploads the
site without rendering again. It checks the upload ID and rechecks
selection. A newer head stops that attempt before deployment.

The [bundle verifier](../scripts/validate_tested_site_bundle.py) passes a
small comparison record through [job outputs](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/pass-job-outputs).
It contains the revision, full input tree digest and a digest for each
public page checked below. The checked-out revision supplies the expected
paths. The [observer](../scripts/validate_public_status_consistency.py)
reads the actual responses. Preserve the run, attempt, upload ID, revision,
tree and [job summary](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands#adding-a-job-summary)
together.

| Last observation for this attempt | What to do |
|---|---|
| Skipped before the deployment request | Check the selected main revision. The previous site may still be serving. |
| Pending notice only, interrupted run or missing URL | Treat publication as uncertain. Inspect the run and recover the expected record before deciding whether to retry. |
| Different revision | Compare both commit IDs with the run history. The site could be behind or a later deployment could have superseded this one. |
| Unavailable response | Inspect the failing path and time. A missing chapter gives no evidence about its contents. |
| Inconsistent status, navigation or bytes | Keep the reported path and both digests where available. Check for mixed renders or a partial rollout. |
| Matching observation after the pending notice | Report the time, revision and coverage. Only the status, landing page and ordered technical chapters were compared byte for byte. |

The pending notice precedes the deployment request so cancellation
needs no cleanup step to signal uncertainty. Only a successful observation
in that attempt resolves it. The workflow permits 12 passes, with 10
seconds between failures, a 30-second socket timeout and a 30-minute
job limit. A timeout can end the run before the twelfth pass.

Rehearse without publishing from the repository root.

```sh
python3 scripts/validate_tested_artifact_deployment.py
python3 -m unittest discover -s tests -p test_browser_report_consumer.py
python3 -m unittest discover -s tests -p test_deployment_observation.py
```

The [handoff tests](../tests/test_deployment_observation.py) use
disposable copies and a loopback server. They cannot establish what
the provider uploaded, cached or served. The live comparison samples
the deployed tree. Unobserved downloads, assets, other editions and
other locations remain outside the result. Recheck when the publication
route or the set of pages changes.

## Bring in Conversation-Mined Context

1. Move the raw packet under `sources/inbox/` so it remains local-only unless explicitly approved for publication.
2. Read provenance and limitations first.
3. Extract only public-safe author intent, terminology, architecture lineage, deduplication decisions, and recovery tasks.
4. Update `docs/book_outline.md`, `book_structure.json`, appendices, or docs only when the mined context changes the future writing plan.
5. Do not quote private conversation wording verbatim or mark claims as source-derived from conversation context.
6. Update the source inventory, outline, roadmap, or existing ingestion ledger that owns the result, then update the changelog. Create a standalone public-safe ingestion report only when a validator, evidence transition, or governance decision consumes it.

## Prepare a Major-Version Reader Edition

The October 2, 2026 maintenance audit found the retained audio-script candidate
stale: it contains 89 script files where the current generator would produce
94, and its companion table/diagram/code totals no longer match. The two
release-only audio gates correctly reject that candidate. This is an unopened
derivative-preparation blocker, not a current HTML failure or permission to
regenerate narration. At an approved major-version freeze, rebuild from that
exact frozen content and perform the existing script/treatment review before
claiming currency or approval.

This workflow is dormant during ordinary manuscript work. Do not render EPUB,
PDF, DOCX, e-reader, or audio derivatives for minor content changes or routine
validation. Open it only after the active roadmap records an approved
major-version content freeze; until then, use the live HTML/Human view and spend
work on manuscript quality, sources, proofs, and executable evidence.

The live book remains the canonical source. Reader, research, and audio editions are derived from a tagged live-book state.

1. Confirm the live-book gate passes:

```bash
python3 scripts/sync_scaffold.py
python3 scripts/sync_proof_manifest.py --check
python3 scripts/validate_source_evidence_audit.py
python3 scripts/validate_release_profiles.py
python3 scripts/validate_reading_mode_toggle.py
python3 scripts/validate_human_reading_paths.py
python3 scripts/validate_source_appendices.py
python3 scripts/validate_v1_status_snapshot.py
python3 scripts/validate_outline_consistency.py
python3 scripts/validate_implementation_horizons.py
python3 scripts/validate_reader_evidence_boundaries.py --check
python3 scripts/sync_reader_overlay_asset.py --check
python3 scripts/validate_reader_overlays.py --check
python3 scripts/validate_reader_spine.py --check
python3 scripts/render_reader_formats.py --check
python3 scripts/validate_book.py
quarto render --to html
python3 scripts/validate_live_human_view.py
node scripts/validate_live_human_view_browser.js --all-chapters --all-viewports
```

2. Check the reader-edition derivation:

```bash
python3 scripts/build_reader_edition.py --check
python3 scripts/sync_reader_overlay_asset.py --check
python3 scripts/validate_reader_overlays.py --check
python3 scripts/validate_reader_evidence_boundaries.py --check
python3 scripts/validate_reader_spine.py --check
```

3. Generate the local reader manuscript source:

```bash
python3 scripts/build_reader_edition.py
```

Review `build/reader_edition/READER_RELEASE_CHECKLIST.md`, `build/reader_edition/companion_notes.md`, and `build/reader_edition/reader_delta_report.md` alongside the generated manuscript. The delta report includes a zero-active-operation note when no overlays exist, or operation digests and before/after excerpts when active overlays exist; treat those excerpts as evidence of derivation, not as editable patches.

If the reader manuscript needs human-edition prose that should not change the AI/research source, edit the tracked overlay files under `editions/reader_overlays/` and regenerate. Do not preserve changes by editing `build/reader_edition/` or by hand-patching `reader_delta_report.md`; the report is generated review evidence for the overlay and strip transformations.

4. Attempt selected local reader renders and write a render report:

```bash
python3 scripts/render_reader_formats.py --formats html epub docx
```

Use `--include-pdf` or add `pdf` to `--formats` only when local PDF dependencies are available.

5. Review the generated manuscript for continuity before publishing EPUB, DOCX, PDF, or HTML from `build/reader_edition/`.
6. Record only the formats that actually render successfully.
7. For audio, create and review a narration script from the reader edition before producing MP3, M4B, or audio-embedded EPUB artifacts.

Do not report an ebook, PDF, DOCX, or audiobook as complete just because the profile lists it as a target.

## Prepare a Major-Version Audio Script

Audio is downstream of the reader edition, not the live book directly.

1. Confirm the reader release candidate was generated and reviewed for human continuity.
2. Generate or check the narration-script workspace:

```bash
python3 scripts/build_audio_script.py --check
python3 scripts/build_audio_script.py
python3 scripts/validate_reader_audio_script_probe_manifest.py
```

3. Confirm the generated `audio_manifest.json` reports a passing implementation-horizon script status, meaning every manifest chapter script keeps both `Minimum Viable Implementation` and `Mature Research Target`.
4. Review `build/audio_script/AUDIO_RELEASE_CHECKLIST.md`, `build/audio_script/companion_notes.md`, and `build/audio_script/chapter_markers.md`, then replace generated narration notes for tables, diagrams, images, code, and schemas with spoken summaries or companion-note references.
5. Keep the pronunciation glossary current.
6. Produce MP3, M4B, or audio-embedded EPUB only after the exact script is reviewed.
7. Add an `edition_release` record under `release_records/` that lists exactly which audio artifacts were produced and checked.

The generated audio script and the tracked audio-script probe are not
audiobooks and do not imply that any audio artifact exists.

### When a featured result changes

Follow the result into the thesis chapter, its Reader example and the study comparison page. At each destination identify the workload, the unit counted and the strongest conventional comparison. If later evidence changes the decision, place the two findings together and link the deciding case. Keep the earlier result and its original denominator available.

The AI dictionary takes plain-language terms, aliases, chapter owners and optional passage anchors from `products/ai_dictionary.json` alongside the existing architectural definitions. Add meaningful new vocabulary when editing a chapter. The subject index covers every addressable section in the two editions; the concordance matches headwords and aliases within headings, paragraphs, lists, captions and table cells. The source index covers every inventoried work and links its source record to chapter assignments. Add reported quantities from worked examples to `products/worked_source_locators.json` with the exact paper locator, comparison and scope.


The agent index and individual section exports are built from the rendered book. After changing a case normalizer, preserve the JSON Pointers for every observation and every separately stored quantity shown for that case. Use `products/dictionary_evidence_links.json` for reviewed links from a term to a worked example, measured result, or primary source. Use the concordance for lexical occurrences.

### Reopen a chapter from a research note

Start with [the blank note](../assets/examples/private-research-note.txt).
Keep your copy outside the project. Record the output of `git rev-parse HEAD`,
the chapter filename without `.qmd` and the original citation. A commit
identifies committed files. If the passage was edited locally, keep the
exact version you read with your private notes as well.

From the project root, compare the recorded version to another commit.

```bash
python3 scripts/book.py semantic-diff --base f27a6a8df --head 77cf530f8 \
  --chapter verification-bandwidth-and-context-adequacy
```

The chapter went from 16 to 20 assignments. Only 19 had mappings at
`77cf530f8`. Omit `--head 77cf530f8` to compare the same starting point
with your working copy. To isolate the December correction, start at
`--base 77cf530f8` and omit `--head`. The new mapping names
`kernel_english_residual_compiler`. Read the [original argument](../papers/kernel_english_residual_compiler.qmd#stage-10-round-trip-verification)
next to the [verification procedure](../chapters/verification-bandwidth-and-context-adequacy.qmd#verify-the-semantic-contract-without-trusting-the-compression-loop).
Would a successful round trip recover a condition that both accounts omitted?

Each heading names what changed. `assignment` means the chapter lists
the source. `mapping` gives its role, limitations and passage information.
`citation` describes an entry in the bibliography for an assigned source.
When the older index is missing, the command skips citation comparisons
and reports the gap. The `chapter` record compares the other fields in the
chapter entry, including open evidence gaps, proof targets, failure modes
and the Reader destination. The source comparison is by ID. Reordering
an unchanged assignment list can change the manifest while leaving the
same paper linked to the same claim.

Use `--format json` for exact values and JSON Pointers into each revision.
Check `before` and `after` for a missing chapter or an assigned source
without a mapping. Then read the changed ranges under **Manuscript**.
Numbers are inclusive, with an empty side for an insertion or deletion.
The command compares the chapter at `chapters/ID.qmd` and prints its
two file hashes. It reads neither your note nor the paper itself.
Unchanged locators can still point at edited passages. If only spacing
changed, inspect code blocks, math and lists in the rendered page.

### Why did the graph change?

Start with these two questions. Did a chapter gain a new obligation?
Did its argument change even if that obligation stayed the same?

```bash
python3 scripts/book.py semantic-diff --base 77cf530f8 --owners
python3 scripts/book.py semantic-diff --base 77cf530f8 --chapter asi-is-a-stack-not-a-model
```

The first command compares manifest digests, parsed data, chapter
membership, part assignments, relative order and field names. Inserting
an owner at the beginning leaves the relative order of its neighbors
intact. Open a changed owner with the second command. If a support
label changes, inspect the underlying decision before accepting it.
If a chapter moves, check the old route and its Reader destination.

In the December 12 comparison with `77cf530f8`, 77 chapter entries
changed. Two more chapters had a changed citation record. The
manuscript comparison found changes in all 89 files. That leaves
ten chapters where the text changed while the selected records
agreed. The opening chapter is one. Check the authority decision in
the stack map. Eight assignments and eight mappings alone cannot tell
you whether a proposed action still needs approval.

If you have kept two local sites, point the comparison at their compressed
navigation graphs. Substitute the directories you actually saved for
`earlier` and `later`. The comparison reads both files locally.

```bash
python3 scripts/book.py semantic-diff --graphs \
  earlier/products/evidence-registry/knowledge-graph/graph.json.gz \
  later/products/evidence-registry/knowledge-graph/graph.json.gz
```

A change to the compressed bytes can leave the decoded snapshot identical.
A new input digest can also change the snapshot ID without changing the
navigation records. In that case read the listed inputs. The graph does
not encode every qualification in the manuscript. If a relationship
changes, check its direction, source locator and qualifiers. The JSON
report preserves repeated relationships and all affected IDs.

The command recomputes the internal snapshot ID. A matching ID establishes
internal consistency only. Keep the exact site report and rerun
`python3 scripts/validate_book_knowledge_graph.py` against the source
under review. Artifact approval and publication remain separate.

### Review changes to meaning

`python3 scripts/book.py semantic-diff --base HEAD` compares the authored definitions, aliases, chapter destinations, typed evidence links, and study scope in your working copy with Git. Add `--head REVISION` to compare two Git revisions or `--format json` to retain the output. The evidence registry publishes a [semantic review](https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/semantic-review.html) comparing the public edition with the state immediately before the latest change to those registries.

Inspect the before and after values and their JSON Pointers. For an alias or evidence link, check the exact passage and whether the wording preserves the population, units, comparison, and limits. Treat a change in headword identity as an addition and removal until an editor verifies the relationship. A tool may propose a change with a source excerpt. The authored record carries the reviewed decision.

When a recorded decision is corrected, keep both exact records and attach the typed `supersedes_decision` edge from the correction. Check one current question and one historical question against the compact routes. When a study leaves a dimension unmeasured, list it in the specific run and use `outside_question` for an inference the workload cannot settle. Use one supported question and one outside-scope question to check that readers can cite the measured result and explain the missing evidence from the same export.
