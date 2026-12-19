#!/usr/bin/env python3
"""Synchronize dynamic public trust counts from canonical book records.

The live chapter count, source count, and core-claim disposition counts are
authoritative in JSON. Public prose surfaces retain explanatory prose, but the
counted fragments below are regenerated so ordinary manifest additions do not
require hand-edited counters.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from build_canonical_public_status import build_status, public_status_summary_block


from projection_files import ProjectionFiles
from source_refresh import SCAFFOLD_GROUPS, refresh
from validate_source_evidence_audit import traceability_counts

ROOT = Path(__file__).resolve().parents[1]
STRUCTURE = ROOT / "book_structure.json"
INVENTORY = ROOT / "sources" / "source_inventory.json"
DISPOSITIONS = ROOT / "claim_decisions" / "v1_x_core_claim_dispositions.json"
EVIDENCE_PLAN = ROOT / "docs" / "per_chapter_evidence_plan.md"
ACTIVE_CYCLE = ROOT / "docs" / "v1_x_active_evidence_cycle.md"
NON_CORE_LEDGER = ROOT / "docs" / "non_core_evidence_ledger.md"
NO_PROMOTION_TRANSITION_DIRS = [
    ROOT / "evidence_transitions" / "v1_x_measured",
    ROOT / "evidence_transitions" / "post_v2",
    ROOT / "evidence_transitions" / "post_v2_1",
    ROOT / "evidence_transitions" / "post_v2_3",
]


def read_json(path: Path) -> object:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def replace_once(text: str, pattern: str, replacement: str, path: Path) -> str:
    updated, count = re.subn(pattern, replacement, text)
    if count != 1:
        raise ValueError(f"{path.relative_to(ROOT)}: expected one match for {pattern!r}, found {count}")
    return updated


def replace_optional(text: str, pattern: str, replacement: str) -> str:
    """Update legacy detail when present without making it a public-surface requirement."""
    updated, count = re.subn(pattern, replacement, text)
    if count > 1:
        raise ValueError(f"ambiguous optional public count: {pattern}")
    return updated


def chapter_count() -> int:
    structure = read_json(STRUCTURE)
    if not isinstance(structure, dict):
        raise TypeError("book_structure.json must contain an object")
    return sum(len(part.get("chapters", [])) for part in structure.get("parts", []))


def chapter_ids() -> list[str]:
    structure = read_json(STRUCTURE)
    if not isinstance(structure, dict):
        raise TypeError("book_structure.json must contain an object")
    return [
        str(chapter["id"])
        for part in structure.get("parts", [])
        for chapter in part.get("chapters", [])
        if isinstance(chapter, dict) and isinstance(chapter.get("id"), str)
    ]


def source_count() -> int:
    inventory = read_json(INVENTORY)
    if not isinstance(inventory, list):
        raise TypeError("sources/source_inventory.json must contain a list")
    return len(inventory)


def disposition_counts() -> tuple[int, int, int]:
    data = read_json(DISPOSITIONS)
    if not isinstance(data, dict) or not isinstance(data.get("summary"), dict):
        raise TypeError("v1_x core-claim disposition data is missing a summary")
    summary = data["summary"]
    values = (
        summary.get("manifest_chapter_core_claims"),
        summary.get("accepted_core_transition_dispositions"),
        summary.get("accepted_no_promotion_dispositions"),
    )
    if not all(isinstance(value, int) for value in values):
        raise TypeError("v1_x core-claim disposition summary has non-integer counts")
    return values  # type: ignore[return-value]


def no_promotion_side_lane_count() -> int:
    """Count accepted, non-promoting side-lane decisions from their records."""
    total = 0
    for directory in NO_PROMOTION_TRANSITION_DIRS:
        for path in directory.glob("*.json"):
            record = read_json(path)
            if not isinstance(record, dict):
                raise TypeError(f"{path.relative_to(ROOT)} must contain an object")
            if (
                record.get("transition_effect") == "no_change"
                and record.get("support_state_effect") == "blocks_promotion"
            ):
                total += 1
    return total


def sync_evidence_lane_counts(ids: list[str], files: ProjectionFiles) -> None:
    plan = files.text(EVIDENCE_PLAN)
    plan = replace_once(
        plan,
        r"active \d+-chapter evidence-lane backlog",
        f"active {len(ids)}-chapter evidence-lane backlog",
        EVIDENCE_PLAN,
    )
    if re.search(r"the other (?:[a-z-]+|\d+) remain planned-only", plan):
        plan = replace_once(
            plan,
            r"the other (?:[a-z-]+|\d+) remain planned-only",
            f"the other {len(ids) - 3} remain planned-only",
            EVIDENCE_PLAN,
        )
    elif "Unselected lanes do not receive fixtures or" not in plan:
        raise ValueError(f"{EVIDENCE_PLAN.relative_to(ROOT)}: missing current unselected-lane boundary")
    files.write(EVIDENCE_PLAN, plan)

    cycle = files.text(ACTIVE_CYCLE)
    selected_section_match = re.search(
        r"## Selected Lanes\n(.*?)\n## Planned-Only Lanes",
        cycle,
        flags=re.DOTALL,
    )
    if selected_section_match is None:
        raise ValueError(f"{ACTIVE_CYCLE.relative_to(ROOT)}: missing selected-lanes section")
    selected_ids = re.findall(
        r"^\|\s*`([^`]+)`\s*\|",
        selected_section_match.group(1),
        flags=re.MULTILINE,
    )
    selected = set(selected_ids)
    if not selected or any(chapter_id not in ids for chapter_id in selected):
        raise ValueError(f"{ACTIVE_CYCLE.relative_to(ROOT)}: selected-lane IDs are invalid")
    planned_ids = [chapter_id for chapter_id in ids if chapter_id not in selected]
    cycle = replace_once(
        cycle,
        r"leaves the other (?:[a-z-]+|\d+) chapter lanes planned-only",
        f"leaves the other {len(planned_ids)} chapter lanes planned-only",
        ACTIVE_CYCLE,
    )
    cycle = replace_once(
        cycle,
        r"\| Planned-only chapter lanes \| \d+ \|",
        f"| Planned-only chapter lanes | {len(planned_ids)} |",
        ACTIVE_CYCLE,
    )
    cycle = replace_once(
        cycle,
        r"all \d+ chapter core claims remain `argument`",
        f"all {len(ids)} chapter core claims remain `argument`",
        ACTIVE_CYCLE,
    )
    cycle = replace_once(
        cycle,
        r"No \d+-lane fixture sweep is claimed or implied",
        f"No {len(ids)}-lane fixture sweep is claimed or implied",
        ACTIVE_CYCLE,
    )
    planned_section_match = re.search(
        r"## Planned-Only Lanes\n(.*?)\n## Non-Claims",
        cycle,
        flags=re.DOTALL,
    )
    if planned_section_match is None:
        raise ValueError(f"{ACTIVE_CYCLE.relative_to(ROOT)}: missing planned-only section")
    bullets = list(re.finditer(r"^-\s*`([^`]+)`\s*$", planned_section_match.group(1), re.MULTILINE))
    if not bullets:
        raise ValueError(f"{ACTIVE_CYCLE.relative_to(ROOT)}: missing planned-only chapter list")
    first = planned_section_match.start(1) + bullets[0].start()
    last = planned_section_match.start(1) + bullets[-1].end()
    if any(not re.fullmatch(r"-[ \t]*`[^`]+`[ \t]*", line)
           for line in cycle[first:last].splitlines() if line.strip()):
        raise ValueError("unexpected prose within the planned-only chapter list")
    cycle = cycle[:first] + "\n".join(f"- `{chapter_id}`" for chapter_id in planned_ids) + cycle[last:]
    files.write(ACTIVE_CYCLE, cycle)


def library_summary(records: list[dict]) -> str:
    from sync_paper_library import paper_groups
    originals, syntheses, projects = paper_groups(records)
    return (f"The library contains {len(records)} entries. "
            f"It includes {len(originals)} original manuscripts, "
            f"{len(syntheses)} derived syntheses and {len(projects)} project working papers.")


def update_library(text, records, path):
    return replace_once(text, r"<!-- library:begin -->.*?<!-- library:end -->",
                        f"<!-- library:begin -->{library_summary(records)}<!-- library:end -->", path)


def sync_public_trust_metrics(files: ProjectionFiles | None = None) -> str:
    if files is None:
        return refresh(ROOT, SCAFFOLD_GROUPS, sync_public_trust_metrics, write=True)
    if files.exists(ROOT / ".git"):
        status = build_status()
    else:
        # Dynamic-spine fixtures copy the source tree without Git metadata.
        # The generated prose block consumes content metrics only; a zero SHA
        # and dirty state cannot be mistaken for release/deployment identity.
        status = build_status(
            source_commit_override="0" * 40,
            source_tree_state_override="dirty",
        )
    ids = chapter_ids()
    chapters = int(status["counts"]["chapters"])
    sources = int(status["counts"]["sources"])
    externally_positioned = int(status["counts"]["externally_positioned_chapters"])
    disposition_chapters = chapters
    transitions = int(status["transition_counts"]["core_no_change_dispositions"])
    no_promotions = int(status["transition_counts"]["core_no_promotion_dispositions"])
    side_lane_no_promotions = no_promotion_side_lane_count()
    if disposition_chapters != chapters:
        raise ValueError(
            "core-claim disposition count does not match manifest chapter count; "
            "write dispositions before synchronizing public metrics"
        )

    sync_evidence_lane_counts(ids, files=files)

    ledger = files.text(NON_CORE_LEDGER)
    ledger = replace_once(
        ledger,
        r"\| Chapter core claims \| All \d+ remain at `argument`\. \|",
        f"| Chapter core claims | All {chapters} remain at `argument`. |",
        NON_CORE_LEDGER,
    )
    ledger = replace_once(
        ledger,
        r"\| Accepted no-promotion side-lane decisions \| \d+ accepted `blocks_promotion` decisions; no support-state movement\. \|",
        f"| Accepted no-promotion side-lane decisions | {side_lane_no_promotions} accepted `blocks_promotion` decisions; no support-state movement. |",
        NON_CORE_LEDGER,
    )
    ledger = replace_once(
        ledger,
        r"the active manifest now has \d+ core claims, all at `argument`",
        f"the active manifest now has {chapters} core claims, all at `argument`",
        NON_CORE_LEDGER,
    )
    files.write(NON_CORE_LEDGER, ledger)

    readme_path = ROOT / "README.md"
    readme = files.text(readme_path)
    readme = replace_once(
        readme,
        r"[Tt]he inventory has \d+ public-safe records; \d+/\d+ chapters are externally positioned",
        f"The inventory has {sources} public-safe records; {externally_positioned}/{chapters} chapters are externally positioned",
        readme_path,
    )
    readme = replace_once(
        readme,
        r"The \[core-claim disposition ledger\]\(docs/core_claim_disposition_ledger\.md\) records \d+ per-chapter core-claim dispositions, \d+ accepted no-change transition dispositions, \d+ accepted no-promotion dispositions",
        f"The [core-claim disposition ledger](docs/core_claim_disposition_ledger.md) records {disposition_chapters} per-chapter core-claim dispositions, {transitions} accepted no-change transition dispositions, {no_promotions} accepted no-promotion dispositions",
        readme_path,
    )
    readme = replace_optional(
        readme,
        r"all \d+ chapter core claims, derived from `docs/per_chapter_evidence_plan\.md`",
        f"all {chapters} chapter core claims, derived from `docs/per_chapter_evidence_plan.md`",
    )
    readme = replace_optional(
        readme,
        r"\d+ of \d+ chapters currently have in-prose `ext_\*` positioning",
        f"{externally_positioned} of {chapters} chapters currently have in-prose `ext_*` positioning",
    )
    readme = replace_optional(
        readme,
        r"turn that placement audit into a \d+-chapter grounding ledger: all \d+ chapters have source-noted external positioning records",
        f"turn that placement audit into a {chapters}-chapter grounding ledger: all {externally_positioned} chapters have source-noted external positioning records",
    )
    readme = replace_optional(
        readme,
        r"All \d+ chapters now carry a `\.asi-human-only` Human Reading Path bridge",
        f"All {chapters} chapters now carry a `.asi-human-only` Human Reading Path bridge",
    )
    files.write(readme_path, readme)

    publication_path = ROOT / "docs" / "publication_readiness.md"
    publication = files.text(publication_path)
    publication = replace_once(
        publication,
        r"\d+ of \d+ chapters currently have in-prose `ext_\*` positioning",
        f"{externally_positioned} of {chapters} chapters currently have in-prose `ext_*` positioning",
        publication_path,
    )
    publication = replace_once(
        publication,
        r"currently has \d+ source-noted chapters, 0 explicit exceptions",
        f"currently has {chapters} source-noted chapters, 0 explicit exceptions",
        publication_path,
    )
    files.write(publication_path, publication)

    snapshot_path = ROOT / "docs" / "v1_0_candidate_status.md"
    snapshot = files.text(snapshot_path)
    structure = read_json(STRUCTURE)
    chapter_rows = [chapter for part in structure["parts"] for chapter in part["chapters"]]
    assigned_pairs, mapping_count, reviewed = traceability_counts(chapter_rows)
    snapshot = replace_once(
        snapshot,
        r"\| Source inventory \| \d+ public-safe source records",
        f"| Source inventory | {sources} public-safe source records",
        snapshot_path,
    )
    snapshot = replace_once(
        snapshot,
        r"\| Claim/source traceability \| \d+ assigned source/chapter pairs, \d+ exact claim-source mappings, \d+ passage-reviewed mappings",
        f"| Claim/source traceability | {assigned_pairs} assigned source/chapter pairs, {mapping_count} exact claim-source mappings, {reviewed} passage-reviewed mappings",
        snapshot_path,
    )
    from validate_v1_status_snapshot import WORD_RE, FRONT_MATTER_RE
    chapter_paths = sorted((ROOT / "chapters").glob("*.qmd"))
    chapter_texts = [files.text(path) for path in chapter_paths]
    body = sum(len(WORD_RE.findall(FRONT_MATTER_RE.sub("", text, count=1))) for text in chapter_texts)
    raw = sum(len(WORD_RE.findall(text)) for text in chapter_texts)
    snapshot = replace_once(
        snapshot, r"\| Manuscript scale \| [^|]+\|",
        f"| Manuscript scale | {len(chapter_paths)} chapter files; {body:,} chapter words excluding YAML front matter; "
        f"{raw:,} raw chapter-file words including metadata and live scaffolding |", snapshot_path)
    files.write(snapshot_path, snapshot)

    block = public_status_summary_block(status)
    for surface in (
        ROOT / "README.md",
        ROOT / "index.qmd",
        ROOT / "docs" / "v1_0_candidate_status.md",
        ROOT / "docs" / "publication_readiness.md",
    ):
        text = files.text(surface)
        if surface in (ROOT / "index.qmd", ROOT / "README.md"):
            text = update_library(text, read_json(ROOT / "papers/paper_library.json")["records"], surface)
        updated = update_status_block(text, block, surface)
        files.write(surface, updated)

    return (
        "Public trust metrics: "
        f"{chapters} chapters, {sources} sources, {transitions} core transitions, "
        f"{no_promotions} core no-promotion decisions."
    )


def update_status_block(text: str, block: str, surface: Path) -> str:
    begin, _, end = block.splitlines()
    if text.count(begin) != 1 or text.count(end) != 1:
        raise ValueError(f"expected one canonical generated-status block in {surface}")
    start = text.index(begin)
    stop = text.index(end) + len(end)
    previous = text[start:stop]
    # Only counts can change automatically. Do not discard an intervening note.
    if re.sub(r"\d+", "#", previous) != re.sub(r"\d+", "#", block):
        raise ValueError(f"review unexpected text in the generated status block in {surface}")
    return text[:start] + block + text[stop:]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Identify stale public counts without writing.")
    args = parser.parse_args()
    if args.check:
        def changes(files):
            sync_public_trust_metrics(files)
            return files.changes(ROOT)

        stale = refresh(ROOT, SCAFFOLD_GROUPS, changes, write=False)
        if stale:
            raise SystemExit(f"Stale public trust metrics: {[item['path'] for item in stale]}")
        print("Public trust metrics current.")
    else:
        print(sync_public_trust_metrics())


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as error:
        raise SystemExit(f"Public trust refresh refused: {error}") from error
