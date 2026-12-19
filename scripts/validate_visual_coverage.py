#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]

MERMAID_BLOCK_RE = re.compile(r"```(?:\{mermaid\}|mermaid)\s*\n(.*?)\n```", re.DOTALL)
MERMAID_EDGE_RE = re.compile(r"(-->|---|-.->|==>|->>|-->>|-\)|--\)|-x|--x|--o)")
MERMAID_LABELED_EDGE_RE = re.compile(
    r"("
    r"[-.=]+\s*(?:\"[^\"]+\"|\|[^|]+\|)\s*[-.=]*>"
    r"|[-.=]+>\|[^|]+\|"
    r"|--[ \t]+[^>\n|\"]+?[ \t]+-->"
    r"|\b[A-Za-z][A-Za-z0-9_]*\s*[-]+>>\s*[A-Za-z][A-Za-z0-9_]*\s*:"
    r")"
)
MERMAID_NODE_RE = re.compile(r"\b([A-Za-z][A-Za-z0-9_]*)\s*(?=[\[\(\{])")
MERMAID_DECL_RE = re.compile(r"^\s*(participant|actor|boundary|control|entity|database|collections|queue)\s+([A-Za-z][A-Za-z0-9_]*)\b", re.IGNORECASE)
DIAGRAM_WALKTHROUGH_RE = re.compile(
    r"\*\*((?:"
    r"How to read (?:the|this) [^:\n*]{3,80}|"
    r"Reading (?:the|this) [^:\n*]{3,80}|"
    r"What (?:the|this) [^:\n*]{3,80} shows"
    r")):\*\*",
    re.IGNORECASE,
)
DIAGRAM_NOTE_REQUIRED_PARTS = {
    "foundations-alignment-governance",
    "planning-memory-reasoning-execution",
    "routing-compression-representation-substrates",
    "evidence-implementation-living-book",
}

MIN_DIAGRAM_EDGES = 6
MIN_DIAGRAM_NODES = 7
MIN_LABELED_EDGES = 2


def fail(errors: list[str]) -> None:
    for error in errors:
        print(error)
    sys.exit(1)


def diagram_stats(block: str) -> tuple[int, int, int, int]:
    lines = [
        line.strip()
        for line in block.splitlines()
        if line.strip() and not line.strip().startswith(("%%", "accTitle:", "accDescr:"))
    ]
    edges = sum(len(MERMAID_EDGE_RE.findall(line)) for line in lines)
    labeled_edges = sum(len(MERMAID_LABELED_EDGE_RE.findall(line)) for line in lines)
    nodes: set[str] = set()
    for line in lines:
        nodes.update(MERMAID_NODE_RE.findall(line))
        declaration = MERMAID_DECL_RE.match(line)
        if declaration:
            nodes.add(declaration.group(2))
    return len(lines), edges, len(nodes), labeled_edges


def is_substantive_diagram(block: str) -> bool:
    _, edge_count, node_count, labeled_edge_count = diagram_stats(block)
    return (
        edge_count >= MIN_DIAGRAM_EDGES
        and node_count >= MIN_DIAGRAM_NODES
        and labeled_edge_count >= MIN_LABELED_EDGES
    )


def diagram_errors(text: str) -> list[str]:
    """Check the rendered-book contract separately from graph complexity."""
    errors = []
    for number, match in enumerate(MERMAID_BLOCK_RE.finditer(text), 1):
        if not match[0].startswith("```{mermaid}"):
            errors.append(f"Diagram {number} is a code sample. Use a Quarto {{mermaid}} block.")
        block = match[1]
        if not re.match(r"^%%\|[ \t]*fig-cap:", block):
            errors.append(f"Diagram {number} must start with a Quarto figure caption.")
        fields = []
        for key in (r"%%\|\s*fig-cap", "accTitle", "accDescr"):
            values = re.findall(r"^[ \t]*" + key + r":[ \t]*(.*)$", block, re.MULTILINE)
            if len(values) == 1:
                fields.append(values[0].strip().strip('"').strip())
        if len(set(fields)) != 3 or not all(fields):
            errors.append(f"Diagram {number} needs a distinct caption, accessible title and description.")
    return errors


def main() -> None:
    errors: list[str] = []

    structure = json.loads((ROOT / "book_structure.json").read_text(encoding="utf-8"))
    checked = 0
    diagrams = 0
    diagram_labels: dict[str, list[str]] = {}
    for part in structure.get("parts", []):
        for chapter in part.get("chapters", []):
            path = ROOT / chapter["file"]
            text = path.read_text(encoding="utf-8", errors="ignore")
            blocks = MERMAID_BLOCK_RE.findall(text)
            if not blocks:
                errors.append(f"Chapter lacks a Mermaid interface/lifecycle diagram: {chapter['file']}")
                continue
            checked += 1
            diagrams += len(blocks)
            errors.extend(f"{chapter['file']} {issue}" for issue in diagram_errors(text))
            if not any(is_substantive_diagram(block) for block in blocks):
                best = max((diagram_stats(block) for block in blocks), default=(0, 0, 0, 0))
                errors.append(
                    "Chapter Mermaid diagram is too thin: "
                    f"{chapter['file']} "
                    f"(best lines={best[0]}, edges={best[1]}, nodes={best[2]}, labeled_edges={best[3]}; "
                    f"minimum edges={MIN_DIAGRAM_EDGES}, "
                    f"nodes={MIN_DIAGRAM_NODES}, labeled_edges={MIN_LABELED_EDGES})"
                )
            label_matches = DIAGRAM_WALKTHROUGH_RE.findall(text)
            if part.get("id") in DIAGRAM_NOTE_REQUIRED_PARTS and not label_matches:
                errors.append(
                    "Chapter in a diagram-note-ratcheted part lacks a diagram walkthrough note "
                    "for reader/audio accessibility: "
                    f"{chapter['file']}"
                )
            for label in label_matches:
                diagram_labels.setdefault(label.lower(), []).append(chapter["file"])

    for label, files in sorted(diagram_labels.items()):
        if len(files) > 1:
            errors.append(
                "Diagram walkthrough label is reused; make labels chapter-specific: "
                f"{label!r} in {', '.join(files)}"
            )

    index = (ROOT / "index.qmd").read_text(encoding="utf-8", errors="ignore")
    hero = ROOT / "assets" / "images" / "asi-stack-hero.png"
    if "assets/images/asi-stack-hero.png" not in index:
        errors.append("index.qmd does not reference the landing-page hero image.")
    if not hero.exists():
        errors.append("Landing-page hero image is missing: assets/images/asi-stack-hero.png")

    if errors:
        fail(errors)

    print(
        f"Visual coverage validation passed for {diagrams} diagrams in {checked} chapters. "
        f"Diagram walkthrough notes required for {len(DIAGRAM_NOTE_REQUIRED_PARTS)} part(s)."
    )


if __name__ == "__main__":
    main()
