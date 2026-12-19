#!/usr/bin/env python3
"""Audit the tracked curated reader PDF for extractable text and layout drift."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from review_capture import capture, format_review, review_workspace


ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / "build/curated_reader_edition/format_artifacts/pdf/_reader_site/The-ASI-Stack.pdf"
MANIFEST = ROOT / "editions" / "reader_manuscript" / "v1_0" / "curated_format_probe_manifest.json"
REQUIRED_MARKERS = (
    "The ASI Stack",
    "Reader Edition Draft",
    "evidence boundary",
    "Reader Source List",
    "External Citation Policy",
)
LONG_LINE_LIMIT = 160


def rel(path: Path) -> str:
    return str(path.relative_to(ROOT))


def load_manifest() -> dict[str, Any]:
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def bbox_metrics(path: Path, html_path: Path) -> dict[str, Any]:
    capture(ROOT, ["pdftotext", "-bbox", str(path), str(html_path)], work=html_path.parent, timeout=90)
    root = ET.parse(html_path).getroot()
    pages_checked = 0
    textless_pages = 0
    word_boxes_checked = 0
    out_of_bounds = 0
    heights: list[float] = []

    for page in root.iter():
        if not page.tag.endswith("page"):
            continue
        pages_checked += 1
        width = float(page.attrib["width"])
        height = float(page.attrib["height"])
        page_words = 0
        for word in page:
            if not word.tag.endswith("word"):
                continue
            page_words += 1
            word_boxes_checked += 1
            x_min = float(word.attrib["xMin"])
            y_min = float(word.attrib["yMin"])
            x_max = float(word.attrib["xMax"])
            y_max = float(word.attrib["yMax"])
            heights.append(y_max - y_min)
            if x_min < 0 or y_min < 0 or x_max > width or y_max > height:
                out_of_bounds += 1
        if page_words == 0:
            textless_pages += 1

    return {
        "pages_checked": pages_checked,
        "word_boxes_checked": word_boxes_checked,
        "textless_pages": textless_pages,
        "out_of_bounds_word_boxes": out_of_bounds,
        "min_word_box_height": round(min(heights), 3) if heights else 0,
        "max_word_box_height": round(max(heights), 3) if heights else 0,
    }


def layout_metrics(path: Path, text_path: Path) -> dict[str, Any]:
    capture(ROOT, ["pdftotext", "-layout", str(path), str(text_path)], work=text_path.parent, timeout=90)
    text = text_path.read_text(encoding="utf-8", errors="replace")
    long_lines = sum(1 for line in text.splitlines() if len(line) > LONG_LINE_LIMIT)
    present = [marker for marker in REQUIRED_MARKERS if marker in text]
    return {
        "long_layout_lines_over_160_chars": long_lines,
        "required_text_markers_present": present,
    }


def fail(errors: list[str]) -> None:
    print("Curated reader PDF layout audit failed:")
    for error in errors:
        print(f" - {error}")
    sys.exit(1)


def observe() -> dict[str, Any]:
    manifest = load_manifest()
    audit = manifest.get("pdf_layout_audit", {})
    if not isinstance(audit, dict):
        fail(["pdf_layout_audit must be an object in the curated format probe manifest."])

    source_artifact = audit.get("source_artifact")
    if not isinstance(source_artifact, str):
        fail(["pdf_layout_audit.source_artifact must be a string."])
    if source_artifact != rel(PDF):
        fail(["Unexpected PDF source location."])
    pdf_path = PDF
    if not pdf_path.exists():
        fail([f"Missing PDF artifact: {source_artifact}"])

    with review_workspace(ROOT) as tmpdir:
        observed = {
            "status": "passed_full_text_bbox_probe",
            "source_artifact": source_artifact,
            "source_sha256": sha256_file(pdf_path),
        }
        observed.update(bbox_metrics(pdf_path, tmpdir / "bbox.html"))
        observed.update(layout_metrics(pdf_path, tmpdir / "layout.txt"))
        observed["review_boundary"] = (
            "All-page text and bounding-box extraction is stronger local PDF layout evidence than representative "
            "sampling, but it is not manual PDF page-by-page review and does not approve the PDF artifact for release."
        )

    return observed


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-manifest", action="store_true", help="write observed PDF layout audit into the curated format probe manifest")
    args = parser.parse_args()

    observed = format_review(ROOT, MANIFEST, PDF, "pdf_layout_audit",
                             write=args.write_manifest, observe=observe)

    print(
        "Curated reader PDF layout audit passed: "
        f"{observed['pages_checked']} pages, "
        f"{observed['word_boxes_checked']} word boxes, "
        f"{observed['out_of_bounds_word_boxes']} out-of-bounds boxes."
    )


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
        raise SystemExit(str(error)) from error
