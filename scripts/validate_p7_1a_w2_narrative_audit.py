#!/usr/bin/env python3
from __future__ import annotations

import copy
import json
import re
import sys
from pathlib import Path
from typing import Any

from repository_custody import historical_files
from validate_chapter_handoffs import HANDOFF_HEADING_RE, section_body_after

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "evidence_quality/p7_1a_w2_narrative_audit.json"
STRUCTURE = ROOT / "book_structure.json"
ATOM_LEDGER = ROOT / "experiments/claim_family_terminal_coverage/results/result.json"
INDEX = ROOT / "index.qmd"
OUTLINE = ROOT / "docs/book_outline.md"
CURRENT_ROLE_MAP = ROOT / "evidence_quality/current_chapter_role_map.json"
WORD = re.compile(r"[A-Za-z0-9_`'-]+")
CLAIM = re.compile(r"\[[^\]\n]+support:\s*[^\]\n]+\]")
PROOF_TAG = re.compile(r"lean:[a-z0-9_.-]+")
ARTIFACT_REF = re.compile(r"(?:schemas|protocols)/[A-Za-z0-9_./-]+")
MATH = re.compile(r"(?s)\$\$.*?\$\$|(?<!\$)\$(?!\$).*?(?<!\$)\$(?!\$)|\\\[.*?\\\]")
EXPECTED_ROLE_COUNTS = {
    "thesis-bearing": 11,
    "load-bearing-reference": 31,
    "implementation-case": 7,
    "speculative-deferred-research": 11,
}


# These sentences identify the accepted W2 edit, whose successor chapter
# order and examples have since changed. Keep the two tests independent.
W2_REVISION = "493a3aa08308e66a342b550610b0ff9c9b31ea01"
W2_HANDOFFS = {
    "asi-is-a-stack-not-a-model": "falsifiable allocation question",
    "the-efficient-asi-hypothesis": "widens authority is an unsafe saving",
    "failure-modes-of-ungoverned-intelligence": "seeded detector pass",
}


def handoff(text: str) -> str:
    matches = list(HANDOFF_HEADING_RE.finditer(text))
    return section_body_after(text, matches[0]) if len(matches) == 1 else ""


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def manifest_rows(value: dict[str, Any]) -> list[dict[str, Any]]:
    return [chapter for part in value["parts"] for chapter in part["chapters"]]


def preservation_set(pattern: re.Pattern[str], text: str) -> set[str]:
    return {match.group(0) for match in pattern.finditer(text)}


def errors(data: dict[str, Any]) -> list[str]:
    out: list[str] = []
    audit = data["audit"]
    structure = data["structure"]
    baseline_structure = data["baseline_structure"]
    rows = manifest_rows(structure)
    baseline_rows = manifest_rows(baseline_structure)
    ids = [row["id"] for row in rows]
    if audit.get("state") != "terminal_complete" or audit.get("packet_id") != "P7.1a-W2-opening-variation-and-thesis-depth-leveling":
        out.append("packet identity or terminal state drifted")
    if audit.get("manifest_chapter_count") != 60 or len(ids) != len(set(ids)) or len(ids) < 60:
        out.append("historical or live manifest chapter denominator drifted")

    roles = audit.get("chapter_roles", {})
    if set(roles) != set(EXPECTED_ROLE_COUNTS):
        out.append("reader role vocabulary drifted")
    flattened: list[str] = []
    for role, count in EXPECTED_ROLE_COUNTS.items():
        values = roles.get(role, [])
        if len(values) != count or len(values) != len(set(values)):
            out.append(f"{role}: count or uniqueness drifted")
        flattened.extend(values)
    if (
        len(flattened) != len(set(flattened))
        or len(flattened) != audit.get("manifest_chapter_count")
        or not set(flattened).issubset(set(ids))
    ):
        out.append("chapter roles are not an exact one-role partition of the historical W2 manifest")

    phrase_data = audit.get("opening_variation", {})
    phrases = phrase_data.get("audited_phrase_families", [])
    baseline_all = "\n".join(data["baseline_chapters"].values())
    current_all = "\n".join(data["current_chapters"][chapter_id] for chapter_id in flattened)
    before = sum(baseline_all.count(phrase) for phrase in phrases)
    after = sum(current_all.count(phrase) for phrase in phrases)
    if before != phrase_data.get("baseline_occurrence_count") or after != phrase_data.get("final_occurrence_count") or after != 0:
        out.append(f"opening formula metric drifted: {before} -> {after}")

    baseline_by_id = {row["id"]: row for row in baseline_rows}
    current_by_id = {row["id"]: row for row in rows}
    for record in audit.get("depth_leveling", []):
        chapter_id = record.get("chapter_id")
        old = data["baseline_chapters"].get(chapter_id, "")
        new = data["current_chapters"].get(chapter_id, "")
        old_words = len(WORD.findall(old))
        new_words = len(WORD.findall(new))
        if old_words != record.get("baseline_word_tokens"):
            out.append(f"{chapter_id}: historical baseline word-token metric drifted: {old_words}")
        if new_words < record.get("final_word_tokens", 0):
            out.append(
                f"{chapter_id}: current word-token metric regressed below the "
                f"terminal W2 floor: {new_words} < {record.get('final_word_tokens')}"
            )
        if new_words <= old_words or new_words - old_words < 500:
            out.append(f"{chapter_id}: depth-leveling delta is not substantive")
        for heading in record.get("added_section_headings", []):
            if f"## {heading}" not in new:
                out.append(f"{chapter_id}: missing depth section {heading}")
        for pattern, label in ((CLAIM, "claim marker"), (PROOF_TAG, "proof tag"), (ARTIFACT_REF, "protocol/schema ref"), (MATH, "equation")):
            missing = preservation_set(pattern, old) - preservation_set(pattern, new)
            if missing:
                out.append(f"{chapter_id}: deleted {label}: {sorted(missing)[:3]}")
        baseline_source_ids = set(baseline_by_id[chapter_id].get("source_ids", []))
        current_source_ids = set(current_by_id[chapter_id].get("source_ids", []))
        if not baseline_source_ids.issubset(current_source_ids):
            out.append(f"{chapter_id}: an assigned baseline source ID was deleted")
        for key in ("evidence_level", "claim_label"):
            if baseline_by_id[chapter_id].get(key) != current_by_id[chapter_id].get(key):
                out.append(f"{chapter_id}: {key} moved")

    atom_count = data["atom_ledger"].get("atom_count")
    if atom_count != audit.get("protected_terminal_atom_count"):
        out.append(f"protected atom denominator drifted: {atom_count}")
    custody = audit.get("meaning_custody", {})
    zero_fields = (
        "unique_claim_markers_deleted", "assigned_source_ids_deleted", "equations_deleted",
        "proof_tags_deleted", "protocol_or_schema_refs_deleted",
        "chapter_core_support_movements", "protected_atom_rows_mutated",
    )
    if any(custody.get(field) != 0 for field in zero_fields):
        out.append("meaning-custody record claims a deletion or support movement")
    if custody.get("new_argument_sections_claim_empirical_or_formal_support") is not False or custody.get("flagship_case_structure_precommitted") is not False:
        out.append("W2 overclaims evidence or precommits the blocked flagship structure")
    if any(audit.get(key) != "none" for key in ("support_state_effect", "release_effect", "publication_effect")):
        out.append("W2 claims an unauthorized support, release, or publication effect")

    index = data["index"]
    outline = data["outline"]
    for phrase in (
        "## Chapter roles", "Thesis-bearing", "Load-bearing reference",
        "Implementation case", "Speculative research",
        "evidence_quality/current_chapter_role_map.json",
        "white-box evidence, thresholds, adversarial evaluation, safety cases, and operations",
    ):
        if phrase not in index:
            out.append(f"overview surface missing: {phrase}")
    for phrase in (
        "### Current reader-role classification",
        "P7.1a-W2 assigns every chapter in its historical 60-chapter scope",
        "evidence_quality/current_chapter_role_map.json",
    ):
        if phrase not in outline:
            out.append(f"outline role surface missing: {phrase}")
    if audit.get("overview_and_handoffs", {}).get("handoff_chapter_ids") != list(W2_HANDOFFS):
        out.append("historical W2 handoff owners changed")
    successors = {row["id"]: following for row, following in zip(rows, rows[1:])}
    for chapter_id, phrase in W2_HANDOFFS.items():
        if phrase not in handoff(data["terminal_handoffs"][chapter_id]):
            out.append(f"{chapter_id}: historical W2 handoff missing")
        body = handoff(data["current_chapters"][chapter_id])
        successor = successors.get(chapter_id)
        if not successor:
            out.append(f"{chapter_id}: missing current successor")
            continue
        label = re.escape(successor["title"])
        target = re.escape(Path(successor["file"]).name)
        if not re.search(rf"\[{label}\]\({target}(?:#[^\s)]+)?\)", body):
            out.append(f"{chapter_id}: handoff must link to the current successor {successor['file']}")
    return out


def main() -> None:
    audit = load(AUDIT)
    baseline = audit["baseline_commit"]
    structure = load(STRUCTURE)
    rows = manifest_rows(structure)
    baseline_structure = json.loads(historical_files(baseline, ["book_structure.json"], root=ROOT)["book_structure.json"])
    frozen_rows = manifest_rows(baseline_structure)
    frozen = historical_files(baseline, [row["file"] for row in frozen_rows], root=ROOT)
    current_chapters = {row["id"]: (ROOT / row["file"]).read_text(encoding="utf-8") for row in rows}
    baseline_chapters = {row["id"]: frozen[row["file"]].decode("utf-8") for row in frozen_rows}
    terminal = historical_files(W2_REVISION, [f"chapters/{key}.qmd" for key in W2_HANDOFFS], root=ROOT)
    data = {
        "terminal_handoffs": {key: terminal[f"chapters/{key}.qmd"].decode("utf-8") for key in W2_HANDOFFS},
        "audit": audit,
        "structure": structure,
        "baseline_structure": baseline_structure,
        "current_chapters": current_chapters,
        "baseline_chapters": baseline_chapters,
        "atom_ledger": load(ATOM_LEDGER),
        "current_role_map": load(CURRENT_ROLE_MAP),
        "index": INDEX.read_text(encoding="utf-8"),
        "outline": OUTLINE.read_text(encoding="utf-8"),
    }
    failures = errors(data)
    mutations = [
        ("delete role", lambda value: value["audit"]["chapter_roles"]["thesis-bearing"].pop()),
        ("duplicate role", lambda value: value["audit"]["chapter_roles"]["implementation-case"].append(value["audit"]["chapter_roles"]["thesis-bearing"][0])),
        ("restore formula", lambda value: value["current_chapters"].__setitem__("human-intent-as-a-formal-input", value["current_chapters"]["human-intent-as-a-formal-input"] + "\nThis chapter treats\n")),
        ("erase depth heading", lambda value: value["current_chapters"].__setitem__("asi-is-a-stack-not-a-model", value["current_chapters"]["asi-is-a-stack-not-a-model"].replace("## What the stack thesis commits us to", "## Removed", 1))),
        ("delete claim marker", lambda value: value["current_chapters"].__setitem__("the-efficient-asi-hypothesis", CLAIM.sub("", value["current_chapters"]["the-efficient-asi-hypothesis"], count=1))),
        ("delete source", lambda value: next(row for row in manifest_rows(value["structure"]) if row["id"] == "failure-modes-of-ungoverned-intelligence")["source_ids"].pop()),
        ("invent support effect", lambda value: value["audit"].__setitem__("support_state_effect", "promotion")),
        ("erase overview", lambda value: value.__setitem__("index", value["index"].replace("## Chapter roles", "## Removed", 1))),
        ("precommit flagship", lambda value: value["audit"]["meaning_custody"].__setitem__("flagship_case_structure_precommitted", True)),
    ]
    first = next(iter(W2_HANDOFFS))
    mutations.extend([
        ("erase terminal handoff", lambda value: value["terminal_handoffs"].__setitem__(first, "")),
        ("detach current handoff", lambda value: value["current_chapters"].__setitem__(
            first, value["current_chapters"][first].replace("## Handoff", "## Other"))),
        ("change current destination", lambda value: value["current_chapters"].__setitem__(
            first, re.sub(r"\]\([^\s)]+\.qmd(?=[#)])", "](other.qmd", value["current_chapters"][first]))),
    ])
    if not failures:
        for label, mutation in mutations:
            candidate = copy.deepcopy(data)
            mutation(candidate)
            if not errors(candidate):
                failures.append(f"negative mutation accepted: {label}")
    if failures:
        raise SystemExit("P7.1a W2 narrative audit failed:\n - " + "\n - ".join(failures))
    print(
        "P7.1a W2 narrative audit passed: 60 chapters classified "
        "(11 thesis, 31 reference, 7 implementation, 11 speculative/deferred); "
        "8 opening formulas -> 0; three central chapters deepened by "
        f"711/728/664 tokens; {len(mutations)} mutations rejected; support effect none."
    )


if __name__ == "__main__":
    main()
