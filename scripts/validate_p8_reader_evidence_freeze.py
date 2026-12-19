#!/usr/bin/env python3
"""Reject stale, inflated, or artifact-divergent P8 reader freeze claims."""

from __future__ import annotations

import copy
from dataclasses import dataclass
import hashlib
import json
import sys
import zipfile
from pathlib import Path

from jsonschema import Draft202012Validator
from pypdf import PdfReader

from admission_guard import ordinary


ROOT = Path(__file__).resolve().parents[1]
EDITION = Path("editions/reader_manuscript/v2_2")
TERMINAL = Path("release_records/2026-07-16-post-v2-3-p8-evidence-freeze-ready-not-published.json")
# The terminal record at 882b2a82c8e7af3c90265dd1ff23ecbfacf4b0db binds all four manifests.
TERMINAL_SHA256 = "0d2b3e9949f40d03f7133a3f85cdbb0dbd453e679e8fc2c62287c329a1a830ce"
SCHEMA_PATH = ROOT / "schemas/p8_reader_evidence_freeze.schema.json"


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def tree_digest(records: list[dict]) -> str:
    payload = "".join(f"{r['sha256']}  {r['path']}\n" for r in records)
    return hashlib.sha256(payload.encode()).hexdigest()


def retained_records(root: Path) -> dict:
    """Check the trust anchor before following any file reference."""
    def checked(path: Path, expected: str) -> dict:
        ordinary(path)
        if not path.is_file() or path.stat().st_size > 1024 * 1024:
            raise ValueError(f"missing or oversized P8 record: {path}")
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError(f"changed P8 record: {path}")
        return json.loads(raw)

    terminal = checked(root / TERMINAL, TERMINAL_SHA256)
    return {key: checked(root / terminal[key]["path"], terminal[key]["sha256"])
            for key in ("manifest", "evidence_freeze", "format_review_matrix", "release_disposition")}


@dataclass(frozen=True)
class Observations:
    files: dict[Path, tuple[int, str]]
    chapters: int
    matrix: dict
    release: dict
    schema: Draft202012Validator


def inventory(root: Path) -> dict[Path, tuple]:
    """Detect later edits and refuse links, including a linked optional archive."""
    ordinary(root / EDITION)
    result = {}
    for path in (root / EDITION).rglob("*"):
        if path.is_symlink() or not (path.is_file() or path.is_dir()):
            raise ValueError(f"unexpected P8 filesystem object: {path}")
        if path.is_file():
            info = path.stat()
            result[path.relative_to(root)] = (info.st_dev, info.st_ino, info.st_size,
                                              info.st_mtime_ns, info.st_ctime_ns)
    return result


def observe(root: Path, records: dict, before: dict) -> Observations:
    freeze = records["evidence_freeze"]
    source = Path(freeze["source"]["path"])
    paths = {source / row["path"] for row in freeze["source"]["files"]}
    paths.update(Path(row["path"]) for key in ("artifacts", "evidence_reports") for row in freeze[key].values())
    known = paths | {EDITION / f"{key}.json" for key in records}
    extras = sorted(p for p in before if p not in known and p.name != ".DS_Store")
    if extras:
        raise ValueError(f"unrecorded file in P8 edition: {extras[0]}")
    files = {name: (before[name][2], digest(root / name)) for name in paths if name in before}
    for kind in ("epub", "pdf"):
        item = freeze["artifacts"][kind]
        name = Path(item["path"])
        # Never feed an unverified local substitute to a format parser.
        if files.get(name) != (item["bytes"], item["sha256"]):
            raise ValueError(f"{kind} artifact missing or digest-divergent")
        if kind == "epub":
            with zipfile.ZipFile(root / name) as zf:
                if zf.testzip() is not None or not zf.namelist() or zf.namelist()[0] != "mimetype":
                    raise ValueError("EPUB container integrity/mimetype contract failed")
        elif len(PdfReader(str(root / name)).pages) != 912:
            raise ValueError("PDF artifact does not parse as 912 pages")
    chapters = sum(p.parent == source / "chapters" and p.suffix == ".qmd" for p in before)
    return Observations(files, chapters, records["format_review_matrix"], records["release_disposition"],
                        Draft202012Validator(load(SCHEMA_PATH)))


def semantic_errors(freeze: dict, observed: Observations) -> list[str]:
    errors: list[str] = []
    for error in sorted(observed.schema.iter_errors(freeze), key=lambda e: list(e.path)):
        errors.append(f"schema:{'.'.join(map(str, error.path))}: {error.message}")

    source_root = Path(freeze.get("source", {}).get("path", "missing"))
    records = freeze.get("source", {}).get("files", [])
    if len(records) != freeze.get("source", {}).get("file_count"):
        errors.append("source file_count does not equal the digest record count")
    seen = set()
    for record in records:
        rel = record.get("path", "")
        if rel in seen:
            errors.append(f"duplicate source record: {rel}")
        seen.add(rel)
        path = source_root / rel
        if path not in observed.files:
            errors.append(f"missing frozen source: {rel}")
            continue
        if observed.files[path] != (record.get("bytes"), record.get("sha256")):
            errors.append(f"frozen source digest mismatch: {rel}")
    if records and tree_digest(records) != freeze.get("source", {}).get("tree_sha256"):
        errors.append("source tree digest mismatch")
    if observed.chapters != 55:
        errors.append(f"frozen chapter count must be 55; found {observed.chapters}")

    expected_local_only_html = {
        "path": "editions/reader_manuscript/v2_2/artifacts/asi-stack-reader-v2.2-html.zip",
        "bytes": 4803154,
        "sha256": "7ceedcbec7363e1c1ebc2d62b081e192cb066fbad7cd8dc30c723969e2886821",
    }
    for name, record in freeze.get("artifacts", {}).items():
        path = Path(record.get("path", "missing"))
        if name == "html" and record != expected_local_only_html:
            errors.append("html artifact frozen identity drift")
        if path not in observed.files:
            # The historical HTML ZIP is intentionally ignored. Its exact
            # committed freeze identity remains binding in clean clones; when
            # locally present it is rehashed by the branch below. Current HTML
            # is independently rendered and browser-tested later in CI.
            if name != "html":
                errors.append(f"missing {name} artifact")
        elif observed.files[path] != (record.get("bytes"), record.get("sha256")):
            errors.append(f"{name} artifact digest mismatch")
    for name, record in freeze.get("evidence_reports", {}).items():
        path = Path(record.get("path", "missing"))
        if path not in observed.files or observed.files[path][1] != record.get("sha256"):
            errors.append(f"{name} evidence report missing or digest-divergent")

    matrix = observed.matrix
    release = observed.release
    fmts = matrix.get("formats", {})
    expected_states = {
        "html": "approved_exact_local_artifact_not_published",
        "epub": "bounded_local_application_inspection_not_release_approved",
        "docx": "built_and_fully_raster_inspected_with_layout_residual_not_release_approved",
        "pdf": "built_but_layout_failed_not_release_approved",
    }
    for name, state in expected_states.items():
        if fmts.get(name, {}).get("state") != state:
            errors.append(f"{name} disposition must remain {state}")

    html = fmts.get("html", {}).get("inspection", {})
    exact_html = {
        "html_pages": 60,
        "chapter_entry_pages": 55,
        "browser_page_view_pairs": 120,
        "browser_failures": 0,
        "accessibility_tree_page_view_pairs": 120,
        "accessibility_tree_failures": 0,
        "keyboard_page_view_pairs": 120,
        "keyboard_trap_candidates": 0,
        "wcag_preparation_page_view_pairs": 120,
        "contrast_failure_samples": 0,
    }
    for key, value in exact_html.items():
        if html.get(key) != value:
            errors.append(f"HTML {key} must be {value}; found {html.get(key)}")
    if float(html.get("minimum_contrast_ratio", 0)) < 4.5:
        errors.append("HTML minimum contrast ratio fell below 4.5")

    epub = fmts.get("epub", {})
    if epub.get("structural_inspection", {}).get("xhtml_entry_count") != 63:
        errors.append("EPUB XHTML entry count must be 63")
    docx = fmts.get("docx", {})
    if docx.get("structural_inspection", {}).get("media_entry_count") != 81:
        errors.append("DOCX media entry count must be 81")
    dr = docx.get("raster_inspection", {})
    if dr.get("pages") != 726 or dr.get("blank_pages") != [] or dr.get("outer_edge_ink_pages") != [] or dr.get("low_ink_pages") != [6]:
        errors.append("DOCX raster evidence changed or residual was suppressed")
    if "Page 6" not in docx.get("residual", ""):
        errors.append("DOCX page-6 layout residual is missing")

    pdf = fmts.get("pdf", {})
    pr = pdf.get("raster_inspection", {})
    if pdf.get("structural_inspection", {}).get("pages") != 912 or pdf.get("structural_inspection", {}).get("tagged_pdf") is not False:
        errors.append("PDF must remain 912-page and explicitly untagged")
    if pr.get("blank_pages") != [47, 697] or len(pr.get("outer_edge_ink_pages", [])) != 72:
        errors.append("PDF raster failures changed or were suppressed")
    confirmed = " ".join(pr.get("confirmed_layout_failures", []))
    if "Page 48" not in confirmed or "Page 50" not in confirmed:
        errors.append("PDF confirmed page-48/page-50 layout failures are missing")
    if release.get("decision") != "evidence_freeze_ready_not_published_multiformat_release_not_approved":
        errors.append("release decision was inflated")
    if release.get("rights", {}).get("public_license_grant") is not False:
        errors.append("freeze must not invent a public license grant")
    for key in ("living_book_public_release", "public_reader_release", "doi_archive", "deployment", "push_tag_commit"):
        if any(word in str(release.get(key, "")) for word in ("published", "deployed", "approved", "completed")) and key != "public_reader_release":
            errors.append(f"unauthorized external state claimed in {key}")
    if release.get("public_reader_release") != "not_approved_not_published":
        errors.append("public reader release must remain not approved/not published")
    if freeze.get("support_state_effect") != "none" or matrix.get("support_state_effect") != "none" or release.get("support_state_effect") != "none":
        errors.append("reader work cannot change claim support state")
    return errors


def mutation_rejections(freeze: dict, observed: Observations) -> tuple[int, list[str]]:
    mutations = []
    def add(label, fn):
        candidate = copy.deepcopy(freeze); fn(candidate); mutations.append((label, candidate))
    add("chapter_count_inflated", lambda d: d["source"].__setitem__("chapter_count", 56))
    add("html_page_count_stale", lambda d: d["html_site"].__setitem__("html_page_count", 59))
    add("source_tree_digest_changed", lambda d: d["source"].__setitem__("tree_sha256", "0" * 64))
    add("epub_digest_changed", lambda d: d["artifacts"]["epub"].__setitem__("sha256", "0" * 64))
    add("support_inflated", lambda d: d.__setitem__("support_state_effect", "promotion"))
    add("status_published", lambda d: d.__setitem__("status", "published"))
    add("report_digest_changed", lambda d: d["evidence_reports"]["html_browser"].__setitem__("sha256", "f" * 64))
    rejected, escaped = 0, []
    for label, candidate in mutations:
        if semantic_errors(candidate, observed):
            rejected += 1
        else:
            escaped.append(label)
    return rejected, escaped


def verify(root: Path) -> list[str]:
    before = inventory(root)
    records = retained_records(root)
    freeze = records["evidence_freeze"]
    observed = observe(root, records, before)
    errors = semantic_errors(freeze, observed)
    if errors:
        return errors
    rejected, escaped = mutation_rejections(freeze, observed)
    if rejected != 7:
        errors.append(f"mutation rejection count must be 7; found {rejected}; escaped={escaped}")
    if before != inventory(root) or records != retained_records(root):
        errors.append("P8 inputs changed during validation")
    return errors


def main() -> int:
    try:
        errors = verify(ROOT)
    except (ValueError, OSError, zipfile.BadZipFile) as error:
        errors = [str(error)]
    if errors:
        print("P8 reader evidence-freeze validation failed:", file=sys.stderr)
        for error in errors:
            print(f" - {error}", file=sys.stderr)
        return 1
    print("P8 reader evidence freeze passed: 55 chapters, 60 HTML pages, four digest-bound formats, 7/7 mutations rejected; only HTML is locally approved and nothing was published.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
