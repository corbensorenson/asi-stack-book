#!/usr/bin/env python3
"""Validate the exact v2.0 curated-reader HTML archive and inspection packet."""

from __future__ import annotations

import copy
import hashlib
import json
import posixpath
import stat
import zipfile
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit

from bs4 import BeautifulSoup


ROOT = Path(__file__).resolve().parents[1]
EDITION = ROOT / "editions/reader_manuscript/v2_0"
SITE = ROOT / "build/curated_reader_v2_0/_reader_site"
MANIFEST = EDITION / "manifest.json"
ARTIFACT = EDITION / "html_artifact_manifest.json"
BROWSER = EDITION / "html_browser_report.json"
ACCESSIBILITY = EDITION / "html_accessibility_tree_report.json"
KEYBOARD = EDITION / "html_keyboard_report.json"
WCAG = EDITION / "html_wcag_report.json"
REPORT = EDITION / "html_release_inspection.json"
ARCHIVE = EDITION / "artifacts/asi-stack-curated-reader-v2.0-html.zip"
MAX_BYTES = 64 * 1024 * 1024
EXPECTED_PAGES = 59
EXPECTED_CHAPTERS = 54
EXPECTED_PAIRS = 118


def load(path: Path) -> dict:
    return json.loads(path.read_text())


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def archive_members(zipped: zipfile.ZipFile) -> dict[str, bytes]:
    """Read the frozen site without extracting ZIP members into a checkout."""
    entries = zipped.infolist()
    if len(entries) > 1024 or sum(info.file_size for info in entries) > MAX_BYTES:
        raise ValueError("Reader archive exceeds the member or byte budget")
    members = {}
    for info in entries:
        name = info.filename
        path = PurePosixPath(name)
        if (not path.parts or path.is_absolute() or ".." in path.parts or path.as_posix() != name
                or "\\" in name or info.orig_filename != name or name in members
                or stat.S_IFMT(info.external_attr >> 16) not in (0, stat.S_IFREG)):
            raise ValueError(f"unsafe or duplicate Reader archive member: {name!r}")
        members[name] = zipped.read(info)
    return members


def check_site(members: dict[str, bytes], expected_digest: str, site: Path) -> list[str]:
    digest = hashlib.sha256()
    errors = []
    for name in sorted(members, key=PurePosixPath):
        digest.update(name.encode() + b"\0" + members[name] + b"\0")
    if digest.hexdigest() != expected_digest:
        errors.append("archive-replayed site-tree digest drift")
    if sum(name.endswith(".html") for name in members) != EXPECTED_PAGES:
        errors.append("archive HTML page count drift")
    if any(path.is_symlink() for path in (site, *site.parents)):
        errors.append("local site traverses a link")
    elif site.exists():
        seen = set()
        for path in site.rglob("*"):
            if path.is_symlink() or not (path.is_file() or path.is_dir()):
                errors.append("local site contains linked or special files")
                break
            if path.is_file():
                name = path.relative_to(site).as_posix()
                if (name not in members or path.stat().st_size != len(members[name])
                        or path.read_bytes() != members[name]):
                    errors.append("archive bytes differ from inspected local site")
                    break
                seen.add(name)
        if seen != set(members):
            errors.append("archive member set differs from inspected local site")
    return errors


def validate_reports(manifest: dict, artifact: dict, browser: dict, access: dict, keyboard: dict, wcag: dict) -> list[str]:
    errors: list[str] = []
    if manifest.get("selected_initial_format") != "canonical_curated_html":
        errors.append("canonical curated HTML is not the prospectively selected format")
    if len(manifest.get("chapter_records", [])) != EXPECTED_CHAPTERS:
        errors.append("source manifest does not contain 54 chapter records")
    if manifest.get("support_state_effect") != "none":
        errors.append("source manifest launders support movement")
    expected_artifact = {
        "edition_id": "asi-stack-curated-reader-v2.0",
        "format": "canonical_curated_html",
        "html_page_count": EXPECTED_PAGES,
        "chapter_entry_point_count": EXPECTED_CHAPTERS,
        "support_state_effect": "none",
    }
    for key, expected in expected_artifact.items():
        if artifact.get(key) != expected:
            errors.append(f"artifact {key} must be {expected!r}; found {artifact.get(key)!r}")

    if browser.get("status") != "passed" or browser.get("page_count") != EXPECTED_PAGES:
        errors.append("browser report does not pass the 59-page artifact")
    if browser.get("expected_page_count") != EXPECTED_PAGES or browser.get("page_view_pairs") != EXPECTED_PAIRS:
        errors.append("browser report denominator drift")
    if browser.get("failures"):
        errors.append("browser report contains failed page views")
    browser_rows = browser.get("results", [])
    if len(browser_rows) != EXPECTED_PAIRS or any(row.get("status") != "passed" for row in browser_rows):
        errors.append("browser result rows are incomplete or failed")
    if any(int(row.get("horizontal_overflow_px", 0)) > 0 for row in browser_rows):
        errors.append("browser report contains horizontal reflow overflow")

    access_summary = access.get("summary", {})
    if access.get("status") != "passed_accessibility_tree_release_preparation_probe":
        errors.append("accessibility-tree report is not passing")
    for key, expected in {
        "pages_checked": EXPECTED_PAGES,
        "expected_pages": EXPECTED_PAGES,
        "page_view_pairs": EXPECTED_PAIRS,
        "failed_page_view_pairs": 0,
        "lang_en_us_pairs": EXPECTED_PAIRS,
        "titled_pairs": EXPECTED_PAIRS,
        "one_h1_pairs": EXPECTED_PAIRS,
        "main_landmark_pairs": EXPECTED_PAIRS,
        "navigation_landmark_pairs": EXPECTED_PAIRS,
        "skip_link_pairs": EXPECTED_PAIRS,
        "focus_visible_rule_pairs": EXPECTED_PAIRS,
        "accessibility_tree_pairs": EXPECTED_PAIRS,
        "unnamed_interactive_elements": 0,
        "image_alt_failures": 0,
        "table_header_failures": 0,
        "duplicate_id_page_views": 0,
        "live_marker_leak_pairs": 0,
        "raw_core_claim_marker_leak_pairs": 0,
    }.items():
        if access_summary.get(key) != expected:
            errors.append(f"accessibility summary {key} must be {expected}; found {access_summary.get(key)}")

    keyboard_summary = keyboard.get("summary", {})
    if keyboard.get("status") != "passed_automated_keyboard_traversal_review":
        errors.append("keyboard report is not passing")
    for key, expected in {
        "pages_checked": EXPECTED_PAGES,
        "expected_pages": EXPECTED_PAGES,
        "page_view_pairs": EXPECTED_PAIRS,
        "failed_page_view_pairs": 0,
        "skip_link_reached_pairs": EXPECTED_PAIRS,
        "skip_link_activated_pairs": EXPECTED_PAIRS,
        "main_content_route_available_pairs": EXPECTED_PAIRS,
        "navigation_focus_reached_pairs": EXPECTED_PAIRS,
        "search_focus_reached_pairs": EXPECTED_PAIRS,
        "keyboard_trap_candidates": 0,
    }.items():
        if keyboard_summary.get(key) != expected:
            errors.append(f"keyboard summary {key} must be {expected}; found {keyboard_summary.get(key)}")

    wcag_summary = wcag.get("summary", {})
    if wcag.get("status") != "accepted_wcag_automation_evidence_for_release_preparation":
        errors.append("WCAG-preparation report is not accepted")
    for key, expected in {
        "pages_checked": EXPECTED_PAGES,
        "expected_pages": EXPECTED_PAGES,
        "page_view_pairs": EXPECTED_PAIRS,
        "failed_page_view_pairs": 0,
        "contrast_failure_samples": 0,
        "duplicate_id_page_views": 0,
        "unnamed_interactive_elements": 0,
        "image_alt_failures": 0,
        "table_header_failures": 0,
    }.items():
        if wcag_summary.get(key) != expected:
            errors.append(f"WCAG summary {key} must be {expected}; found {wcag_summary.get(key)}")
    if int(wcag_summary.get("text_contrast_samples", 0)) < 4000:
        errors.append("WCAG report contains fewer than 4,000 rendered-text contrast samples")
    if float(wcag_summary.get("minimum_contrast_ratio", 0)) < 4.5:
        errors.append("minimum rendered-text contrast is below 4.5:1")
    return errors


def resolve_target(source: str, href: str, files: set[str]) -> tuple[str | None, str]:
    split = urlsplit(href)
    if split.scheme or split.netloc or href.startswith("//"):
        return None, ""
    raw_path = unquote(split.path)
    fragment = unquote(split.fragment)
    if not raw_path:
        target = source
    elif raw_path.startswith("/"):
        target = posixpath.normpath(raw_path.lstrip("/"))
    else:
        target = posixpath.normpath(posixpath.join(posixpath.dirname(source), raw_path))
    candidates = [target]
    if target in ("", "."):
        candidates.append("index.html")
    elif target.endswith("/"):
        candidates.append(target + "index.html")
    elif "." not in posixpath.basename(target):
        candidates.extend([target + ".html", target + "/index.html"])
    for candidate in candidates:
        if candidate in files:
            return candidate, fragment
    return target, fragment


def inspect_links(members: dict[str, bytes]) -> tuple[int, int, list[str]]:
    files = set(members)
    html_files = sorted(path for path in files if path.endswith(".html"))
    ids: dict[str, set[str]] = {}
    links: dict[str, list[str]] = {}
    for rel in html_files:
        soup = BeautifulSoup(members[rel].decode("utf-8", errors="replace"), "html.parser")
        links[rel] = [str(node.get("href", "")).strip() for node in soup.find_all(href=True)]
        ids[rel] = {
            str(node.get("id"))
            for node in soup.find_all(attrs={"id": True})
            if str(node.get("id")).strip()
        } | {
            str(node.get("name"))
            for node in soup.find_all(attrs={"name": True})
            if str(node.get("name")).strip()
        }
        soup.decompose()
    checked = 0
    anchors = 0
    errors: list[str] = []
    ignored_schemes = ("mailto:", "tel:", "javascript:", "data:")
    for source, destinations in links.items():
        for href in destinations:
            if not href or href.startswith(ignored_schemes):
                continue
            target, fragment = resolve_target(source, href, files)
            if target is None:
                continue
            checked += 1
            if target not in files:
                errors.append(f"{source}: unresolved internal link {href!r} -> {target!r}")
                continue
            if fragment and target.endswith(".html"):
                anchors += 1
                if fragment not in ids.get(target, set()):
                    errors.append(f"{source}: unresolved anchor {href!r} -> {target}#{fragment}")
    return checked, anchors, errors


def main() -> None:
    required = [MANIFEST, ARTIFACT, BROWSER, ACCESSIBILITY, KEYBOARD, WCAG]
    missing = [str(path.relative_to(ROOT)) for path in required if not path.is_file()]
    if missing:
        raise SystemExit("Reader HTML validation failed; missing: " + ", ".join(missing))
    manifest, artifact, browser, access, keyboard, wcag = map(load, required)
    errors = validate_reports(manifest, artifact, browser, access, keyboard, wcag)

    if (artifact.get("archive") != ARCHIVE.relative_to(ROOT).as_posix()
            or any(path.is_symlink() for path in (ARCHIVE, *ARCHIVE.parents))
            or not ARCHIVE.is_file() or ARCHIVE.stat().st_size > MAX_BYTES
            or ARCHIVE.stat().st_size != artifact.get("archive_bytes")):
        raise SystemExit("Reader HTML validation failed. Unexpected archive location or size.")
    archive_sha256 = sha256(ARCHIVE)
    if archive_sha256 != artifact.get("archive_sha256"):
        raise SystemExit("Reader HTML validation failed. Archive digest drift.")
    with zipfile.ZipFile(ARCHIVE) as zipped:
        members = archive_members(zipped)
    errors.extend(check_site(members, artifact.get("site_tree_sha256"), SITE))
    link_count, anchor_count, link_errors = inspect_links(members)
    errors.extend(link_errors)

    mutation_count = 0
    mutations = [
        (1, None, "archive_sha256", "0" * 64),
        (2, None, "page_count", 58),
        (3, "summary", "duplicate_id_page_views", 1),
        (4, "summary", "keyboard_trap_candidates", 1),
        (5, "summary", "contrast_failure_samples", 1),
        (0, None, "selected_initial_format", "epub"),
    ]
    for target, section, key, value in mutations:
        docs = [copy.deepcopy(manifest), copy.deepcopy(artifact), copy.deepcopy(browser), copy.deepcopy(access), copy.deepcopy(keyboard), copy.deepcopy(wcag)]
        if section:
            docs[target][section][key] = value
        else:
            docs[target][key] = value
        caught = bool(validate_reports(*docs))
        if target == 1 and key == "archive_sha256":
            caught = docs[1][key] != archive_sha256
        if not caught:
            errors.append(f"negative mutation was accepted: {key}")
        mutation_count += 1

    report = {
        "schema_version": "asi_stack.curated_reader_html_release_inspection.v2",
        "edition_id": "asi-stack-curated-reader-v2.0",
        "status": "passed_exact_html_release_inspection" if not errors else "failed_exact_html_release_inspection",
        "artifact_archive": artifact.get("archive"),
        "archive_sha256": artifact.get("archive_sha256"),
        "site_tree_sha256": artifact.get("site_tree_sha256"),
        "html_page_count": EXPECTED_PAGES,
        "chapter_entry_point_count": EXPECTED_CHAPTERS,
        "page_view_pairs": EXPECTED_PAIRS,
        "internal_links_checked": link_count,
        "internal_anchors_checked": anchor_count,
        "unresolved_internal_links_or_anchors": len(link_errors),
        "report_digests": {
            str(path.relative_to(ROOT)): sha256(path)
            for path in [BROWSER, ACCESSIBILITY, KEYBOARD, WCAG]
        },
        "negative_mutations_rejected": mutation_count,
        "review_boundary": "Exact deterministic HTML archive replay plus local-render parity when present, browser, automated accessibility-tree, automated keyboard, rendered contrast, reflow, link, anchor, heading, landmark, language, alt-text, table-header, and duplicate-ID inspection. This is not independent external-human review, screen-reader use, third-party WCAG certification, or approval of another format.",
        "support_state_effect": "none",
        "errors": errors,
        "non_claims": [
            "Does not approve EPUB, DOCX, PDF, audio, or embedded-audio artifacts.",
            "Does not claim independent external-human, screen-reader, assistive-technology, or legal WCAG review.",
            "Does not promote any chapter claim or establish model quality, safety, readiness, AGI, or ASI.",
        ],
    }
    if not REPORT.is_file() or REPORT.read_bytes() != (json.dumps(report, indent=2) + "\n").encode():
        errors.append("saved HTML inspection differs from the exact replay. Preserve the historical report.")
    if errors:
        raise SystemExit("Reader HTML validation failed:\n - " + "\n - ".join(errors[:60]))
    print(
        f"Reader HTML release inspection passed: {EXPECTED_PAGES} pages, {EXPECTED_PAIRS} browser/accessibility views, "
        f"{link_count} internal links, {anchor_count} anchors, exact archive bytes, and {mutation_count} rejecting mutations."
    )


if __name__ == "__main__":
    main()
