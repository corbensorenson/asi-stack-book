#!/usr/bin/env python3
from __future__ import annotations
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re

from projection_files import ProjectionFiles, manifest_bytes

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "book_structure.json"
READINGS = ROOT / "validation" / "chapter_counterarguments.json"
REPORT = ROOT / "docs/chapter_packet_contract_audit.md"
HEADINGS = [
    "Problem", "Why existing approaches are insufficient", "Core Claim",
    "Mechanism", "Interfaces", "Invariants", "Failure modes",
    "Minimum Viable Implementation", "Mature Research Target",
    "Codex test plan", "Source crosswalk", "Summary", "Handoff",
]


def chapters(value: dict) -> list[dict]:
    return [chapter for part in value["parts"] for chapter in part["chapters"]]


def section(text: str, heading: str) -> str:
    match = re.search(rf"^## {re.escape(heading)}\s*$", text, re.M | re.I)
    if not match:
        return ""
    tail = text[match.end():]
    stop = re.search(r"^## ", tail, re.M)
    return tail[:stop.start()] if stop else tail


def reading_section(text: str, record: dict) -> str:
    """Use the exact subsection when a chapter has a dedicated objection."""
    heading = record.get("section", HEADINGS[1])
    if heading == HEADINGS[1]:
        return section(text, heading)
    if heading != "Strongest objection":
        raise ValueError(f"Unsupported comparison section: {heading}")
    matches = list(re.finditer(r"^#{2,3} Strongest objection[ \t]*$", text, re.M | re.I))
    if len(matches) != 1:
        raise ValueError("Need one unambiguous Strongest objection heading")
    return re.split(r"^#{2,3} ", text[matches[0].end():], flags=re.M)[0]


def check_reading(why: str, record: dict) -> list[str]:
    """Bind both excerpts to the same argument, including the surrounding qualifications."""
    normalized = " ".join(why.split())
    errors = []
    if record.get("section_sha256") != sha256(normalized.encode()).hexdigest():
        errors.append("reviewed section changed, revisit the counterargument")
    for key in ("alternative", "discriminator"):
        quote = record.get(key)
        if not isinstance(quote, str) or len(quote.split()) < 6 or normalized.count(quote) != 1:
            errors.append(f"{key} needs one specific excerpt in the reviewed section")
    if record.get("alternative") == record.get("discriminator"):
        errors.append("alternative and discriminator need different excerpts")
    if not isinstance(record.get("reading"), str) or not record["reading"].strip():
        errors.append("missing interpretation of the comparison")
    return errors


def audit(chapter: dict, readings: dict) -> tuple[list[str], str]:
    path = ROOT / chapter["file"]
    text = path.read_text(encoding="utf-8")
    errors: list[str] = []
    for heading in HEADINGS:
        if not re.search(rf"^## {re.escape(heading)}\s*$", text, re.M | re.I):
            errors.append(f"missing heading {heading}")
    for field, minimum in (("mechanism", 3), ("interfaces", 3), ("invariants", 3), ("failure_modes", 3)):
        if not isinstance(chapter.get(field), list) or len(chapter[field]) < minimum:
            errors.append(f"manifest {field} needs at least {minimum} entries")
    for field in ("problem", "insufficient", "core_claim", "minimal_implementation", "beyond_state_of_art"):
        if not isinstance(chapter.get(field), str) or len(chapter[field].split()) < 5:
            errors.append(f"manifest {field} is missing or too thin")
    if not chapter.get("source_ids") or not chapter.get("claim_source_mappings"):
        errors.append("source route or exact claim mapping missing")
    if not chapter.get("codex_tests"):
        errors.append("test route missing")
    if not chapter.get("proof_targets") or not chapter.get("lean_module"):
        errors.append("proof route missing")
    if "```{mermaid}" not in text:
        errors.append("useful interface/lifecycle diagram missing")
    if len(section(text, "Handoff").split()) < 35:
        errors.append("handoff is too thin")
    why = section(text, HEADINGS[1])
    explicit = bool(re.search(r"^#{2,3} Strongest objection\s*$", text, re.M | re.I))
    bounded_challenge = any(token in why.lower() for token in (" objection", " but ", " however", " cannot ", " does not ", " risk"))
    if chapter["id"] in readings:
        record = readings[chapter["id"]]
        try:
            errors.extend(check_reading(reading_section(text, record), record))
        except ValueError as error:
            errors.append(str(error))
        objection_route = "paired excerpts"
    elif explicit:
        objection_route = "explicit heading"
    elif bounded_challenge:
        objection_route = "wording cue only"
    else:
        objection_route = "missing"
        errors.append("strongest objection or bounded counterargument missing")
    all_text = text.lower()
    if sum(token in all_text for token in ("authority", "lifecycle", "state", "scope", "boundary")) < 3:
        errors.append("authority/state/lifecycle boundary vocabulary too thin")
    if not chapter.get("open_evidence_gaps") and "open_evidence_gaps:" not in text:
        errors.append("weakening/evidence-change condition missing")
    return errors, objection_route


def render(rows: list[tuple[dict, list[str], str]], readings: dict, parts: list[dict]) -> str:
    lines = [
        "# How would you test the argument?", "", "Updated December 13, 2026", "",
        "Pick a chapter. Read the linked passage and write down the best alternative you can defend. "
        "Before opening the evidence, predict an outcome that would make you choose that alternative. "
        "Decide what you would do if the available data could support either explanation.", "",
        "For example, a second stream solves one more task. You still need the elapsed time to decide "
        "whether it delivers more useful work per second. Try the "
        "[break-even calculation](../chapters/fast-generation-architectures.qmd#theseus-task-comparison) "
        "before looking at the imported counts.", "",
        "Each chapter link opens the relevant argument. In the last column, **Claim** takes you to the "
        "evidence matrix and **Challenge** gives you a second question about the same claim.", "",
    ]
    for part in parts:
        anchor = part["title"].lower().replace(",", "").replace(" ", "-")
        lines.append(f"- [{part['title']}](#{anchor})")
    lines.append("")
    owners = {c["id"]: part["title"] for part in parts for c in part["chapters"]}
    last = None
    for chapter, errors, route in rows:
        key = chapter["id"]
        if owners[key] != last:
            last = owners[key]
            lines.extend([f"## {last}", "", "| Argument | What would change your mind? | Appendix C |",
                          "|---|---|---|"])
        record = readings.get(key, {})
        prompt = record.get("reading", "Inspect the argument in context.")
        heading = record.get("section", HEADINGS[1]) if route != "explicit heading" else "Strongest objection"
        anchor = heading.lower().replace(" ", "-")
        link = f"[{chapter['title']}](../{chapter['file']}#{anchor})"
        matrix = "../appendices/C_claim_evidence_matrix.qmd"
        links = f"[Claim]({matrix}#{key}.core) · [Challenge]({matrix}#challenge-{key})"
        lines.append(f"| {link} | {prompt} | {links} |")
    passed = sum(not errors for _, errors, _ in rows)
    lines.extend(["", "## What the checks establish", "",
                  f"{passed} of {len(rows)} chapters pass the structural checks. "
                  f"The [reading record](../validation/chapter_counterarguments.json) pairs excerpts in {len(readings)} chapters. "
                  "Each pair comes from the same section. Changes to the surrounding argument trigger another reading.", "",
                  "The questions suggest comparisons. They do not establish an experimental outcome, "
                  "an independent review or a reader’s ability to transfer the idea to a new case.", ""])
    return "\n".join(lines)


def build_report() -> str:
    value = json.loads(MANIFEST.read_text(encoding="utf-8"))
    readings = json.loads(READINGS.read_text(encoding="utf-8"))
    active = chapters(value)
    extra = readings.keys() - {chapter["id"] for chapter in active}
    failures = [f"unknown chapter in counterarguments: {key}" for key in sorted(extra)]
    rows = []
    for chapter in active:
        errors, route = audit(chapter, readings)
        rows.append((chapter, errors, route))
        if errors:
            failures.append(f"{chapter['id']}: {', '.join(errors)}")
    if failures:
        raise SystemExit("Chapter packet contract audit failed:\n - " + "\n - ".join(failures))
    return render(rows, readings, value["parts"])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    previous = manifest_bytes(REPORT)
    body = build_report()
    if previous != body.encode():
        if not args.write:
            raise SystemExit("docs/chapter_packet_contract_audit.md is stale. Run with --write.")

        def check(staged: Path) -> None:
            if (manifest_bytes(staged) != body.encode() or manifest_bytes(REPORT) != previous
                    or build_report() != body):
                raise ValueError("Chapter packet inputs or report changed during generation")

        ProjectionFiles().write(REPORT, body, check_stage=check)
    print("Chapter packet contract audit passed. Structural report current.")


if __name__ == "__main__":
    main()
