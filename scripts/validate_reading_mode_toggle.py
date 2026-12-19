#!/usr/bin/env python3
"""Validate the live-site reading-mode toggle wiring.

The toggle is a convenience projection of the reader-release strip policy. It
does not generate or publish a reader edition, but it should hide the same
live-only chapter sections in the rendered HTML view.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
PROFILES = ROOT / "editions" / "release_profiles.json"
READING_MODE_INCLUDE = ROOT / "assets" / "reading-mode.html"
READER_OVERLAY_INCLUDE = ROOT / "assets" / "reader-overlays.html"
STYLES = ROOT / "assets" / "styles.scss"
SYNC_SCAFFOLD = ROOT / "scripts" / "sync_scaffold.py"
QUARTO = ROOT / "_quarto.yml"


def normalize(title: str) -> str:
    return re.sub(r"\s+", " ", title.strip()).lower()


def load_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def reader_strip_keys() -> set[str]:
    data = load_json(PROFILES)
    if not isinstance(data, dict) or not isinstance(data.get("profiles"), list):
        raise TypeError("editions/release_profiles.json must contain a profiles list")
    reader = next(
        (profile for profile in data["profiles"] if isinstance(profile, dict) and profile.get("id") == "reader_release"),
        None,
    )
    if not isinstance(reader, dict):
        raise KeyError("reader_release profile is missing")
    keys: set[str] = set()
    for record in reader.get("strip_headings", []):
        if not isinstance(record, dict):
            continue
        keys.add(f"{int(record['level'])}:{normalize(str(record['title']))}")
    return keys


def live_human_view_policy() -> dict:
    data = load_json(PROFILES)
    if not isinstance(data, dict) or not isinstance(data.get("live_human_view_policy"), dict):
        raise TypeError("editions/release_profiles.json must define live_human_view_policy")
    return data["live_human_view_policy"]


def reader_include_error(text: str) -> str | None:
    """Check actual HTML order, including when navigation assets precede the pair."""
    try:
        includes = yaml.safe_load(text)["format"]["html"]["include-after-body"]
    except (yaml.YAMLError, KeyError, TypeError):
        return "_quarto.yml requires format.html.include-after-body"
    pair = ("assets/reader-overlays.html", "assets/reading-mode.html")
    if not isinstance(includes, list) or any(includes.count(path) != 1 for path in pair):
        return "_quarto.yml requires one reader overlay and one reading mode include"
    if includes.index(pair[0]) > includes.index(pair[1]):
        return "_quarto.yml must include reader-overlays.html before reading-mode.html"
    return None


def main() -> None:
    errors: list[str] = []
    expected = reader_strip_keys()
    policy = live_human_view_policy()

    include_text = READING_MODE_INCLUDE.read_text(encoding="utf-8", errors="ignore") if READING_MODE_INCLUDE.exists() else ""
    overlay_text = READER_OVERLAY_INCLUDE.read_text(encoding="utf-8", errors="ignore") if READER_OVERLAY_INCLUDE.exists() else ""
    style_text = STYLES.read_text(encoding="utf-8", errors="ignore") if STYLES.exists() else ""
    sync_text = SYNC_SCAFFOLD.read_text(encoding="utf-8", errors="ignore") if SYNC_SCAFFOLD.exists() else ""
    quarto_text = QUARTO.read_text(encoding="utf-8", errors="ignore") if QUARTO.exists() else ""

    if not include_text:
        errors.append("Missing assets/reading-mode.html")
    if not overlay_text:
        errors.append("Missing assets/reader-overlays.html")
    if error := reader_include_error(quarto_text):
        errors.append(error)
    for path, text in (
        ("scripts/sync_scaffold.py", sync_text),
        ("_quarto.yml", quarto_text),
    ):
        if "include-after-body:" not in text:
            errors.append(f"{path} is missing include-after-body.")
        if "assets/reader-overlays.html" not in text:
            errors.append(f"{path} does not include the reader overlay after-body asset")
        if "assets/reading-mode.html" not in text:
            errors.append(f"{path} does not include the reading-mode after-body asset")
    if 'html[data-asi-reading-mode="human"] section[data-asi-live-section="true"]' not in style_text:
        errors.append("assets/styles.scss is missing the human-mode live-section hide rule")
    if 'html[data-asi-reading-mode="human"] [data-asi-live-toc-link="true"]' not in style_text:
        errors.append("assets/styles.scss is missing the human-mode live TOC hide rule")
    if '[data-asi-human-toc-link="true"]' not in style_text:
        errors.append("assets/styles.scss is missing the Human Reading Path TOC hide rule")
    if 'html[data-asi-reading-mode="human"] [data-asi-ai-toc-link="true"]' not in style_text:
        errors.append("assets/styles.scss is missing the human-mode AI/live block TOC hide rule")
    if 'html[data-asi-reading-mode="human"] main.content .header-section-number' not in style_text:
        errors.append("assets/styles.scss is missing the human-mode body section-number hide rule")
    if 'html[data-asi-reading-mode="human"] #TOC .header-section-number' not in style_text:
        errors.append("assets/styles.scss is missing the human-mode TOC section-number hide rule")
    if 'html[data-asi-reading-mode="human"] .asi-core-claim-marker' not in style_text:
        errors.append("assets/styles.scss is missing the human-mode core claim marker hide rule")
    if 'html[data-asi-reading-mode="human"] .asi-support-boilerplate-ai' not in style_text:
        errors.append("assets/styles.scss is missing the human-mode support-boilerplate hide rule")
    if 'html[data-asi-reading-mode="human"] .asi-support-boundary-human' not in style_text:
        errors.append("assets/styles.scss is missing the human-mode support-boundary display rule")
    if 'html[data-asi-reading-mode="human"] .asi-reader-overlay-only' not in style_text:
        errors.append("assets/styles.scss is missing the human-mode reader overlay display rule")
    if 'html[data-asi-reading-mode="human"] .asi-reader-overlay-original' not in style_text:
        errors.append("assets/styles.scss is missing the human-mode reader overlay replacement hide rule")
    if ".asi-support-boundary-human--claim" not in style_text:
        errors.append("assets/styles.scss is missing the inline claim support-boundary style")
    if ".asi-sr-only" not in style_text:
        errors.append("assets/styles.scss is missing the assistive-only helper class")
    if 'html[data-asi-reading-mode="human"] .asi-human-only' not in style_text:
        errors.append("assets/styles.scss is missing the Human view Human Reading Path emphasis rule")
    for css_class in ("asi-ai-only", "asi-human-only", "asi-live-only"):
        if css_class not in style_text:
            errors.append(f"assets/styles.scss is missing the {css_class} view-mode class")

    expected_policy = {
        "toggle_asset": "assets/reading-mode.html",
        "reader_overlay_asset": "assets/reader-overlays.html",
        "reader_overlay_asset_sync": "scripts/sync_reader_overlay_asset.py",
        "static_validator": "scripts/validate_live_human_view.py",
        "browser_validator": "scripts/validate_live_human_view_browser.js",
        "browser_report_path": "build/live_human_view_browser_report.json",
        "default_mode": "ai",
        "human_mode": "human",
        "storage_key": "asi-stack-reading-mode",
        "url_query_parameter": "view",
        "mode_status_selector": "[data-asi-reading-mode-status]",
        "toc_link_marker": "data-asi-live-toc-link",
        "human_toc_link_marker": "data-asi-human-toc-link",
        "ai_toc_link_marker": "data-asi-ai-toc-link",
        "core_claim_marker_class": "asi-core-claim-marker",
        "human_view_core_claim_marker_policy": "hide raw bracketed core-claim markers in Human view while preserving claim text and support-state prose",
        "support_boundary_ai_class": "asi-support-boilerplate-ai",
        "support_boundary_human_class": "asi-support-boundary-human",
        "human_view_support_boundary_policy": "hide repeated AI/research support-state boilerplate in Human view and attach a compact evidence-boundary phrase to the core claim while preserving the original sentence in AI view",
        "assistive_description_class": "asi-sr-only",
        "human_view_section_number_policy": "hide rendered section numbers in Human view to avoid numbering gaps left by stripped live-only sections and unheaded bridge prose",
        "ai_only_class": "asi-ai-only",
        "human_only_class": "asi-human-only",
        "live_only_class": "asi-live-only",
    }
    for key, value in expected_policy.items():
        if policy.get(key) != value:
            errors.append(f"live_human_view_policy.{key} must be {value!r}")

    required_asset_strings = {
        "storage key": 'const storageKey = "asi-stack-reading-mode"',
        "URL query parameter": 'const queryParam = "view"',
        "URL mode reader": "function modeFromUrl",
        "URL mode initializer": "function initialMode",
        "URL mode updater": "function updateUrlMode",
        "URLSearchParams reader": "new URLSearchParams(window.location.search)",
        "history URL replacement": "window.history.replaceState",
        "toggle URL update": "{ updateUrl: true }",
        "assistive description": 'control.setAttribute("aria-describedby", "asi-reading-mode-description")',
        "assistive helper": 'class="asi-sr-only"',
        "status role": 'role="status"',
        "polite live region": 'aria-live="polite"',
        "mode status selector": "data-asi-reading-mode-status",
        "toc link marker": "data-asi-live-toc-link",
        "human TOC link marker": "data-asi-human-toc-link",
        "AI TOC link marker": "data-asi-ai-toc-link",
        "view-mode TOC marker function": "function markViewModeTocLinks",
        "view-mode TOC marker call": "markViewModeTocLinks(adjacentIds)",
        "core claim marker regex": "const coreClaimMarkerPattern",
        "core claim marker function": "function markCoreClaimMarkers",
        "core claim marker call": "markCoreClaimMarkers()",
        "core claim marker class": "asi-core-claim-marker",
        "core claim text class": "asi-core-claim-text",
        "core claim data marker": "data-asi-core-claim",
        "support boundary regex": "const supportBoundaryPattern",
        "support boundary replacement copy": "Evidence boundary: architectural argument.",
        "inline support boundary function": "function appendHumanSupportBoundaryToClaim",
        "inline support boundary class": "asi-support-boundary-human--claim",
        "support boundary function": "function markSupportBoundaryPhrases",
        "support boundary call": "markSupportBoundaryPhrases()",
        "support AI class": "asi-support-boilerplate-ai",
        "support human class": "asi-support-boundary-human",
        "support data marker": "data-asi-support-boundary",
        "reader overlay payload id": "asi-reader-overlays",
        "reader overlay payload function": "function readerOverlayPayload",
        "reader overlay source file function": "function currentSourceFile",
        "reader overlay section finder": "function findOverlaySection",
        "reader overlay operation function": "function applyReaderOverlayOperation",
        "reader overlay apply function": "function applyReaderOverlays",
        "reader overlay payload load": "readerOverlayPayload().then((payload) =>",
        "reader overlay apply call": "applyReaderOverlays(payload);",
        "reader overlay metric prefix": 'const overlayMetricPrefix = "data-asi-reader-overlay"',
        "reader overlay processed attribute": "const overlayProcessedAttribute",
        "reader overlay total attribute": "const overlayTotalAttribute",
        "reader overlay matching attribute": "const overlayMatchingAttribute",
        "reader overlay skipped attribute": "const overlaySkippedAttribute",
        "reader overlay metrics function": "function setReaderOverlayMetrics",
        "reader overlay applied attribute": "const overlayAppliedAttribute",
        "reader overlay only class": "asi-reader-overlay-only",
        "reader overlay original class": "asi-reader-overlay-original",
        "toc link marker function": "function markLiveTocLinks",
        "toc link marker call": "markLiveTocLinks(liveIds)",
        "ai status copy": "AI/research view active.",
        "human status copy": "Human view active.",
        "ai button title": "Show the full AI and researcher scaffold",
        "human button title": "Read the human-facing chapter prose",
        "active button aria label": "active",
        "switch button aria label": "Switch to",
    }
    for label, needle in required_asset_strings.items():
        if needle not in include_text:
            errors.append(f"assets/reading-mode.html is missing {label}: {needle!r}")

    for needle in (
        '<script type="application/json" id="asi-reader-overlays">',
        '"schema_version": "0.1"',
        '"profile": "reader_release"',
        '"manifest_path": "editions/reader_overlays/v1_0/manifest.json"',
        '"operation_count":',
        '"operations":',
    ):
        if needle not in overlay_text:
            errors.append(f"assets/reader-overlays.html is missing required payload text: {needle!r}")

    actual = set(re.findall(r'"([23]:[a-z0-9][^"]+)"', include_text))
    if actual != expected:
        missing = sorted(expected - actual)
        extra = sorted(actual - expected)
        if missing:
            errors.append("reading-mode heading list missing: " + ", ".join(missing))
        if extra:
            errors.append("reading-mode heading list has extra entries: " + ", ".join(extra))

    if errors:
        for error in errors:
            print(error)
        sys.exit(1)

    print(f"Reading mode toggle validation passed: {len(expected)} live-only headings tracked.")


if __name__ == "__main__":
    main()
