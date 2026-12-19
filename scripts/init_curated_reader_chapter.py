#!/usr/bin/env python3
"""Initialize a curated reader-manuscript chapter record.

This tool prepares the future parallel human-reader source path without making
the curated manuscript an evidence authority. By default it prints the record it
would add. Use --write only after review decides that reader overlays are too
small for the intended prose edit.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import re
from typing import Any

from admission_guard import canonical_access
from build_reader_edition import source_snapshot
from generated_directory import RECEIPT, VERSION
from projection_files import file_identity, install_file_set
from repository_custody import historical_files, offline_git_environment
from source_refresh import check_stages
from validate_reader_manuscript_manifest import validate_chapter_records, validate_curation_contract


ROOT = Path(__file__).resolve().parents[1]
STRUCTURE = ROOT / "book_structure.json"
MANIFEST = ROOT / "editions" / "reader_manuscript" / "v1_0" / "manifest.json"
CURATED_DIR = ROOT / "editions" / "reader_manuscript" / "v1_0" / "chapters"
GENERATED_DIR = ROOT / "build" / "reader_edition"

DEFAULT_CURATION_SCOPE = ["pacing", "section flow", "sentence-level voice"]
DEFAULT_RELEASE_BLOCKERS = [
    "reader_release_record_not_created",
    "format_artifact_not_reviewed",
    "curated_reconciliation_not_approved",
]
DEFAULT_MEANING_CHECKS = [
    "support-state boundary preserved in reader prose",
    "source boundary preserved or reconciled back to the live chapter",
    "proof/test status preserved without adding unrun results",
    "implementation horizon preserved without implying current implementation",
    "release blocker status preserved until an edition release record clears it",
]
DEFAULT_VOICE_PASS_SLOT_ID = "opening-origin"


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def flatten_chapters(structure: dict[str, Any]) -> dict[str, dict[str, Any]]:
    chapters: dict[str, dict[str, Any]] = {}
    for part in structure.get("parts", []):
        if not isinstance(part, dict):
            continue
        for chapter in part.get("chapters", []):
            if isinstance(chapter, dict) and isinstance(chapter.get("id"), str):
                if chapter["id"] in chapters:
                    raise ValueError(f"duplicate live chapter: {chapter['id']}")
                chapters[chapter["id"]] = chapter
    return chapters


def git_head() -> str:
    revision = subprocess.check_output(
        ["git", "rev-parse", "--verify", "HEAD"], cwd=ROOT, text=True,
        env=offline_git_environment(), timeout=30,
    ).strip()
    if not re.fullmatch("[a-f0-9]{40}", revision):
        raise ValueError("missing live chapter revision")
    return revision


def relative(path: Path) -> str:
    return str(path.relative_to(ROOT))


def generated_chapter_path(chapter: dict[str, Any]) -> Path:
    live_file = Path(str(chapter.get("file", "")))
    return GENERATED_DIR / live_file


def curated_chapter_path(chapter: dict[str, Any]) -> Path:
    live_file = Path(str(chapter.get("file", "")))
    return CURATED_DIR / live_file.name


def starter_text(chapter: dict[str, Any], generated_path: Path, head: str) -> str:
    baseline = generated_path.read_text(encoding="utf-8")
    marker = (
        "<!--\n"
        "Curated reader manuscript draft.\n"
        f"chapter_id: {chapter['id']}\n"
        f"generated_baseline_ref: {relative(generated_path)}\n"
        f"live_source_ref: {chapter['file']}@{head}\n"
        "This file is a reader-prose derivative only. Preserve claim meaning,\n"
        "support-state boundaries, source boundaries, proof/test status,\n"
        "implementation horizons, and release blockers.\n"
        "-->\n\n"
    )
    return marker + baseline


def default_voice_pass_slot_id(manifest: dict[str, Any]) -> str:
    handoff = manifest.get("reader_handoff_contract")
    if not isinstance(handoff, dict):
        return DEFAULT_VOICE_PASS_SLOT_ID
    slots = handoff.get("corben_voice_pass_slots")
    if not isinstance(slots, list):
        return DEFAULT_VOICE_PASS_SLOT_ID
    for slot in slots:
        if isinstance(slot, dict) and isinstance(slot.get("slot_id"), str) and slot["slot_id"].strip():
            return slot["slot_id"]
    return DEFAULT_VOICE_PASS_SLOT_ID


def build_record(
    chapter: dict[str, Any],
    generated_path: Path,
    curated_path: Path,
    head: str,
    manifest: dict[str, Any],
) -> dict[str, Any]:
    chapter_id = str(chapter["id"])
    title = str(chapter["title"])
    return {
        "chapter_id": chapter_id,
        "title": title,
        "file": relative(curated_path),
        "reconciliation_status": "drafting",
        "generated_baseline_ref": relative(generated_path),
        "live_source_ref": f"{chapter['file']}@{head}",
        "claim_boundary_ref": f"appendices/C_claim_evidence_matrix.qmd#{chapter_id}.core",
        "implementation_horizon_ref": f"appendices/K_implementation_horizons.qmd#{chapter_id}",
        "curation_scope": DEFAULT_CURATION_SCOPE,
        "reader_stakes": (
            f"Readers need to understand why {title} matters to the ASI Stack before the "
            "curated prose can become release-candidate human reading."
        ),
        "reader_payoff": (
            f"The reader should leave {title} with a clear boundary, an implementation horizon, "
            "and the evidence limits that keep the idea honest."
        ),
        "voice_pass_slot_ids": [default_voice_pass_slot_id(manifest)],
        "divergence_summary": (
            "Curated reader source initialized from the generated reader baseline "
            "for future prose editing; no meaning divergence has been approved yet."
        ),
        "meaning_preservation_checks": DEFAULT_MEANING_CHECKS,
        "release_blockers": DEFAULT_RELEASE_BLOCKERS,
        "canonical_change_required": False,
        "canonical_change_ref": "",
        "review_notes": "Initialized for future curated-reader drafting; not release-reviewed.",
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Create a starter curated reader chapter file and manifest record. "
            "Defaults to dry-run output."
        )
    )
    parser.add_argument("--chapter-id", required=True, help="Manifest chapter ID to initialize.")
    parser.add_argument(
        "--write",
        action="store_true",
        help="Write the starter file and update the curated reader manifest.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Allow an exact starter to be reused or a missing half restored. Preserve edits.",
    )
    return parser.parse_args()


LIMIT = 16 * 1024 * 1024


def checked_baseline(chapter: dict, head: str) -> Path:
    name = chapter["file"]
    path = generated_chapter_path(chapter)
    receipt = GENERATED_DIR / RECEIPT
    if not file_identity(receipt, LIMIT) or not (identity := file_identity(path, LIMIT)):
        raise ValueError("missing generated baseline or receipt. Run scripts/build_reader_edition.py")
    saved = load_json(receipt)
    inputs = source_snapshot("reader_release")
    matches = [row for row in saved["files"] if row["path"] == name]
    if (saved["schema_version"] != VERSION or saved["family"] != "reader_edition"
            or saved["input_sha256"] != inputs or len(matches) != 1
            or matches[0]["sha256"] != identity[-1] or matches[0]["size"] != path.stat().st_size):
        raise ValueError("stale or edited Reader baseline, preserve it and inspect the source changes")
    if historical_files(head, [name], root=ROOT)[name] != (ROOT / name).read_bytes():
        raise ValueError("the live chapter differs from its Git reference")
    return path


def initialize(chapter_id: str, *, write: bool, force: bool) -> None:
    if not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", chapter_id):
        raise ValueError("invalid chapter ID")
    with canonical_access(ROOT, write=write):
        stage = check_stages(ROOT, "curated-starter", "reader-review")
        manifest_id = file_identity(MANIFEST, LIMIT)
        manifest = load_json(MANIFEST)
        if (manifest.get("edition_scope") != "active_reader_draft"
                or manifest.get("historical_spine_snapshot") is not None
                or manifest.get("status") not in ("not_graduated", "drafting")):
            raise ValueError("preserve the recorded Reader edition. Initialization requires an active draft")
        structure_id = file_identity(STRUCTURE, LIMIT)
        chapters = flatten_chapters(load_json(STRUCTURE))
        chapter = chapters.get(chapter_id)
        if not chapter or chapter.get("file") != f"chapters/{chapter_id}.qmd":
            raise ValueError(f"unknown chapter or noncanonical source path: {chapter_id}")
        head = git_head()
        baseline = checked_baseline(chapter, head)
        target = curated_chapter_path(chapter)
        prior = file_identity(target, LIMIT)
        entry = build_record(chapter, baseline, target, head, manifest)
        text = starter_text(chapter, baseline, head)
        records = manifest["chapter_records"]
        if not isinstance(records, list):
            raise ValueError("expected a list of chapter records")
        previous = [row for row in records if row["chapter_id"] == chapter_id or row["file"] == relative(target)]
        if (previous and previous != [entry]) or (prior and target.read_bytes() != text.encode()):
            raise ValueError("preserve the existing Reader review or authored chapter")
        if (previous or prior) and not force:
            raise ValueError("starter already exists. Use --force only for an exact retry")
        if not previous:
            records.append(entry)
        manifest["status"] = "drafting"
        errors = []
        contract_path = MANIFEST.with_name("curation_contract.json")
        if manifest["curation_contract"].get("path") != relative(contract_path):
            raise ValueError("unexpected Reader curation contract")
        contract_id = file_identity(contract_path, LIMIT)
        contract = validate_curation_contract(manifest, errors)
        if not contract or not contract_id:
            raise ValueError("missing Reader curation contract")
        slots = {row["slot_id"] for row in manifest["reader_handoff_contract"]["corben_voice_pass_slots"]}
        validate_chapter_records(manifest, chapters, contract, slots, errors,
                                 proposed={relative(target): text})
        if errors:
            raise ValueError("\n".join(errors[:8]))
        if not write:
            print(json.dumps(entry, indent=2, ensure_ascii=False))
            print("Dry run only. Both files are unchanged.")
            return

        outputs = {target: text, MANIFEST: json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"}

        def verify():
            if (git_head() != head or file_identity(STRUCTURE, LIMIT) != structure_id
                    or file_identity(contract_path, LIMIT) != contract_id
                    or starter_text(chapter, checked_baseline(chapter, head), head) != text):
                raise ValueError("Reader inputs changed before installation")
            return outputs

        install_file_set(ROOT, stage, MANIFEST, outputs, verify,
                         expected={target: prior, MANIFEST: manifest_id})
        print(f"Verified draft starter and record for {chapter_id}. Reconciliation remains pending.")


def main() -> None:
    args = parse_args()
    try:
        initialize(args.chapter_id, write=args.write, force=args.force)
    except (OSError, ValueError, RuntimeError, KeyError, TypeError, subprocess.SubprocessError) as error:
        raise SystemExit(f"Reader chapter initialization refused: {error}") from error


if __name__ == "__main__":
    main()
