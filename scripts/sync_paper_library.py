#!/usr/bin/env python3
"""Build the public Corben-paper library from an explicit publication manifest.

The manifest is the publication authority. Each record points to a private/local
canonical source for authoring custody and to a tracked exact-byte publication
copy. Reader pages are deterministic presentation projections; they may remove
front matter, demote headings, and replace unavailable image references with an
explicit notice, but they never replace the exact publication copy.
"""

from __future__ import annotations

import argparse
import hashlib
from html import escape
import json
import re
import sys
from pathlib import Path
from admission_guard import canonical_access, ordinary
from projection_files import file_identity, install_file_set
from research_bibliographies import paper_role
from search_navigation import render_search_navigation


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "papers" / "paper_library.json"
INVENTORY = ROOT / "sources" / "source_inventory.json"
STRUCTURE = ROOT / "book_structure.json"
CLOSURE = ROOT / "sources" / "corben_paper_corpus_closure.json"
RECEIPTS = ROOT / "sources" / "corben_raw_source_receipts.json"
INDEX = ROOT / "papers" / "index.qmd"
QUARTO_CONFIG = ROOT / "papers" / "_quarto.yml"

# Covers approved downloads and generated pages together (23 MB in December).
MAX_LIBRARY_BYTES = 32 * 1024 * 1024
FRONT_MATTER_RE = re.compile(r"\A---\s*\n.*?\n---\s*\n", re.DOTALL)
ATX_HEADING_RE = re.compile(r"^(#{1,5})(\s+)", re.MULTILINE)
IMAGE_RE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+[^)]*)?\)(?:\{[^}]*\})?")


def load_json(path: Path) -> object:
    ordinary(path)
    if not path.is_file() or path.stat().st_size > MAX_LIBRARY_BYTES:
        raise ValueError(f"missing or oversized paper metadata: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def yaml_string(value: object) -> str:
    return json.dumps("" if value is None else str(value), ensure_ascii=False)


def qmd_escape(value: object) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ").strip()


def html_path(qmd_path: str) -> str:
    return str(Path(qmd_path).with_suffix(".html"))


def publication_files(records: list[dict], receipts: dict) -> dict[str, tuple[int, str]]:
    """Resolve only explicitly published files. Folder contents are never authority."""
    approved = {}

    def register(path, size, sha):
        if path in approved:
            raise ValueError(f"duplicate paper file {path}")
        if type(size) is not int or size < 1 or not re.fullmatch(r"[0-9a-f]{64}", str(sha)):
            raise ValueError(f"missing paper file identity for {path}")
        approved[path] = size, sha

    for record in records:
        sid = record["source_id"]
        if not re.fullmatch(r"[a-z0-9_]+", sid):
            raise ValueError(f"invalid paper ID {sid!r}")
        path = f"papers/source/{sid}.md"
        if record.get("published_source", path) != path:
            raise ValueError(f"{sid} must publish its own manuscript")
        receipt = receipts.get(sid, {})
        register(path, record.get("bytes", receipt.get("bytes")),
                 record.get("sha256", receipt.get("sha256")))
        assets = record.get("published_assets", [])
        if not isinstance(assets, list):
            raise ValueError(f"{sid} published_assets must be an array")
        for item in assets:
            if not isinstance(item, dict) or set(item) != {"path", "bytes", "sha256"}:
                raise ValueError(f"incomplete paper asset for {sid}")
            name = item["path"]
            if (isinstance(name, str) and sid.startswith("circle_") and record.get("author_credit") == "Circle Math"
                    and name in {f"papers/source/{sid}_references.md", f"papers/assets/{sid}/figure.svg",
                                 f"papers/assets/{sid}/memory.svg"}):
                register(name, item["bytes"], item["sha256"])
                continue
            if not isinstance(name, str) or not re.fullmatch(
                rf"papers/(?:assets/{sid}/figures/[a-zA-Z0-9_.-]+\.png|source/{sid}(?:\.pdf|_claim_evidence\.json))",
                name,
            ):
                raise ValueError(f"unrecognized publication path for {sid}")
            register(name, item["bytes"], item["sha256"])
    if not approved:
        raise ValueError("empty paper selection")
    return approved


def approved_downloads() -> dict[str, tuple[int, str]]:
    receipts = {row["source_id"]: row for row in load_json(RECEIPTS)["records"]}
    return publication_files(load_json(MANIFEST)["records"], receipts)


def paper_file_errors(root: Path, approved: dict, *, authoring_tree: bool = False,
                      allow_missing: bool = False, verified: dict[Path, bytes] | None = None) -> list[str]:
    """Check both public trees before reading the manuscripts or writing projections."""
    papers = root / "papers"
    if papers.is_symlink():
        return ["unexpected link at papers"]
    found = set()
    errors = []
    for prefix in ("source", "assets"):
        folder = papers / prefix
        if folder.is_symlink() or (folder.exists() and not folder.is_dir()):
            errors.append(f"expected ordinary paper directory at papers/{prefix}")
            continue
        for path in sorted(folder.rglob("*")):
            name = path.relative_to(root).as_posix()
            if path.is_symlink():
                errors.append(f"unexpected paper link at {name}")
            elif path.is_dir():
                continue
            elif authoring_tree and path.name == ".DS_Store" and path.is_file():
                continue  # Never selected in Quarto. Rendered trees remain exact.
            elif name not in approved or not path.is_file():
                errors.append(f"undeclared paper file {name}")
            else:
                found.add(name)
                size, expected = approved[name]
                data = path.read_bytes() if path.stat().st_size == size else b""
                if len(data) != size or digest(data) != expected:
                    errors.append(f"publication bytes do not match manifest identity at {name}")
                elif verified is not None:
                    verified[path] = data
    if not allow_missing:
        errors.extend(f"missing paper file {name}" for name in sorted(set(approved) - found))
    return errors


def flatten_chapters(structure: dict) -> list[dict]:
    return [
        chapter
        for part in structure.get("parts", [])
        if isinstance(part, dict)
        for chapter in part.get("chapters", [])
        if isinstance(chapter, dict)
    ]


def chapter_owners(record: dict, structure: dict) -> list[dict]:
    routed = set(record.get("chapter_routes", []))
    return [chapter for chapter in flatten_chapters(structure)
            if chapter["id"] in routed or record["source_id"] in chapter.get("source_ids", [])]


def chapter_links(record: dict, structure: dict, *, from_paper: bool) -> list[str]:
    links = []
    for chapter in chapter_owners(record, structure):
        label = qmd_escape(chapter.get("title", chapter.get("id", "chapter")))
        file_name = Path(str(chapter["file"])).with_suffix(".html").name
        links.append(f"[{label}](../chapters/{file_name})")
    return links


def strip_front_matter(text: str) -> tuple[str, bool]:
    match = FRONT_MATTER_RE.match(text)
    if not match:
        return text, False
    return text[match.end():], True


def render_body(
    exact_bytes: bytes,
    source_dir: Path,
    *,
    canonical_asset_root: Path | None = None,
    public_asset_prefix: str | None = None,
    available: set[Path] | None = None,
) -> tuple[str, int, bool]:
    text = exact_bytes.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
    text, stripped_front_matter = strip_front_matter(text)
    text = text.replace("\\newpage", "<!-- page break in original manuscript -->")
    # Quarto's book-navigation metadata probe can misread manuscript horizontal
    # rules as nested YAML documents. Preserve the visual separator in HTML
    # while keeping the exact original bytes available in papers/source/.
    text = re.sub(r"(?m)^---\s*$", "<hr>", text)
    text = ATX_HEADING_RE.sub(lambda match: "#" + match.group(0), text)

    missing_images = 0

    def image_replacement(match: re.Match[str]) -> str:
        nonlocal missing_images
        alt, target = match.group(1).strip(), match.group(2).strip()
        if target.startswith(("http://", "https://", "data:")):
            return match.group(0)
        relative = Path(target)
        if relative.is_absolute() or ".." in relative.parts:
            missing_images += 1
            caption = alt or "Figure"
            return (
                "\n\n::: {.callout-warning title=\"Unsafe figure path withheld\"}\n"
                f"**{caption}**  \nThe original manuscript references `{target}` outside its publication root. "
                "The reference is preserved in the exact source but is not copied into the public site.\n:::\n\n"
            )
        target_path = (canonical_asset_root or source_dir) / relative
        present = target_path.is_file() if available is None else target_path in available
        if present:
            if canonical_asset_root is not None and public_asset_prefix:
                rewritten = f"{public_asset_prefix}/{relative.as_posix()}"
                return match.group(0).replace(f"]({target}", f"]({rewritten}", 1)
            return match.group(0)
        missing_images += 1
        caption = alt or "Figure"
        return (
            "\n\n::: {.callout-note title=\"Figure asset unavailable in the supplied source package\"}\n"
            f"**{caption}**  \n"
            f"The original manuscript references `{target}`, but that asset was not present in the publication source package. "
            "The reference is preserved here rather than replaced with a reconstructed image.\n"
            ":::\n\n"
        )

    text = IMAGE_RE.sub(image_replacement, text)
    # Exact source bytes retain their original whitespace. The QMD projection
    # removes incidental trailing whitespace so repository checks remain useful;
    # explicit Markdown hard breaks are retained as HTML breaks.
    normalized_lines: list[str] = []
    in_fence = False
    fence_char = ""
    fence_len = 0
    for line in text.splitlines():
        cleaned = line.rstrip(" \t")
        fence = re.match(r"^\s*(`{3,}|~{3,})", cleaned)
        if not in_fence and fence:
            in_fence = True
            fence_char = fence.group(1)[0]
            fence_len = len(fence.group(1))
        elif in_fence and re.match(rf"^\s*{re.escape(fence_char)}{{{fence_len},}}\s*$", cleaned):
            in_fence = False
        trailing = line[len(cleaned):]
        if not in_fence and cleaned and (trailing.count(" ") >= 2 or "\t" in trailing):
            cleaned += "<br>"
        normalized_lines.append(cleaned)
    text = "\n".join(normalized_lines)
    return text.strip() + "\n", missing_images, stripped_front_matter


def circle_presentation(source: bytes) -> bytes:
    """Keep package navigation and local reproduction instructions in the original download."""
    text = source.decode()
    text = text.split("\n## Reproduction\n")[0]
    text = re.sub(r"\n## Editorial handoff\n.*?(?=\n## Evidence and limits\n)", "\n", text, flags=re.S)
    text = text.replace("../../../docs/../papers/research/wo20/memory.svg", "memory.svg")
    text = re.sub(r"(?m)^\[(?:Proof status|Evidence and challenges)\]\(\.\./.*$", "", text)
    text = re.sub(r"(?<!!)\[([^]\n]+)\]\(\.\./[^)\n]+\)", r"\1", text)
    return text.encode()


def expected_page(record: dict, inventory_record: dict, structure: dict, exact_bytes: bytes,
                  *, studies: list[dict] | None = None, available: set[Path] | None = None,
                  references: bytes | None = None) -> str:
    from research_studies import PUBLIC_REGISTRY, RECORDS, study_page

    source_copy = ROOT / record["published_source"]
    circle = record.get("author_credit") == "Circle Math"
    sid = record["source_id"]
    has_figure = any(a["path"].startswith(f"papers/assets/{sid}/") for a in record.get("published_assets", []))
    canonical_asset_root = (ROOT / "papers/assets" / sid
                            if record.get("canonical_asset_root") or (circle and has_figure) else None)
    body, missing_images, stripped_front_matter = render_body(
        circle_presentation(exact_bytes) if circle else exact_bytes,
        source_copy.parent,
        available=available,
        canonical_asset_root=canonical_asset_root,
        public_asset_prefix=f"assets/{record['source_id']}" if canonical_asset_root else None,
    )
    chapter_refs = chapter_links(record, structure, from_paper=True)
    chapter_text = ", ".join(chapter_refs) if chapter_refs else "No current chapter assignment."
    if studies is None and record.get("page"):
        studies = load_json(ROOT / RECORDS)["studies"]
    related = [
        study for study in studies
        if study.get("paper") == html_path(record.get("page", ""))
    ] if record.get("page") else []
    study_links = "".join(
        f"- [{study['title']}]({PUBLIC_REGISTRY}/{study_page(study['id'])})\n"
        for study in related
    )
    if record["source_id"] == "answerability_atlas_synthesis":
        study_links += (f"- [Run the paired-world estimator on synthetic data]({PUBLIC_REGISTRY}/atlas-estimator-example.html). "
                        "The invented inputs demonstrate the correction procedure and are separate from the retained study.\n")
    followup = f"\n\n## Follow-up research\n\n{study_links.rstrip()}" if study_links else ""
    date = inventory_record.get("published") or "Date not normalized"
    updated = inventory_record.get("updated") or "Not separately recorded"
    source_type = inventory_record.get("source_type", "author paper")
    document_class = record.get("document_class", "paper_or_architecture_source")
    source_note = record.get("source_note", f"sources/source_notes/{record['source_id']}.md")
    source_note_link = "https://github.com/corbensorenson/asi-stack-book/blob/main/" + source_note
    exact_link = "source/" + Path(record["published_source"]).name
    presentation_notes = [
        "The HTML page normalizes line endings and trailing whitespace, preserves explicit Markdown hard breaks, and demotes manuscript headings beneath the page title."
    ]
    if stripped_front_matter:
        presentation_notes.append("The manuscript YAML front matter is represented by the provenance panel rather than repeated in the body.")
    if missing_images:
        presentation_notes.append(
            f"{missing_images} referenced figure asset{'s were' if missing_images != 1 else ' was'} absent from the supplied source package and "
            f"{'are' if missing_images != 1 else 'is'} marked in place."
        )
    if canonical_asset_root and not missing_images:
        presentation_notes.append("Supplied local figure assets are copied byte-for-byte and their relative paths are rewritten into this reader page.")
    if circle:
        if missing_images or has_figure != bool(IMAGE_RE.search(body)):
            raise ValueError(f"{sid}: figure does not match the manuscript")
        presentation_notes.append("The original download retains project navigation, editorial notes and local reproduction instructions omitted from this reading view.")
        if any(a["path"] == f"papers/source/{sid}_references.md" for a in record["published_assets"]):
            followup += f"\n\n[Download the original references and reading notes](source/{sid}_references.md)"
            if references is None:
                raise ValueError(f"{sid}: missing approved reading notes")
            # Only external bibliography entries belong in the HTML view.
            # The teaching draft instead cites the book's own saved task records.
            citations = [line for line in references.decode().splitlines()
                         if re.match(r"^- \[[^]]+\]\(https?://", line)]
            if citations:
                followup += " · [Browse the references](#circle-reading)"
                body += "\n## References from the reading notes {#circle-reading}\n\n" + "\n".join(citations) + "\n"
    presentation = " ".join(presentation_notes)
    status_note = record.get(
        "status_note",
        "Archived author paper; its claims retain the status and limits stated in the paper and do not inherit the living book's current evidence state.",
    )
    is_derived_synthesis = record.get("lineage_role") == "derived_book_synthesis"
    author_credit = record.get("author_credit", "Corben Sorenson — original collaborator credits preserved in the manuscript")
    callout_title = "Derived synthesis, not independent evidence" if is_derived_synthesis else "Original paper, not rewritten book prose"
    callout_body = (
        "This manuscript is a compact authorial synthesis derived from the living book and its earlier source lineage. "
        "It is published as a readable research surface, not counted as independent corroboration of the book, and cannot promote a claim by repeating material already present in its inputs."
        if is_derived_synthesis else
        "This page publishes Corben Sorenson's original source manuscript so readers can inspect the ideas that preceded or informed the living book. "
        "The text may contain historical terminology, claims, confidence, citations, or implementation status that the book later narrows, revises, tests, or rejects. "
        "Publication here establishes provenance and access—not correctness, novelty, replication, or support-state promotion."
    )
    if record.get("author_credit") and not is_derived_synthesis:
        callout_body = (
            "This page publishes a source manuscript supplied by Corben, with the manuscript's own attribution preserved. "
            "Publication establishes provenance and access, not correctness, novelty, independent replication or book support-state promotion."
        )
    route_heading = "Where this synthesis maps onto the living book" if is_derived_synthesis else "Where this paper enters the living book"
    bibliography_line = f"bibliography: ../{record['bibliography']}\nlink-citations: true\n" if record.get("bibliography") else ""
    description = (
        "Compact authorial synthesis derived from The ASI Stack and its source lineage."
        if is_derived_synthesis else
        "Original Corben Sorenson paper published as part of The ASI Stack source and lineage library."
    )
    if record.get("author_credit") and not is_derived_synthesis:
        description = "Supplied source manuscript; attribution follows the exact manuscript rather than the library's default personal credit."

    if circle:
        callout_title = "Circle Math · local draft"
        callout_body = "These examples and proposed arguments are open for review. The book uses them to test decisions under stated assumptions. They establish no deployment result or independent confirmation."
        description = f"Circle Math {document_class.replace('_', ' ')}. {record['title']}"
    return f"""---
title: {yaml_string(record['title'])}
author: {yaml_string(author_credit)}
date: {yaml_string(date)}
page-layout: article
toc: true
toc-depth: 3
number-sections: false
description: {yaml_string(description)}
{bibliography_line}---

[← Corben Papers and Architecture Sources](index.qmd)

::: {{.callout-important title="{callout_title}"}}
{callout_body}
:::

## Publication and provenance

| Field | Record |
|---|---|
| Source ID | `{qmd_escape(record['source_id'])}` |
| Source class | `{qmd_escape(source_type)}` |
| Library class | `{qmd_escape(document_class)}` |
| Manuscript date | {qmd_escape(date)} |
| Inventory updated | {qmd_escape(updated)} |
| Exact published-source SHA-256 | `{qmd_escape(record['sha256'])}` |
| Exact published-source bytes | {record['bytes']:,} |
| Exact source text | [Download/view the tracked Markdown source]({exact_link}) |
| Book's source note | [Read the bounded mining note]({source_note_link}) |
| Authorship and collaborator credits | Preserved from the exact original manuscript; this library wrapper does not replace or simplify them. |
| Rights | No new license grant. Corben Sorenson's rights are reserved; collaborator, quotation, source-title, and third-party rights remain with their holders. |

**Current publication boundary.** {qmd_escape(status_note)}

**HTML presentation note.** {qmd_escape(presentation)} The digest above applies to the linked exact source text, not to this presentation wrapper.

## {route_heading}

{chapter_text}{followup}

<hr>

## Original manuscript

{body}
""".rstrip() + "\n"


def paper_groups(records: list[dict]) -> tuple[list[dict], list[dict], list[dict]]:
    return (
        [r for r in records if paper_role(r) == "Original author paper"],
        [r for r in records if paper_role(r) == "Derived synthesis"],
        [r for r in records if paper_role(r) == "Project working paper"],
    )


def paper_entries(records: list[dict], inventory: dict[str, dict], structure: dict) -> str:
    entries = []
    for record in records:
        sid = record["source_id"]
        inv = inventory[sid]
        layer = str(inv.get("layer") or "Unclassified").replace("_", " ")
        date = inv.get("published") or "date unavailable"
        links = [
            f'<li><a href="../chapters/{escape(Path(c["file"]).stem)}.html">{escape(c["title"])}</a></li>'
            for c in chapter_owners(record, structure)
        ]
        count = len(links)
        owners = (f'<details><summary>{count} owner chapter{"s" if count != 1 else ""}</summary>'
                  f'<ul>{"".join(links)}</ul></details>' if links else '<p>No current chapter assignment.</p>')
        credit = f' · {escape(record["author_credit"])}' if record.get("author_credit") else ""
        entries.append(
            f'<article class="paper-entry" data-role="{paper_role(record)}">'
            f'<small>{paper_role(record)}{credit} · {escape(str(date))}</small>'
            f'<h3><a href="{escape(Path(record["page"]).stem)}.html">{escape(record["title"])}</a></h3>'
            f'<p class="paper-layer">{escape(layer)} · {escape(record["document_class"].replace("_", " "))}</p>'
            f'<p><code class="paper-id">{escape(sid)}</code> · SHA-256 <code>{escape(record["sha256"][:12])}…</code></p>'
            f'{owners}</article>'
        )
    return "```{=html}\n" + "\n".join(entries) + "\n```"


def expected_index(records: list[dict], inventory: dict[str, dict], structure: dict) -> str:
    original, derived, project = paper_groups(records)
    return f"""# Corben Papers and Architecture Sources

The earlier collection has **{len(original) + len(derived)} entries**. It includes
**{len(original)} original manuscripts** and **{len(derived)} derived syntheses**.
The **{len(project)} project drafts** bring the library to **{len(records)} manuscripts**.

Use an original to check what its authors proposed. Use a synthesis to
trace an idea across the book. Repeating the idea adds no independent
evidence. For the current judgment, follow an owner chapter and check
what it tested. Publication here gives access and leaves claim support unchanged.

## Find a paper

Try *compression* or *memory*. Mechanism terms come from the paper title
and source inventory. Expand **owner chapters** to follow a paper into
the book. An assignment records a connection, even when the chapter
disagrees with the paper.

```{{=html}}
<form id="paper-filters" hidden role="search" aria-label="Filter paper library">
<label>Mechanism, title or source ID<input type="search" name="terms"></label>
<label>Source role<select name="kind"><option value="">All roles</option>
<option>Original author paper</option><option>Derived synthesis</option>
<option>Project working paper</option></select></label>
<label>Owner chapter<select name="owner"><option value="">All chapters</option></select></label>
<button type="reset">Clear filters</button>
<p role="status" aria-live="polite" aria-atomic="true"></p>
</form>
<script defer src="library-filter.js"></script>
```

## Original papers and architecture sources

{paper_entries(original, inventory, structure)}

## Governed Intelligence: six-paper synthesis

These six papers reorganize the book and the earlier original manuscripts.
Check the corresponding sources before citing an observation.

{paper_entries(derived, inventory, structure)}

## Project working papers

Start with [the routing exercise](circle_selector.qmd). Which answers
could the selector actually return? The eight Circle Math drafts explore
how that question changes when labels, information and time have prices.
The papers retain their draft status.

The Answerability Atlas Project reports a retrospective study. Follow its
paper to the research record. The separate estimator example uses synthetic
inputs and cannot reproduce the retained study by itself.

{paper_entries(project, inventory, structure)}

## How to read the library

- **Check the date.** Missing manuscript dates stay open. An inventory update only dates the catalog entry.
- **Original text stays identifiable.** Every page links an exact tracked source copy and reports its SHA-256 digest and byte count.
- **Derived syntheses stay labeled.** A compact restatement of the book is separated from original source inputs and cannot increase support by repetition.
- **Book interpretation stays separate.** A provenance panel links the source note and every current chapter assignment; no paper silently becomes current book prose.
- **Historical negatives stay visible.** Deprecated or failed designs such as SpiderSynapse remain readable alongside their successors.
- **Presentation changes are disclosed.** HTML pages may normalize line endings, move YAML metadata into the provenance panel, demote headings, or mark unavailable figures. They do not pretend missing assets were recovered.
- **Credits remain authoritative.** Authorship and collaborator credits in each exact manuscript control; the library wrapper does not silently rewrite them.
- **Rights remain explicit.** Publication makes the manuscripts readable but grants no new license. Corben Sorenson's rights are reserved, while collaborator and third-party rights remain with their holders.

## Corpus boundary

This is the public **paper and architecture-source** subset, not every item Corben has supplied. Standalone conversation records, private project dumps, transient notes, credentials, and third-party documents are excluded. A manuscript may still preserve its own quoted sources, drafting history, or collaborator dialogue where those are part of the paper itself. [Appendix G](../appendices/G_corben_source_corpus.html) remains the complete public-safe Corben/local source crosswalk; entries with a paper reader route link back into this library.

New papers enter only through `papers/paper_library.json` with an explicit source ID, exact byte identity, source note, and publication path. Publication does not change any claim's evidence state.
"""


def expected_quarto_config(records: list[dict]) -> str:
    render = ["index.qmd", *[f"{record['source_id']}.qmd" for record in records]]
    original_records, synthesis_records, projects = paper_groups(records)
    sidebar = [
        "      - index.qmd",
        '      - section: "Original manuscripts"',
        "        contents:",
        *[f"          - {record['source_id']}.qmd" for record in original_records],
        '      - section: "Project working papers"',
        "        contents:",
        *[f"          - {record['source_id']}.qmd" for record in projects],
        '      - section: "Governed Intelligence synthesis"',
        "        contents:",
        *[f"          - {record['source_id']}.qmd" for record in synthesis_records],
    ]
    return "\n".join(
        [
            "# Generated by scripts/sync_paper_library.py from paper_library.json.",
            "project:",
            "  type: website",
            "  output-dir: ../_site/papers",
            "  resources:",
            '    - "library-filter.js"',
            *[f'    - "{name.removeprefix("papers/")}"' for name in sorted(publication_files(records, {}))],
            "  render:",
            *[f"    - {path}" for path in render],
            "",
            "lang: en-US",
            "",
            "website:",
            '  title: "The ASI Stack — Corben Papers"',
            '  site-url: "https://corbensorenson.github.io/asi-stack-book/papers/"',
            "  search: true",
            "  navbar:",
            "    left:",
            '      - text: "Living book"',
            "        href: ../index.html",
            '      - text: "Paper library"',
            "        href: index.qmd",
            "  sidebar:",
            '    title: "Papers and source lineage"',
            "    contents:",
            *sidebar,
            "",
            "format:",
            "  html:",
            "    theme:",
            "      - cosmo",
            "      - styles.scss",
            "    toc: true",
            "    filters:",
            "      - manuscript-presentation.lua",
            "    include-after-body:",
            "      - search-navigation.html",
            "    link-external-newwindow: true",
            "",
        ]
    )


def validate_manifest(
    data: object,
    inventory: dict[str, dict],
    closure: dict[str, dict],
    receipts: dict[str, dict],
    structure: dict,
) -> tuple[list[dict], list[str]]:
    errors: list[str] = []
    if not isinstance(data, dict) or data.get("schema_version") != "asi_stack.paper_library.v1":
        return [], ["papers/paper_library.json must use schema_version asi_stack.paper_library.v1"]
    records = data.get("records")
    if not isinstance(records, list) or not records:
        return [], ["paper library records must be a non-empty array"]
    seen: set[str] = set()
    chapter_ids = {str(chapter.get("id")) for chapter in flatten_chapters(structure)}
    hydrated: list[dict] = []
    for index, record in enumerate(records):
        if not isinstance(record, dict):
            errors.append(f"record {index} is not an object")
            continue
        source_id = str(record.get("source_id", ""))
        if not source_id or source_id in seen:
            errors.append(f"record {index} has a missing or duplicate source_id: {source_id!r}")
        seen.add(source_id)
        if source_id not in inventory:
            errors.append(f"{source_id}: missing source inventory record")
        for key in ("document_class",):
            if record.get(key) in (None, ""):
                errors.append(f"{source_id or index}: missing {key}")
        closure_record = closure.get(source_id, {})
        receipt = receipts.get(source_id, {})
        derived = dict(record)
        derived.update(
            {
                "title": inventory.get(source_id, {}).get("title", source_id),
                "canonical_source": record.get("canonical_source") or closure_record.get("raw_source", ""),
                "published_source": f"papers/source/{source_id}.md",
                "page": f"papers/{source_id}.qmd",
                "source_note": record.get("source_note") or closure_record.get("source_note", f"sources/source_notes/{source_id}.md"),
                "sha256": record.get("sha256") or receipt.get("sha256", ""),
                "bytes": record.get("bytes") or receipt.get("bytes", 0),
            }
        )
        for key in ("title", "canonical_source", "source_note", "sha256", "bytes"):
            if derived.get(key) in (None, ""):
                errors.append(f"{source_id or index}: missing derived {key}")
        for key in ("canonical_source", "published_source", "page", "source_note"):
            value = str(derived.get(key, ""))
            if value.startswith("/") or ".." in Path(value).parts:
                errors.append(f"{source_id or index}: unsafe {key} path {value!r}")
        if record.get("document_class") == "derived_synthesis_paper" and record.get("lineage_role") != "derived_book_synthesis":
            errors.append(f"{source_id}: derived synthesis paper must declare lineage_role derived_book_synthesis")
        if source_id == "answerability_atlas_synthesis" and (
            record.get("author_credit") != "Answerability Atlas Project"
            or paper_role(record) != "Project working paper"
        ):
            errors.append(f"{source_id}: preserve the project credit and working paper role")
        if source_id.startswith("circle_") and (record.get("author_credit") != "Circle Math"
                or paper_role(record) != "Project working paper"
                or record.get("document_class") not in {"teaching_draft", "research_draft", "working_manuscript"}):
            errors.append(f"{source_id}: preserve Circle Math project credit and draft status")
        unknown_routes = sorted(set(record.get("chapter_routes", [])) - chapter_ids)
        if unknown_routes:
            errors.append(f"{source_id}: unknown chapter_routes: {', '.join(unknown_routes)}")
        bibliography = record.get("bibliography")
        if bibliography:
            bibliography_path = ROOT / str(bibliography)
            ordinary(bibliography_path)
            if (not str(bibliography).startswith("papers/references/") or ".." in bibliography_path.parts
                    or not bibliography_path.is_file() or bibliography_path.is_symlink()):
                errors.append(f"{source_id}: bibliography is missing or outside papers/references")
        asset_root = derived.get("canonical_asset_root")
        if asset_root:
            value = str(asset_root)
            if not value.startswith("sources/raw/") or value.startswith("/") or ".." in Path(value).parts:
                errors.append(f"{source_id or index}: unsafe canonical_asset_root path {value!r}")
        if not re.fullmatch(r"[0-9a-f]{64}", str(derived.get("sha256", ""))):
            errors.append(f"{source_id}: sha256 must be lowercase hexadecimal")
        if not isinstance(derived.get("bytes"), int) or derived.get("bytes", 0) <= 0:
            errors.append(f"{source_id}: bytes must be a positive integer")
        hydrated.append(derived)
    return hydrated, errors


def candidate(*, check: bool) -> dict[Path, str | bytes]:
    """Validate the complete selection before touching any publication path."""
    from research_studies import RECORDS

    manifest = load_json(MANIFEST)
    raw_inventory = load_json(INVENTORY)
    structure = load_json(STRUCTURE)
    closure_data = load_json(CLOSURE)
    receipt_data = load_json(RECEIPTS)
    if not isinstance(raw_inventory, list) or not isinstance(structure, dict) or not isinstance(closure_data, dict) or not isinstance(receipt_data, dict):
        raise ValueError("source inventory must be an array; structure, closure, and receipts must be objects")
    inventory = {str(row.get("id")): row for row in raw_inventory if isinstance(row, dict) and row.get("id")}
    closure = {str(row.get("source_id")): row for row in closure_data.get("records", []) if isinstance(row, dict) and row.get("source_id")}
    receipts = {str(row.get("source_id")): row for row in receipt_data.get("records", []) if isinstance(row, dict) and row.get("source_id")}
    records, errors = validate_manifest(manifest, inventory, closure, receipts, structure)
    if errors:
        raise ValueError("\n".join(errors))

    approved = publication_files(manifest["records"], receipts)
    if sum(size for size, _ in approved.values()) > MAX_LIBRARY_BYTES:
        raise ValueError("paper downloads exceed the library budget")
    downloads = {}
    errors.extend(paper_file_errors(ROOT, approved, authoring_tree=True, allow_missing=not check,
                                    verified=downloads))
    pages = {ROOT / record["page"] for record in records}
    if INDEX in pages or len(pages) != len(records):
        errors.append("a paper page collides with another route or the library index")
    for stale in sorted(set((ROOT / "papers").glob("*.qmd")) - pages - {INDEX}):
        errors.append(f"stale page outside the paper manifest: {stale.relative_to(ROOT)}")
    if errors:
        raise ValueError("\n".join(errors))

    def include(source: Path, destination: Path) -> None:
        ordinary(source)
        size, expected = approved[destination.relative_to(ROOT).as_posix()]
        if not source.is_file() or source.stat().st_size != size:
            raise ValueError(f"missing or wrong-sized paper input: {source}")
        data = source.read_bytes()
        if len(data) != size or digest(data) != expected:
            raise ValueError(f"paper input differs from its approved bytes: {source}")
        downloads[destination] = data

    for record in records:
        sid = record["source_id"]
        source = ROOT / record["canonical_source"]
        destination = ROOT / record["published_source"]
        if not check and source.exists():
            include(source, destination)
        if destination not in downloads:
            raise ValueError(f"{sid}: missing exact manuscript")
        note = ROOT / record["source_note"]
        ordinary(note)
        if not note.is_file():
            raise ValueError(f"{sid}: missing source note {record['source_note']}")
        if record.get("canonical_asset_root"):
            prefix = f"papers/assets/{sid}/"
            references = {Path(m.group(2)).as_posix() for m in IMAGE_RE.finditer(
                downloads[destination].decode("utf-8-sig"))}
            for asset in record.get("published_assets", []):
                name = asset["path"]
                if not name.startswith(prefix):
                    continue
                relative = name.removeprefix(prefix)
                if relative not in references:
                    raise ValueError(f"{sid} does not cite {relative}")
                if ROOT / name not in downloads and not check:
                    include(ROOT / record["canonical_asset_root"] / relative, ROOT / name)

    available = {ROOT / name for name in approved}
    if missing := available - downloads.keys():
        raise ValueError(f"missing approved paper download: {min(missing)}")
    # A cited figure can be about to be installed. Resolve references from
    # the approved candidate, never from an incompletely updated directory.
    studies = load_json(ROOT / RECORDS)["studies"]
    outputs = dict(downloads)
    for record in records:
        outputs[ROOT / record["page"]] = expected_page(
            record, inventory[record["source_id"]], structure, downloads[ROOT / record["published_source"]],
            studies=studies, available=available,
            references=downloads.get(ROOT / "papers/source" / f"{record['source_id']}_references.md"))
    outputs[INDEX] = expected_index(records, inventory, structure)
    kinds = {"index.html": "Paper library guide"}
    kinds.update({f"{row['source_id']}.html": paper_role(row) for row in records})
    outputs[ROOT / "papers/search-navigation.html"] = render_search_navigation(kinds)
    outputs[QUARTO_CONFIG] = expected_quarto_config(records)
    return outputs


def synchronize(check: bool) -> list[str]:
    stage = ROOT / "build/.paper-library-incomplete"
    try:
        with canonical_access(ROOT, write=not check):
            ordinary(stage)
            if stage.exists():
                raise ValueError(f"inspect the interrupted paper library at {stage}")

            def previous():
                pages = [*(ROOT / "papers").glob("*.qmd"), QUARTO_CONFIG, ROOT / "papers/search-navigation.html"]
                return {path: file_identity(path, MAX_LIBRARY_BYTES) for path in pages}

            before = previous()
            outputs = candidate(check=check)
            if check and previous() != before:
                raise ValueError("paper pages changed while preparing the library")
            exact = frozenset(path for path, value in outputs.items() if isinstance(value, bytes))
            if check:
                return [f"{path.relative_to(ROOT)} is missing or stale"
                        for path, value in outputs.items() if path not in exact
                        and (not before.get(path) or before[path][-1] != digest(value.encode()))]
            install_file_set(ROOT, stage, QUARTO_CONFIG, outputs, lambda: candidate(check=False),
                             create_only=exact, limit=MAX_LIBRARY_BYTES, expected=before)
    except (OSError, ValueError, KeyError, TypeError) as error:
        return str(error).splitlines()
    return []


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Check generated paper-library artifacts without writing.")
    args = parser.parse_args()
    errors = synchronize(check=args.check)
    if errors:
        print("Paper library synchronization failed:")
        for error in errors:
            print(f" - {error}")
        sys.exit(1)
    mode = "validated" if args.check else "synchronized"
    count = len(load_json(MANIFEST)["records"])
    print(f"Paper library {mode}: {count} exact manuscripts or derived syntheses and HTML reader routes.")


if __name__ == "__main__":
    main()
