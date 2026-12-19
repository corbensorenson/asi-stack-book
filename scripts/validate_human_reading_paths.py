#!/usr/bin/env python3
"""Validate per-chapter Human Reading Path blocks.

The live book uses `.asi-human-only` fenced divs to provide interested-human
orientation while keeping the default AI/research view dense and auditable.
Every manifest chapter should have exactly one Human Reading Path block, and
reader-edition generation should unwrap that block into ordinary prose.
"""

from __future__ import annotations

import json
import re
import sys
import tempfile
from pathlib import Path

import build_reader_edition
from validate_live_human_view_status_ledger import CONCRETE_LENS_RE, MIN_ORIENTATION_WORDS, orientation_words

ROOT = Path(__file__).resolve().parents[1]
HUMAN_CLASS = "asi-human-only"
HUMAN_HEADING = "## Human Reading Path"
MAX_BRIDGE_WORDS = 230
MIN_OPENING_SENTENCE_WORDS = 11
MIN_CLOSING_SENTENCE_WORDS = 11
SHORT_SENTENCE_WORDS = 13
TAIL_SENTENCES_CHECKED = 5
MAX_SHORT_TAIL_SENTENCES = 3
WORD_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9'_-]*")
OPEN_RE = re.compile(r"^(:{3,})\s+\{([^}]*)\}\s*$")
CLOSE_RE = re.compile(r"^(:{3,})\s*$")
BANNED_BRIDGE_PHRASES = (
    "For a human reader",
    "For the reader",
    "This chapter",
    "The reader should",
    "reader should",
    "The human point",
    "The human intuition",
    "The human reason",
    "The human test",
    "The human caveat",
    "The human promise",
    "The next question is",
    "the book",
    "this book",
    "Part I",
    "Part II",
    "Part III",
    "Part IV",
    "previous chapter",
    "previous chapters",
    "previous layers",
    "first two chapters",
    "first half",
    "closing move",
    "begins by",
    "ended by",
)
BANNED_TEMPLATE_BRIDGE_PHRASES = (
    "The useful",
    "The practical",
    "The point is",
    "useful only when",
    "The mature test",
    "The mature version is",
)
BANNED_BRIDGE_PATTERNS = (
    (re.compile(r"\bchapter\b", re.IGNORECASE), "chapter meta-language"),
)


def load_structure() -> dict:
    value = json.loads((ROOT / "book_structure.json").read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise TypeError("book_structure.json must contain an object")
    return value


def flatten_chapters(structure: dict) -> list[dict]:
    chapters: list[dict] = []
    for part in structure.get("parts", []):
        if not isinstance(part, dict):
            continue
        for chapter in part.get("chapters", []):
            if isinstance(chapter, dict):
                merged = dict(chapter)
                merged["_part_id"] = part.get("id", "")
                chapters.append(merged)
    return chapters


def fenced_div_classes(attributes: str) -> set[str]:
    return {match.group(1) for match in re.finditer(r"\.([A-Za-z0-9_-]+)", attributes)}


def extract_human_blocks(text: str) -> list[dict[str, object]]:
    lines = text.splitlines()
    blocks: list[dict[str, object]] = []
    active: dict[str, object] | None = None

    for index, line in enumerate(lines, start=1):
        if active is None:
            open_match = OPEN_RE.match(line)
            if not open_match:
                continue
            if HUMAN_CLASS not in fenced_div_classes(open_match.group(2)):
                continue
            active = {
                "start": index,
                "fence": len(open_match.group(1)),
                "lines": [],
            }
            continue

        close_match = CLOSE_RE.match(line)
        if close_match and len(close_match.group(1)) >= int(active["fence"]):
            blocks.append(
                {
                    "start": active["start"],
                    "end": index,
                    "text": "\n".join(active["lines"]),
                }
            )
            active = None
            continue

        active["lines"].append(line)  # type: ignore[index]

    if active is not None:
        blocks.append(
            {
                "start": active["start"],
                "end": None,
                "text": "\n".join(active["lines"]),  # type: ignore[index]
            }
        )

    return blocks


def word_count(text: str) -> int:
    return len(WORD_RE.findall(re.sub(r"```.*?```", " ", text, flags=re.DOTALL)))


def sentences(text: str) -> list[str]:
    return [sentence.strip() for sentence in re.split(r"(?<=[.!?])\s+", normalize_text(text)) if sentence.strip()]


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip())


def reader_bridge_text(block_text: str) -> str:
    lines = [line for line in block_text.splitlines() if line.strip() != HUMAN_HEADING]
    return normalize_text("\n".join(lines))


def reader_narrative_text(block_text: str) -> str:
    """Return the original bridge prose without its chapter-specific lens.

    Sentence-shape and meta-language checks apply to the narrative itself. The
    Concrete lens is separately required and uniqueness-checked; folding it into
    the opening-sentence probe would make the label, rather than the prose,
    determine the result.
    """

    return normalize_text(CONCRETE_LENS_RE.sub("", bridge_body(block_text), count=1))


def bridge_body(block_text: str) -> str:
    return "\n".join(line for line in block_text.splitlines() if line.strip() != HUMAN_HEADING).strip()


def concrete_lens(block_text: str) -> str:
    body = bridge_body(block_text)
    match = CONCRETE_LENS_RE.match(body)
    if not match or body.count("**Concrete lens.**") != 1:
        return ""
    return normalize_text(match.group("lens"))


def heading_line(text: str, heading: str) -> int | None:
    matches = [index for index, line in enumerate(text.splitlines(), start=1)
               if line.strip() == heading]
    return matches[0] if len(matches) == 1 else None


def heading_order_ok(text: str, block: dict[str, object]) -> bool:
    status = heading_line(text, "## Chapter status")
    drafting = heading_line(text, "## Drafting guardrail")
    problem = heading_line(text, "## Problem")
    start_line = int(block["start"])
    if status is None or drafting is None or problem is None or block["end"] is None:
        return False
    if int(block["end"]) >= problem or status >= drafting:
        return False
    if drafting < start_line:
        return True
    # A decision can precede both inventories if the opening still gives
    # a direct route to the evidence. Never split the pair around the bridge.
    lead = "\n".join(text.splitlines()[:start_line - 1])
    lead = re.sub(r"```.*?```|~~~.*?~~~|<!--.*?-->|`[^`]*`", "", lead, flags=re.DOTALL)
    return problem < status and bool(re.search(r"(?<!!)\[\s*\w[^\]\n]*\]\(#chapter-status\)", lead))


def validate_source_chapters(chapters: list[dict]) -> tuple[list[dict[str, object]], list[str]]:
    records: list[dict[str, object]] = []
    errors: list[str] = []
    for chapter in chapters:
        chapter_id = str(chapter.get("id", ""))
        relative = str(chapter.get("file", ""))
        path = ROOT / relative
        text = path.read_text(encoding="utf-8", errors="ignore")
        blocks = extract_human_blocks(text)

        reading_blocks = [block for block in blocks if HUMAN_HEADING in str(block["text"])]
        if len(reading_blocks) != 1:
            errors.append(
                f"{relative}: expected exactly one {HUMAN_HEADING} .{HUMAN_CLASS} block, "
                f"found {len(reading_blocks)} among {len(blocks)} human-only blocks."
            )
            continue

        block = reading_blocks[0]
        block_text = str(block["text"])
        bridge_text = reader_bridge_text(block_text)
        narrative_text = reader_narrative_text(block_text)
        lens = concrete_lens(block_text)
        words = word_count(bridge_text)
        record = {
            "chapter_id": chapter_id,
            "file": relative,
            "start_line": block["start"],
            "word_count": words,
            "concrete_lens": lens,
        }
        records.append(record)

        if block["end"] is None:
            errors.append(f"{relative}: .{HUMAN_CLASS} block is not closed.")
        if HUMAN_HEADING not in block_text:
            errors.append(f"{relative}: .{HUMAN_CLASS} block must contain {HUMAN_HEADING!r}.")
        if not heading_order_ok(text, block):
            errors.append(
                f"{relative}: Human Reading Path must precede Problem. Keep Chapter status and "
                "Drafting guardrail in order before the bridge or after Problem with an opening "
                "link to #chapter-status."
            )
        orientation = orientation_words(text, bridge_body(block_text))
        if orientation < MIN_ORIENTATION_WORDS:
            errors.append(f"{relative}: Opening and bridge have {orientation} words. "
                          f"Minimum is {MIN_ORIENTATION_WORDS}.")
        if words > MAX_BRIDGE_WORDS:
            errors.append(f"{relative}: Human Reading Path has {words} words; maximum is {MAX_BRIDGE_WORDS}.")
        if not lens:
            errors.append(f"{relative}: Human Reading Path requires exactly one non-empty Concrete lens.")
        bridge_sentences = sentences(narrative_text)
        if not bridge_sentences:
            errors.append(f"{relative}: Human Reading Path needs prose after the Concrete lens.")
        else:
            opening_words = word_count(bridge_sentences[0])
            if opening_words < MIN_OPENING_SENTENCE_WORDS:
                errors.append(
                    f"{relative}: Human Reading Path opening sentence has {opening_words} words; "
                    f"minimum is {MIN_OPENING_SENTENCE_WORDS}."
                )
            closing_words = word_count(bridge_sentences[-1])
            if closing_words < MIN_CLOSING_SENTENCE_WORDS:
                errors.append(
                    f"{relative}: Human Reading Path closing sentence has {closing_words} words; "
                    f"minimum is {MIN_CLOSING_SENTENCE_WORDS}."
                )
            tail_sentence_word_counts = [word_count(sentence) for sentence in bridge_sentences[-TAIL_SENTENCES_CHECKED:]]
            short_tail_sentences = sum(
                1 for count in tail_sentence_word_counts if count <= SHORT_SENTENCE_WORDS
            )
            if short_tail_sentences > MAX_SHORT_TAIL_SENTENCES:
                errors.append(
                    f"{relative}: Human Reading Path ends with {short_tail_sentences} short sentences "
                    f"in its final {TAIL_SENTENCES_CHECKED}; maximum is {MAX_SHORT_TAIL_SENTENCES}."
                )
        if "::: " in block_text or f".{HUMAN_CLASS}" in block_text:
            errors.append(f"{relative}: Human Reading Path text contains a nested fenced-div marker.")
        normalized_block = narrative_text.lower()
        for phrase in BANNED_BRIDGE_PHRASES:
            if phrase.lower() in normalized_block:
                errors.append(f"{relative}: Human Reading Path uses meta-reader phrase {phrase!r}.")
        normalized_bridge = narrative_text.lower()
        for phrase in BANNED_TEMPLATE_BRIDGE_PHRASES:
            if phrase.lower() in normalized_bridge:
                errors.append(f"{relative}: Human Reading Path uses repeated bridge formula {phrase!r}.")
        for pattern, label in BANNED_BRIDGE_PATTERNS:
            if pattern.search(narrative_text):
                errors.append(f"{relative}: Human Reading Path uses {label}.")
        for forbidden in ("## Chapter status", "## Drafting guardrail", "## Codex test plan", "## Source crosswalk"):
            if forbidden in block_text:
                errors.append(f"{relative}: Human Reading Path contains live-only heading {forbidden!r}.")

    return records, errors


def expected_reader_prose(text: str, site_url: str) -> str:
    """Keep exact link labels and paths when a bridge points outside the edition."""
    projected, _ = build_reader_edition.humanize_reader_chapter_meta_terms(text)
    # The standalone reader does not package the reference site's products.
    # Compare against the exact expected URL so a different target still fails.
    return projected.replace("](../products/", f"]({site_url.rstrip('/')}/products/")


def validate_generated_reader(chapters: list[dict]) -> list[str]:
    errors: list[str] = []
    site_url = load_structure()["site_url"]
    with tempfile.TemporaryDirectory(prefix="asi-human-reader-paths-") as temp_dir:
        output_dir = Path(temp_dir)
        build_reader_edition.generate(output_dir, "reader_release")
        for chapter in chapters:
            relative = str(chapter.get("file", ""))
            path = output_dir / relative
            if not path.exists():
                errors.append(f"{relative}: generated reader chapter missing.")
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            heading_count = text.count(HUMAN_HEADING)
            if heading_count != 0:
                errors.append(f"{relative}: generated reader chapter should hide Human Reading Path heading, found {heading_count}.")
            if f".{HUMAN_CLASS}" in text:
                errors.append(f"{relative}: generated reader chapter still contains .{HUMAN_CLASS} marker.")
            source_text = (ROOT / relative).read_text(encoding="utf-8", errors="ignore")
            source_blocks = [
                block for block in extract_human_blocks(source_text)
                if HUMAN_HEADING in str(block["text"])
            ]
            if len(source_blocks) == 1:
                expected_bridge = reader_narrative_text(str(source_blocks[0]["text"]))
                projected = expected_reader_prose(expected_bridge, site_url)
                if projected and projected not in normalize_text(text):
                    errors.append(f"{relative}: generated reader chapter lost Human Reading Path bridge prose.")
                lens = concrete_lens(str(source_blocks[0]["text"]))
                projected_lens = expected_reader_prose(lens, site_url)
                if projected_lens and projected_lens not in normalize_text(text):
                    errors.append(f"{relative}: generated reader chapter lost its Concrete lens.")
    return errors


def main() -> None:
    chapters = flatten_chapters(load_structure())
    records, errors = validate_source_chapters(chapters)
    lenses = [str(record.get("concrete_lens", "")) for record in records]
    if len(lenses) != len(set(lenses)):
        errors.append("Human Reading Path Concrete lenses must be unique across canonical chapters.")
    errors.extend(validate_generated_reader(chapters))

    if errors:
        print("Human Reading Path validation failed:")
        for error in errors:
            print(f" - {error}")
        sys.exit(1)

    min_words = min((int(record["word_count"]) for record in records), default=0)
    max_words = max((int(record["word_count"]) for record in records), default=0)
    print(
        "Human Reading Path validation passed: "
        f"{len(records)} chapters, {len(set(lenses))} unique Concrete lenses, "
        f"bridge range {min_words}-{max_words} words."
    )


if __name__ == "__main__":
    main()
