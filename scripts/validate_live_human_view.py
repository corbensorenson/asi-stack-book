#!/usr/bin/env python3
"""Validate the rendered live-site Human view surface after Quarto render.

This is a static rendered-HTML check. It verifies that every rendered book page
includes the reading-mode toggle asset, and that chapter live-only headings are
present in HTML at levels the runtime script can mark and hide in Human view. It
does not claim that a reviewed reader release, ebook, or audiobook exists.
"""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
from html.parser import HTMLParser
import json
import re
import sys
from pathlib import Path
from urllib.parse import urljoin

import build_reader_edition
from implementation_readings import EXERCISES
from chapter_freshness import declarations as freshness_declarations, rendered_errors as freshness_errors
from validate_source_evidence_audit import NOTE_REFERENCE, passage_refs, passage_reviewed

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SITE = ROOT / "_site"
DEFAULT_REPORT = ROOT / "build" / "live_human_view_report.json"
RENDER_HINT = "Run `LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8 quarto render --to html` before this validator."


class HeadingParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.current_level: int | None = None
        self.current_anchor: str | None = None
        self.current_text: list[str] = []
        self.headings: list[tuple[int, str, str | None]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if re.fullmatch(r"h[1-6]", tag):
            attr_map = dict(attrs)
            self.current_level = int(tag[1])
            self.current_anchor = attr_map.get("data-anchor-id") or attr_map.get("id")
            self.current_text = []

    def handle_endtag(self, tag: str) -> None:
        if self.current_level is None or tag != f"h{self.current_level}":
            return
        text = normalize_html_heading(" ".join(self.current_text))
        if text:
            self.headings.append((self.current_level, text, self.current_anchor))
        self.current_level = None
        self.current_anchor = None
        self.current_text = []

    def handle_data(self, data: str) -> None:
        if self.current_level is not None:
            self.current_text.append(data)


class ClassCounter(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.classes: dict[str, int] = {}
        self.line_depth = 0
        self.line_text: list[str] = []
        self.loose_sources: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "div" and (self.line_depth or "line-block" in (dict(attrs).get("class") or "").split()):
            self.line_depth += 1
        if self.line_depth and tag == "br":
            self.line_text.append("\n")
        for name, value in attrs:
            if name != "class" or value is None:
                continue
            for css_class in value.split():
                self.classes[css_class] = self.classes.get(css_class, 0) + 1

    def handle_data(self, data: str) -> None:
        if self.line_depth:
            self.line_text.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag != "div" or not self.line_depth:
            return
        self.line_depth -= 1
        if not self.line_depth:
            # Pandoc renders an isolated Markdown table row as a line block.
            self.loose_sources.extend(re.findall(
                r"(?m)^\s*([\w.-]+)\s*\|\s*(?:(?:Metadata-first|Passage-reviewed) comparator:"
                r"|(?:Source note only|Project note only|Author manuscript|External comparator|"
                r"Project material|Derived synthesis|Project working paper) ·)",
                "".join(self.line_text),
            ))
            self.line_text.clear()


def load_structure() -> dict:
    value = json.loads((ROOT / "book_structure.json").read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise TypeError("book_structure.json must contain an object")
    return value


def display_path(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def flatten_chapters(structure: dict) -> list[dict]:
    chapters: list[dict] = []
    for part in structure.get("parts", []):
        if not isinstance(part, dict):
            continue
        for chapter in part.get("chapters", []):
            if isinstance(chapter, dict):
                chapters.append(chapter)
    return chapters


def book_pages(structure: dict) -> list[dict[str, object]]:
    pages: list[dict[str, object]] = []
    for source_file in structure.get("front_matter", []):
        if isinstance(source_file, str):
            pages.append(
                {
                    "kind": "front_matter",
                    "id": Path(source_file).stem,
                    "title": Path(source_file).stem,
                    "file": source_file,
                }
            )
    for chapter in flatten_chapters(structure):
        page = dict(chapter)
        page["kind"] = "chapter"
        pages.append(page)
    for appendix in structure.get("appendices", []):
        if isinstance(appendix, dict):
            page = dict(appendix)
            page["kind"] = "appendix"
            pages.append(page)
    return pages


def site_readiness_errors(site_dir: Path, pages: list[dict[str, object]]) -> list[str]:
    if not site_dir.exists():
        return [f"Rendered site directory is missing: {display_path(site_dir)}. {RENDER_HINT}"]
    if not site_dir.is_dir():
        return [f"Rendered site path is not a directory: {display_path(site_dir)}. {RENDER_HINT}"]

    errors: list[str] = []
    if not (site_dir / "index.html").exists():
        errors.append(f"Rendered site is missing index.html under {display_path(site_dir)}. {RENDER_HINT}")

    global_inputs = [
        ROOT / "_quarto.yml",
        ROOT / "assets/filters/chapter-freshness.lua",
        ROOT / "book_structure.json",
        ROOT / "assets" / "reading-mode.html",
        ROOT / "assets" / "reader-overlays.html",
        ROOT / "assets" / "styles.scss",
    ]
    newest_global_input = max(path.stat().st_mtime for path in global_inputs if path.exists())
    missing_html: list[str] = []
    stale_html: list[str] = []
    for page in pages:
        source_file = str(page.get("file", ""))
        source_path = ROOT / source_file
        html_path = site_dir / Path(source_file).with_suffix(".html")
        if not html_path.exists():
            missing_html.append(f"{source_file} -> {display_path(html_path)}")
            continue
        newest_page_input = newest_global_input
        if source_path.exists():
            newest_page_input = max(newest_page_input, source_path.stat().st_mtime)
        if html_path.stat().st_mtime + 1 < newest_page_input:
            stale_html.append(f"{source_file} -> {display_path(html_path)}")

    if missing_html:
        sample = "; ".join(missing_html[:8])
        suffix = f" and {len(missing_html) - 8} more" if len(missing_html) > 8 else ""
        errors.append(f"Rendered site is incomplete: missing {sample}{suffix}. {RENDER_HINT}")
    if stale_html:
        sample = "; ".join(stale_html[:8])
        suffix = f" and {len(stale_html) - 8} more" if len(stale_html) > 8 else ""
        errors.append(f"Rendered site appears stale: {sample}{suffix}. {RENDER_HINT}")

    return errors


def normalize_html_heading(title: str) -> str:
    normalized = re.sub(r"\s+", " ", title.strip())
    normalized = re.sub(r"^\d+(\.\d+)*\s+", "", normalized)
    return normalized.lower()


def source_live_heading_keys(path: Path, strip_headings: set[tuple[int, str]]) -> list[tuple[int, str]]:
    keys: list[tuple[int, str]] = []
    for line in build_reader_edition.strip_frontmatter(path.read_text(encoding="utf-8")).splitlines():
        match = build_reader_edition.HEADING_RE.match(line)
        if not match:
            continue
        key = (len(match.group(1)), build_reader_edition.normalize_heading_title(match.group(2)))
        if key in strip_headings:
            keys.append(key)
    return keys


def source_view_class_counts(path: Path) -> dict[str, int]:
    text = path.read_text(encoding="utf-8")
    return {
        css_class: len(re.findall(rf"\.{re.escape(css_class)}\b", text))
        for css_class in ("asi-human-only", "asi-ai-only", "asi-live-only")
    }


def rendered_headings(path: Path) -> set[tuple[int, str]]:
    parser = HeadingParser()
    parser.feed(path.read_text(encoding="utf-8", errors="ignore"))
    return {(level, text) for level, text, _anchor in parser.headings}


def rendered_heading_anchors(path: Path) -> dict[tuple[int, str], str]:
    parser = HeadingParser()
    parser.feed(path.read_text(encoding="utf-8", errors="ignore"))
    return {
        (level, text): anchor
        for level, text, anchor in parser.headings
        if anchor
    }


def rendered_toc_targets(html: str) -> set[str]:
    targets = set(re.findall(r'data-scroll-target="#([^"]+)"', html))
    targets.update(re.findall(r'href="#([^"]+)"', html))
    return targets


def rendered_class_counts(path: Path, errors: list[str] | None = None) -> dict[str, int]:
    parser = ClassCounter()
    parser.feed(path.read_text(encoding="utf-8", errors="ignore"))
    parser.close()
    if errors is not None:
        for source in parser.loose_sources:
            errors.append(f"{display_path(path)}: source row outside a table for {source}")
    return {
        css_class: parser.classes.get(css_class, 0)
        for css_class in ("asi-human-only", "asi-ai-only", "asi-live-only")
    }


class ReadingLinks(HTMLParser):
    """Index claim rows and source sections without accepting sidebar links."""

    def __init__(self, path: Path):
        super().__init__()
        self.path = path.parent.name + "/" + path.name
        self.links = []
        self.ids = Counter()
        self.rows = {}
        self.sections = {}
        self.in_main = False
        self.shortcut_links = []
        self.exercise_links = {}
        self.exercise = None
        self.exercise_depth = 0
        self.in_shortcuts = False
        self.row = None
        self.reading = None
        self.item = None
        self.headings = {}
        self.manuscript = []
        self.in_manuscript = False
        self.heading = None
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        identity = a.get("id") or ""
        if identity:
            self.ids[identity] += 1
        if tag == "main":
            self.in_main = True
        if not self.in_main:
            return
        if tag in {"h2", "h3", "h4"} and a.get("data-anchor-id"):
            self.heading = []
            self.headings[a["data-anchor-id"]] = self.heading
        if tag == "div":
            if identity.startswith("check-"):
                self.exercise = identity
                self.exercise_links[identity] = []
            if self.exercise:
                self.exercise_depth += 1
        if tag == "details" and identity == "chapter-readings":
            self.in_shortcuts = True
        if self.in_shortcuts and tag == "a" and a.get("href"):
            self.shortcut_links.append(urljoin(self.path, a["href"]))
        if tag == "tr":
            self.row = []
        if self.row is not None and identity.endswith(".core"):
            self.rows[identity] = self.row
        if tag == "section" and identity == "original-manuscript":
            self.in_manuscript = True
        if tag == "section" and identity.startswith(("reading-", "coverage-")):
            self.reading = {"body": [], "links": [], "uses": []}
            self.sections[identity] = self.reading
        if tag == "li" and self.reading:
            self.item = {"body": [], "links": []}
            self.reading["uses"].append(self.item)
        if tag == "a" and a.get("href"):
            href = urljoin(self.path, a["href"])
            self.links.append(href)
            if self.exercise:
                self.exercise_links[self.exercise].append(href)
            if self.row is not None:
                self.row.append(href)
            if self.reading:
                (self.item or self.reading)["links"].append(href)

    def handle_data(self, data):
        if self.in_manuscript:
            self.manuscript.append(data)
        if self.heading is not None:
            self.heading.append(data)
        if self.reading:
            (self.item or self.reading)["body"].append(data)

    def handle_endtag(self, tag):
        if tag in {"h2", "h3", "h4"}:
            self.heading = None
        if tag == "div" and self.exercise:
            self.exercise_depth -= 1
            if not self.exercise_depth:
                self.exercise = None
        if tag == "main":
            self.in_main = self.in_manuscript = False
        if tag == "tr":
            self.row = None
        if tag == "details":
            self.in_shortcuts = False
        if tag == "li":
            self.item = None
        if tag == "section":
            self.reading = self.item = None


def chapter_reading_errors(site: Path, structure: dict) -> list[str]:
    """Require a chapter-local route for each reading, even for repeated works."""
    errors = []
    guide = "appendices/K_implementation_horizons.html"
    guide_page = ReadingLinks(site / guide) if (site / guide).is_file() else None
    for chapter in flatten_chapters(structure):
        path = site / Path(chapter["file"]).with_suffix(".html")
        if not path.is_file():
            errors.append(f"{chapter['id']}: missing chapter page")
            continue
        page = ReadingLinks(path)
        owner = chapter["id"]
        if owner in EXERCISES:
            anchor = f"check-{owner}"
            to_guide = [href for href in page.links if href.startswith(guide + "#check-")]
            returns = [page.path + "#" + name for name in ("minimum-viable-implementation", "mature-research-target")]
            if (page.ids["implementation-exercise"] != 1 or to_guide != [guide + "#" + anchor]
                    or not guide_page or guide_page.ids[anchor] != 1
                    or guide_page.exercise_links.get(anchor) != returns
                    or any(page.ids[ref.split("#")[1]] != 1 for ref in returns)):
                errors.append(f"{owner}: implementation exercise or return link missing or misdirected")
        wanted = []
        for mapping in chapter.get("claim_source_mappings", []):
            review = mapping.get("passage_correction") or mapping.get("external_reading") or mapping.get("author_reading")
            if review:
                appendix = "G_corben_source_corpus" if review["basis"] == "author_note" else "H_external_sources"
                wanted.append(f"appendices/{appendix}.html#reading-{mapping['source_id']}")
        if (page.ids["chapter-readings"] != int(bool(wanted))
                or Counter(page.shortcut_links) != Counter(wanted)):
            errors.append(f"{chapter['id']}: chapter reading shortcuts differ from selected passages")
    return errors


def reading_link_errors(site: Path, structure: dict) -> list[str]:
    """Check each current reading in both directions, including repeated uses."""
    pairs = [(c, m) for part in structure["parts"] for c in part["chapters"]
             for m in c.get("claim_source_mappings", []) if "passage_correction" in m or "external_reading" in m or "author_reading" in m]
    errors = []
    pages = {}

    def contains(record, expected):
        return " ".join(expected.split()) in " ".join("".join(record["body"]).split())

    for chapter, mapping in pairs:
        sid = mapping["source_id"]
        claim = chapter["id"] + ".core"
        key = "reading-" + sid
        info = mapping.get("passage_correction") or mapping.get("author_reading") or mapping["external_reading"]
        author = info["basis"] == "author_note"
        page = "G_corben_source_corpus" if author else "H_external_sources"
        for name in ("C_claim_evidence_matrix", page):
            if name not in pages:
                path = site / "appendices" / (name + ".html")
                if not path.is_file():
                    return [f"Missing source reading page {name}."]
                pages[name] = ReadingLinks(path)
        matrix, readings = pages["C_claim_evidence_matrix"], pages[page]
        prefix = f"{claim} / {sid}"
        if matrix.ids[claim] != 1 or matrix.rows.get(claim, []).count(f"{readings.path}#{key}") != 1:
            errors.append(f"{prefix}: missing or ambiguous claim-to-source route")
        section = readings.sections.get(key)
        if readings.ids[key] != 1 or not section:
            errors.append(f"{prefix}: missing or ambiguous reading")
            continue
        if not contains(section, info["location"]) or not contains(section, info["finding"]):
            errors.append(f"{prefix}: source finding or location differs")
        if not author and any(ref not in section["links"] for ref in mapping["passage_refs"]):
            errors.append(f"{prefix}: source edition link differs")
        chapter_url = Path(chapter["file"]).with_suffix(".html").as_posix()
        matches = [item for item in section["uses"] if chapter_url in item["links"]]
        if (len(matches) != 1 or f"{matrix.path}#{claim}" not in matches[0]["links"]
                or not contains(matches[0], mapping["passage_review_note"])):
            errors.append(f"{prefix}: chapter interpretation or return link differs")
    return errors


def paper_link_errors(site: Path, structure: dict) -> list[str]:
    """A reference in one chapter cannot satisfy a different chapter's obligation."""
    pairs = [(chapter, m) for chapter in flatten_chapters(structure)
             for m in chapter.get("claim_source_mappings", []) if m.get("paper_review")]
    if not pairs:
        return []
    location = site / "appendices/C_claim_evidence_matrix.html"
    if not location.is_file():
        return ["Missing claim matrix for author readings"]
    matrix = ReadingLinks(location)
    errors, pages = [], {}
    for chapter, mapping in pairs:
        sid = mapping["source_id"]
        owner = chapter["id"] + ".core"
        if not re.fullmatch(r"[A-Za-z0-9_-]+", sid):
            errors.append(f"{owner}: invalid public paper ID")
            continue
        target = f"papers/{sid}.html"
        if not (site / target).is_file():
            errors.append(f"{owner}: missing {target}")
            continue
        if target not in pages:
            pages[target] = ReadingLinks(site / target)
        page = pages[target]
        links = [href for href in matrix.rows.get(owner, []) if href.startswith(target + "#")]
        expected = [ref.replace(".qmd#", ".html#") for ref in mapping["passage_refs"]
                    if ref.startswith("papers/") and "#" in ref]
        # A matrix-only citation is valid. Check chapter links separately because
        # Quarto builds the paper library outside the reference book.
        if chapter.get("file"):
            chapter_url = Path(chapter["file"]).with_suffix(".html").as_posix()
            if not (site / chapter_url).is_file():
                errors.append(f"{owner}: missing {chapter_url}")
                continue
            if chapter_url not in pages:
                pages[chapter_url] = ReadingLinks(site / chapter_url)
            for href in pages[chapter_url].links:
                if href.partition("#")[0] in {target, f"papers/{sid}.qmd"}:
                    if href != target and href not in expected:
                        errors.append(f"{owner}: incorrect direct paper link {href}")
        if "passages" in mapping["paper_review"]:
            if (matrix.ids[owner] != 1 or links != expected or links != [target + "#original-manuscript"]
                    or page.ids["original-manuscript"] != 1):
                errors.append(f"{owner}: incorrect manuscript link for {sid}")
            body = " ".join("".join(page.manuscript).split()).casefold()
            for item in mapping["paper_review"]["passages"]:
                if body.count(item["find"].casefold()) != 1:
                    errors.append(f"{owner}: cannot locate unique manuscript text in {sid}")
            continue
        numbers = mapping["paper_review"]["sections"]
        if matrix.ids[owner] != 1 or links != expected or len(links) != len(numbers):
            errors.append(f"{owner}: incorrect section links for {sid}")
            continue
        for link, number in zip(links, numbers, strict=True):
            anchor = link.split("#", 1)[1]
            heading = "".join(page.headings.get(anchor, [])).strip()
            if page.ids[anchor] != 1 or not re.match(re.escape(number) + r"\.?\s", heading):
                errors.append(f"{owner}: {link} does not resolve to section {number}")
    return errors


def coverage_link_errors(site: Path, structure: dict) -> list[str]:
    """Reconcile per-chapter counts and each unresolved assignment with the rendered inventory."""
    path = site / "appendices/A_source_matrix.html"
    if not path.is_file():
        return ["Missing chapter review index in Appendix A"]
    page = ReadingLinks(path)
    errors = []
    owners = flatten_chapters(structure)
    actual = {key for key in page.sections if key.startswith("coverage-")}
    if actual != {"coverage-" + c["id"] for c in owners}:
        errors.append("Chapter review index has missing or unexpected chapters")
    for chapter in owners:
        cid = chapter["id"]
        anchor = "coverage-" + cid
        if page.ids[anchor] != 1 or anchor not in page.sections:
            errors.append(f"{cid}: missing or duplicate coverage section")
            continue
        section = page.sections[anchor]
        body = " ".join("".join(section["body"]).split())
        mappings = {m["source_id"]: m for m in chapter.get("claim_source_mappings", [])}
        assigned = chapter["source_ids"]
        reviewed = [m for m in mappings.values() if passage_reviewed(m)]
        only_notes = sum(all(NOTE_REFERENCE.fullmatch(ref) for ref in passage_refs(m)) for m in reviewed)
        summary = f"{len(assigned)} assigned · {len(mappings)} mapped · {len(reviewed)} with a recorded passage review"
        if summary not in body or f"Reviews that cite only local notes — {only_notes}." not in body:
            errors.append(f"{cid}: incorrect source review totals")
        missing = [sid for sid in assigned if sid not in mappings]
        pending = [sid for sid in assigned if sid in mappings and not passage_reviewed(mappings[sid])]
        for label, ids in (("No claim mapping", missing), ("Mapped, passage review open", pending)):
            if ids and f"{label} ({len(ids)}) — {', '.join(ids)}." not in body:
                errors.append(f"{cid}: incorrect {label} list")
        records = [href for href in section["links"] if "#record-" in href]
        if (records != [f"{page.path}#record-{sid}" for sid in missing + pending]
                or any(page.ids[f"record-{sid}"] != 1 for sid in missing + pending)):
            errors.append(f"{cid}: incorrect or ambiguous inventory links")
        for target in (Path(chapter["file"]).with_suffix(".html").as_posix(),
                       f"appendices/C_claim_evidence_matrix.html#{cid}.core"):
            if section["links"].count(target) != 1:
                errors.append(f"{cid}: missing or duplicate link to {target}")
    return errors


def validate(site_dir: Path) -> dict[str, object]:
    structure = load_structure()
    pages = book_pages(structure)
    readiness_errors = site_readiness_errors(site_dir, pages)
    if readiness_errors:
        chapter_count = sum(1 for page in pages if page.get("kind") == "chapter")
        return {
            "schema_version": "0.2",
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "site_dir": str(site_dir),
            "page_count": 0,
            "expected_page_count": len(pages),
            "chapter_count": 0,
            "expected_chapter_count": chapter_count,
            "live_only_heading_count": 0,
            "live_only_toc_target_count": 0,
            "view_mode_blocks": {"asi-human-only": 0, "asi-ai-only": 0, "asi-live-only": 0},
            "status": "fail",
            "page_records": [],
            "chapter_records": [],
            "errors": readiness_errors,
            "non_claims": [
                "This static check validates rendered Human view wiring and declaration/display consistency for chapter revision events.",
                "Declared dates do not establish source truth, complete source-review coverage, manuscript quality or evidence reconciliation.",
                "It does not claim a reviewed reader edition, ebook, PDF, DOCX, audiobook, or support-state promotion exists.",
            ],
        }

    profile = build_reader_edition.find_profile("reader_release")
    strip_headings = build_reader_edition.profile_strip_headings(profile)

    errors = reading_link_errors(site_dir, structure)
    errors.extend(chapter_reading_errors(site_dir, structure))
    errors.extend(coverage_link_errors(site_dir, structure))
    errors.extend(paper_link_errors(site_dir, structure))
    records: list[dict[str, object]] = []
    chapter_records: list[dict[str, object]] = []
    total_live_headings = 0
    total_live_toc_targets = 0
    total_view_blocks = {"asi-human-only": 0, "asi-ai-only": 0, "asi-live-only": 0}

    for page in pages:
        page_kind = str(page.get("kind", "unknown"))
        source_file = str(page.get("file", ""))
        source_path = ROOT / source_file
        html_path = site_dir / Path(source_file).with_suffix(".html")
        expected = (
            source_live_heading_keys(source_path, strip_headings)
            if source_path.exists() and page_kind == "chapter"
            else []
        )
        expected_view_classes = (
            source_view_class_counts(source_path)
            if source_path.exists() and page_kind == "chapter"
            else {"asi-human-only": 0, "asi-ai-only": 0, "asi-live-only": 0}
        )
        total_live_headings += len(expected)
        for css_class, count in expected_view_classes.items():
            total_view_blocks[css_class] += count

        record: dict[str, object] = {
            "page_kind": page_kind,
            "page_id": page.get("id", ""),
            "source_file": source_file,
            "html_file": display_path(html_path),
            "live_only_heading_count": len(expected),
            "live_only_toc_target_count": 0,
            "view_mode_blocks": expected_view_classes,
        }

        if not source_path.exists():
            errors.append(f"{source_file}: source book page is missing.")
            records.append(record)
            continue

        if not html_path.exists():
            errors.append(f"{source_file}: rendered book-page HTML is missing at {html_path}")
            records.append(record)
            continue

        html = html_path.read_text(encoding="utf-8", errors="ignore")
        if page_kind == "chapter":
            try:
                declared_dates = freshness_declarations(source_path.read_text(encoding="utf-8"))
                date_errors = freshness_errors(html, declared_dates, chapter_id=page["id"])
                record["declared_revision_events"] = declared_dates
                record["revision_display_errors"] = date_errors
                errors.extend(f"{source_file}: revision display: {message}" for message in date_errors)
            except ValueError as error:
                errors.append(f"{source_file}: revision metadata: {error}")

        for needle in (
            "asi-stack-reading-mode",
            "const queryParam = \"view\"",
            "function modeFromUrl",
            "function updateUrlMode",
            "window.history.replaceState",
            "{ updateUrl: true }",
            "data-asi-reading-choice=\"ai\"",
            "data-asi-reading-choice=\"human\"",
            "control.setAttribute(\"aria-describedby\", \"asi-reading-mode-description\")",
            "role=\"status\"",
            "aria-live=\"polite\"",
            "data-asi-reading-mode-status",
            "data-asi-live-toc-link",
            "data-asi-human-toc-link",
            "data-asi-ai-toc-link",
            "const coreClaimMarkerPattern",
            "function markCoreClaimMarkers",
            "markCoreClaimMarkers()",
            "data-asi-core-claim",
            "asi-core-claim-marker",
            "asi-core-claim-text",
            "const supportBoundaryPattern",
            "Evidence boundary: architectural argument.",
            "function appendHumanSupportBoundaryToClaim",
            "asi-support-boundary-human--claim",
            "function markSupportBoundaryPhrases",
            "markSupportBoundaryPhrases()",
            "data-asi-support-boundary",
            "asi-support-boilerplate-ai",
            "asi-support-boundary-human",
            'id="asi-reader-overlays"',
            "function readerOverlayPayload",
            "function currentSourceFile",
            "function findOverlaySection",
            "function applyReaderOverlayOperation",
            "function applyReaderOverlays",
            "applyReaderOverlays(payload)",
            "asi-reader-overlay-only",
            "asi-reader-overlay-original",
            "function markLiveTocLinks",
            "function markViewModeTocLinks",
            "AI/research view active.",
            "Human view active.",
            "AI view",
            "Human view",
        ):
            if needle not in html:
                errors.append(f"{html_path.relative_to(ROOT)}: missing reading-mode toggle text {needle!r}")

        headings = rendered_headings(html_path)
        heading_anchors = rendered_heading_anchors(html_path)
        toc_targets = rendered_toc_targets(html)
        missing_headings = sorted(set(expected) - headings)
        if missing_headings:
            record["missing_rendered_live_headings"] = [
                f"h{level}:{title}" for level, title in missing_headings
            ]
            errors.append(
                f"{html_path.relative_to(ROOT)}: live-only source headings are not present "
                f"as rendered headings: {record['missing_rendered_live_headings']}"
            )
        missing_toc_targets: list[str] = []
        for key in expected:
            anchor = heading_anchors.get(key)
            if not anchor:
                continue
            if anchor not in toc_targets:
                missing_toc_targets.append(f"h{key[0]}:{key[1]} -> #{anchor}")
        live_toc_count = len(expected) - len(missing_toc_targets)
        record["live_only_toc_target_count"] = live_toc_count
        total_live_toc_targets += live_toc_count
        if missing_toc_targets:
            record["missing_live_toc_targets"] = missing_toc_targets
            errors.append(
                f"{html_path.relative_to(ROOT)}: live-only rendered headings are not present "
                f"as TOC targets: {missing_toc_targets}"
            )

        actual_view_classes = rendered_class_counts(html_path, errors)
        missing_view_classes: list[str] = []
        for css_class, expected_count in expected_view_classes.items():
            if actual_view_classes.get(css_class, 0) < expected_count:
                missing_view_classes.append(
                    f"{css_class}: expected {expected_count}, rendered {actual_view_classes.get(css_class, 0)}"
                )
        if missing_view_classes:
            record["missing_rendered_view_classes"] = missing_view_classes
            errors.append(
                f"{html_path.relative_to(ROOT)}: source view-mode blocks did not survive render: "
                f"{missing_view_classes}"
            )

        records.append(record)
        if page_kind == "chapter":
            chapter_records.append(record)

    return {
        "schema_version": "0.2",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "site_dir": str(site_dir),
        "page_count": len(records),
        "chapter_count": len(chapter_records),
        "live_only_heading_count": total_live_headings,
        "live_only_toc_target_count": total_live_toc_targets,
        "view_mode_blocks": total_view_blocks,
        "status": "pass" if not errors else "fail",
        "page_records": records,
        "chapter_records": chapter_records,
        "errors": errors,
        "non_claims": [
            "This static check validates rendered Human view wiring and declaration/display consistency for chapter revision events.",
            "Declared dates do not establish source truth, complete source-review coverage, manuscript quality or evidence reconciliation.",
            "It does not claim a reviewed reader edition, ebook, PDF, DOCX, audiobook, or support-state promotion exists.",
        ],
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", default=str(DEFAULT_SITE), help="rendered Quarto site directory")
    parser.add_argument("--report", help="optional JSON report path")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    report = validate(Path(args.site))
    if args.report:
        path = Path(args.report)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    if report["status"] != "pass":
        print("Live Human view validation failed:")
        for error in report["errors"]:
            print(f" - {error}")
        sys.exit(1)

    print(
        "Live Human view validation passed: "
        f"{report['page_count']} rendered book pages, "
        f"{report['chapter_count']} rendered chapter pages, "
        f"{report['live_only_heading_count']} live-only headings available for runtime hiding, "
        f"{report['live_only_toc_target_count']} live-only TOC targets available for runtime hiding, "
        f"{report['view_mode_blocks']} view-mode blocks rendered."
    )


if __name__ == "__main__":
    main()
