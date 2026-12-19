#!/usr/bin/env python3
"""Render the curated reader workspace and inspect key figures in HTML.

This is a local HTML probe for the draft reader key figures. It checks rendered
HTML structure only; it is not visual design review, release approval, or a
format artifact approval.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from html import unescape
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from typing import Any

from book_rehearsal import workspace
from validate_reader_key_figures import REFERENCE, draft_record
from review_capture import capture, review_pair
from repository_custody import historical_files


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "editions" / "reader_manuscript" / "v1_0" / "manifest.json"
BOOK_STRUCTURE = ROOT / "book_structure.json"
RESULT = ROOT / "experiments" / "reader_key_figure_html_probe" / "results" / "2026-07-02-local.json"
DOC = ROOT / "docs" / "reader_key_figure_html_probe.md"
EXPECTED_COUNT = 10
BOUNDARY_PHRASES = (
    "does not prove",
    "not evidence",
    "not release",
    "not release-reviewed",
    "not a deployment",
    "no support-state",
)


def rel(path: Path) -> str:
    return str(path.relative_to(ROOT))


def words(text: str) -> list[str]:
    return re.findall(r"[A-Za-z0-9][A-Za-z0-9'-]*", text)


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def active_spine_differs_from_historical_snapshot() -> bool:
    manifest = load_json(MANIFEST)
    structure = load_json(BOOK_STRUCTURE)
    if not isinstance(manifest, dict) or not isinstance(structure, dict):
        fail(["reader manifest and book structure must be objects."])
    snapshot = manifest.get("historical_spine_snapshot", {})
    snapshot_ids = snapshot.get("chapter_ids", []) if isinstance(snapshot, dict) else []
    active_ids = [
        str(chapter.get("id", ""))
        for part in structure.get("parts", [])
        if isinstance(part, dict)
        for chapter in part.get("chapters", [])
        if isinstance(chapter, dict)
    ]
    if not isinstance(snapshot_ids, list) or not all(isinstance(item, str) for item in snapshot_ids):
        fail(["historical_spine_snapshot.chapter_ids must be a list of chapter IDs."])
    return active_ids != snapshot_ids


def fail(errors: list[str]) -> None:
    print("Reader key-figure HTML probe validation failed:")
    for error in errors:
        print(f" - {error}")
    raise SystemExit(1)


def run_command(cmd: list[str], cwd: Path, work: Path, timeout: int) -> None:
    capture(ROOT, cmd, cwd=cwd, work=work, timeout=timeout,
            env={**os.environ, "LANG": "en_US.UTF-8", "LC_ALL": "en_US.UTF-8"})


def build_and_render(output_dir: Path) -> Path:
    run_command(
        [
            sys.executable,
            str(ROOT / "scripts" / "build_curated_reader_edition.py"),
            "--output",
            str(output_dir),
        ],
        ROOT, output_dir.parent, 120,
    )
    run_command(["quarto", "render", "--to", "html"], output_dir, output_dir.parent, 900)
    site = output_dir / "_reader_site"
    if not site.exists():
        raise RuntimeError("curated reader render did not create _reader_site")
    return site


def rendered_chapter_path(site: Path, reader_ref: str) -> Path:
    path_part = reader_ref.split("#", 1)[0]
    source_path = Path(path_part)
    return site / "chapters" / f"{source_path.stem}.html"


def inspect_figure(site: Path, figure: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    errors: list[str] = []
    figure_id = str(figure.get("id", ""))
    asset = str(figure.get("draft_asset_path", ""))
    asset_name = Path(asset).name
    reader_ref = str(figure.get("reader_manuscript_ref", ""))
    anchor = reader_ref.split("#", 1)[1] if "#" in reader_ref else ""
    html_path = rendered_chapter_path(site, reader_ref)
    copied_asset = site / "assets" / "diagrams" / asset_name

    row: dict[str, Any] = {
        "id": figure_id,
        "asset": asset,
        "reader_ref": reader_ref,
        "rendered_chapter_html": str(html_path.relative_to(site.parent)),
        "rendered_asset": str(copied_asset.relative_to(site.parent)),
        "status": "rendered_present",
    }

    if not html_path.exists():
        errors.append(f"{figure_id}: rendered chapter missing: {html_path}")
        row["status"] = "missing_rendered_chapter"
        return row, errors
    if not copied_asset.exists():
        errors.append(f"{figure_id}: rendered SVG asset missing: {copied_asset}")
        row["status"] = "missing_rendered_asset"

    text = html_path.read_text(encoding="utf-8", errors="ignore")
    if anchor not in text:
        errors.append(f"{figure_id}: rendered figure anchor missing: {anchor}")
        row["status"] = "missing_anchor"
        return row, errors
    index = text.find(anchor)
    window = text[index : index + 2600]
    lower_window = window.lower()

    if asset_name not in window:
        errors.append(f"{figure_id}: rendered figure block missing asset {asset_name}")
    img_match = re.search(r"<img\b[^>]*>", window, re.IGNORECASE)
    img_tag = img_match.group(0) if img_match else ""
    if not img_tag:
        errors.append(f"{figure_id}: rendered figure block missing img tag")
    src_match = re.search(r'\bsrc="([^"]+)"', img_tag)
    alt_match = re.search(r'\balt="([^"]+)"', img_tag)
    class_match = re.search(r'\bclass="([^"]+)"', img_tag)
    src = unescape(src_match.group(1)) if src_match else ""
    alt = unescape(alt_match.group(1)) if alt_match else ""
    classes = class_match.group(1) if class_match else ""
    caption_match = re.search(r"<figcaption>(.*?)</figcaption>", window, re.IGNORECASE | re.DOTALL)
    caption = unescape(re.sub(r"<[^>]+>", "", caption_match.group(1))).strip() if caption_match else ""
    boundary_match = re.search(r"</div>\s*<p>(.*?)</p>", window, re.IGNORECASE | re.DOTALL)
    boundary = (
        unescape(re.sub(r"<[^>]+>", "", boundary_match.group(1))).strip()
        if boundary_match
        else ""
    )

    row.update(
        {
            "img_src": src,
            "img_class": classes,
            "alt_word_count": len(words(alt)),
            "caption": caption,
            "boundary_excerpt": boundary,
        }
    )

    if f"../assets/diagrams/{asset_name}" != src:
        errors.append(f"{figure_id}: unexpected rendered img src {src!r}")
    if "img-fluid" not in classes or "figure-img" not in classes:
        errors.append(f"{figure_id}: rendered img classes should include img-fluid figure-img")
    if len(words(alt)) < 12 or "draft" not in alt.lower():
        errors.append(f"{figure_id}: rendered alt text is too thin or not draft-scoped")
    if len(words(caption)) < 3 or "draft" not in caption.lower():
        errors.append(f"{figure_id}: rendered caption is too thin or not draft-scoped")
    if "figure boundary:" not in lower_window:
        errors.append(f"{figure_id}: rendered figure block missing Figure boundary paragraph")
    if not any(phrase in boundary.lower() for phrase in BOUNDARY_PHRASES):
        errors.append(f"{figure_id}: rendered boundary lacks a non-claim phrase")
    if "release-approved" in lower_window:
        errors.append(f"{figure_id}: rendered figure block must not claim release approval")

    return row, errors


def current_probe_result(*, historical: bool) -> dict[str, Any]:
    # A historical reader artifact must not be rebuilt from a changed active spine.
    # The active generated reader has separate spine and Human-view validators.
    manifest = load_json(MANIFEST)
    figures = manifest.get("reader_handoff_contract", {}).get("key_figure_targets", [])
    if not isinstance(figures, list) or len(figures) != EXPECTED_COUNT:
        fail(["reader_handoff_contract.key_figure_targets must contain exactly 10 records."])
    if historical:
        stored = json.loads(draft_record(RESULT))
        draft_record(DOC)
        targets = [(item["id"], item["draft_asset_path"], item["reader_manuscript_ref"]) for item in figures]
        recorded = [(item["id"], item["asset"], item["reader_ref"]) for item in stored["figures"]]
        if targets != recorded:
            fail(["The historical HTML probe and the manifest name different figure targets."])
        return stored

    with workspace(ROOT) as work:
        site = build_and_render(work / "reader")
        rows: list[dict[str, Any]] = []
        errors: list[str] = []
        for figure in figures:
            row, row_errors = inspect_figure(site, figure)
            rows.append(row)
            errors.extend(row_errors)
        if errors:
            fail(errors)

    return {
        "schema_version": "0.1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "probe": "reader_key_figure_html_probe",
        "source_manifest": rel(MANIFEST),
        "builder": "python3 scripts/build_curated_reader_edition.py",
        "render_command": "LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8 quarto render --to html",
        "rendered_site": "_reader_site",
        "figure_count": len(rows),
        "status": "passed",
        "figures": rows,
        "non_claims": [
            "This probe inspects rendered curated-reader HTML structure only.",
            "This probe is not final figure-artifact review.",
            "This probe is not HTML, EPUB, DOCX, PDF, e-reader, audio, or release approval.",
            "This probe does not prove model quality, deployed runtime behavior, evidence transitions, or support-state promotion.",
        ],
    }


def comparable(result: dict[str, Any]) -> dict[str, Any]:
    return {
        "schema_version": result.get("schema_version"),
        "probe": result.get("probe"),
        "source_manifest": result.get("source_manifest"),
        "builder": result.get("builder"),
        "render_command": result.get("render_command"),
        "rendered_site": result.get("rendered_site"),
        "figure_count": result.get("figure_count"),
        "status": result.get("status"),
        "figures": result.get("figures"),
        "non_claims": result.get("non_claims"),
    }


def render_doc(result: dict[str, Any]) -> str:
    lines = [
        "# Reader Key-Figure HTML Probe",
        "",
        f"Last checked: {result['generated_at_utc'][:10]}",
        "",
        "Command:",
        "",
        "```bash",
        "python3 scripts/validate_reader_key_figure_html_probe.py --write-result",
        "```",
        "",
        "This probe records a rendered HTML structural review of the frozen v1.0 curated",
        "reader snapshot. When the active book spine differs from that snapshot, the",
        "validator preserves this historical result rather than rebuilding the curated",
        "manuscript from newer chapters. The active generated reader has separate spine",
        "and Human-view validation. The recorded probe checks image references, copied",
        "SVG assets, alt text, captions, responsive image classes, and visible non-claim",
        "boundary paragraphs. It is not a release approval and not final figure-artifact review.",
        "",
        "## Result",
        "",
        f"- Status: `{result['status']}`",
        f"- Figures checked: {result['figure_count']}",
        f"- Result artifact: `{rel(RESULT)}`",
        "",
        "## Rendered Figure Checks",
        "",
        "| Figure | Rendered chapter HTML | Alt words | Caption | Boundary excerpt |",
        "|---|---|---:|---|---|",
    ]
    for row in result["figures"]:
        boundary = str(row.get("boundary_excerpt", "")).replace("|", "\\|")
        caption = str(row.get("caption", "")).replace("|", "\\|")
        lines.append(
            f"| `{row['asset']}` | `{row['rendered_chapter_html']}` | "
            f"{row['alt_word_count']} | {caption} | {boundary} |"
        )
    lines.extend(
        [
            "",
            "## Non-Claims",
            "",
            "- This probe does not approve the figures as final art.",
            "- This probe does not approve HTML, EPUB, DOCX, PDF, e-reader, audio, or release artifacts.",
            "- This probe does not promote any chapter core claim or support state.",
            "- EPUB, DOCX, PDF, e-reader, visual-design, contrast, page-break, and audio companion review remain open.",
        ]
    )
    return "\n".join(lines) + "\n"


def validate_doc(text: str, errors: list[str]) -> None:
    required = [
        "python3 scripts/validate_reader_key_figure_html_probe.py --write-result",
        "not a release approval",
        "not final figure-artifact review",
        "EPUB",
        "DOCX",
        "PDF",
        "audio",
    ]
    for phrase in required:
        if phrase not in text:
            errors.append(f"{rel(DOC)} missing required phrase {phrase!r}.")


def verify_probe(historical: bool, write: bool) -> None:
    def sources():
        from build_reader_edition import source_snapshot
        inputs = source_snapshot("reader_release", curated=True, extra=["scripts/build_curated_reader_edition.py"])
        return [ROOT / key for key in inputs]

    def observe():
        # This dated result belongs to one particular review. A fresh timestamp
        # or a different result must never replace the recorded observation.
        saved = historical_files(REFERENCE, [rel(RESULT), rel(DOC)], root=ROOT)
        prior = json.loads(saved[rel(RESULT)])
        if (comparable(current_probe_result(historical=False)) != comparable(prior)
                or render_doc(prior).encode() != saved[rel(DOC)]):
            raise ValueError("preserve the dated figure probe and record the changed result separately")
        return prior

    def validate_result(value):
        if historical != active_spine_differs_from_historical_snapshot():
            return ["Reader selection changed before the probe"]
        if not write and comparable(value) != comparable(current_probe_result(historical=historical)):
            return ["Saved HTML probe differs from the observed figure targets"]
        text = render_doc(value)
        return [f"Missing figure {row['asset']}" for row in value["figures"] if row["asset"] not in text]

    review_pair(ROOT, RESULT, DOC, observe=observe, validate_result=validate_result, render_doc=render_doc,
                validate_doc=validate_doc, sources=sources, write_manifest=write, write_doc=write,
                edition=MANIFEST.parent)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-result", action="store_true", help="write the tracked JSON result and docs page")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    historical = active_spine_differs_from_historical_snapshot()
    if historical and args.write_result:
        fail(["Preserve the historical HTML review. A changed spine needs a separate result."])
    try:
        verify_probe(historical, args.write_result)
    except (OSError, ValueError, RuntimeError, KeyError, TypeError, subprocess.TimeoutExpired) as error:
        fail([str(error)])
    if historical:
        print(f"Reader key-figure HTML probe passed: {EXPECTED_COUNT} saved figures at {REFERENCE}. No new render.")
        return
    print(
        "Reader key-figure HTML probe passed: "
        f"{EXPECTED_COUNT} rendered curated-reader figure blocks checked."
    )


if __name__ == "__main__":
    main()
