#!/usr/bin/env python3
from __future__ import annotations
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess

from repository_custody import offline_git_environment, reviewed_record, verify_revision

ROOT = Path(__file__).resolve().parents[1]
INVENTORY = ROOT / "licensing/provenance_inventory.json"
OUTPUT = ROOT / "licensing/final_release_rights_routing.json"
CC = "CC-BY-4.0"
APACHE = "Apache-2.0"
EXCLUDED = "excluded-no-grant"
RELEASE = "v2.3.0"
REVISION = "e27661166e9105f37cb36d63b15795f80715ca24"
DECISION_DATE = "2026-07-13"


def exact_release_paths() -> set[str]:
    """This decision is tied to a published tag. Missing history cannot widen it."""
    revision = verify_revision(REVISION, tag=RELEASE, root=ROOT)
    body = subprocess.check_output(
        ["git", "ls-tree", "-r", "-z", "--name-only", revision],
        cwd=ROOT, timeout=30, env=offline_git_environment(),
    )
    if not body.endswith(b"\0") or len(body) > 1024 * 1024:
        raise ValueError("unexpected v2.3.0 path inventory")
    paths = body[:-1].decode("utf-8").split("\0")
    if len(paths) != 4144 or len(set(paths)) != len(paths):
        raise ValueError("incomplete or repeated paths in v2.3.0")
    return set(paths)


def route(record: dict, release_paths: set[str]) -> tuple[str, str]:
    path = record["path"]
    lane = record["candidate_lane"]
    provenance = record["provenance_status"]
    if path not in release_paths:
        return EXCLUDED, f"post-tag path; not present in the exact {RELEASE} release tree"
    if path == "LICENSE.md":
        return EXCLUDED, "operative routing document; not self-licensed"
    if path.startswith("licenses/"):
        return EXCLUDED, "verbatim third-party license text retained under its own terms"
    if lane == "prose_or_figures_candidate" and provenance in {
        "author_ownership_assertion_required", "author_assertion_and_embedded_asset_review_required"
    }:
        return CC, "author-created prose/figure lane cleared for the completed HTML/live-book release"
    if lane == "software_candidate" and provenance == "author_ownership_assertion_required":
        return APACHE, "author-created software/proof/schema/automation lane cleared for release"
    if lane == "metadata_candidate" and provenance == "author_ownership_assertion_required":
        return CC, "author-created public metadata/governance record cleared as documentation"
    return EXCLUDED, f"excluded from grant: {lane}; {provenance}"


def build() -> dict:
    inventory = json.loads(INVENTORY.read_text(encoding="utf-8"))
    release_paths = exact_release_paths()
    if {row["path"] for row in inventory["files"]} != release_paths:
        raise ValueError("provenance inventory differs from the tagged paths")
    records = []
    for item in inventory["files"]:
        license_id, basis = route(item, release_paths)
        records.append({
            "path": item["path"],
            "artifact_class": item["artifact_class"],
            "provenance_status": item["provenance_status"],
            "license_route": license_id,
            "review_basis": basis,
        })
    counts = Counter(item["license_route"] for item in records)
    return {
        "schema_version": "asi_stack.final_release_rights_routing.v1",
        "release_candidate": RELEASE,
        "decision_date": DECISION_DATE,
        "selected_formats": ["html-live-book"],
        "license_texts": {
            CC: {"path": "licenses/CC-BY-4.0.txt", "official_url": "https://creativecommons.org/licenses/by/4.0/legalcode.txt", "normalized_sha256": "fe7b4ce83b8381cc5b216bbb4af73c570688d1b819c73bbaed8ca401f4677cd6"},
            APACHE: {"path": "licenses/Apache-2.0.txt", "official_url": "https://www.apache.org/licenses/LICENSE-2.0.txt", "normalized_sha256": "58d1e17ffe5109a7ae296caafcadfdbe6a7d176f0bc4ab01e12a689b0499d8bd"},
        },
        "summary": {"path_count": len(records), "by_license_route": dict(sorted(counts.items())), "unresolved_count": 0},
        "files": records,
        "non_claims": [
            "Excluded paths receive no license grant from this release.",
            f"The {RELEASE} routing review is an internal authorship/provenance decision, not legal advice or third-party clearance.",
            "Trademarks, endorsement, patents outside Apache-2.0, privacy, publicity, and third-party rights are not granted.",
        ],
    }


def checked_routing(*, restore: bool = False) -> dict:
    def candidate():
        return (json.dumps(build(), indent=2, ensure_ascii=False) + "\n").encode()

    return json.loads(reviewed_record(ROOT, OUTPUT, REVISION, restore=restore, regenerate=candidate))


def main() -> None:
    parser = argparse.ArgumentParser(description="Check the exact v2.3.0 routing decision offline.")
    parser.add_argument("--write", action="store_true", help="restore a missing exact decision after verification")
    args = parser.parse_args()
    try:
        value = checked_routing(restore=args.write)
    except (ValueError, OSError, subprocess.SubprocessError, KeyError) as error:
        raise SystemExit(f"Final-release routing refused: {error}") from error
    print(f"Final-release rights routing passed: {value['summary']}")


if __name__ == "__main__":
    main()
