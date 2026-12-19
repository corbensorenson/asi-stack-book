#!/usr/bin/env python3
"""Check technical owners and narrative examples in the two glossary tables."""
from __future__ import annotations

import json
from pathlib import Path
import re

from build_human_reader_current import CONCEPT_ENTRY_POINTS, slugify

ROOT = Path(__file__).resolve().parents[1]
GLOSSARY = ROOT / "appendices/B_glossary.qmd"
MANIFEST = ROOT / "book_structure.json"


def chapter_titles() -> dict[str, str]:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    return {
        chapter["id"]: chapter["title"]
        for part in manifest["parts"] for chapter in part["chapters"]
        if chapter["file"] == f"chapters/{chapter['id']}.qmd"
    }


def check_explanations(term, slug, cell, chapters):
    """The chapter teaching an example may differ from the owner of a definition."""
    links = [link.strip() for link in cell.split(";")]
    expected = f"[{term} in the Human Reader](../reader/index.html#concept-{slug})"
    issues = []
    if links[-1] != expected:
        issues.append(f"{term} needs its Reader link {expected}")
    seen = set()
    for link in links[:-1]:
        match = re.fullmatch(r"\[([^\]]+)\]\(\.\./chapters/([a-z0-9-]+)\.qmd\)", link)
        if not match or match[2] not in chapters:
            issues.append(f"{term} has an invalid chapter link {link!r}")
            continue
        title, owner = match.groups()
        if chapters[owner] != title:
            issues.append(f"{term} should cite {chapters[owner]!r} for {owner}")
        if owner in seen:
            issues.append(f"{term} repeats {owner}")
        seen.add(owner)
    if not seen:
        issues.append(f"{term} needs at least one technical explanation")
    return issues


ESSENTIAL = ("Term", "Meaning in this book", "What it does not establish", "Canonical explanation")
REFERENCE = ("Term", "Working definition", "Owner", "Status")


def validate(source, chapters):
    issues = []
    names = set()
    headers = set()
    primary = set()
    # A second teaching entry (e.g. Revocation) can share the Lease definition.
    expected = {key: term for term, _, _, _, key in CONCEPT_ENTRY_POINTS if slugify(term) == key}
    table = None
    for number, line in enumerate(source.splitlines(), start=1):
        if not line.startswith("|"):
            table = None
            continue
        cells = tuple(cell.strip() for cell in re.split(r"(?<!\\)\|", line.strip())[1:-1])
        if not line.rstrip().endswith("|") or len(cells) != 4 or not all(cells):
            issues.append(f"line {number} must have four columns with text")
            continue
        if cells in (ESSENTIAL, REFERENCE):
            if cells in headers:
                issues.append(f"line {number} repeats a glossary header")
            table = cells
            headers.add(cells)
            continue
        if table is None:
            issues.append(f"line {number} needs a recognized glossary header")
            continue
        if all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells):
            continue
        name, definition, owner, status = cells
        if table == ESSENTIAL:
            anchor = re.fullmatch(r"\[(.+)\]\{#term-([a-z0-9-]+)\}", name)
            if not anchor:
                issues.append(f"line {number} needs a term anchor")
                continue
            name, slug = anchor.groups()
            if expected.get(slug) != name:
                issues.append(f"{name} has an incorrect term anchor")
            primary.add(slug)
            issues.extend(check_explanations(name, slug, status, chapters))
        else:
            match = re.fullmatch(r"`([a-z0-9-]+)` \[chapter\]\(\.\./chapters/\1\.qmd\)", owner)
            if not match or match[1] not in chapters:
                issues.append(f"{name} has an invalid owner {owner!r}")
            if "initial" in status.lower() or "refine after" in status.lower():
                issues.append(f"{name} has a provisional status")
            if "lineage label" in status.lower() and "lineage" not in definition.lower():
                issues.append(f"{name} must explain its lineage in the definition")
        if name.casefold() in names:
            issues.append(f"duplicate term {name}")
        names.add(name.casefold())
        if len(definition.split()) < 8:
            issues.append(f"{name} needs a fuller definition")
    for missing in sorted(expected.keys() - primary):
        issues.append(f"missing Reader term {missing}")
    if len(headers) != 2:
        issues.append("both glossary tables are required")
    if len(names) < 20:
        issues.append("expected at least 20 glossary terms")
    return issues


def main() -> None:
    source = GLOSSARY.read_text(encoding="utf-8")
    errors = validate(source, chapter_titles())
    if errors:
        raise SystemExit("Terminology ownership validation failed:\n - " + "\n - ".join(errors))
    print("Terminology ownership passed for shared terms, Reader links and individual chapter owners.")


if __name__ == "__main__":
    main()
