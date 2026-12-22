# Release Reproducibility

Release observations date from 2026-07-13. On 2026-12-22 the build gained
a prerequisite that runs the PR tier on its own commit. The [handoff
contract](tested_artifact_deployment_contract.md) explains the local checks.
Only a hosted run can confirm that GitHub executed the dependency.

This note records the current toolchain and citation boundary for the completed
`v2.3.0` release while preserving the tagged `v2.2.0`, `v2.1.0`, and historical
`v1.0.0` citation records. It is a reproducibility and citability record, not an approval of EPUB,
DOCX, PDF, e-reader, audio, or curated-reader artifacts.

The November 6 HTML workflow uses the existing pinned publication dependencies,
Quarto, Node and browser runtime for source, render and artifact checks.
Research/deep validation retains the separate shared runtime, including Lean.
This change follows a Pages build that failed before rendering because its
Lean-installer review expired; it does not renew that review or alter retained
scientific/proof results. The exact-artifact deployment and public attestation
boundaries remain in force.

The [December 14 review](ci_supply_chain_pinning.md#december-14-local-review)
renewed the nine inventory entries with their existing pins. The registry
jobs now check full history and the [installed tier prerequisites](validation_registry_and_ci_tiers.md#tiers)
before launching validators. A hosted pass still needs an observed run.

## CI Toolchain

| Surface | Pinned or controlled value | Source of truth |
|---|---|---|
| Quarto | `1.9.38` | `.github/workflows/build-pages-artifact.yml` |
| Python | `3.11` in CI; Python `3.9.23` was the July 13 local observation | `.github/workflows/build-pages-artifact.yml`; dated local command output |
| Node | `22` in CI; `v22.15.0` was the July 13 local observation | `.github/workflows/build-pages-artifact.yml`; dated local command output |
| Lean | `leanprover/lean4:v4.31.0` | `lean/lean-toolchain` |
| Lake | `Lake version 5.0.0-src+68218e8` with Lean `4.31.0` locally | local command output |
| elan | `elan 4.2.2` locally | local command output |
| HTML render locale | `C.UTF-8` in CI render step | `.github/workflows/build-pages-artifact.yml` |
| PDF probe locale | `LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8` when running the isolated PDF probe | `docs/reader_pdf_probe_manifest.md`; `docs/reader_format_dry_run.md` |

## Local Tool Paths Observed

| Tool | Observed path or status |
|---|---|
| `quarto` | `/Users/corbensorenson/miniforge3/bin/quarto` |
| `python3` | `/Users/corbensorenson/miniforge3/bin/python3` |
| `node` | `/opt/homebrew/opt/node@22/bin/node` |
| `libreoffice` | not found on `PATH` in the current shell during this audit |

The current shell reports `LANG=C.UTF-8` and `LC_ALL=C`. That is sufficient for the HTML validation run recorded here. PDF probing remains a separate path that must set `LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8` unless a later audit retests and records a different locale requirement.

## Reader-Format Dependencies

HTML is the primary living-book target. EPUB, DOCX, PDF, e-reader conversion, and audio are release-profile outputs with separate blocker ledgers. Local reader-format probes exist, but the public release rule remains stricter:

- EPUB approval requires application-level e-reader review and an edition release record naming the exact artifact.
- DOCX approval requires full application review of the converted document and an edition release record naming the exact artifact.
- PDF approval requires page-level layout review and an edition release record naming the exact artifact.
- Audio approval requires a reviewed reader edition, reviewed audio script, generated audio artifacts, packaging checks, and a release record naming the exact artifacts.

## Fonts And Layout

The HTML book currently relies on Quarto's generated site assets, the repository stylesheet in `assets/styles.scss`, rendered Mermaid diagrams, and the generated landing-page image. No custom book font is declared as a release-critical dependency. If a future reader, PDF, EPUB, or DOCX profile introduces custom fonts or layout-sensitive font substitutions, this file and the corresponding format-review row must name them before artifact approval.

## Citation Boundary

Root `CITATION.cff` describes version `2.3.0` dated `2026-07-13`. Cite exact tag
`v2.3.0` and source commit
`e27661166e9105f37cb36d63b15795f80715ca24`. The tracked release record is
`release_records/2026-07-13-v2.3.0-qcsa-e2766116.json`, the source release is
<https://github.com/corbensorenson/asi-stack-book/releases/tag/v2.3.0>,
and the immutable rendered-site archive and SHA-256 are recorded in
`status/versioned_release_policy.json`. The recorded archive SHA-256 is
`ebb3cccb0841a15a49d7d20ee8d5c7f7dce97dac562ca05068025951274ee28c`. The
public root and `/latest/` are mutable channels, not immutable citation targets.

How to cite v2.3.0:

- Cite the repository and tag-specific GitHub Release.
- Include version string `2.3.0`, tag `v2.3.0`, and source commit
  `e27661166e9105f37cb36d63b15795f80715ca24`.
- Use the immutable rendered-site archive URL and recorded SHA-256 when citing
  rendered bytes.
- Do not cite a DOI; no DOI or Zenodo archive identifier has been issued.

### Historical v1.0.0 citation

`citations/v1.0.0.cff` preserves the former-title release citation as version
`1.0.0` with date `2026-06-29`. Its exact source state is tag `v1.0.0` at commit
`96d0ca3c6b62f3530202535573941b1f6e50a83d`. The tracked record is
`release_records/2026-06-29-v1.0.0-living-book-96d0ca3c.json`. This historical
metadata does not override root `CITATION.cff`.

The historical snapshot is version `1.0.0`, tag `v1.0.0` at commit `96d0ca3c6b62f3530202535573941b1f6e50a83d`.

How to cite v1.0.0:

- Cite the public site: `https://corbensorenson.github.io/asi-stack-book/`.
- Cite the repository: `https://github.com/corbensorenson/asi-stack-book`.
- Include the version string `1.0.0`.
- Include tag `v1.0.0` and source commit `96d0ca3c6b62f3530202535573941b1f6e50a83d`.
- Do not cite a DOI for v1.0.0; no DOI or Zenodo archive has been issued.

ORCID metadata is not recorded because no ORCID was provided during this audit. DOI/Zenodo metadata is explicitly pending until a real archive exists.

## Reproduction Commands

Run the full local gate from the repository root:

```bash
python3 scripts/sync_scaffold.py
python3 scripts/sync_proof_manifest.py --check
python3 scripts/validate_release_reproducibility.py
python3 scripts/validate_publication.py
python3 scripts/validate_book.py
python3 scripts/validate_visual_coverage.py
python3 scripts/validate_schemas.py
python3 scripts/validate_protocol_examples.py
(cd lean && lake build)
quarto render --to html
python3 scripts/validate_live_human_view.py
node scripts/validate_live_human_view_browser.js --all-chapters --all-viewports
```

For the isolated PDF probe, use the documented UTF-8 locale:

```bash
LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8 python3 scripts/render_reader_formats.py --output build/reader_edition_pdf_probe_utf8 --formats pdf
```

## Non-Claims

This file does not claim that a DOI exists, that EPUB/DOCX/PDF/audio artifacts are approved, that local reader-format probes are release artifacts, that Lean proves broad system safety, or that any chapter core support state moved above `argument`.


## Candidate archive for the effect-reconciliation evaluation

Archive a public tested revision with the rendered book, exact Git source
commit, and independently inspectable inputs and outputs for the finding. The
evidence cutoff for the fresh-task comparison is the retained 2026-11-20
result. Include its protocol, execution plan and lock, task fixtures, runner,
clean-checkout reproduction command, and all paired outcomes. Preserve the
separate historical source-link replay and its competent Git comparator where
the book cites both results.

Use a version-specific record for citation. Verify the archive bytes and
manifest against the deployed commit before deposit. Record the issued DOI,
archive checksum, date, source commit and evidence cutoff together, and update
the live citation route after the DOI resolves. The identifier in
`CITATION.cff` should continue to cite the latest completed immutable archive
until the successor has been published and verified. [Zenodo deposit guide](https://help.zenodo.org/docs/deposit/create-new-upload/)
