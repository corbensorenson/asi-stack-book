#!/usr/bin/env python3
"""Build the maintained X Article source manifest without rewriting history."""

from __future__ import annotations

import hashlib
import argparse
import json
import re
from pathlib import Path

from PIL import Image

if __package__:
    from .projection_files import install_manifest, manifest_bytes
    from .synopsis_sources import source_file, source_paths
    from .validate_x_article_synopsis import errors
else:
    from projection_files import install_manifest, manifest_bytes
    from synopsis_sources import source_file, source_paths
    from validate_x_article_synopsis import errors


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "editions/x_article"
ARTICLE = OUT / "asi_stack_synopsis.md"
CROSSWALK = OUT / "claim_crosswalk.json"
HEADER = OUT / "asi_stack_synopsis_header.png"
PROVENANCE = OUT / "header_provenance.json"
PREFLIGHT = OUT / "composer_preflight.json"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def record(path: Path) -> dict[str, object]:
    return {"path": path.relative_to(ROOT).as_posix(), "bytes": path.stat().st_size, "sha256": sha(path)}


def visible_words(text: str) -> list[str]:
    visible = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    return re.findall(r"\b[\w’'-]+\b", visible)


def build() -> dict:
    required = [ARTICLE, CROSSWALK, HEADER, PROVENANCE, PREFLIGHT]
    missing = [str(p.relative_to(ROOT)) for p in required if not p.exists()]
    if missing:
        raise SystemExit("Missing X Article input(s): " + ", ".join(missing))
    article_text = ARTICLE.read_text(encoding="utf-8")
    words = visible_words(article_text)
    markers = re.findall(r"<!-- claim: (XA-\d{2}) -->", article_text)
    crosswalk = json.loads(CROSSWALK.read_text())
    provenance = json.loads(PROVENANCE.read_text())
    preflight = json.loads(PREFLIGHT.read_text())
    with Image.open(HEADER) as image:
        dimensions = [image.width, image.height]
        mode = image.mode
    input_records = {key: record(source_file(ROOT, name))
                     for key, name in source_paths(crosswalk["claims"]).items()}
    artifacts = {
        "article": record(ARTICLE),
        "claim_crosswalk": record(CROSSWALK),
        "header": record(HEADER),
        "header_provenance": record(PROVENANCE),
        "composer_preflight": record(PREFLIGHT),
        "desktop_preview": record(OUT / "previews/desktop.png"),
        "mobile_preview": record(OUT / "previews/mobile.png"),
        "platform_header_derivative": record(OUT / "platform_derivatives/x_header_1200x480.jpg"),
    }
    manifest = {
        "schema_version": "asi_stack.x_article_manifest.v2",
        "derivative_id": "asi-stack-x-article-synopsis-2026-07-16",
        "status": "source_ready_composer_refresh_required",
        "canonical_live_book_url": "https://corbensorenson.github.io/asi-stack-book/",
        "latest_public_book_release": "v2.3.0",
        "article": {
            "title": "The ASI Stack: Building Intelligence We Can Inspect, Challenge, and Change",
            "visible_word_count": len(words),
            "maximum_visible_word_count": 9999,
            "first_visible_body_line": article_text.splitlines()[2],
            "claim_marker_count": len(markers),
            "claim_markers": markers,
            "crosswalk_claim_count": len(crosswalk["claims"]),
            "negative_results_required_and_present": True,
        },
        "header": {
            "dimensions": dimensions,
            "aspect_ratio": "5:2",
            "mode": mode,
            "alt_text_characters": provenance["alt_text_characters"],
            "desktop_preview": "passed",
            "mobile_preview": "passed",
            "platform_alt_text_control": "not_exposed_exact_residual",
        },
        "composer": {
            "draft_id": preflight["account_and_route"]["draft_id"],
            "state": "historical_draft_stale_after_source_refresh",
            "composer_reported_word_count": preflight["article"]["composer_reported_word_count"],
            "top_link_passed": preflight["article"]["top_link_passed"],
            "header_upload_passed": preflight["header"]["upload"] == "passed",
            "publication_decision": "refresh_required_before_publish",
        },
        "bound_inputs": input_records,
        "artifacts": artifacts,
        "staleness": {
            "state": "source_current_platform_draft_stale",
            "triggers": [
                "public book release identity changes",
                "summarized chapter is added, removed, renamed, or reordered",
                "summarized claim is promoted, narrowed, refuted, deprecated, or removed",
                "decisive result, proof, source, or evidence-freeze input changes",
                "canonical live-book URL changes",
                "article source, crosswalk, header, provenance, or platform preview changes",
                "X Article or header-media behavior changes",
            ],
            "successor_authority": "docs/post_v2_3_maintenance_transfer_and_publication_roadmap.md",
            "release_rule": "Every public book release must refresh and validate this derivative or record an exact not_refreshed disposition.",
        },
        "publication": {
            "external_publication_authorized": False,
            "article_url": None,
            "state": "source_ready_composer_refresh_required",
        },
        "rights": {
            "authority": "LICENSE.md",
            "public_license_grant": False,
            "state": "all_rights_reserved_no_new_grant",
        },
        "support_state_effect": "none",
        "non_claims": [
            "This derivative is not canonical claim, source, proof, experiment, or release authority.",
            "An unpublished X draft is not a public Article, deployment, endorsement, or license grant.",
            "The historical platform draft predates the competence-language refresh and must not be published until it is replaced or updated and rechecked.",
            "Composer acceptance and image preview do not prove article accuracy or book claims.",
            "No chapter-core support state changed.",
        ],
    }
    failures = errors(manifest)
    if failures:
        raise ValueError("Invalid local synopsis:\n" + "\n".join(failures))
    return manifest


def refresh(path: Path, *, check: bool) -> dict:
    previous = manifest_bytes(path)
    manifest = build()
    if check:
        if previous is None or json.loads(previous) != manifest:
            raise SystemExit("X source manifest is stale; review cited claims, then run scripts/build_x_article_manifest.py. Platform draft still requires separate refresh and review.")
    else:
        install_manifest(path, previous, manifest, build, ensure_ascii=False)
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check local bindings without changing any file or platform draft")
    args = parser.parse_args()
    try:
        manifest = refresh(OUT / "manifest.json", check=args.check)
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from error
    print(json.dumps({
        "visible_words": manifest["article"]["visible_word_count"],
        "claim_markers": manifest["article"]["claim_marker_count"],
        "header": manifest["header"]["dimensions"],
        "composer_words": manifest["composer"]["composer_reported_word_count"],
        "draft_id": manifest["composer"]["draft_id"],
        "decision": manifest["publication"]["state"],
    }, indent=2))


if __name__ == "__main__":
    main()
