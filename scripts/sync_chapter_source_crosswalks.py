#!/usr/bin/env python3
"""Add manifest-assigned sources missing from chapter source crosswalks.

Generated rows preserve the strongest recorded mapping boundary: metadata-first
assignments remain metadata-first, while passage-reviewed claim mappings retain
their mapped support and limits. They are traceability supplements, never local
reproduction or support-state promotion.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


from projection_files import ProjectionFiles
from source_refresh import refresh
from validate_source_evidence_audit import NOTE_REFERENCE, passage_refs, passage_reviewed

ROOT = Path(__file__).resolve().parents[1]
STRUCTURE = ROOT / "book_structure.json"
INVENTORY = ROOT / "sources" / "source_inventory.json"
PAPER_LIBRARY = ROOT / "papers" / "paper_library.json"
BLOCK_RE = re.compile(
    r"(?ms)^### Manifest source assignment reconciliation\n.*?^<!-- manifest-source-reconciliation:end -->\n?"
)


BLOCK_HEADER = (
    "### Manifest source assignment reconciliation",
    "",
    "Check local implementation, reproduction, performance, safety and deployment separately. "
    "[What can a citation establish?](asi-is-a-stack-not-a-model.qmd#what-the-stack-thesis-commits-us-to)",
    "",
    "| Source | What the reference contributes | Where the inference stops |",
    "|---|---|---|",
)


def qmd_escape(value: object) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ").strip()


def load_records() -> tuple[list[dict], dict[str, dict]]:
    structure = json.loads(STRUCTURE.read_text(encoding="utf-8"))
    inventory = json.loads(INVENTORY.read_text(encoding="utf-8"))
    if not isinstance(structure, dict) or not isinstance(inventory, list):
        raise TypeError("book structure and source inventory must be JSON objects/arrays")
    records = [chapter for part in structure.get("parts", []) if isinstance(part, dict) for chapter in part.get("chapters", []) if isinstance(chapter, dict)]
    by_id = {str(record.get("id")): record for record in inventory if isinstance(record, dict) and record.get("id")}
    return records, by_id


def paper_records() -> dict[str, dict]:
    if not PAPER_LIBRARY.exists():
        return {}
    data = json.loads(PAPER_LIBRARY.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("records"), list):
        raise TypeError("papers/paper_library.json must contain an object with a records array")
    return {
        str(record["source_id"]): record
        for record in data["records"]
        if isinstance(record, dict) and record.get("source_id")
    }


def source_rows(source_ids: list[str], inventory: dict[str, dict], chapter: dict,
                readable_papers: dict[str, dict] | None = None) -> str:
    if readable_papers is None:
        readable_papers = paper_records()
    mappings = {
        str(row.get("source_id")): row
        for row in chapter.get("claim_source_mappings", [])
        if isinstance(row, dict) and row.get("source_id")
    }
    rows = list(BLOCK_HEADER)
    for source_id in source_ids:
        record = inventory.get(source_id, {})
        mapping = mappings.get(source_id, {})
        title = qmd_escape(
            mapping.get("crosswalk_display_title", record.get("title", "Inventory record"))
        )
        if source_id in readable_papers:
            title = f"[{title}](../papers/{source_id}.html)"
        notes = qmd_escape(record.get("notes", "Metadata-first source intake; consult the public source note."))
        mapping_reviewed = passage_reviewed(mapping)
        inventory_reviewed = record.get("source_crosswalk_review_state") == "reviewed"
        if mapping_reviewed:
            support = qmd_escape(mapping.get("mapped_support", notes))
            limits = qmd_escape(
                mapping.get(
                    "limits",
                    record.get("passage_review_limits", "The mapping remains bounded to the reviewed passages."),
                )
            )
            refs = passage_refs(mapping)
            if refs and all(NOTE_REFERENCE.fullmatch(ref) for ref in refs):
                label = "Project note only" if "author_reading" in mapping else "Source note only"
            elif source_id in readable_papers:
                paper = readable_papers[source_id]
                if paper.get("lineage_role") == "derived_book_synthesis":
                    label = "Derived synthesis"
                elif paper.get("author_credit"):
                    label = "Project working paper"
                else:
                    label = "Author manuscript"
            elif record.get("priority") == "external_literature":
                label = "External comparator"
            else:
                label = "Project material"
            punctuation = "" if title.endswith((".", "?", "!")) else "."
            rows.append(
                f"| `{source_id}` | **{label}** · {title}{punctuation} {support} "
                f"| {limits or 'Limited to the referenced passages.'} |"
            )
        elif inventory_reviewed or mapping:
            # An intake review travels with the work. Acceptance of a passage
            # for a particular claim belongs only to that chapter's mapping.
            status = "Mapped. Passage review open." if mapping else "No claim mapping."
            intake = "Reviewed at source intake. " if inventory_reviewed else ""
            limits = qmd_escape(mapping.get("limits") or record.get("passage_review_limits") or "")
            rows.append(
                f"| `{source_id}` | {title}. {intake}{qmd_escape(mapping.get('mapped_support') or notes)} "
                f"| **{status}** {limits} |"
            )
        else:
            rows.append(
                f"| `{source_id}` | Metadata-first comparator: {title}. {notes} | "
                "No passage review recorded. |"
            )
    rows.extend(["", "<!-- manifest-source-reconciliation:end -->", ""])
    return "\n".join(rows)


def without_generated_block(path: Path, text: str) -> str:
    """Refuse ambiguous boundaries instead of discarding intervening chapter prose."""
    opening = "### Manifest source assignment reconciliation"
    closing = "<!-- manifest-source-reconciliation:end -->"
    if opening not in text and closing not in text:
        return text
    block = BLOCK_RE.search(text)
    if text.count(opening) != 1 or text.count(closing) != 1 or block is None:
        raise ValueError(f"ambiguous reconciliation markers in {path}")
    body = block.group().splitlines()
    if (tuple(body[:len(BLOCK_HEADER)]) != BLOCK_HEADER or body[-1] != closing
            or any(line and not re.fullmatch(r"\| `[^|`]+` \| .* \| .* \|", line)
                   for line in body[len(BLOCK_HEADER):-1])):
        raise ValueError(f"unexpected text in generated source rows in {path}")
    return text[:block.start()] + text[block.end():]


def synchronize_chapter_source_crosswalks(write: bool = False, files: ProjectionFiles | None = None) -> int:
    if files is None:
        return refresh(ROOT, ("scaffold",), lambda plan: synchronize_chapter_source_crosswalks(True, plan),
                       write=write)
    chapters, inventory = load_records()
    papers = paper_records()
    changed = 0
    seen = set()
    for chapter in chapters:
        relative = chapter.get("file")
        if not isinstance(relative, str) or Path(relative).parent != Path("chapters") or not relative.endswith(".qmd"):
            raise ValueError(f"invalid chapter path: {relative}")
        path = ROOT / relative
        if path in seen:
            raise ValueError(f"duplicate chapter path: {relative}")
        seen.add(path)
        source_ids = chapter.get("source_ids", [])
        if (not isinstance(source_ids, list)
                or any(not isinstance(sid, str) or sid not in inventory for sid in source_ids)
                or len(source_ids) != len(set(source_ids))):
            raise ValueError(f"invalid source assignments in {relative}")
        if not files.exists(path):
            raise ValueError(f"missing chapter: {relative}")
        original = files.text(path)
        text = without_generated_block(path, original)
        headings = list(re.finditer(r"(?m)^## Source crosswalk\n", text))
        if len(headings) != 1:
            raise ValueError(f"expected one Source crosswalk in {relative}")
        section_start = headings[0].end()
        next_heading = re.search(r"(?m)^## ", text[section_start:])
        section_end = section_start + next_heading.start() if next_heading else len(text)
        section = text[section_start:section_end]
        missing = [sid for sid in source_ids if f"`{sid}`" not in section]
        updated_section = section
        if missing:
            replacement = source_rows(missing, inventory, chapter, papers)
            closing_fences = list(re.finditer(r"(?m)^:::[ \t]*$", section))
            closing = closing_fences[-1].start() if closing_fences else len(section)
            updated_section = section[:closing].rstrip() + "\n\n" + replacement + section[closing:]
        updated = text[:section_start] + updated_section + text[section_end:]
        if updated != original:
            changed += 1
            if write:
                files.write(path, updated)
    return changed


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true", help="Write missing source-crosswalk reconciliation rows.")
    args = parser.parse_args()
    try:
        changed = synchronize_chapter_source_crosswalks(write=args.write)
    except (OSError, TypeError, ValueError) as error:
        raise SystemExit(f"Chapter crosswalk refresh refused: {error}") from error
    action = "wrote" if args.write else "would write"
    print(f"Chapter source-crosswalk synchronization {action}: {changed} chapter file(s).")


if __name__ == "__main__":
    main()
