#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlsplit
from typing import Any



ROOT = Path(__file__).resolve().parents[1]
STRUCTURE = ROOT / "book_structure.json"
SOURCE_INVENTORY = ROOT / "sources" / "source_inventory.json"
SOURCE_NOTES = ROOT / "sources" / "source_notes"
APPENDIX_C = ROOT / "appendices" / "C_claim_evidence_matrix.qmd"
REPORT = ROOT / "docs" / "source_evidence_audit.md"

SUPPORT_STATES_REQUIRING_EVIDENCE = {
    "source-derived",
    "prototype-backed",
    "synthetic-test-backed",
    "empirical-test-backed",
    "external-literature-backed",
}

ACCEPTED_PASSAGE_STATES = {"reviewed", "accepted", "complete"}


def read_json(path: Path) -> Any:
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def flatten_chapters(structure: dict[str, Any]) -> list[dict[str, Any]]:
    chapters: list[dict[str, Any]] = []
    for part in structure.get("parts", []):
        for chapter in part.get("chapters", []):
            if isinstance(chapter, dict):
                chapters.append(chapter)
    return chapters


def qmd_escape(value: object) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ").strip()


def note_texts() -> dict[str, str]:
    return {
        path.stem: path.read_text(encoding="utf-8", errors="ignore")
        for path in SOURCE_NOTES.glob("*.md")
        if path.name not in {"README.md", "_template.md"}
    }


NOTE_REFERENCE = re.compile(r"sources/source_notes/([A-Za-z0-9_.-]+)\.md(?::([0-9]+)(?:-([0-9]+))?)?")


def passage_refs(mapping: dict[str, Any]) -> list[str]:
    refs = mapping.get("passage_refs") or mapping.get("passage_references") or []
    if isinstance(refs, str):
        refs = [refs]
    if not isinstance(refs, list) or not all(isinstance(ref, str) and ref.strip() for ref in refs):
        return []
    return [ref.strip() for ref in refs]


def passage_reviewed(mapping: dict[str, Any]) -> bool:
    state = str(mapping.get("passage_review_state", "")).strip().lower()
    return bool(passage_refs(mapping)) and state in ACCEPTED_PASSAGE_STATES


def traceability_counts(chapters: list[dict]) -> tuple[int, int, int]:
    """Count assignments, mappings and reviewed mappings for both status writers."""
    assigned = sum(len(chapter.get("source_ids", [])) for chapter in chapters)
    mappings = [m for chapter in chapters for m in chapter.get("claim_source_mappings", [])]
    return assigned, len(mappings), sum(passage_reviewed(m) for m in mappings)


def note_references(mapping: dict[str, Any], notes: dict[str, str]) -> tuple[bool, Counter, list[tuple]]:
    """Check only exact note paths in the supplied text. Never open a referenced path."""
    refs = passage_refs(mapping)
    counts = Counter()
    invalid = []
    for ref in refs:
        match = NOTE_REFERENCE.fullmatch(ref)
        if not match:
            continue
        note, first, last = match.groups()
        counts["notes"] += 1
        size = len(notes[note].splitlines()) if note in notes else None
        if size is None or (first and not 1 <= int(first) <= int(last or first) <= size):
            counts["invalid"] += 1
            invalid.append((note, first, last, size))
        elif first:
            counts["in_bounds"] += 1
        else:
            counts["whole"] += 1
    return bool(refs) and counts["notes"] == len(refs), counts, invalid


def pdf_page_matches(fragment: str, locator: str) -> bool:
    page = re.fullmatch(r"page=([1-9][0-9]*)", fragment)
    return bool(page and re.search(r"PDF p\. " + page.group(1) + r"\b", locator))


def earlier_location(ref: object, record: dict[str, Any]) -> str | None:
    """Describe the superseded reference without upgrading its precision."""
    if not isinstance(ref, str):
        return None
    note = NOTE_REFERENCE.fullmatch(ref)
    if note and note.group(1) == record.get("id"):
        return ref.split(".md:", 1)[1] if note.group(2) else "whole note"
    paper = record.get("arxiv_id")
    if record.get("priority") == "external_literature" and paper:
        # Some older readings named the work and a section in plain text.
        # These labels are valid only in the history, never as new locators.
        identifier = re.escape(paper)
        if ref == f"https://arxiv.org/html/{paper}":
            # A rolling HTML link identifies the work, never a numbered edition.
            return ref
        if re.fullmatch(rf"arXiv:{identifier}(?:v[1-9][0-9]*)?, [A-Za-z0-9][A-Za-z0-9 ,.:()–-]*", ref):
            return ref
        if re.fullmatch(rf"https://arxiv\.org/(?:pdf/{identifier}v[1-9][0-9]*#page=[1-9][0-9]*|abs/{identifier}v[1-9][0-9]*)", ref):
            return ref
    return None


def correction_errors(mapping: dict[str, Any], record: dict[str, Any], notes: dict[str, str]) -> list[str]:
    """Check both first readings and replacements, requiring history only for replacements."""
    keys = [k for k in ("external_reading", "author_reading", "passage_correction", "paper_review") if k in mapping]
    if len(keys) > 1:
        return ["conflicting review records"]
    if not keys or keys[0] == "paper_review":
        return []
    first = keys[0] != "passage_correction"
    correction = mapping[keys[0]]
    if not isinstance(correction, dict):
        return ["reading must be an object"]
    errors = []
    identity = mapping.get("source_id")
    prior = correction.get("previous_refs", [])
    if first:
        if "previous_refs" in correction or "previous_revision" in correction:
            errors.append("use a correction to retain previous references")
        if keys[0] == "author_reading":
            if (identity != record.get("id") or not record.get("priority") or
                    record["priority"] == "external_literature"):
                return ["a first author reading requires the assigned project note"]
        elif record.get("priority") != "external_literature" or identity != record.get("id"):
            errors.append("a first external reading requires the assigned external source")
    else:
        if identity != record.get("id"):
            errors.append("a correction requires the assigned source")
        if not isinstance(prior, list) or not prior or any(
            earlier_location(ref, record) is None for ref in prior
        ):
            errors.append("retain earlier locations for the same source")
        if not re.fullmatch("[0-9a-f]{40}", str(correction.get("previous_revision", ""))):
            errors.append("identify the earlier source revision")
    try:
        checked = date.fromisoformat(correction["checked_on"])
        if checked > date.today() or checked.isoformat() != correction["checked_on"]:
            raise ValueError
    except (KeyError, ValueError, TypeError):
        errors.append("identify the review date")
    refs = passage_refs(mapping)
    if not passage_reviewed(mapping) or not refs or refs == prior:
        errors.append("a reading needs a reviewed location")
    if any(not isinstance(v, str) or not v.strip() for v in
           (correction.get("location"), correction.get("finding"), mapping.get("passage_review_note"))):
        errors.append("separate the locator, source finding and chapter interpretation")
    external = record.get("priority") == "external_literature"
    if not external:
        only_notes, counts, _ = note_references(mapping, notes)
        if (correction.get("basis") != "author_note" or not only_notes or
                counts["in_bounds"] != len(refs) or
                any(NOTE_REFERENCE.fullmatch(ref).group(1) != identity for ref in refs)):
            errors.append("author readings require bounded lines of the assigned public note")
        elif first:
            text = notes[identity]
            if correction.get("note_sha256") != sha256(text.encode("utf-8")).hexdigest():
                errors.append("public note changed since review")
            lines = text.splitlines()
            ranges = []
            end = 0
            for ref in refs:
                _, start, stop = NOTE_REFERENCE.fullmatch(ref).groups()
                left, right = int(start), int(stop or start)
                if left <= end or not any(line.strip() for line in lines[left-1:right]):
                    errors.append("use distinct ordered passages with text")
                ranges.append(str(left) if left == right else f"{left}–{right}")
                end = right
            if correction.get("location") != "Public note, lines " + ", ".join(ranges):
                errors.append("printed note location differs from reviewed lines")
        return errors
    if correction.get("basis") not in {"paper", "abstract", "standard", "documentation", "publisher_summary"}:
        errors.append("external reading needs an external review basis")
    if len(refs) != 1:
        return errors + ["identify one public edition for this reading"]
    try:
        url = urlsplit(refs[0])
    except ValueError:
        return errors + ["invalid reading link"]
    if url.scheme != "https" or not url.hostname or url.username is not None or url.password is not None:
        errors.append("external reading needs a public HTTPS reference")
    if record.get("arxiv_id"):
        version = re.fullmatch(r"/(abs|pdf)/" + re.escape(record["arxiv_id"]) + r"(v[1-9][0-9]*)", url.path)
        locator = str(correction.get("location", ""))
        if url.hostname != "arxiv.org" or not version or not locator.startswith(version.group(2) + ","):
            errors.append("edition and arXiv identity must match the location")
        elif version.group(1) == "pdf":
            if not pdf_page_matches(url.fragment, locator):
                errors.append("PDF page must match the locator")
        elif correction.get("basis") != "abstract":
            errors.append("an arXiv abstract cannot stand in for a paper passage")
    else:
        # Preserve the edition even when the catalog points to a rolling manual
        # or a repository. A cross-site release needs an explicit catalog link.
        # A publisher can expose a separate abstract and full paper.
        # Keep the catalog reading bound to its original abstract.
        expected = (record.get("url") if correction.get("basis") == "abstract" and
                    str(record.get("url", "")).endswith("-Abstract-Conference.html") else
                    record.get("edition_url") or record.get("url"))
        if not expected or refs[0].split("#")[0] != expected:
            errors.append("reading URL must match the assigned source or its recorded edition")
        # An edition match alone would allow the link to silently move to a
        # different table or a different set of options in the same manual.
        locator = str(correction.get("location", ""))
        if url.path.lower().endswith((".pdf", "/pdf")):
            if not pdf_page_matches(url.fragment, locator):
                errors.append("PDF page must match the locator")
        if url.hostname == "github.com" and "/blob/" in url.path:
            lines = re.fullmatch(r"L([1-9][0-9]*)(?:-L([1-9][0-9]*))?", url.fragment)
            if lines:
                start, end = lines.groups()
                label = f"lines {start}-{end}" if end else f"line {start}"
                if ((end and int(end) < int(start)) or
                        not re.search(r"\b" + re.escape(label) + r"\b(?!-)", locator)):
                    errors.append("GitHub lines must match the locator in ascending order")
            elif re.match(r"L[0-9]", url.fragment) or re.search(r"\blines? [0-9]", locator):
                errors.append("GitHub line references need a valid line fragment")
    return errors


def paper_review_errors(mapping: dict, papers: dict[str, bytes]) -> list[str]:
    """Verify section links or distinctive text and line ranges in the public manuscript."""
    sid = mapping.get("source_id")
    review = mapping.get("paper_review")
    refs = [ref for ref in passage_refs(mapping) if ref.startswith("papers/") and "#" in ref]
    if review is None and not refs:
        return []
    if not isinstance(review, dict) or not passage_reviewed(mapping) or "passage_correction" in mapping:
        return ["public paper sections require a distinct completed paper review"]
    if sid not in papers or sha256(papers[sid]).hexdigest() != review.get("paper_sha256"):
        return ["paper unavailable in the public library or changed since inspection"]
    try:
        when = date.fromisoformat(review["checked_on"])
        if when > date.today() or when.isoformat() != review["checked_on"]:
            raise ValueError
    except (KeyError, ValueError, TypeError):
        return ["invalid paper review date"]
    if "passages" in review:
        items = review["passages"]
        if ("sections" in review or not isinstance(items, list) or not items or
                refs != [f"papers/{sid}.qmd#original-manuscript"]):
            return ["identify passages in the original manuscript separately from numbered sections"]
        lines = papers[sid].decode("utf-8").splitlines()
        if lines.count("## Original manuscript") != 1:
            return ["missing or ambiguous manuscript"]
        end = lines.index("## Original manuscript") + 1
        body = " ".join(" ".join(lines[end:]).split()).casefold()
        for item in items:
            if not isinstance(item, dict) or set(item) != {"lines", "find"}:
                return ["supply a line range and a search phrase for each passage"]
            span, phrase = item["lines"], item["find"]
            if not isinstance(span, str) or not re.fullmatch(r"[1-9][0-9]{0,7}-[1-9][0-9]{0,7}", span):
                return ["invalid manuscript range"]
            start, stop = map(int, span.split("-"))
            if not end < start <= stop <= len(lines):
                return ["manuscript ranges must be ordered, nonoverlapping and within the public text"]
            excerpt = " ".join(" ".join(lines[start-1:stop]).split()).casefold()
            if (not isinstance(phrase, str) or not 8 <= len(phrase) <= 100 or
                    not re.fullmatch(r"[A-Za-z0-9]+(?:[ -][A-Za-z0-9]+)+", phrase) or
                    body.count(phrase.casefold()) != 1 or phrase.casefold() not in excerpt):
                return ["use a distinct search phrase found within the cited lines"]
            end = stop
        return []
    numbers = review.get("sections")
    if (not isinstance(numbers, list) or not numbers or not all(
            isinstance(n, str) and re.fullmatch(r"(?:[0-9]+|[A-Z][.][0-9]+)(?:[.][0-9]+)*", n)
            for n in numbers)
            or len(set(numbers)) != len(numbers)):
        return ["expected distinct numbered sections"]
    headings = defaultdict(list)
    used_anchors = set()
    for n, title in re.findall(r"^#{2,4} ((?:[0-9]+|[A-Z][.][0-9]+)(?:[.][0-9]+)*)\.? (.+)$",
                               papers[sid].decode("utf-8"), re.MULTILINE):
        # Quarto drops initial digits, but keeps the letter and number in A.8.
        prefix = n.lower() + "-" if n[0].isalpha() else ""
        # Quarto joins letters across apostrophes and the en dash in
        # "rate–distortion". An ordinary hyphen remains in the anchor.
        title = re.sub(r"(?<=[a-z0-9])['’–](?=[a-z0-9])", "", title.lower())
        # The paper may return to an earlier heading later (e.g. §§4.11
        # and 11.4). Quarto assigns the first unused suffix in document order.
        base = prefix + re.sub(r"[^a-z0-9]+", "-", title).strip("-")
        anchor = base
        suffix = 0
        while anchor in used_anchors:
            suffix += 1
            anchor = f"{base}-{suffix}"
        used_anchors.add(anchor)
        headings[n].append(anchor)
    if any(len(headings[n]) != 1 for n in numbers):
        return ["missing or ambiguous paper section"]
    if refs != [f"papers/{sid}.qmd#{headings[n][0]}" for n in numbers]:
        return ["paper section number, source or anchor differs"]
    return []


def appendix_c_has_current_counts(chapter_count: int, mapping_count: int) -> bool:
    if not APPENDIX_C.exists():
        return False
    text = APPENDIX_C.read_text(encoding="utf-8", errors="ignore")
    return (
        "No chapter core claim is marked `source-derived`" in text
        and str(chapter_count) in text
        and str(mapping_count) in text
    )


def open_assignments(chapters: list[dict], inventory: dict[str, dict]) -> str:
    """Group missing work by source without treating repeated uses as new evidence."""
    pending = defaultdict(lambda: ([], []))
    counts = Counter()
    for chapter in chapters:
        by_source = {m.get("source_id"): m for m in chapter.get("claim_source_mappings", []) if isinstance(m, dict)}
        for identity in chapter.get("source_ids", []):
            mapping = by_source.get(identity)
            if mapping is not None and passage_reviewed(mapping):
                continue
            external = inventory.get(identity, {}).get("priority") == "external_literature"
            mapped = mapping is not None
            counts[external, mapped] += 1
            pending[identity][int(mapped)].append(f"[`{chapter['id']}`](../{chapter['file']})")
    if not pending:
        return """## Assignments without completed passage review

Every assignment has a mapping with a recorded review. This checks the records. Use the [local note list](#reviews-that-cite-only-local-notes) to find claims that still need a closer look at the source."""
    rows = []
    for identity, groups in sorted(pending.items(), key=lambda item: (-sum(map(len, item[1])), item[0])):
        if not re.fullmatch(r"[A-Za-z0-9_.-]+", identity):
            continue
        note = f"[`{identity}`](../sources/source_notes/{identity}.md)"
        uses = [" · ".join(items) or "—" for items in groups]
        rows.append(f"| {note} | {sum(map(len, groups))} | {uses[0]} | {uses[1]} |")
    total = sum(counts.values())
    amount = "There is 1 open assignment" if total == 1 else f"There are {total} open assignments"
    size = "1 source" if len(pending) == 1 else f"{len(pending)} sources"
    return f"""## Assignments without completed passage review

{amount} across {size} in this queue. A note can serve several chapters. Read it once, then check each use against the original work. The same paper can support one statement and supply only a comparison for another. This queue excludes mappings with an accepted review label, including those that still point only to notes.

| Source collection | No mapping | Mapped, passage review open |
|---|---:|---:|
| External | {counts[True, False]} | {counts[True, True]} |
| Author and project | {counts[False, False]} | {counts[False, True]} |

Start with a consequential claim. For missing mappings, decide whether the assignment belongs in the chapter at all. For open reviews, record the passage, the observation it bears on and the remaining rival explanation. Preserve earlier locations when correcting a citation. A source shared by many chapters can spread a mistake. Its frequency says nothing about credibility.

| Public note | Uses to check | Decide relevance and scope | Check the passage |
|---|---:|---|---|
{chr(10).join(rows)}"""


def note_only_reviews(chapters: list[dict], inventory: dict[str, dict], pairs: set[tuple[str, str]]) -> str:
    """Reuse the audit's exact set of note-only assignments, including shared sources."""
    heading = "## Reviews that cite only local notes"
    if not pairs:
        return heading + "\n\nNo recorded review relies solely on recognized local note references."

    paths = {c["id"]: c["file"] for c in chapters}
    groups = defaultdict(list)
    for chapter, source in sorted(pairs):
        groups[source].append(f"[`{chapter}`](../{paths[chapter]})")
    rows = [heading, "", "Pick a consequential conclusion. Check each use of a shared source separately. "
            "A count of chapters measures the reach of a possible correction, never the strength of evidence."]
    for external, title, action in [
        (True, "External literature", "Find the cited edition and the passage that could change the decision."),
        (False, "Author and project work", "Distinguish a proposal from an observed result. Keep private material private."),
    ]:
        sources = [s for s in groups if (inventory.get(s, {}).get("priority") == "external_literature") == external]
        if not sources:
            continue
        total = sum(len(groups[s]) for s in sources)
        amount = "1 assignment" if total == 1 else f"{total:,} assignments"
        size = "1 source" if len(sources) == 1 else f"{len(sources):,} sources"
        rows.extend(["", f"### {title}", "", f"{amount} across {size}. {action}",
                     "", "| Public note | Uses | Chapters to check |", "|---|---:|---|"])
        for source in sorted(sources, key=lambda s: (-len(groups[s]), s)):
            label = qmd_escape(source)
            if re.fullmatch(r"[A-Za-z0-9_.-]+", source):
                label = f"[`{source}`](../sources/source_notes/{source}.md)"
            rows.append(f"| {label} | {len(groups[source])} | {' · '.join(groups[source])} |")
    return "\n".join(rows)


def build_report() -> tuple[str, list[str]]:
    structure = read_json(STRUCTURE)
    inventory = read_json(SOURCE_INVENTORY)
    if not isinstance(structure, dict):
        raise TypeError("book_structure.json must contain an object")
    if not isinstance(inventory, list):
        raise TypeError("sources/source_inventory.json must contain a list")

    by_id = {str(record.get("id", "")): record for record in inventory if isinstance(record, dict)}
    inventory_ids = set(by_id)
    notes = note_texts()
    chapters = flatten_chapters(structure)
    cited = {m.get("source_id") for c in chapters for m in c.get("claim_source_mappings", [])
             if isinstance(m, dict) and "paper_review" in m}
    library = set()
    if cited:
        library = {r["source_id"] for r in read_json(ROOT / "papers/paper_library.json")["records"]}
    papers = {}
    for sid in library & cited:
        if re.fullmatch(r"[A-Za-z0-9_-]+", sid):
            path = ROOT / "papers" / f"{sid}.qmd"
            if path.is_file() and not path.is_symlink():
                papers[sid] = path.read_bytes()

    errors: list[str] = []
    warnings: list[str] = []
    chapter_rows: list[str] = []
    trace_rows: list[str] = []
    note_counts = Counter()
    first_readings = []
    author_readings = []
    corrections = []
    paper_rows = defaultdict(list)
    correction_counts = Counter()
    corrected_sources = set()
    invalid_rows = []
    invalid_pairs = set()
    notes_only_pairs = set()
    source_counts: Counter[str] = Counter()
    support_counts: Counter[str] = Counter()
    chapter_review_counts: dict[str, Counter[str]] = defaultdict(Counter)

    assigned_pairs = 0
    mapping_count = 0
    passage_reviewed_count = 0
    note_present_count = 0
    chapter_listed_count = 0
    unmapped_pairs = 0

    for chapter in chapters:
        chapter_id = str(chapter.get("id", ""))
        title = str(chapter.get("title", ""))
        claim_id = f"{chapter_id}.core"
        source_ids = [str(source_id) for source_id in chapter.get("source_ids", [])]
        if len(source_ids) != len(set(source_ids)):
            errors.append(f"{chapter_id}: duplicate assigned source ID.")
        assigned_pairs += len(source_ids)
        support_state = str(chapter.get("evidence_level", "argument"))
        support_counts[support_state] += 1

        mapping_by_source: dict[str, dict[str, Any]] = {}
        for index, mapping in enumerate(chapter.get("claim_source_mappings", [])):
            if not isinstance(mapping, dict):
                errors.append(f"{chapter_id}: claim_source_mappings[{index}] is not an object.")
                continue
            source_id = str(mapping.get("source_id", ""))
            if source_id in mapping_by_source:
                errors.append(f"{chapter_id}: duplicate claim-source mapping for {source_id}.")
            mapping_by_source[source_id] = mapping

        missing_mappings = [source_id for source_id in source_ids if source_id not in mapping_by_source]
        extra_mappings = [source_id for source_id in mapping_by_source if source_id not in source_ids]
        unmapped_pairs += len(missing_mappings)
        if support_state in SUPPORT_STATES_REQUIRING_EVIDENCE and (missing_mappings or not source_ids):
            errors.append(f"{chapter_id}: {support_state} requires mapped sources.")
        for source_id in extra_mappings:
            errors.append(f"{chapter_id}: claim-source mapping uses unassigned source {source_id}.")

        chapter_passage_reviewed = 0
        chapter_note_present = 0
        chapter_listed = 0

        for source_id in source_ids:
            source_counts[source_id] += 1
            if source_id not in inventory_ids:
                errors.append(f"{chapter_id}: assigned source {source_id} is missing from source_inventory.json.")

            mapping = mapping_by_source.get(source_id)
            note_text = notes.get(source_id, "")
            note_state = "note present" if note_text else "note missing"
            chapter_listing = bool(note_text and (chapter_id in note_text or title in note_text))
            mapping_state = "mapped" if mapping else "unmapped"
            review_state = "not passage-reviewed"

            if note_text:
                note_present_count += 1
                chapter_note_present += 1
            else:
                errors.append(f"{chapter_id}: source note missing for {source_id}.")
            if chapter_listing:
                chapter_listed_count += 1
                chapter_listed += 1
            elif note_text:
                errors.append(f"{chapter_id}: source note {source_id}.md does not list this chapter.")

            if mapping:
                mapping_count += 1
                issues = paper_review_errors(mapping, papers)
                errors.extend(f"{chapter_id}: {source_id}: {error}" for error in issues)
                if not issues and (review := mapping.get("paper_review")):
                    if "passages" in review:
                        sections = ", ".join(
                            f"[{item['lines']}](../papers/{source_id}.qmd#L{item['lines'].replace('-', '-L')}) "
                            f"· find “{item['find']}”" for item in review["passages"]
                        )
                    else:
                        sections = ", ".join("§" + n for n in review["sections"])
                    paper_rows[source_id].append(
                        f"| [`{chapter_id}`](../{chapter['file']}) | {sections} | {review['checked_on']} | "
                        f"{qmd_escape(mapping['mapped_support'])} {qmd_escape(mapping['limits'])} | "
                        f"{qmd_escape(mapping['passage_review_note'])} |"
                    )
                if any(key in mapping for key in ("external_reading", "author_reading", "passage_correction")):
                    issues = correction_errors(mapping, by_id.get(source_id, {}), notes)
                    errors.extend(f"{chapter_id}: {source_id}: {issue}" for issue in issues)
                    if not issues and "external_reading" in mapping:
                        item = mapping["external_reading"]
                        ref = passage_refs(mapping)[0]
                        first_readings.append(
                            f"| [`{chapter_id}`](../{chapter['file']}) | [`{source_id}`](../appendices/H_external_sources.qmd#reading-{source_id}) "
                            f"| {item['checked_on']} · {item['basis'].replace('_', ' ')} | [{qmd_escape(item['location'])}]({ref}) |"
                        )
                    elif not issues and "author_reading" in mapping:
                        item = mapping["author_reading"]
                        ranges = ", ".join(
                            f"[{ref.split(':')[-1]}](../{ref.split(':')[0]}#L{ref.split(':')[-1].replace('-', '-L')})"
                            for ref in passage_refs(mapping)
                        )
                        author_readings.append(
                            f"| [`{chapter_id}`](../{chapter['file']}) | [`{source_id}`](../appendices/G_corben_source_corpus.qmd#reading-{source_id}) "
                            f"| {item['checked_on']} | {ranges} | `{item['note_sha256'][:12]}` |"
                        )
                    elif not issues:
                        correction = mapping["passage_correction"]
                        basis = correction["basis"]
                        correction_counts[basis] += 1
                        corrected_sources.add(source_id)
                        appendix = "G_corben_source_corpus" if basis == "author_note" else "H_external_sources"
                        prior = ", ".join(qmd_escape(earlier_location(ref, by_id[source_id]))
                                          for ref in correction["previous_refs"])
                        ref = passage_refs(mapping)[0]
                        location = qmd_escape(correction["location"])
                        if basis != "author_note":
                            location = f"[{location}]({ref})"
                        else:
                            location = ", ".join(r.split(".md:", 1)[-1] for r in passage_refs(mapping))
                        corrections.append(
                            f"| [`{chapter_id}`](../{chapter['file']}) | [`{source_id}`](../appendices/{appendix}.qmd#reading-{source_id}) "
                            f"| {correction['previous_revision'][:9]} · {prior} | {correction['checked_on']} · {basis.replace('_', ' ')} | {location} |"
                        )
                support = str(mapping.get("mapped_support", "")).strip()
                limits = str(mapping.get("limits", "")).strip()
                if not support:
                    errors.append(f"{chapter_id}: mapping for {source_id} missing mapped_support.")
                if not limits:
                    errors.append(f"{chapter_id}: mapping for {source_id} missing limits.")
                if passage_reviewed(mapping):
                    passage_reviewed_count += 1
                    chapter_passage_reviewed += 1
                    review_state = "passage-reviewed"
                    only_notes, counts, invalid = note_references(mapping, notes)
                    note_counts.update(counts)
                    if only_notes:
                        notes_only_pairs.add((chapter_id, source_id))
                        review_state += " (local note references only)"
                    if invalid:
                        invalid_pairs.add((chapter_id, source_id))
                        review_state += " (check location)"
                        if support_state in SUPPORT_STATES_REQUIRING_EVIDENCE:
                            errors.append(f"{chapter_id}: unresolved note location for {source_id}.")
                    for note, first, last, size in invalid:
                        lines = f"{first}–{last}" if last else first or "whole note"
                        target = f"[{note}](../sources/source_notes/{note}.md)" if size is not None else qmd_escape(note)
                        invalid_rows.append(f"| [`{chapter_id}`](../{chapter['file']}) | `{source_id}` | {target} | {lines} | {size if size is not None else 'missing'} |")
                if support_state in SUPPORT_STATES_REQUIRING_EVIDENCE and not passage_reviewed(mapping):
                    errors.append(
                        f"{chapter_id}: support state {support_state} requires passage-reviewed mapping for {source_id}."
                    )

            trace_rows.append(
                f"| `{qmd_escape(claim_id)}` | `{qmd_escape(chapter_id)}` | `{qmd_escape(source_id)}` | {qmd_escape(mapping_state)} | {qmd_escape(note_state)} | {qmd_escape('chapter listed' if chapter_listing else 'chapter listing missing')} | {qmd_escape(review_state)} |"
            )

        chapter_review_counts[chapter_id]["assigned"] = len(source_ids)
        chapter_review_counts[chapter_id]["mapped"] = len(mapping_by_source) - len(extra_mappings)
        chapter_review_counts[chapter_id]["notes"] = chapter_note_present
        chapter_review_counts[chapter_id]["listed"] = chapter_listed
        chapter_review_counts[chapter_id]["passage_reviewed"] = chapter_passage_reviewed

        actions = []
        locations = sum((chapter_id, key) in invalid_pairs for key in source_ids)
        notes_only = sum((chapter_id, key) in notes_only_pairs for key in source_ids)
        if locations:
            actions.append(f"check locations for {locations} pairs")
        if missing_mappings:
            actions.append(f"resolve {len(missing_mappings)} unmapped")
        pending = chapter_review_counts[chapter_id]["mapped"] - chapter_passage_reviewed
        if pending:
            actions.append(f"review {pending} mapped")
        if notes_only:
            actions.append(f"trace {notes_only} from notes")
        next_action = ", ".join(actions) or "verify original passages and rivals"
        chapter_rows.append(
            f"| `{qmd_escape(chapter_id)}` | {len(source_ids)} | {len(mapping_by_source) - len(extra_mappings)} | {chapter_note_present} | {chapter_listed} | {chapter_passage_reviewed} | {qmd_escape(support_state)} | {qmd_escape(next_action)} |"
        )

    if not appendix_c_has_current_counts(len(chapters), mapping_count):
        errors.append("Appendix C does not expose the current chapter/mapping count and no-promotion boundary.")

    source_rows = []
    for source_id, count in source_counts.most_common():
        source_rows.append(f"| `{qmd_escape(source_id)}` | {count} | {'yes' if source_id in notes else 'no'} |")

    if invalid_pairs:
        warnings.append(f"Check {len(invalid_rows)} note locations across {len(invalid_pairs)} assigned pairs before relying on them.")
    location_report = (
        f"{len(invalid_rows):,} references across {len(invalid_pairs):,} assignments in "
        f"{len({key for key, _ in invalid_pairs})} chapters need a check. Lines are one-based and inclusive. "
        "Recover the cited version and compare the passage with the claim before replacing a range.\n\n"
        "| Chapter | Assigned source | Note | Cited lines | Current lines |\n|---|---|---|---|---:|\n" + "\n".join(invalid_rows)
        if invalid_rows else
        "All recognized active line ranges fit the current notes. A range can still point to the wrong text. "
        "Whole-note references, other locator formats and the accuracy of the findings need separate review."
    )
    basis_counts = ", ".join(f"{basis.replace('_', ' ')} ({count})" for basis, count in sorted(correction_counts.items()))
    summary_rows = [
        f"| Chapters audited | {len(chapters)} |",
        f"| Assigned source/chapter pairs | {assigned_pairs} |",
        f"| Exact claim-source mappings | {mapping_count} |",
        f"| Unmapped assigned pairs | {unmapped_pairs} |",
        f"| Source notes present for assigned pairs | {note_present_count} |",
        f"| Source notes listing assigned chapter | {chapter_listed_count} |",
        f"| Passage-reviewed mappings recorded | {passage_reviewed_count} |",
        f"| Support-state counts | {qmd_escape(json.dumps(dict(sorted(support_counts.items()))))} |",
        f"| Validation errors | {len(errors)} |",
        f"| Warnings | {len(warnings)} |",
    ]

    error_text = "\n".join(f"- {qmd_escape(error)}" for error in errors) if errors else "- None."
    warning_text = "\n".join(f"- {qmd_escape(warning)}" for warning in warnings) if warnings else "- None."

    paper_tables = []
    for sid, entries in sorted(paper_rows.items()):
        paper_tables.append(
            f"### [`{sid}`](../papers/{sid}.qmd)\n\n"
            f"One author manuscript, {len(entries)} chapter uses. "
            f"Public source SHA-256 `{sha256(papers[sid]).hexdigest()}`.\n\n"
            "| Chapter | Sections or lines | Checked | Finding and limit | Proposed check |\n"
            "|---|---|---|---|---|\n" + "\n".join(entries)
        )
    report = f"""# Source Evidence Audit

Generated by `python3 scripts/validate_source_evidence_audit.py --write`.

Use the [chapter queue](#chapter-review-queue) to find a claim or find a source in [open assignments](#assignments-without-completed-passage-review) and [reviews that cite only local notes](#reviews-that-cite-only-local-notes). Check the [locations needing review](#locations-needing-review) before following the [source trace](#claim-source-trace).

The audit counts recorded assignments and review labels. A label alone cannot establish that a passage supports a claim. Private source text stays outside this report. No support state changes here.

## Summary

| Metric | Value |
|---|---:|
{chr(10).join(summary_rows)}

## What remains to check

Of {assigned_pairs:,} assignments, {unmapped_pairs:,} have no mapping and {mapping_count - passage_reviewed_count:,} have a mapping without an accepted passage review. The remaining {passage_reviewed_count:,} have a recorded review and at least one reference. Among those, **{len(notes_only_pairs):,} cite only local notes** using the exact path format below. The other {passage_reviewed_count - len(notes_only_pairs):,} include another form of reference, which can be a URL or a description. Neither count measures independent corroboration.

Across the recorded reviews the audit found {note_counts['notes']:,} references matching `sources/source_notes/<id>.md` with an optional line or range. Of these, {note_counts['whole']:,} name a whole note, {note_counts['in_bounds']:,} fit its present line count and {note_counts['invalid']:,} need attention. These are references. One assignment may cite several. Review actions in the chapter queue can overlap.

## Locations needing review

{location_report}

## First external readings

These {len(first_readings)} assignments previously lacked a mapping. Follow the work to its observation and the proposed check for each chapter. The links identify the editions consulted. Repeated uses of one source share its evidence.

| Chapter | Work and proposed check | Checked and basis | Passage |
|---|---|---|---|
{chr(10).join(first_readings)}

## First readings of public project notes

These {len(author_readings)} assignments cite the author’s public summaries. They count toward note-only coverage. Each link opens a proposed check or the lines that motivated it. The digest identifies the reviewed text after newline normalization. These readings provide no independent evaluation or review of an underlying paper.

| Chapter | Proposed check | Checked | Note lines | SHA-256 prefix |
|---|---|---|---|---|
{chr(10).join(author_readings)}

## Replaced note references

The {len(corrections)} corrected assignments cover {len(corrected_sources)} distinct sources. The counts by review basis are {basis_counts}. A shared paper counts once per chapter here. An earlier reference may have named a whole note or a range that the [revision search](living_update_workflow.md#recover-the-version-behind-a-note-reference) could not recover. The current locator records a fresh reading. It cannot establish which passage an earlier reader consulted.

The earlier column preserves the original level of detail. An arXiv label without a version identifies the work only. A range refers to the public note at the recorded revision. Exact strings remain in `book_structure.json` under `passage_correction.previous_refs`. Follow the source ID to the interpretation and proposed test. For author notes, the last column lists lines in the public note. No raw project export is required.

| Chapter | Source and test | Earlier revision and lines | Checked and basis | New location |
|---|---|---|---|---|
{chr(10).join(corrections)}

## Readings of public author manuscripts

Check each chapter against the cited sections of the same edition. Repeated uses share one underlying source. The last column gives an editorial proposal. Completing the reading leaves that test open.

{(chr(10) * 2).join(paper_tables) or "No section-level author manuscript readings recorded."}

## Review Policy

- A source note is drafting context, not evidence promotion.
- A claim-source mapping is a public-safe summary of why a source matters to a chapter claim, not a passage-level citation.
- A passage-reviewed mapping requires explicit passage references and a reviewed/accepted/complete passage review state in the mapping record.
- No claim should move above `argument` support until source passages, accepted evidence transitions, proof/test artifacts, or reproduced external evidence justify the narrower move.
- Raw Google Docs exports and connector-only sources remain private/local unless explicitly approved for publication.

{open_assignments(chapters, by_id)}

{note_only_reviews(chapters, by_id, notes_only_pairs)}

## Chapter Review Queue

| Chapter ID | Assigned pairs | Claim-source mappings | Source notes present | Source notes listing chapter | Passage-reviewed mappings | Support state | Next action |
|---|---:|---:|---:|---:|---:|---|---|
{chr(10).join(chapter_rows)}

## Source Load Priority

Sources are sorted by chapter assignments, including those that lack mappings. Shared references can make apparent corroboration dependent.

| Source ID | Assigned chapter count | Source note exists |
|---|---:|---|
{chr(10).join(source_rows)}

## Claim-Source Trace

| Claim ID | Chapter ID | Source ID | Mapping state | Source note state | Source-note chapter listing | Passage review state |
|---|---|---|---|---|---|---|
{chr(10).join(trace_rows)}

## Validation Errors

{error_text}

## Warnings

{warning_text}
"""
    return report, errors


def prepare_report(files, write: bool) -> str:
    report, errors = build_report()
    if errors:
        print("Source evidence audit failed:")
        for error in errors:
            print(f" - {error}")
        sys.exit(1)

    if write:
        files.write(REPORT, report)
    elif not REPORT.exists():
        print(f"{REPORT.relative_to(ROOT)} is missing; run scripts/validate_source_evidence_audit.py --write")
        sys.exit(1)
    else:
        current = REPORT.read_text(encoding="utf-8")
        if current != report:
            print(f"{REPORT.relative_to(ROOT)} is out of date; run scripts/validate_source_evidence_audit.py --write")
            sys.exit(1)

    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true", help="Write docs/source_evidence_audit.md.")
    args = parser.parse_args()

    from source_refresh import refresh
    try:
        report = refresh(ROOT, ("source-evidence", "scaffold"), lambda files: prepare_report(files, args.write),
                         write=args.write, destinations=(REPORT,))
    except (OSError, TypeError, KeyError, ValueError) as exc:
        print(f"Source evidence audit failed: {exc}")
        sys.exit(1)

    records = re.search(r"\| Assigned source/chapter pairs \| (\d+) \|", report)
    count = records.group(1) if records else "unknown"
    action = "refreshed" if args.write else "validated"
    print(f"Source evidence audit {action}: {count} assigned source/chapter pairs.")


if __name__ == "__main__":
    main()
