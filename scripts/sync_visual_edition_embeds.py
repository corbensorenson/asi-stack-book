#!/usr/bin/env python3
"""Check or reconcile governed YouTube embeds and adjacent transcripts."""

from __future__ import annotations

import argparse
import html
import json
import re
from pathlib import Path

from visual_chapter_source import canonicalize_chapter_source
from admission_guard import canonical_access, ordinary
from book_rehearsal import remove_workspace
from projection_files import install_text_set
from validation_runtime import execute_guarded, run_directory


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "visual_edition/manifest.json"
PREVIEW_BINDINGS = ROOT / "visual_edition/youtube_preview_bindings.json"
INDEX = ROOT / "index.qmd"
BEGIN = "<!-- BEGIN MANAGED VISUAL ABSTRACT:{chapter_id} -->"
END = "<!-- END MANAGED VISUAL ABSTRACT:{chapter_id} -->"
ROSTER_BEGIN = "<!-- BEGIN MANAGED VISUAL PREVIEW ROSTER -->"
ROSTER_END = "<!-- END MANAGED VISUAL PREVIEW ROSTER -->"


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def transcript_body(path: Path) -> str:
    ordinary(path)
    if path.stat().st_size > 1024 * 1024:
        raise ValueError("descriptive transcript exceeds 1 MiB")
    value = path.read_text(encoding="utf-8").strip()
    value = re.sub(r"^# [^\n]+\n+", "", value, count=1)
    work = run_directory(ROOT, "transcript-check")
    owned = work.lstat()
    source = work / "input.md"
    log = work / "output.html"
    try:
        source.write_text(value, encoding="utf-8")
        result = execute_guarded(
            ["quarto", "pandoc", "--from", "gfm", "--to", "html", source.name],
            source_root=work, cwd=work, timeout=30, log=log, stderr_log=work / "stderr.log",
            max_log_bytes=2 * 1024 * 1024,
        )
    finally:
        source.unlink(missing_ok=True)
    if result["status"] != "passed" or result["log_truncated"]:
        reason = result["diagnostic_id"] if result["status"] != "passed" else "truncated output"
        raise ValueError(f"Pandoc {reason}. Inspect {work}")
    rendered = log.read_text(encoding="utf-8").strip()
    remove_workspace(work, owned)
    # Raw HTML headings remain inside <details>; Markdown headings would be
    # sectionized by the outer Quarto render and escape the disclosure widget.
    rendered = rendered.replace("<h2", '<h3 class="asi-visual-transcript-heading"')
    rendered = rendered.replace("</h2>", "</h3>")
    return rendered


def render_block(packet: dict, preview: dict | None = None) -> str:
    chapter_id = packet["chapter_id"]
    youtube_id = (
        preview["video_id"] if preview is not None
        else packet["youtube"]["video_id"]
    )
    title = html.escape(packet["quarto_embed"]["frame_title"], quote=True)
    aria = html.escape(packet["quarto_embed"]["aria_label"], quote=True)
    transcript = transcript_body(ROOT / packet["artifacts"]["descriptive_transcript"])
    preview_class = (
        " .asi-visual-abstract--preview" if preview is not None else ""
    )
    heading = "Visual abstract preview" if preview is not None else "Visual abstract"
    preview_notice = ""
    if preview is not None:
        caption_state = preview.get("platform_caption_state")
        caption_note = (
            "The reviewed caption track is attached on YouTube."
            if caption_state == "published"
            else "The reviewed local caption track has not yet been attached on YouTube."
        )
        thumbnail_note = (
            "The reviewed thumbnail is applied."
            if preview.get("platform_thumbnail_state") == "applied"
            else "The reviewed thumbnail is not yet applied."
        )
        preview_notice = f"""
<div class="asi-visual-preview-notice" role="status">
<strong>Visual-edition preview — {preview["position"]} of 84.</strong>
This is an unlisted staging preview. The complete edition is not public yet;
{caption_note} {thumbnail_note}
this preview does not count as <code>published_current</code> or change any
book claim.
</div>
"""
    return f"""{BEGIN.format(chapter_id=chapter_id)}
::: {{#{packet["quarto_embed"]["chapter_anchor"]} .asi-visual-abstract{preview_class}}}
## {heading}

{preview_notice}
<div class="ratio ratio-16x9">
<iframe
  src="https://www.youtube-nocookie.com/embed/{youtube_id}"
  title="{title}"
  aria-label="{aria}"
  loading="lazy"
  allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
  referrerpolicy="strict-origin-when-cross-origin"
  allowfullscreen>
</iframe>
</div>

<p class="asi-visual-preview-links"><a href="https://www.youtube.com/watch?v={youtube_id}">Open this unlisted preview on YouTube</a></p>

<details class="asi-visual-transcript">
<summary>Read the descriptive transcript</summary>

{transcript}

</details>
:::
{END.format(chapter_id=chapter_id)}"""


def managed_pattern(chapter_id: str) -> re.Pattern[str]:
    return re.compile(
        re.escape(BEGIN.format(chapter_id=chapter_id))
        + r".*?"
        + re.escape(END.format(chapter_id=chapter_id)),
        re.DOTALL,
    )


def insert_after_front_matter(source: str, block: str) -> str:
    if not source.startswith("---\n"):
        raise ValueError("chapter lacks opening YAML front matter")
    close = source.find("\n---\n", 4)
    if close < 0:
        raise ValueError("chapter YAML front matter is not closed")
    at = close + len("\n---\n")
    # Keep the manuscript's own leading whitespace with its body. Removing
    # the generated block must recover a prose lead as well as a heading.
    return source[:at] + "\n" + block + "\n" + source[at:]


def reconcile(
    source: str,
    packet: dict,
    preview: dict | None = None,
) -> tuple[str, str | None]:
    chapter_id = packet["chapter_id"]
    pattern = managed_pattern(chapter_id)
    current = pattern.search(source)
    published = (
        packet["lifecycle_state"] == "published_current"
        and packet["youtube"]["publication_state"] == "published_current"
        and packet["quarto_embed"]["state"] == "published_current"
    )
    if published:
        expected = render_block(packet)
        if current:
            updated = source[:current.start()] + expected + source[current.end():]
        else:
            updated = insert_after_front_matter(source, expected)
        if updated != source:
            return updated, "published embed/transcript block is absent or stale"
        return source, None
    if preview is not None:
        expected = render_block(packet, preview)
        if current:
            updated = source[:current.start()] + expected + source[current.end():]
        else:
            updated = insert_after_front_matter(source, expected)
        if updated != source:
            return updated, "preview embed/transcript block is absent or stale"
        return source, None
    if current:
        updated = canonicalize_chapter_source(source, label=chapter_id)
        return updated, "non-current video retains a managed public embed"
    if "youtube.com/embed/" in source or "youtube-nocookie.com/embed/" in source:
        return source, "chapter contains an unmanaged YouTube embed"
    return source, None


def roster_pattern() -> re.Pattern[str]:
    return re.compile(
        re.escape(ROSTER_BEGIN) + r".*?" + re.escape(ROSTER_END),
        re.DOTALL,
    )


def render_roster(preview: dict) -> str:
    entries = preview["entries"]
    withdrawn = preview.get("state") == "owner_withdrew_partial_unlisted_preview"
    positions = [entry["position"] for entry in entries]
    if positions and positions == list(range(1, len(positions) + 1)):
        coverage = f"the first **{len(entries)} of 84**"
    elif positions:
        rendered_positions = ", ".join(str(position) for position in positions)
        coverage = (
            f"**{len(entries)} of 84** currently linked visual abstracts "
            f"(canonical positions {rendered_positions})"
        )
    else:
        coverage = "no visual abstracts"
    lines = [
        ROSTER_BEGIN,
        "## Visual edition preview",
        "",
        (
            "No visual abstracts are currently linked from the living book. "
            "The first-generation 1–12 predecessors were withdrawn from the "
            "current projection and preserved as historical custody while "
            "generation-two replacements are reviewed. Chapters 13–18 have "
            "no YouTube object yet; generation-two 19–24 are unlisted "
            "candidates, not current embeds."
            if withdrawn
            else (
                f"{coverage} are embedded in their canonical chapters for "
                "integrated review. They remain "
                "unlisted staging previews, not a completed or published-current "
                "visual edition. Every preview includes an adjacent descriptive "
                "transcript, and the observed platform caption and thumbnail "
                "states remain recorded in the binding ledger."
            )
        ),
        "",
        "::: {.asi-visual-preview-roster}",
    ]
    for entry in entries:
        chapter_title = re.sub(
            r"^\d{2}\.\s+|\s+—\s+The ASI Stack$",
            "",
            entry["title"],
        )
        lines.append(
            f"{entry['position']}. "
            f"[{chapter_title}]({entry['chapter_path']}#visual-abstract)"
        )
    lines.extend([":::", ROSTER_END])
    return "\n".join(lines)


def reconcile_roster(source: str, preview: dict) -> tuple[str, str | None]:
    expected = render_roster(preview)
    pattern = roster_pattern()
    current = pattern.search(source)
    if current:
        updated = source[:current.start()] + expected + source[current.end():]
    else:
        marker = re.search(r"^## .*\{#60-second-trust-surface\}$", source, re.MULTILINE)
        if marker is None:
            raise ValueError("landing page lacks the Trust Surface insertion point")
        at = marker.start()
        updated = source[:at] + expected + "\n\n" + source[at:]
    if updated != source:
        return updated, "landing-page preview roster is absent or stale"
    return source, None


def planned_embeds(*, write: bool) -> tuple[dict[Path, str], dict, int]:
    manifest = load(MANIFEST)
    structure = load(ROOT / "book_structure.json")
    chapters = {row["id"]: row["file"] for part in structure["parts"] for row in part["chapters"]}
    ids = [row["chapter_id"] for row in manifest["chapters"]]
    if len(ids) != len(chapters) or set(ids) != set(chapters):
        raise ValueError("Visual chapter bindings must cover the current book exactly once")
    preview = load(PREVIEW_BINDINGS)
    preview_by_chapter = {
        entry["chapter_id"]: entry for entry in preview["entries"]
    }
    outputs = {}
    failures: list[str] = []
    for row in manifest["chapters"]:
        packet_path = row.get("packet_path")
        chapter_path = ROOT / row["chapter_path"]
        if (row["chapter_path"] != chapters[row["chapter_id"]] or chapter_path.parent != ROOT / "chapters"
                or chapter_path.suffix != ".qmd"):
            raise ValueError(f"Unexpected chapter path: {chapter_path}")
        ordinary(chapter_path)
        if packet_path is None:
            source = chapter_path.read_text(encoding="utf-8")
            if "youtube.com/embed/" in source or "youtube-nocookie.com/embed/" in source:
                failures.append(f"{row['chapter_id']}: unmanaged YouTube embed without packet")
            continue
        packet = load(ROOT / packet_path)
        if packet["chapter_id"] != row["chapter_id"] or chapter_path in outputs:
            raise ValueError(f"Conflicting packet binding: {chapter_path}")
        source = chapter_path.read_bytes().decode("utf-8")
        try:
            updated, defect = reconcile(
                source,
                packet,
                preview_by_chapter.get(row["chapter_id"]),
            )
            if updated != source and canonicalize_chapter_source(updated) != canonicalize_chapter_source(source):
                raise ValueError("embed reconciliation changed authored chapter bytes")
        except ValueError as error:
            failures.append(f"{row['chapter_id']}: {error}")
            continue
        if defect and (not write or updated == source):
            failures.append(f"{row['chapter_id']}: {defect}")
        outputs[chapter_path] = updated
    ordinary(INDEX)
    index_source = INDEX.read_bytes().decode("utf-8")
    try:
        index_updated, index_defect = reconcile_roster(index_source, preview)
    except ValueError as error:
        failures.append(f"landing-page: {error}")
    else:
        if index_defect and (not write or index_updated == index_source):
            failures.append(f"landing-page: {index_defect}")
        outputs[INDEX] = index_updated
    if failures:
        raise SystemExit("Visual embed reconciliation failed:\n - " + "\n - ".join(failures))
    return outputs, manifest["counts"], len(preview_by_chapter)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true", help="Reconcile chapter blocks and the index together")
    args = parser.parse_args()
    with canonical_access(ROOT, write=args.write):
        outputs, counts, previews = planned_embeds(write=args.write)
        action = "no-write check passed"
        if args.write:
            changed = install_text_set(ROOT, ROOT / "build/.visual-embeds-incomplete", INDEX,
                                       outputs, lambda: planned_embeds(write=True)[0])
            action = f"reconciled {changed} file(s)"
    print(
        f"Visual embed reconciliation {action}: "
        f"{counts['youtube_videos_published']} published video(s), "
        f"{counts['current_quarto_embeds']} current embed(s), "
        f"{previews} unlisted preview embed(s)."
    )


if __name__ == "__main__":
    main()
