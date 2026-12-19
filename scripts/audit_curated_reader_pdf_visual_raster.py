#!/usr/bin/env python3
"""Audit curated-reader PDF raster rendering without approving release."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any

from review_capture import capture, format_review, review_workspace

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / "build/curated_reader_edition/format_artifacts/pdf/_reader_site/The-ASI-Stack.pdf"
MANIFEST = ROOT / "editions" / "reader_manuscript" / "v1_0" / "curated_format_probe_manifest.json"
DEFAULT_DPI = 72
NONWHITE_THRESHOLD = 245
EDGE_MARGIN_PX = 2
LOW_INK_THRESHOLD = 1000
PAGE_RE = re.compile(r"-(\d+)\.png$")


def rel(path: Path) -> str:
    return str(path.relative_to(ROOT))


def fail(errors: list[str]) -> None:
    print("Curated reader PDF visual raster audit failed:")
    for error in errors:
        print(f" - {error}")
    sys.exit(1)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_manifest() -> dict[str, Any]:
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def page_number(path: Path) -> int:
    match = PAGE_RE.search(path.name)
    if not match:
        fail([f"could not parse rendered PDF page number from {path.name}"])
    return int(match.group(1))


def render_pdf(pdf_path: Path, output_dir: Path, dpi: int) -> list[Path]:
    if shutil.which("pdftoppm") is None:
        fail(["pdftoppm is required for PDF visual raster audit."])
    prefix = output_dir / "page"
    capture(ROOT, ["pdftoppm", "-png", "-r", str(dpi), str(pdf_path), str(prefix)],
            work=output_dir, timeout=300)
    return sorted(output_dir.glob("page-*.png"), key=page_number)


def inspect_page(path: Path) -> dict[str, Any]:
    page = page_number(path)
    with Image.open(path) as source:
        if source.size != (612, 792):
            fail([f"unexpected PDF raster dimensions: {source.size}"])
        image = source.convert("L")
    mask = image.point(lambda value: 255 if value < NONWHITE_THRESHOLD else 0, mode="L")
    bbox = mask.getbbox()
    nonwhite_pixels = sum(1 for value in mask.getdata() if value)
    if bbox is None:
        return {
            "page": page,
            "width": image.width,
            "height": image.height,
            "nonwhite_pixels": 0,
            "blank": True,
            "margins": None,
            "near_edge": False,
        }
    left, top, right, bottom = bbox
    margins = {
        "left": left,
        "top": top,
        "right": image.width - right,
        "bottom": image.height - bottom,
    }
    return {
        "page": page,
        "width": image.width,
        "height": image.height,
        "nonwhite_pixels": nonwhite_pixels,
        "blank": False,
        "margins": margins,
        "near_edge": min(margins.values()) <= EDGE_MARGIN_PX,
    }


def observe(dpi: int) -> dict[str, Any]:
    manifest = load_manifest()
    pdf_audit = manifest.get("pdf_layout_audit", {})
    if not isinstance(pdf_audit, dict):
        fail(["curated format manifest must contain pdf_layout_audit before visual raster audit."])
    source_artifact = pdf_audit.get("source_artifact")
    if not isinstance(source_artifact, str) or not source_artifact:
        fail(["pdf_layout_audit.source_artifact must be present before visual raster audit."])
    if source_artifact != rel(PDF):
        fail(["Unexpected PDF source location."])
    pdf_path = PDF
    if not pdf_path.exists():
        fail([f"Missing PDF artifact: {source_artifact}"])

    with review_workspace(ROOT) as temp_dir:
        page_paths = render_pdf(pdf_path, temp_dir, dpi)
        pages = [inspect_page(path) for path in page_paths]

    if not pages:
        fail(["pdftoppm produced no page PNGs."])

    widths = sorted({page["width"] for page in pages})
    heights = sorted({page["height"] for page in pages})
    blank_pages = [page["page"] for page in pages if page["blank"]]
    low_ink_pages = [
        page["page"]
        for page in pages
        if not page["blank"] and page["nonwhite_pixels"] < LOW_INK_THRESHOLD
    ]
    near_edge_pages = [page["page"] for page in pages if page["near_edge"]]
    nonwhite_counts = [page["nonwhite_pixels"] for page in pages]
    margins = [page["margins"] for page in pages if page["margins"] is not None]

    return {
        "status": "passed_all_page_pdf_raster_probe",
        "source_artifact": source_artifact,
        "source_sha256": sha256_file(pdf_path),
        "raster_dpi": dpi,
        "nonwhite_threshold": NONWHITE_THRESHOLD,
        "edge_margin_px": EDGE_MARGIN_PX,
        "low_ink_threshold": LOW_INK_THRESHOLD,
        "pages_rendered": len(pages),
        "page_width_pixels": widths,
        "page_height_pixels": heights,
        "blank_pages": len(blank_pages),
        "low_ink_pages": len(low_ink_pages),
        "near_edge_content_pages": len(near_edge_pages),
        "min_nonwhite_pixels": min(nonwhite_counts),
        "max_nonwhite_pixels": max(nonwhite_counts),
        "min_left_margin_px": min(item["left"] for item in margins),
        "min_top_margin_px": min(item["top"] for item in margins),
        "min_right_margin_px": min(item["right"] for item in margins),
        "min_bottom_margin_px": min(item["bottom"] for item in margins),
        "sample_low_ink_pages": low_ink_pages[:10],
        "sample_near_edge_pages": near_edge_pages[:10],
        "review_boundary": (
            "All-page low-resolution raster rendering is stronger local PDF visual evidence than sample-page "
            "rendering alone, but it is not manual PDF page-by-page review and does not approve the PDF artifact for release."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-manifest", action="store_true", help="write observed PDF raster audit into the curated format probe manifest")
    args = parser.parse_args()

    observed = format_review(ROOT, MANIFEST, PDF, "pdf_visual_raster_audit",
                             write=args.write_manifest, observe=lambda: observe(DEFAULT_DPI))

    print(
        "Curated reader PDF visual raster audit passed: "
        f"{observed['pages_rendered']} pages, "
        f"{observed['blank_pages']} blank pages, "
        f"{observed['near_edge_content_pages']} near-edge pages."
    )


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
        raise SystemExit(str(error)) from error
