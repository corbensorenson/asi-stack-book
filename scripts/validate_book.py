#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path
import re
import sys

from schema_validation import validate_value as validate_schema_value
from validate_source_evidence_audit import passage_reviewed

ROOT = Path(__file__).resolve().parents[1]

REGISTRY = ROOT / "validation" / "registry.json"


def registry_required_artifacts() -> list[str]:
    if not REGISTRY.exists():
        raise SystemExit(f"Missing declarative validation registry: {REGISTRY.relative_to(ROOT)}")
    value = json.loads(REGISTRY.read_text(encoding="utf-8"))
    artifacts = value.get("required_artifacts") if isinstance(value, dict) else None
    if not isinstance(artifacts, list) or not all(isinstance(path, str) and path for path in artifacts):
        raise SystemExit("validation/registry.json must contain a non-empty required_artifacts list")
    return artifacts


REQUIRED = registry_required_artifacts()

BAD_PHRASES = [
    "solves ASI",
    "guarantees safety",
    "proves alignment",
    "obviously safe",
    "replaces all existing methods",
]

STALE_GENERATED_PHRASES = [
    "Probe whether the chapter claim holds under the relevant",
    "Chapter is a v0.2 manuscript draft; v1.0 still needs source-note substantiation",
    "No Codex tests have been implemented or run for this chapter unless separately recorded",
    "| Test state | Planned only; no tests have been run",
    "Support or falsify this chapter's layer claim",
]

ALLOWED_SUPPORT_STATES = {
    "unsupported",
    "argument",
    "source-derived",
    "prototype-backed",
    "synthetic-test-backed",
    "empirical-test-backed",
    "external-literature-backed",
    "deprecated",
    "refuted",
}

ALLOWED_CLAIM_LABELS = {
    "Demonstrated",
    "Measured",
    "Mechanized",
    "Hypothesized",
    "Design rationale",
    "Speculative",
}


def fail(message: str) -> None:
    print(message)
    sys.exit(1)


def read_json(path: Path) -> object:
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def validate_structure_schema() -> None:
    structure = read_json(ROOT / "book_structure.json")
    schema = read_json(ROOT / "schemas" / "book_structure.schema.json")
    if not isinstance(schema, dict):
        fail("schemas/book_structure.schema.json must contain an object.")
    errors = validate_schema_value(structure, schema, "book_structure.json")
    if errors:
        print("book_structure.json does not match schemas/book_structure.schema.json:")
        for error in errors:
            print(f" - {error}")
        sys.exit(1)


def flatten_chapters(structure: dict) -> list[dict]:
    chapters = []
    for part in structure.get("parts", []):
        for chapter in part.get("chapters", []):
            chapters.append(chapter)
    return chapters


def validate_required_files() -> None:
    missing = [path for path in REQUIRED if not (ROOT / path).exists()]
    if missing:
        print("Missing required files:")
        for path in missing:
            print(f" - {path}")
        sys.exit(1)


def validate_inventory() -> set[str]:
    records = read_json(ROOT / "sources" / "source_inventory.json")
    if not isinstance(records, list):
        fail("sources/source_inventory.json must contain a list.")
    required_keys = {"id", "title", "priority", "layer", "chapter_targets", "url", "notes"}
    bad_records = []
    seen = set()
    duplicates = set()
    for index, record in enumerate(records):
        if not isinstance(record, dict) or not required_keys.issubset(record):
            bad_records.append(index)
            continue
        source_id = record["id"]
        if source_id in seen:
            duplicates.add(source_id)
        seen.add(source_id)
    if bad_records:
        fail(f"Source inventory records missing required keys: {bad_records}")
    if duplicates:
        fail(f"Duplicate source IDs: {sorted(duplicates)}")
    return seen


def validate_structure(source_ids: set[str]) -> list[dict]:
    structure = read_json(ROOT / "book_structure.json")
    if not isinstance(structure, dict):
        fail("book_structure.json must contain an object.")
    chapters = flatten_chapters(structure)
    if not chapters:
        fail("book_structure.json has no chapters.")

    ids = set()
    files = set()
    duplicate_ids = set()
    duplicate_files = set()
    unknown_sources = []
    missing_files = []

    for chapter in chapters:
        chapter_id = chapter.get("id")
        file_path = chapter.get("file")
        if not chapter_id or not file_path:
            fail(f"Chapter entry missing id or file: {chapter}")
        if chapter_id in ids:
            duplicate_ids.add(chapter_id)
        ids.add(chapter_id)
        if file_path in files:
            duplicate_files.add(file_path)
        files.add(file_path)
        if not (ROOT / file_path).exists():
            missing_files.append(file_path)
        claim_label = chapter.get("claim_label")
        if not isinstance(claim_label, str) or not claim_label.strip():
            fail(f"{chapter_id}: missing explicit claim_label in book_structure.json.")
        if claim_label not in ALLOWED_CLAIM_LABELS:
            fail(f"{chapter_id}: invalid claim_label {claim_label!r}.")
        evidence_level = chapter.get("evidence_level")
        if not isinstance(evidence_level, str) or not evidence_level.strip():
            fail(f"{chapter_id}: missing explicit evidence_level in book_structure.json.")
        if evidence_level not in ALLOWED_SUPPORT_STATES:
            fail(f"{chapter_id}: invalid evidence_level {evidence_level!r}.")
        for source_id in chapter.get("source_ids", []):
            if source_id not in source_ids:
                unknown_sources.append((chapter_id, source_id))
        chapter_source_ids = set(chapter.get("source_ids", []))
        for index, mapping in enumerate(chapter.get("claim_source_mappings", [])):
            if not isinstance(mapping, dict):
                fail(f"{chapter_id}: claim_source_mappings[{index}] must be an object.")
            mapping_source = mapping.get("source_id")
            if mapping_source not in chapter_source_ids:
                fail(f"{chapter_id}: claim_source_mappings[{index}] uses unassigned source {mapping_source!r}.")
            for field in ("mapped_support", "limits"):
                if not isinstance(mapping.get(field), str) or not mapping[field].strip():
                    fail(f"{chapter_id}: claim_source_mappings[{index}] missing non-empty {field}.")

    if duplicate_ids:
        fail(f"Duplicate chapter IDs in book_structure.json: {sorted(duplicate_ids)}")
    if duplicate_files:
        fail(f"Duplicate chapter files in book_structure.json: {sorted(duplicate_files)}")
    if missing_files:
        print("Chapter files listed in book_structure.json are missing:")
        for path in missing_files:
            print(f" - {path}")
        sys.exit(1)
    if unknown_sources:
        print("Unknown source IDs in book_structure.json:")
        for chapter_id, source_id in unknown_sources:
            print(f" - {chapter_id}: {source_id}")
        sys.exit(1)

    return chapters


_SMALL = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
_NUMBERS = {word: n for n, word in enumerate(_SMALL)}
for _tens, _name in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split(), 2):
    _NUMBERS[_name] = 10 * _tens
    _NUMBERS.update({_name + "-" + _SMALL[i]: 10 * _tens + i for i in range(1, 10)})
_NUMBER = r"(?:\d+|" + "|".join(_NUMBERS) + r")"
_ASSIGNMENTS = re.compile(
    rf"\b(?:(?P<all>all|every) )?(?:(?P<count>{_NUMBER}) )?assigned (?:source(?: notes?)?s?|records?)\b"
    rf"|\ball assignments (?:have|are) (?:\w+ )?mapped\b|\ball assignments have (?:reviewed )?mappings\b"
    rf"|\b(?:map|cover) the assigned sources\b"
    rf"|\b(?:primary source records|source mapping review) *\| *(?:(?P<mapped>\d+)/)?(?P<table>\d+) assign(?:ed|ments)\b"
)


def coverage_errors(chapter: dict, text: str) -> list[str]:
    """Screen present-tense totals and universal coverage, including front matter.

    Historical subsets and claims about one named source still need editorial review.
    """
    assignments = set(chapter.get("source_ids", []))
    mapped = {m["source_id"]: m for m in chapter.get("claim_source_mappings", [])
              if m.get("source_id") in assignments}
    reviewed = sum(passage_reviewed(row) for row in mapped.values())
    errors = []
    for number, line in enumerate(text.splitlines(), 1):
        for sentence in re.split(r"(?<=[.!?])\s+", " ".join(line.lower().split())):
            for match in _ASSIGNMENTS.finditer(sentence):
                raw = match["count"] or match["table"]
                total = int(raw) if raw and raw.isdigit() else _NUMBERS.get(raw)
                if re.search(r"\b(?:original|earlier|initial|previous|any|not a fresh review of) $",
                             sentence[:match.start()]):
                    continue
                if match["mapped"] and int(match["mapped"]) != len(mapped):
                    errors.append(f"line {number}: current list has {len(mapped)} mappings")
                if total is not None and total != len(assignments):
                    errors.append(f"line {number}: {total} assigned, current list has {len(assignments)}")
                universal = match["all"] or match[0].startswith(("all assignments", "map the", "cover the"))
                if universal and re.search(r"\b(?:map(?:s|ped|pings?)?|cover|have passage reviews)\b", sentence):
                    if len(mapped) != len(assignments):
                        errors.append(f"line {number}: {len(assignments) - len(mapped)} assignments lack mappings")
                    elif re.search(r"passage[- ]reviewed mappings|reviewed mappings|have passage reviews", sentence) and reviewed != len(mapped):
                        errors.append(f"line {number}: {len(mapped) - reviewed} mappings lack passage reviews")
    return errors


def validate_chapter_frontmatter(chapters: list[dict]) -> None:
    from chapter_freshness import duplicate_dates
    stale = []
    coverage = []
    for chapter in chapters:
        path = ROOT / chapter["file"]
        text = path.read_text(encoding="utf-8", errors="ignore")
        coverage.extend(f"{chapter['file']}: {error}" for error in coverage_errors(chapter, text))
        coverage.extend(f"{chapter['file']}: {error}" for error in duplicate_dates(text))
        if 'last_updated: "YYYY-MM-DD"' in text:
            stale.append(path.relative_to(ROOT))
        if f'chapter_id: "{chapter["id"]}"' not in text:
            stale.append(path.relative_to(ROOT))
        if "Source loading state" not in text:
            stale.append(path.relative_to(ROOT))
    if coverage:
        fail("Check current source coverage against book_structure.json:\n" + "\n".join(coverage))
    if stale:
        print("Chapter files need dynamic scaffold status updates:")
        for path in sorted(set(stale)):
            print(f" - {path}")
        sys.exit(1)


def validate_quarto_generated() -> None:
    text = (ROOT / "_quarto.yml").read_text(encoding="utf-8", errors="ignore")
    if "generated by scripts/sync_scaffold.py" not in text:
        fail("_quarto.yml should be generated by scripts/sync_scaffold.py.")
    if "\nlang: en-US\n" not in text:
        fail("_quarto.yml must declare `lang: en-US` so EPUB/PDF metadata does not inherit the shell locale.")


def validate_overclaims() -> None:
    violations = []
    targets = list((ROOT / "chapters").glob("*.qmd")) + list((ROOT / "appendices").glob("*.qmd"))
    for path in targets:
        text = path.read_text(encoding="utf-8", errors="ignore").lower()
        for phrase in BAD_PHRASES:
            if phrase.lower() in text:
                violations.append((path.relative_to(ROOT), phrase))
    if violations:
        print("Potential overclaim phrases found:")
        for path, phrase in violations:
            print(f" - {path}: {phrase}")
        sys.exit(2)


def validate_stale_generated_language() -> None:
    violations = []
    targets = (
        list((ROOT / "chapters").glob("*.qmd"))
        + [
            ROOT / "scripts" / "draft_v02_from_manifest.py",
            ROOT / "scripts" / "sync_scaffold.py",
        ]
    )
    for path in targets:
        text = path.read_text(encoding="utf-8", errors="ignore")
        for phrase in STALE_GENERATED_PHRASES:
            if phrase in text:
                violations.append((path.relative_to(ROOT), phrase))
    if violations:
        print("Stale generated manuscript language found:")
        for path, phrase in violations:
            print(f" - {path}: {phrase}")
        sys.exit(2)


def validate_claim_states() -> None:
    text = (ROOT / "appendices" / "C_claim_evidence_matrix.qmd").read_text(encoding="utf-8", errors="ignore")
    missing = [state for state in ALLOWED_SUPPORT_STATES if state not in text]
    if missing:
        fail(f"Claim/evidence matrix is missing support-state definitions: {sorted(missing)}")
    missing_labels = [label for label in ALLOWED_CLAIM_LABELS if label not in text]
    if missing_labels:
        fail(f"Claim/evidence matrix is missing claim-label definitions: {sorted(missing_labels)}")


def validate_structure_proof_statuses(chapters: list[dict]) -> None:
    manifest = read_json(ROOT / "proofs" / "proof_manifest.json")
    if not isinstance(manifest, dict) or not isinstance(manifest.get("records"), list):
        fail("proofs/proof_manifest.json must contain a records list.")

    manifest_records = {
        record.get("tag"): record
        for record in manifest["records"]
        if isinstance(record, dict) and isinstance(record.get("tag"), str)
    }
    errors: list[str] = []
    for chapter in chapters:
        chapter_id = chapter.get("id", "<missing>")
        for target in chapter.get("proof_targets", []):
            if not isinstance(target, dict):
                errors.append(f"{chapter_id}: proof_targets entry must be an object.")
                continue
            tag = target.get("tag")
            if not isinstance(tag, str) or not tag:
                errors.append(f"{chapter_id}: proof target missing tag.")
                continue
            manifest_record = manifest_records.get(tag)
            if manifest_record is None:
                errors.append(f"{chapter_id}: proof target {tag!r} missing from proofs/proof_manifest.json.")
                continue
            if manifest_record.get("chapter_id") != chapter_id:
                errors.append(
                    f"{chapter_id}: proof target {tag!r} manifest chapter is "
                    f"{manifest_record.get('chapter_id')!r}."
                )
            if manifest_record.get("status") != target.get("status"):
                errors.append(
                    f"{chapter_id}: proof target {tag!r} status "
                    f"{target.get('status')!r} does not match manifest "
                    f"{manifest_record.get('status')!r}."
                )

    if errors:
        print("book_structure.json proof targets disagree with proofs/proof_manifest.json:")
        for error in errors:
            print(f" - {error}")
        sys.exit(1)


def validate_proof_manifest() -> None:
    # The base gate already has a runner budget. Reuse the same read-only
    # comparison as the CLI without launching an unsupervised second Python.
    from sync_proof_manifest import sync_manifest
    sync_manifest(check=True)


def main() -> None:
    validate_required_files()
    validate_structure_schema()
    source_ids = validate_inventory()
    chapters = validate_structure(source_ids)
    validate_quarto_generated()
    validate_chapter_frontmatter(chapters)
    validate_overclaims()
    validate_stale_generated_language()
    validate_claim_states()
    validate_proof_manifest()
    validate_structure_proof_statuses(chapters)
    print("Book base validation passed.")


if __name__ == "__main__":
    from admission_guard import canonical_access
    try:
        with canonical_access(ROOT):
            main()
    except (OSError, ValueError) as error:
        raise SystemExit(f"Book base validation refused: {error}")
