# Repository Map

This file identifies authority and storage boundaries. It is intentionally not an inventory of every tracked file.

## Authority order

When two files appear to describe the same state, use this order:

1. `book_structure.json` owns parts, chapter order, IDs, source assignments, chapter-core claims, implementation horizons, and appendix order.
2. `docs/book_outline.md` owns chapter jobs, source-loading queues, and formal-target planning.
3. `docs/post_v2_3_maintenance_transfer_and_publication_roadmap.md` is the sole active roadmap. Machine authority lives in `roadmap_records/post_v2_3_maintenance_transfer_and_publication_status.json`.
4. `sources/source_inventory.json` owns public-safe source metadata.
5. Accepted evidence transitions and claim decisions own support movement.
6. `appendices/F_changelog.qmd` records meaningful public changes but does not supersede any owner above.

Earlier roadmaps are immutable execution history, not competing current plans. Exactly one current record may correspond to the active-roadmap marker.

## Storage and lifecycle classes

The [Chapter 55 field guide](../assets/architecture/chapter.md) owns the
comparative narrative. Tracked `assets/architecture/` holds the versioned
profiles, source ledger, layout, browser logic and offline comparator.
`scripts/architecture_guide.py` projects them through public route assembly
to `architecture/`. Readers and the standalone agent use those same files.
Retain old snapshots in Git. Check field provenance and arithmetic before
admitting a new revision. Notice policy, replay and learning modules in
`experiments/last_shift/` are maintained public practice consumed by the
editable kit and Appendix N.

| Class | Paths | Rule |
|---|---|---|
| Canonical manuscript | `book_structure.json`, `index.qmd`, `preface.qmd`, `chapters/`, `appendices/`, `docs/book_outline.md` | Tracked and edited through the book workflow. |
| Sources and citations | `sources/source_inventory.json`, `sources/source_notes/`, `research_backlog_records/`, `new_paper_triage_scenarios/`, `citations/` | Track public-safe metadata, reviewed synthesis, and schema-bound source-intake decisions; keep raw/private exports ignored. |
| Public author-paper and synthesis library | `papers/paper_library.json`, `papers/index.qmd`, `papers/*.qmd`, `papers/source/`, `papers/references/`, `schemas/paper_library.schema.json` | The manifest selects exact Corben-supplied paper, architecture-source, and explicitly labeled derived-synthesis bytes for public reading while preserving manuscript-level authorship and collaborator credits. Tracked source copies preserve digest identity; generated QMD pages provide HTML presentation, chapter routes, and evidence/rights boundaries. `derived_book_synthesis` records are navigation and reading products, never independent corroboration of their book or manuscript inputs. Adding a paper requires explicit publication authority, a receipt or exact manifest identity, a source note, and a deterministic reader route. |
| Governed evidence | `evidence_quality/`, `evidence_transitions/`, `claim_decisions/`, `experiments/`, `proofs/`, `release_records/`, `roadmap_records/` | Preserve exact lineage when the bytes are part of an evidence, governance, or release contract. |
| Intelligence development exercises | `experiments/intelligence_development/` | Tracked, bounded examples, protocols, replays and results consumed by the decision, learning and oversight chapters. Retain original comparisons. The standalone Lean exercise is checked separately from the manifest targets. |
| Learning investigations | `docs/learning_investigations_work_order.md`, `experiments/course_lab/learning*` | Maintainers retain the protocol and checks as execution history. Course readers and the short-course validator use the compact teaching supplement and saved observations. |
| Builder curriculum work order | `docs/builder_curriculum/WORK_ORDER.md`, `docs/builder_curriculum/chapters.csv`, `docs/builder_curriculum/plan.py` | Maintainers use the assignment sheet and read-only checker to execute the work order under the active roadmap. Retain reviewed decisions and verification references as history. Generated queues, review bundles and scratch logs stay under ignored `build/`. |
| Research execution record | `docs/intelligence_development_work_order.md` | Maintainers record ordered decisions, evidence and verification for the intelligence development cycle. Retain the completed record for reproducibility under the existing roadmap. |
| Advisory project planning | `docs/project_improvements.md` | Maintained improvement proposal consumed by Corben and maintainers when selecting governance and implementation decisions. It is advisory, not a second active roadmap, evidence transition, release gate, or external-action authorization. Adopted work enters existing canonical owners; transient review diagnostics remain ignored. |
| Implementation | `scripts/`, `schemas/`, `lean/`, `tests/`, `protocols/`, `ci/`, `.github/actions/` | Track reusable code, fixtures, schemas, formal source, shared CI runtime setup, and locked browser dependencies. Record validators consume `schema_validation.py`; historical validators consume `repository_custody.py`; the registry runner consumes `validation_runtime.py`; Pages consumes the exact-main deployment selector. Regression tests run in each CI tier. |
| Knowledge graph companion | `scripts/book_knowledge_graph.py`, `scripts/build_knowledge_graph_companion.py`, `assets/knowledge-graph/`, `experiments/knowledge_graph_navigation/` | The compiler gives the browser and agents a typed, versioned index over the book's records. The Evidence Registry builds it and checks its canonical links. The manuscript and evidence registries retain authority over claims, results, and publication. Generated graph data stays outside version control. |
| Reviewed graph references | [Routing decisions](../products/knowledge_graph_routes.json) and [reference audit](knowledge_graph_reference_audit.md) | The graph compiler and product validator use the retained edition and owner-specific decisions for navigation. Update the register and audit together when an earlier reference changes. |
| Chapter comparisons | [Research questions by chapter](chapter_packet_contract_audit.md), `validation/chapter_counterarguments.json` | Editors maintain paired excerpts, section hashes and suggested tests. `scripts/validate_chapter_packet_contract.py` checks their context and generates the guide. Revisit each comparison when its source section changes. These are reading aids. |
| Research reading tools | `skills/asi-stack-reader/`, `products/evidence_passages.json`, `products/citation_history/`, `scripts/book_semantic_diff.py` | The skill supplies the public guide and download. The evidence catalog indexes scoped passages. Citation history follows a saved record. The semantic review compares authored records across revisions and publishes a generated report. |
| Project mining guide | `products/project_findings.json`, `scripts/agent_reading.py` | The authored finding selection supplies fit, conventional baseline and proposed test. The public project-mining index and its compact findings are generated from current evidence records at the same book revision. Published results and limits remain owned by their evidence records. |
| Decision-study evidence | `experiments/knowledge_graph_navigation/revision-retrieval/`, `experiments/verification_bandwidth_capacity/arrival-study/` | The context and verification-bandwidth chapters consume these pinned protocols, matched inputs, replay programs and retained results. Preserve them as governed evidence; publish later comparisons separately. |
| Featured study replay and receiver follow-up | `experiments/nov20_instrument_audit/`, `experiments/p5_u1_governed_repository_change/` | The Evidence Registry packages the featured Git, verifier, receiver, and scheduler runs. The Git kit archives only the two required baseline blobs. The prospective protocol and input file fix the receiver availability design before scoring. Retain earlier runs and distinguish replay, reanalysis, and a new comparison. |
| Selected claim citations | `products/claim_citations.json`, `evidence_quality/claim_identity_graph.json` | The registry renders the selected transition propositions, limits and exact artifacts. The graph links through the same selections. Citation targets carry no new support decision. |
| Governed visual edition | `visual_edition/`, `skills/asi-stack-manim-videos/`, `schemas/manim_*`, `scripts/*manim*` | Use `scripts/compare_visual_narration.py` for the [four retained pilots](living_update_workflow.md#which-pilot-could-teach-more-than-the-prose). It checks written tracks and historical source bindings without renewing approvals. Track the repository-local audiovisual authoring standard; machine-auditable beat, experience-review, and generation-2 ledger contracts; Manim scene source, storyboards, narration, reviewed captions, descriptive transcripts, thumbnails, manifests, the canonical YouTube channel contract, exact generation-N supersession plans, and immutable render/platform receipts. `visual_edition/manim_v2_production_ledger.json` owns the current 84-target remediation state and preserves the generation-one predecessors; `visual_edition/youtube_ledger.json` owns platform identity after acceptance. Keep animatics, final video, narration audio, review frames, and Manim caches in ignored `build/`; YouTube owns published binaries. |
| Architecture research kit | `assets/examples/model-research-routes.json`, `experiments/neural_architecture_diagnostics/` | The public mechanism registry links symptoms to compact agent evidence. The experiment appendix consumes the frozen protocols, code, measured outcomes and reusable template. |
| Generated local output | `build/`, `_site/`, `.quarto/`, `lean/.lake/`, `site_libs/` | Ignored and non-authoritative; delete after the active review no longer needs it. |
| Private/local intake | `sources/inbox/`, `sources/raw/`, `sources/cache/`, `_archive/local_context/` | Ignored except explicit policy or readiness manifests. |
| Public history | `archive/` | Retain only when current URLs, provenance, or consolidation lineage require tracked bytes. Git history is the default home for superseded process artifacts. |

Tracked files above 40 MiB require an explicit validator allowlist and evidence rationale. 60 MiB is the project hard ceiling for new tracked files.

The P4/M7 evaluators share the restricted reader in
`scripts/p4_m7_update_unlearning_common.py`. Retain its regression tests
in `tests/test_feature_packets.py` as implementation code while the
closed packet readers exist. The PR runtime checks provenance, shape,
type and finiteness without reopening a training run.

The [decision studies](../experiments/decision_studies/README.md) retain the internal E1, E2 and transfer methods. The worker and local model manifests bind inference inputs. The task builders, independent receiver and scoring programs let reviewers inspect selection and outcomes. Keep protocol revisions in Git. Keep raw decisions and answer files in local build storage. The separate `lessons.py` and `lessons.json` are reproducible numerical exercises for Chapters 55, 73 and 74. Neither exercises nor internal pilots authorize support changes.

## Write discipline

Every new tracked file must have:

1. a durable role that cannot be served by an existing canonical owner;
2. a named consumer such as the manuscript, a validator, a governance decision, or a release record;
3. a lifecycle class from the table above.

Do not create one report per work session, validator run, chapter edit, or failed experiment. Update an existing ledger or roadmap when the information is state, use an append-only governed record when exact history is evidence, and keep transient diagnostics under ignored `build/` or `/tmp`.

Prefer targeted checks during drafting. Run the full HTML render when manuscript, navigation, assets, or site behavior changes. EPUB, PDF, DOCX, e-reader, and audio work is reserved for an explicitly approved major-version release gate. This prevents repeated writes and avoids spending compute on derivatives that the next content edit will replace.

For visual text, `python3 -B scripts/sync_visual_edition_embeds.py` checks
the chapter bindings and preview roster without changing either. The
optional `--write` operation plans all text first and installs the index
last. If `build/.visual-embeds-incomplete` survives an interruption,
preserve it and compare its backups with the chapter and index before retrying.
This check grants no permission to create or publish media.

### Refresh the paper library

Run `python3 scripts/sync_paper_library.py --check` against the public
copies. Omit `--check` to refresh the generated pages, search labels and
configuration. The synchronizer verifies the whole selection before staging
changes and installs `papers/_quarto.yml` last. The selection including
generated text must fit in 32 MiB. A clean run leaves every file alone.

The eight Circle Math drafts use their exact tracked Markdown as the
canonical input. The manifest records the original names, intake digest,
project credit and identities of seven SVG figures and six reading lists.
Restore these from the verified selection. The paper builder uses the
listed bytes for the HTML pages and the bibliography links. The reading
view omits private project navigation and local instructions. The original
downloads retain their wording. Keep the supporting research records
outside the collection.

The writer can restore an absent manuscript or cited figure from approved
source bytes. It refuses to overwrite a changed download. Restore a missing
PDF or JSON supplement from the approved copy and verify its digest against
the manifest before retrying. If `build/.paper-library-incomplete` remains,
preserve the files there. Compare the journal's before and after digests
with both the numbered files and their destinations before resolving any
conflicts. A reader outside the repository lock can see a partial update.

## Historical tools

**I edited a chapter.** Start with `python3 scripts/book.py plan --changed chapters/virtual-context-abi.qmd`
using the actual changed path. Check the owning projection, then use
`python3 scripts/book.py projections` to find its current builder.
For a new owner use the proposal and admission path below. The earlier
`integrate_p2_virtual_context_book.py` describes the transaction that
introduced material. Running it again can overwrite later editorial work.

**I need to verify a past decision.** Run `python3 scripts/book.py history`
to list reviewed read-only consumers. Use `history --select` with the
exact ID from that listing. A registry entry can check an old receipt
without authorizing its reconstruction. If an original is missing,
identify the expected revision, artifact and digest in its record.
Inspect the retained object in a separate location and verify its hash.
Leave the check blocked if the original is unavailable. Recomputing an
outcome today cannot recover what was recorded at the time.

| Earlier work | What to keep and why |
|---|---|
| `scripts/integrate_*.py` | Keep as transaction history. The 47 P2 integrations changed book content, references or refinements. Five C6 scripts record proof decisions. Two P6.4 scripts applied chapter changes. The other five cover two manifest updates, Kernel English, QCSA and replaceable substrates. |
| `build_post_v2*` in `scripts/` | The 20 builders preserve versioned corpora, preregistrations, dispositions, evidence ledgers, reader artifacts and release decisions. The terminal handoff check uses the retained commit for its exact inputs. The older reader successor also supplies code to its validator. |
| Other dated decisions | Keep the claim family terminal program, final release rights routing, P5 terminal batch, P6.9 proof handoff, P8 reader freeze, six-chapter addendum, QCSA setup freeze and Theseus T0A closure import with their named evidence. The addendum and Theseus checks import their builders. |

At the December 12 review, the tracked text outside each integration
script named eight of the 59. Four C6 scripts appear in the validation
registry. The two manifest updates, Kernel English and QCSA have registry,
checkpoint or provenance references. All 28 builders in the last two
rows had named references. Seven post-v2.3 builders double as registry
checks. Only the terminal handoff among those seven appeared in the
reviewed `history` listing. Use the live listing as eligibility changes.

**Retirement decision.** All 87 stay at their existing paths. To revisit
one, search tracked text for its module stem with `git grep -F`, inspect
imports, check registry inputs and commands, and follow the resulting
receipts, published URLs and release manifests. Examine dynamic calls and
the original commit as well. An empty search leaves these questions open.
Before retiring a path, record the replacement consumer, replay at the
retained revision, address public links under the [URL policy](chapter_consolidation_url_history_policy.md)
and document the disposition in the owning record. Keep the path when
an unresolved consumer still needs it.

### Check the released v2.0 Reader

In an environment with the locked Beautiful Soup dependencies, run
`python3 -B scripts/render_post_v2_3_reader_successor_html.py --check`.
It checks the saved archive, links and inspection records in place.
The 54 chapters belong to the released selection. A change to today's
book does not authorize replacing that selection.

The render command without `--check` refuses a released edition. A
prospective render requires matching live and curated inputs and empty
destinations. Quarto has ten minutes and a 4 MiB log allowance. Preserve
any `build/.reader-v2-incomplete` directory and inspect the site, archive
and manifest together before a retry.

The separate `inspect_curated_reader_format_artifacts.py --check` may
run local PDF tools and create temporary samples. It leaves saved
samples and the inspection report alone. A conflicting sample set stops
installation. Inspect retained `build/review-tool-*` logs after a failure.

The v2.0 EPUB, DOCX and PDF reproducibility records bind the exact bytes of
`scripts/render_curated_reader_formats.py`. Preserve that historical renderer.
It has six process launches with different or missing limits. Use the
saved checks for this edition. Its original conversion commands can leave
temporary logs and child processes outside the current supervision.

For the earlier v1.0 link repairs, use `--check` with
`scripts/repair_curated_reader_epub_links.py` or
`scripts/repair_curated_reader_docx_links.py` to test a proposed repair in memory.
Only packages under `build/` are eligible. The default packages must match
the recorded inspection or content audit, and repaired bytes must match
the audit. Use an absolute path with `--epub` or `--docx` for a disposable
fixture. The limits are 64 MiB compressed and 128 MiB expanded. Inspect
any `.incomplete` sibling before retrying.

### Verify the v2.1 source amendment

Run `python3 -B scripts/build_post_v2_3_reader_v2_1.py --check-saved`
to compare the saved 54 chapters, README and manifest with the local
July reconciliation commit `f93a4d8fa51ac7cafa0db180d7360ee1fb2c498c`.
The check verifies both historical source trees without rebuilding.
The deep source audit includes this check. Missing Git objects require
a checkout with the relevant history.

Use `--check` for a live rebuild only with the matching source selection.
On those inputs `--write` can restore missing files after an exact rebuild.
It preserves differing files and skips generation when the edition is
already intact. Inspect any `build/.reader-v21-incomplete` directory and
its journal before retrying. The edition remains source only.

## Local storage

### Verify the public source cache

Run `python3 -B scripts/cache_drive_sources.py --check` to verify
recorded public export hashes and sizes offline. This cannot tell whether
a remote document changed. Connector-managed records stay separate.
Use `--only` with a source ID to restrict a download. A repeat reuses
matching files. Use `--force` to request a new export of a verified
file. A local edit stops replacement even with that flag.

The public export directory allows 256 MiB in total. A single file has
a 32 MiB limit and a batch has 64 MiB for new exports. For a large
selection, split it by ID. A failed fetch keeps the previous record.
The command returns a failure when any selected export is unavailable.
Inspect `build/.source-cache-incomplete/staging.json` after a hard
stop. Compare the numbered files with both raw exports and the cache
manifest. Keep raw bytes out of Git and shared diagnostics.

### Repeat a local HTML check

For routine edits, use one disposable rehearsal. Refresh the Human Reader
when its inputs change or when its normal render is missing.
Use the [browser setup](validation_registry_and_ci_tiers.md#full-validation-and-publication)
to install the project Playwright package. The local rehearsal checks that a
browser launches and opens a page before it copies the sources. On macOS
it uses Chrome from the standard Applications folder when available.
An explicit `PLAYWRIGHT_CHROMIUM_EXECUTABLE` takes precedence. Otherwise
Playwright uses its own browser when no system Chrome was selected.
This choice applies only to the local rehearsal.

```sh
python3 scripts/admission_guard.py --run quarto render editions/reader_manuscript/current --to html
python3 scripts/book.py rehearse
```

The first command allows 20 minutes for `quarto render`. Other commands
run through the guard get five minutes. Set `--timeout SECONDS` before
`--run` to override either limit. The guard prints captured output at
the end. A timeout exits with code 124. Output over 10 MiB across both
streams also fails the command. Inspect `build/canonical-command-*/result.json`
and the adjacent logs after failure. A successful command removes its own
logs. These limits cover the command and its logs. The rendered site stays
on disk.

The second command reads the existing Reader render and stages the main book
and paper library in `build/.book-rehearsal/`. The browser probe, renderers
and local checks receive a private `TMPDIR` inside the measured workspace.
Tools that choose their own cache directories can still write elsewhere.
The command assembles the local channels,
runs the post-render checks and prints a short result with two inventory hashes.
It removes its own temporary site, logs and reports on exit, including ordinary
failure and cancellation. It leaves the Reader render, other sites, and existing
evidence alone. Use the normal `book.py html --site ... --local` workflow
on an explicitly retained site when the review needs the full reports.

A second rehearsal refuses to start while that directory exists. The
Reader continuity audit also uses this directory for its checked source
copy. Run these commands one at a time. After a hard stop or a warning
that shutdown could not be confirmed, check for a running job and follow the inspection steps below
before removing the abandoned directory. On macOS the mirror builder
uses a fresh, byte-checked copy in a private temporary directory under
`/private/tmp` on the same volume. It omits Finder metadata. If Finder
recreates a lone `.DS_Store` while a directory is being removed, cleanup
retries that directory up to three times. Other unexpected files stop
the retry. Check `mirror-location.txt` inside the workspace after a hard
stop. The path may already have been cleaned. Never create a fresh numbered
copy to bypass this check.

The HTML rehearsal and the [disposable chapter check](living_update_workflow.md#try-a-chapter-without-keeping-a-workspace)
share one workspace. Both reserve 4 GiB of free space and allow 2 GiB
of working files, including the temporary mirror. They check the planned
copy size first and sample disk use about every two seconds during
supervised commands, even if the child closes its output streams.
Crossing the limit stops the command group and triggers cleanup.
A burst can exceed the limit between samples. Logs retain at most
10 MiB per command. This is a local diagnostic. It cannot qualify a
release, verify freshness of a reused Reader render or limit other commands.

Use `python3 scripts/validate_human_reader_current.py` to check the
authored Reader and its evidence links. Review any changed bindings before
running `python3 scripts/build_human_reader_current.py --write`. It replaces
only changed generated text, installs the manifest last and rolls back
verified swaps on failure. If `build/.human-reader-incomplete` remains,
first check whether a writer is active. After an interruption, match each
numbered slot to its destination and the before and after hashes in
`staging.json`. Preserve both versions of any conflict before recovery.
For a matching stage, [resume and recheck the Reader](living_update_workflow.md#how-do-i-recover-a-refresh-that-changes-several-files).

### How much space can a replacement use?

The tested site bundle, release channels, public Reader and generated
directories check space before copying. Each staging prefix has a
2 GiB allowance shared with older retained attempts. The estimate uses
the larger of the candidate and the tree it could displace, plus 64 KiB
for staging records. A new copy also needs 4 GiB free after staging.
Eight retained stages stop another attempt under that prefix. These limits
apply separately to each destination or family. They do not bound disk
usage by other processes or by the whole checkout.

A verified identical bundle skips copying. When replacement is necessary,
site copies refuse files that appear or grow after inspection. The
release-channel estimate includes the second copy under `latest/`.
After an interruption, check the staging record and compare the live
destination with the retained tree before moving anything. The retained
tree may be the only copy of the previous version.

Use `python3 scripts/build_reader_edition.py --check` to inspect the
current Reader without keeping a copy. The optional
`--narrative-spine products/narrative_product_spine.json` selects the
shorter route. Both use `build/.book-rehearsal`. Source inputs and the
completed source tree each have a 64 MiB limit. A durable build checks
the manuscript before installing the entire directory. An unchanged
repeat preserves file timestamps. A directory with edits, unrecognized
files or rendered snapshots needs a fresh `--output` location.

`python3 scripts/render_reader_formats.py --check` checks source and
Quarto availability without rendering. An authorized format run isolates
each format and installs the source, report and snapshots together only
after every requested format succeeds. The combined payload limit is
256 MiB. HTML, EPUB and DOCX have 15 minutes each. PDF has 30 minutes.
An interrupted or unsuccessful command leaves its bounded log under
`build/reader-render-*` and preserves the previous installation.

The frozen v2.0 HTML check reads its ZIP in memory and compares the
saved inspection. To check saved page evidence without running a page
renderer, use `--saved-only` with either
`scripts/validate_post_v2_3_reader_pdf_disposition.py` or
`scripts/validate_post_v2_3_reader_docx_disposition.py`. The registry
keeps the normal conditional page replay. It runs when the required
Poppler commands or local office export are available for the relevant
format. Page images and contact sheets generated during a replay are
disposable. Existing review directories and historical reports stay
untouched. The old audit `--write` flag verifies the existing report.
A mismatch requires separate review.

The Reader script checks also reserve `build/.book-rehearsal`. They
generate text once per command and remove it after inspection. They
leave `build/audio_script` alone. Inputs and the completed script
workspace each have a 64 MiB limit. Copied assets stay outside the
reading order. To inspect the current draft without retaining files,
run `python3 scripts/build_audio_script.py --check`. No audio is produced.

Explicit script builds install a complete, checked directory. A previous
review with local edits or an older unrecognized file set is preserved.
Choose a fresh `--output` path for a separately authorized rebuild. An
unchanged repeat in a disposable directory rewrote zero of 101 files.
Only the script workspace participates in the directory transaction.
An explicit review manifest update is a separate guarded file write.

The v2.2 Reader freeze is historical. Its builder verifies an existing
edition in place. Recovery requires the exact July terminal record and
the original local build inputs. It stages an absent edition under
`build/.book-rehearsal`, checks all recorded digests and refuses to
overwrite a destination that appears during recovery. Preserve the
original archive and terminal record even when verification fails.

### Inspect storage before cleanup

A December 12 rehearsal used 106,668,235 bytes for the intermediate
render with papers and 505,000,478 bytes for the assembled 12,145-file
site. That second figure includes 252,497,157 bytes under `latest/`.
Budget about 612 MB for those two trees together, plus space for the
staged sources, tool caches, logs and any retained previous edition.
Those are logical file sizes. Shared disk blocks can reduce the space
actually recovered. Check free space with `df -h .` and measure each
specific output with `du -sh`.

1. Start with a render or cache you produced. Identify the command that
   can regenerate it and the last review that used it. Keep both site
   and report while a comparison, a failed check or an appeal needs them.
2. Inspect that exact directory for tracked files, untracked work,
   nested links and unexpected contents. Check `git ls-files -- <path>`
   and `git status --ignored --short -- <path>`. Ignored paths can hold
   private notes or irreplaceable work. Ignore rules provide no privacy
   or access control.
3. After the review closes and the process stops, remove only the
   confirmed reproducible output. Examples include a finished disposable
   Quarto render or a Python bytecode cache. Leave shared build roots,
   admission recovery files, failed attempts awaiting review, experiment
   records, unopened tasks, release archives, local source copies and
   personal notes alone. Keep the existing untracked P2 attempt for
   owner triage. Its presence grants no permission to inspect or admit it.

### What would break if I removed this?

Start with the decision the file helps someone reconstruct. A reference
may name a directory, an input lock or a manifest containing the file.
Searching for one filename can miss all three. A search hit can also
be a historical example. Follow it to the actual reader or check.

At `77cf530f8`, Git held 10,529 files totaling 435,614,136 logical
bytes. Exactly 3,299 paths appeared directly in the validation registry's
required artifact list. Treat the rest with the same care. The comparison
counts exact names only. It measures neither test coverage nor disposable
space. To inspect another revision without opening experiment data, run

```sh
git ls-tree -r -l HEAD -- editions/reader_manuscript
git ls-files -- 'chapters/*.html'
git grep -n -F 'forward_transfer_factorial' HEAD -- products/research_studies.json
```

| Retained material | Consumer and reason to keep it |
|---|---|
| Ten HTML files beside the technical chapters, plus the retired sources under `archive/` | The [consolidation history](chapter_consolidation_url_history_policy.md) preserves old links and the meaning of a redirected claim. These files belong to the source tree. |
| Templates, filters, overlays, diagrams, navigation includes and downloadable paper sources | The [Quarto configuration](../_quarto.yml), [paper library](../papers/paper_library.json) and [projection builder](../scripts/build_product_projections.py) need these exact inputs to serve links, search and downloads. |
| Reader units, edition packages, draft figures and format reports | The [Reader guide](../editions/reader_manuscript/README.md) distinguishes the editable units, derived draft and version-specific inspections. Keep frozen packages with the corresponding checks, even when the current Reader renders successfully. |
| Checkpoints, timing files, result archives, input locks, fixtures and failed attempts | Use the study's protocol, replay command or scope decision. The [study catalog](../products/research_studies.json) and [validation registry](../validation/registry.json) identify many such owners. The 16 tracked logs document two July P2 preflight attempts for the [preflight review](../scripts/validate_p2_replacement_image_resource_preflight.py). They have a different role from a temporary run log. |
| Proof audits and evidence dossiers | The [proof review](proof_adequacy_review.md) and [claim graph](../evidence_quality/claim_identity_graph.json) need the earlier premises, dispositions and failed challenges when a claim changes. Retain previous and contested states. |
| Backlog, triage, source notes and citation history | The [outline](book_outline.md) and [source inventory](../sources/source_inventory.json) keep review decisions traceable. The small tracked intake policies and cache manifest describe availability. They confer no authority over local copies. |
| Release, provenance, reviewer, governance and historical roadmap records | The [release history](../release_records/README.md), [rights inventory](../licensing/provenance_inventory.json) and [external review policy](external_review_status.md) distinguish the decision made then from the current one. An invitation or blocker is no substitute for a review. |
| Test inputs, schema examples, old scripts, CI setup, prompts, contributor guides and skills | Contributors use the [update workflow](living_update_workflow.md) to reproduce an edit and the [historical tools guide](#historical-tools) to inspect a past decision. A retained write command must stay out of ordinary replay. |

**Example.** Keep the [four-bit pilot](../experiments/forward_transfer_pilot/protocol.md)
with the [five-bit follow-up](../experiments/forward_transfer_factorial/protocol.md).
The first comparison changed access to the query along with the choice
of representation. The second crosses those decisions. It also changes
the task width, cases and budget. Deleting the pilot would obscure the
original ambiguity. Subtracting scores across the two runs would still
fail to isolate the effect of representation.

**What counts as a study?** At the same revision, seven of 251 experiment
directories contained only a proposal. The notes on
[compression](../experiments/compression/README.md),
[routing](../experiments/moecot/README.md),
[planning](../experiments/planforge/README.md),
[capability fields](../experiments/scf/README.md),
[reasoning](../experiments/spinoza/README.md),
[execution](../experiments/talos/README.md) and
[virtual context](../experiments/vcm/README.md) let a researcher check
what was proposed before opening a new study. None reports a result.
Other folders can also hold plans or blocked work. Count results only
after checking the individual record.

### Check one disposable render

Compare a closed review's exact output directory with its recorded
inventory. Include directories, hidden files, file types and relative
paths. Compare byte digests with the retained report. Stop if an entry
is unexpected, missing or linked, a writer remains active, the output
is still in use or ownership is unclear. Keep the shared parent and
neighboring files. If a copy inherited read-only permissions, identify
its owner before doing anything with it. Leave the original permissions
intact.

In the December 13 rehearsal an extra sample note and then a symbolic
link each stopped the check. After the fixture was removed, all 12,145
regular files in a separate copy matched the report. Retiring just that
copy removed 505,033,808 logical bytes. The original still matched every
digest. The comparison and retirement took about 16 seconds locally.
The shared parent retained its metadata. No experiment, personal
material or release copy participated in the rehearsal.

## Common workflows

| Change | Owner and action |
|---|---|
| Propose a new chapter | Use `scripts/add_chapter.py` for non-admitted intent; author and validate a complete isolated candidate with `scripts/prepare_chapter_admission.py`. Explicit `--install` runs the full deep gate and a manifest-last transaction; `scripts/recover_chapter_admission.py --rollback` restores an interrupted installation after custody checks. A real valid birth replay remains open under D02. |
| Move, merge, or remove an existing chapter | Edit `book_structure.json`, run `python3 scripts/sync_scaffold.py`, then repair affected handoffs. |
| Change proof scope | Edit the Lean target table in `docs/book_outline.md`, then run `python3 scripts/sync_proof_manifest.py`. |
| Add a source | Update `sources/source_inventory.json`; add a source note only after reviewing the source; regenerate `docs/chapter_external_grounding_status.md` when chapter coverage changes. |
| Publish or update an author paper | Update `papers/paper_library.json`, the Corben corpus closure and receipt when needed, then run `python3 scripts/sync_paper_library.py` followed by `python3 scripts/sync_scaffold.py`. The exact source copy and HTML projection must remain digest-bound; publication does not promote evidence. |
| Change support state | Add or revise the governed transition/decision record; regenerate Appendix C. |
| Audit defended-contribution prior art | Review `docs/defended_contribution_prior_art_positioning.md`, then run `scripts/validate_defended_contribution_prior_art.py`. Positioning is not proof of novelty. |
| Audit evidence-laundering defenses | Review `docs/evidence_laundering_prevention_case_studies.md`, then run `scripts/validate_evidence_laundering_case_studies.py`. Passing preserves case-study boundaries; it does not promote a claim. |
| Audit historical chapter consolidation | Use `docs/chapter_consolidation_sequence.md` and `docs/chapter_consolidation_url_history_policy.md` as public entrypoints; run `scripts/validate_chapter_consolidation_sequence.py` for the complete retained history. |
| Review or execute current publication consolidation | Use the `P7.1-EM` section of `docs/post_v2_3_maintenance_transfer_and_publication_roadmap.md` and `editorial_product_migration` in `roadmap_records/post_v2_3_maintenance_transfer_and_publication_status.json`; preserve the current manifest’s stable technical identities until a gated semantic merge executes. |
| Write the independent human-reader edition | Use `docs/human_reader_26_unit_outline.md` as the canonical 26-unit writing specification and `docs/book_outline.md` as the technical-reference outline. The current 26-unit manuscript and owner crosswalk live under `editions/reader_manuscript/current/` and publish at `/reader/`; `products/narrative_product_spine.json` remains historical 22-unit candidate custody after EM4 cutover. |
| Finish public reading routes | `scripts/finalize_public_reading_routes.py` binds the served improvement log, source-note citations and search indexes to the status commit after render. It runs after the product projections so technical, Reader and paper search can use the revision-bound graph evidence catalog. The Pages build checks projection freshness before packaging. |
| Verify public reading routes in a browser | `scripts/validate_public_reading_routes_browser.js` serves the local Pages candidate to check exact search targets, keyboard navigation, paper contents and reflow, including wide equations in a MathJax output fixture. Use `--live` to run the checks against Pages with actual MathJax typesetting. |
| Render paper presentations | `papers/manuscript-presentation.lua` resolves displayed local links and frames scrollable tables during the paper-library render. The exact downloadable Markdown and its manifest digests remain the publication source. |
| Compare Quickstart change-control workflows | `scripts/compare_repository_change_workflows.py` reuses the original repair and local Git setup. The dated result in `experiments/p5_u1_governed_repository_change/results/` is an append-only evidence record consumed by the Quickstart and Unit 26. The command prints its observation without rewriting the retained record. |
| Replay the fresh effect comparison | `scripts/compare_fresh_effect_workflows.py` consumes the protocol, execution plan, input lock and four task definitions in `experiments/p5_u1_governed_repository_change/`. The dated JSON retains each matched attempt and calibration result. The homepage, reader Quickstart, review packet and citation archive consume the finding. |
| Replay the crossed receiver comparison | `scripts/compare_crossed_receiver_workflows.py --compact` consumes the frozen protocol, fixtures and input lock. The dated JSON preserves all 160 pairs and calibration. The technical reference, reader Quickstart and contribution summary consume the result. |

| Maintain reader paths | `scripts/build_human_reader_current.py` derives `editions/reader_manuscript/current/generated/reading-routes.qmd` from canonical owners and the existing unit routes. The quickstart consumes it; its lifecycle is a generated current projection, rebuilt with reader derivatives and checked by the existing reader validator. Edit route intent in the builder, not generated links. It introduces no second outline, evidence owner, or publication receipt. |
| Audit chapter-template inheritance | Use `docs/p7_1a_w3_inheritance_guard.md` and `evidence_quality/p7_1a_w3_inheritance_guard.json`; rebuild with `scripts/build_p7_1a_w3_inheritance_guard.py` and validate the current prose plus copied/distinct fixtures with `scripts/validate_p7_1a_w3_inheritance_guard.py`. |
| Audit Round 20 chapter substance and atom custody | Use `docs/round_20_depth_and_substance_reconciliation_2026_07_27.md` as the reader decision, `evidence_quality/chapter_substance_contract.json` as the regenerated current-book editorial contract, and `evidence_quality/round20_four_chapter_claim_atom_addendum.json` as the append-only custody packet. Rebuild and validate them with the matching `build_*` and `validate_*` scripts. The substance contract is refreshed after manifest, chapter, or atom-source changes; the atom addendum is immutable evidence-history once superseded. Passing either does not promote support. |
| Inspect or run the Phase 5 harness set | Use `experiments/phase5_harness_registry.json` and `docs/test_harness_status_ledger.md` as the canonical registry and public summary; check them with `scripts/validate_phase5_harness_registry.py` and execute them through `scripts/run_phase5_harnesses.py`. |
| Inspect the P5 natural publication path | Use `experiments/p5_natural_publication_service_trace/results/2026-07-27-development.json` as the governed external-observation record and `docs/p5_natural_publication_service_development_trace.md` as its reader boundary; `scripts/validate_p5_natural_publication_service_trace.py` is the named consumer. The record is retained as evidence-history under the governed-evidence lifecycle class and is superseded only by a later dated trace, never rewritten into prospective or claim-bearing evidence. |
| Replay the [Circle claim review](../experiments/c2_exit_ladder/README.md) | Run `python3 -B scripts/validate_c2_exit_ladder_preregistration.py` for the [original freeze](../experiments/c2_exit_ladder/preregistration.json) and `python3 -B experiments/c2_exit_ladder/run.py` for the first admitted case. Keep `tests/test_c2_freeze.py` as a separate comparison with the first main commit. The result covers one reproduction claim and three authored errors. |
| Reproduce the E11 change and test transfer | [Adaptive completion](../experiments/adaptive_completion/README.md) owns its dated design, proposal code, checker, controller and scored record. Keep them with the [transfer design](../experiments/adaptive_completion/transfer.md), runner and per-document result for the Phase 3 decision and replay. Keep the [pair analysis](../experiments/adaptive_completion/README.md#did-the-preceding-word-help), its mechanism design, code and aggregate record for replay with `tests/test_adaptive_completion_mechanism.py`. The [lifecycle study](../experiments/adaptive_completion/README.md#would-a-smaller-refit-deliver-the-same-service) also retains its measurement plan, meter and eight timings with the failed attempt header. Reproduce to stdout without replacing the observed costs. Retain earlier results on a new comparison. The memory, grant and derived index are temporary. |
| Check one interrupted prediction | Retain `tests/recovery_decision.py` as a reusable implementation test for the [P5 recovery comparison](p5_effect_complete_reference_report.md#should-the-worker-retry). Its input copies, databases and journals are disposable. Recheck when the learner, adapter or observer changes. Keep the dated P5 results intact. |
| Run the P5-U1 governed repository-change demonstrator | Keep the [first repair exercise](first_repair.md) with `scripts/inspect_governed_change.py`. Its `--kit NEW.zip` option packages the six replay files and instructions. The zip is disposable. The [review guide](p5_effect_complete_reference_report.md#give-a-new-implementer-the-exercise) stays outside it. For the [first exercise](p5_effect_complete_reference_report.md#follow-a-repair-and-a-refusal) use `python3 -I -B scripts/inspect_governed_change.py --archived`. It reuses the two locked blobs, creates temporary repositories and removes them by default. For the historical run use `python3 scripts/run_p5_u1_governed_repository_change.py`, inspect the printed result path and the twelve route/path workspaces, then run `python3 scripts/validate_p5_u1_governed_repository_change.py` against the tracked result. The task is a retrospective replay of a real Human Reader source-link defect; it compares direct, record-only, and fully governed local Git routes but is not a prospective utility, human-effort, production, safety, or support-state result. |
| Test a grant change during stateful recovery | Keep `tests/test_p5_continuation.py` with the [recovery comparison](p5_stateful_service_reference_report.md#which-check-stopped-a-stale-write). It reuses the public trainer and `tests/local_effect_followup.py` for the 32 paired recovery controls. Recreate and discard the temporary backups, databases and logs on each run. |
| Inspect or advance the P5 natural stateful-service campaign | For live input status run `scripts/check_p5_local_inputs.py` under the MLX interpreter. Keep it with `tests/test_p5_local_inputs.py` and the [input findings](p5_natural_stateful_service_campaign_qualification.md#can-this-checkout-run-the-model-now). This offline diagnostic confers no authority. Run `tests/test_p5_qualification_boundary.py` to reproduce the [December readback](p5_natural_stateful_service_campaign_qualification.md#december-15-findings). Retain this regression test for the public July instrument. It uses `scripts/p5_recovery_observer.py` to compare a prior checkpoint and the local receiver and pass only seven observations to a fresh scorer. For the optional [five-minute timing check](p5_natural_stateful_service_campaign_qualification.md#what-can-disappear-between-two-observations), use `tests/p5_elapsed_observation.py --five-minutes` with Python. It removes its private sample databases on exit. Keep both diagnostics separate from campaign admission. Its temporary checkpoint copies are disposable. Use `experiments/governed_operations_argument_exit/preregistration.json` as the sole prospective campaign authority and `docs/p5_natural_stateful_service_campaign_preregistration.md` as its design decision. The authored implementation receipt is `experiments/governed_operations_argument_exit/qualification/2026-07-28-local.json`; its reader boundary is `docs/p5_natural_stateful_service_campaign_qualification.md`, and `scripts/validate_p5_natural_service_campaign_qualification.py` reruns and adversarially validates it. When an independently necessary eligible task is discovered before solution investigation, prepare its candidate envelope outside the repository and run `python3 scripts/admit_p5_natural_task.py --candidate /absolute/path/to/candidate.json`; inspect the prospective receipt, then repeat with `--write` only if the assignment and redaction are correct. `scripts/validate_p5_natural_task_admission.py` validates the seeded 15-development/40-heldout allocation, heldout redaction, source binding, exact custody/receipt reconciliation, and [25 rejecting controls](p5_natural_stateful_service_campaign_qualification.md#could-the-same-task-be-replayed-in-a-clean-worktree). Every admission invalidates the prior empty-custody qualification and requires requalification before execution. Preserve dated amendments before held-out opening; after opening, task/arm/metric/denominator changes are forbidden. The [first admission](p5_natural_stateful_service_campaign_qualification.md#first-natural-admission) is held out. The second is also held out. The [first development assignment](p5_natural_stateful_service_campaign_qualification.md#first-development-assignment) needs live requalification. Run `python3 -B scripts/recheck_p5_development.py --check` for the amended Qwen3-4B diagnostic and `python3 -I -B tests/p5_crash_comparison.py` for the separate retry controls. No P2/Q1/Q2 overlap, Theseus T4 substitution, public effect or support or release change is authorized. |
| Revise human prose | Edit the chapter's human path or governed reader overlay while preserving evidence boundaries. |
| Build or update a chapter visual abstract | Follow `skills/asi-stack-manim-videos/SKILL.md`; place generation-2 source under `visual_edition/chapters/<chapter-id>/generation-2/`; keep animatics and review frames under ignored `build/visual_edition/`; update and validate `visual_edition/manim_v2_production_ledger.json`; and do not promote a valid render past animatic, picture-and-sound lock, release candidate, independent review, technical, claim-fidelity, and acceptance gates. After acceptance, regenerate the publication ledger and use `scripts/prepare_youtube_supersession.py`, `scripts/record_youtube_supersession_receipt.py`, and `scripts/reconcile_youtube_supersession_receipt.py`. Each replacement requires its own exact plan-digest authority, keeps immutable generation receipts, makes the predecessor unlisted and points it to the successor, removes only its canonical playlist item, and never deletes either generation automatically. A video becomes current in Quarto only after the reconciled current YouTube identity exists. |
| Prepare a major release | Follow `docs/major_version_release_runbook.md` only after the roadmap opens that gate. |
| Validate ordinary work | Run targeted validators and `python3 scripts/validate_book.py`. For a complete public site, render the manifest-defined technical book with `quarto render --to html`, then render the unnumbered sibling paper library with `quarto render papers --to html`. |

## Reusable tools

Use `python3 scripts/build_editorial_migration_preview.py --write` to
refresh the editorial preview. It leaves the chapter manifest alone.
Use `--initialize-metadata` only to fill missing publication records or
Reader routes. Existing review decisions survive, and a conflict stops
the operation. Initialization installs the checked preview first and the
chapter manifest last. Inspect `build/.editorial-preview-incomplete/` if
interrupted. The registration command reads the reviewed contract from
`validation/unit_contract_overrides.json` and preserves other entries.

`scripts/book.py`, `scripts/validation_projection_plan.py` and
`scripts/projection_files.py` are reusable authoring/validation mechanisms.
`scripts/prepare_chapter_admission.py` prepares an isolated, non-admitted
candidate consumed by the existing registered birth checks and maintainer
review. Its explicit installation mode uses `scripts/canonical_admission_transaction.py`
and the cooperating directory lease in `scripts/admission_guard.py`; interrupted
installation is inspected/restored through `scripts/recover_chapter_admission.py`.
Its durable regressions live in `tests/test_chapter_admission_staging.py`,
`tests/test_chapter_proposals.py` and `tests/test_canonical_admission_transaction.py`,
executed by the shared CI runtime. Synthetic successful gates establish
mechanism controls, not a real semantically valid new chapter.
Proposals, candidate patches, copied workspaces and interrupted receipts are
ignored diagnostics under `build/`; they do not become another admission owner.
`scripts/install_lean_runtime.py` is the shared CI bootstrap mechanism owned
by the existing pin inventory; its durable consumers are the composite
runtime, pin/reproducibility validators and archive/expiry regressions.
After the last replay, downloaded tool binaries and isolated tool homes
can be regenerated from their pins. The authoritative registry validator,
projection checks, scaffold family and CI infrastructure tests consume
the reusable command and projection tools.
The HTML command consumes the canonical Pages workflow's post-render interfaces;
its reports identify exact checked site bytes and declared inputs, not clean
render provenance. No second build or publication pipeline is introduced.
The dependency graph lives inside `validation/registry.json`; no second
command inventory or active roadmap is introduced. Plans and doctor reports
belong under ignored `build/` and are disposable diagnostics. Review-required
packets and retained history keep their existing custody classes.

## Non-claims

- A tracked file is not evidence merely because it passes schema validation.
- A source note is not a claim promotion.
- A Lean theorem proves its encoded model, not the whole chapter.
- A local render is not a public release.
- Historical files do not reopen completed work.

## Learning and Training

The [training work order](learning_and_training_work_order.md) is a maintained
editorial plan and acceptance record for the eight-chapter course. Book
editors use it to check coverage, experiment provenance and both reading
routes. Retain its completion evidence when the course changes.

The [journey lab](../experiments/training_journeys/README.md) is maintained
teaching source. The generator, trainer, tests and independent audit support
readers reproducing the training course. Preserve the protocol and retained
run together as versioned teaching evidence. Amend prospectively before
changing the experiment. The scalar examples in `steps.py` and the follow-up
in `positions.py` and `positions.json` support checks on the worked examples.
Keep them separate from the original design and outcomes. Discard temporary
replay directories after comparison.

The Quarto manuscripts under `training/` are maintained course chapters.
Start with [How neural networks learn](../training/how-neural-networks-learn.qmd).
The course draws its measured examples from the journey lab. Check examples
against its saved observations on every revision. Keep rendered previews
disposable and historical editions unchanged.

The [course checks](../tests/test_training_course.py) compare navigation,
resource lists and examples with their sources. Run them with
`TRAINING_SITE` set to a disposable rendered book with the Reader installed
to include search entries, downloaded bytes and links in both directions.

## Consolidation and teaching depth

The [consolidation and depth work order](consolidation_and_depth_work_order.md)
is a maintained editorial delivery record for reference, Reader and lab
editors. Use it to check the 56-entry main route, trace specialist chapters,
and locate the tests of the nine worked investigations. Keep the acceptance
record with later revisions. The manifest remains the authority for chapter
identity, order and publication roles.

The two files under [decision_lab](../experiments/decision_lab/) are
maintained teaching assets. Run `python3 -B experiments/decision_lab/check.py`
to test the nine investigations consumed by the [book guide](../index.qmd#decision-lab).
The [literature intake](../new_paper_triage_scenarios/chapter_depth_2026_12_19.json)
and [backlog](../research_backlog_records/chapter_depth_2026_12_19.json)
record the eight new comparisons. The matching notes under `sources/source_notes/`
supply passage limits for the inventory and chapter crosswalks.
The [offline navigation check](../tests/check_reference_route.cjs) is a maintained
browser test. Run `node tests/check_reference_route.cjs /path/to/_site` against
a rendered technical book including its architecture reference projection.

The [Shaw et al. intake](../new_paper_triage_scenarios/shaw_transformer_mdl_2026_12_21.json)
and [backlog](../research_backlog_records/shaw_transformer_mdl_2026_12_21.json)
record why Learning Theory and Artifact Compression use different passages.
The [source note](../sources/source_notes/ext_shaw_transformer_mdl_2026.md)
supplies the version and scope for the two chapter reviews. Maintain these
source records with the corresponding assignments.

## Inference and optimization

The [inference work order](inference_work_order.md) is the maintained plan
and acceptance record for course editors, lab maintainers and researchers.
Retain its milestone evidence and protocol decisions as the book evolves.

The manuscripts in `inference/` are maintained teaching material. The first
[prediction lesson](../inference/from-prompt-to-prediction.qmd) uses the
original journey vocabulary and saved run. Editors use the maintained
[course checks](../tests/test_inference_course.py) to verify the examples
against those inputs. Run them with `python3 -B tests/test_inference_course.py`.

The shared [offline experiments](../inference/_lab.md) are maintained
Quarto source for the inference lessons. Use
`node tests/check_inference_labs.cjs /path/to/_site` on a rendered book.
The [browser test](../tests/check_inference_labs.cjs) exercises the actual
controls and their boundary cases, including the non-script reading path.
Keep runtime captures temporary. The [intake decision](../new_paper_triage_scenarios/inference_course_2026_12_18.json)
and [research record](../research_backlog_records/inference_course_2026_12_18.json)
preserve editorial scope for the nine new primary source notes. Check
their assignment against Fast Generation when revising the readings.

Run `node tests/check_inference_routes.cjs /path/to/_site` to follow
the pencil, practical and research routes from fresh offline contexts.
Use `INFERENCE_SITE=/path/to/_site` with the course and research tests to
include the rendered links, search and file checks.

The [precision study](../experiments/inference_research/precision/README.md)
and [residency study](../experiments/inference_research/residency/README.md)
retain their original registrations, input identities, code, observations
and independent calculations. Run `python3 -B tests/test_inference_research.py`
for the [offline checks](../tests/test_inference_research.py). Use a new
study ID for a changed protocol. Keep downloaded inputs, fresh replay
folders, virtual environments and timing diagnostics outside the checkout.
The [literature screen](../new_paper_triage_scenarios/inference_research_2026_12_19.json)
and [backlog record](../research_backlog_records/inference_research_2026_12_19.json)
document five comparison sources and their limits.

## Inference timing

The [inference lab](../experiments/inference_lab/README.md) is maintained
teaching material. Readers replay the saved fixed-window answers, train
the separate itinerary Transformer and check the shared-board timing
experiment. Keep the programs, protocols, frozen observations and
independent audits together. Version changes to measured inputs before
rerunning. Retain the original rows and the lossless changes for the
second runs in `repeat.json`. Run `python3 -B repeat.py` in the lab to
reconstruct and verify both. Keep duplicates and diagnostics outside
the book.

Run `python3 -B tests/test_inference_timing.py` when revising the
[Fast Generation examples](../chapters/fast-generation-architectures.qmd#stream-clocks).
The [test](../tests/test_inference_timing.py) checks the invented stream
times separately from the [deadline recount](../chapters/fast-generation-architectures.qmd#dory-deadline-replay).
The recount reads the existing Dory trial records. Keep the original
protocol and results intact. Neither check needs a server or a model.

### Revisit a non-core decision

Use `scripts/current_support.py` to resolve the 22 December review in
`claim_decisions/support_corrections.json` against the original accepted
records. The book, graph, status and citation builders consume the same
view. The reviewed file and accepted event set are pinned independently.
The sole earlier view is the recorded decision at the named Git revision.
A later review requires a new edition and explicit evidence review.
Never drop a withdrawal when rotating pins. Exercise both editions with
`python3 -m unittest discover -s tests -p test_current_support.py`.

For Chapter 34, `scripts/reproduce_reflexive.py` compares the author
package with a fresh execution. Keep the comparison receipt in the
source note. A different release requires review of its manifest and code
before running. Private data and scratch executions stay outside the book.

The course download builder in `scripts/course_lab.py` packages
`experiments/course_lab/workshop.py`, the actual receipt rule and
replacement writer. Regenerate `experiments/course_lab/retry.csv`
with the workshop's `table` command. Check the receiver assumptions
and `tests/test_recovery_receipts.py` before rebuilding the ZIP. Keep
historical effect counts and the public teaching grid out of fresh trials.
