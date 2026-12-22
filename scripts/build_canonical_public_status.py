#!/usr/bin/env python3
"""Build the single public status record for a source tree or tested commit.

The tracked config contains policy only. Counts, order, state distributions,
digests, commit identity, tree state, and build time are derived at execution.
Release automation writes the complete record into the rendered site so the
uploaded artifact carries the exact status envelope used by downstream checks.
"""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import current_support as support
import json
import os
from pathlib import Path
import re
import subprocess
from typing import Any

import build_claim_identity_graph as identities
import validate_evidence_transitions as transitions
import validate_non_core_evidence_ledger as ledger
from validate_external_sota_positioning import chapter_rows as external_positioning_rows
from schema_validation import validate_value
from projection_files import ProjectionFiles


ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "status" / "public_status_config.json"
SCHEMA = ROOT / "schemas" / "canonical_public_status.schema.json"
STRUCTURE = ROOT / "book_structure.json"
INVENTORY = ROOT / "sources" / "source_inventory.json"
DISPOSITIONS = ROOT / "claim_decisions" / "v1_x_core_claim_dispositions.json"
RELEASE_PROFILES = ROOT / "editions" / "release_profiles.json"
CLAIM_IDENTITY_GRAPH = ROOT / "evidence_quality" / "claim_identity_graph.json"
TRANSITION_DIRS = (
    ROOT / "evidence_transitions" / "v1_0_measured",
    ROOT / "evidence_transitions" / "v1_x_measured",
)
GENERATED_STATUS_BEGIN = "<!-- canonical-status:generated-begin -->"
GENERATED_STATUS_END = "<!-- canonical-status:generated-end -->"


def public_status_summary_block(status: dict[str, Any]) -> str:
    counts = status["counts"]
    arguments = status["claim_state_distribution"]["support_states"].get("argument", 0)
    promoted = status["transition_counts"]["promoted_core_claims"]
    identity = status["claim_identity"]
    return (
        f"{GENERATED_STATUS_BEGIN}\n"
        "_Current canonical metrics (generated from machine records): "
        f"**{counts['chapters']} manifest chapters; {counts['sources']} public-safe records; "
        f"{counts['chapters']} chapter-core claims; {arguments}/{counts['chapters']} at `argument`; "
        f"{counts['externally_positioned_chapters']}/{counts['chapters']} chapters externally positioned; "
        f"{promoted} promoted core claims; "
        f"{identity['resolved_transition_count']}/{identity['review_accepted_transition_count']} accepted transitions identity-resolved "
        f"({identity['direct_atom_relation_count']} direct, {identity['subclaim_relation_count']} subclaim, "
        f"{identity['proxy_relation_count']} proxy; {identity['parent_support_movements']} parent movements).**_\n"
        f"{GENERATED_STATUS_END}"
    )


def current_claim_errors(surface: str, text: str, chapters: int,
                         arguments: int | None = None) -> list[str]:
    """Check the current support figures independently of surrounding editorial prose."""
    headings = {
        "README.md": "## 60-Second Trust Surface",
        "index.qmd": "## Current status",
        "docs/publication_readiness.md": "# Publication Readiness",
        "docs/public_status_contract.md": "## Deployment Object",
    }
    heading = headings[surface]
    expected = chapters if arguments is None else arguments
    # An old release quotation or an example cannot supply today's claim counts.
    visible = re.sub(r"^ {0,3}(```+|~~~+)[^\n]*\n.*?^ {0,3}\1[ \t]*$", "", text, flags=re.M | re.S)
    start, end = GENERATED_STATUS_BEGIN, GENERATED_STATUS_END
    visible = re.sub(
        r"<!--.*?(?:-->|\Z)", lambda m: m[0] if m[0] in (start, end) else "", visible, flags=re.S,
    )
    headings_here = list(re.finditer(rf"^{re.escape(heading)}[ \t]*$", visible, re.M))
    if len(headings_here) != 1:
        return [f"{surface} needs one {heading} section for current support"]
    body = re.split(r"^#{1,2}\s", visible[headings_here[0].end():], maxsplit=1, flags=re.M)[0]
    if surface == "docs/public_status_contract.md":
        # This contract also contains a deliberately historical example.
        body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
        counts = re.findall(r"\b(\d+)/(\d+) chapter-core claims at `argument`", " ".join(body.split()))
        if counts != [(str(expected), str(chapters))]:
            return [f"{surface} deployment support differs from {expected}/{chapters} at argument"]
        return []

    parts = body.splitlines()
    if (text.count(start) != 1 or text.count(end) != 1 or start not in parts
            or end not in parts or parts.index(start) >= parts.index(end)):
        return [f"{surface} needs one visible generated status block in {heading}"]
    block = " ".join(" ".join(parts[parts.index(start) + 1:parts.index(end)]).split())
    totals = re.findall(r"(?<![\w./+-])(\d+) chapter-core claims;", block)
    support = re.findall(r"(?<![\w./+-])(\d+)/(\d+) at `([^`]+)`;", block)
    promotions = re.findall(r"(?<![\w./+-])(\d+) promoted core claims;", block)
    if (totals != [str(chapters)] or support != [(str(expected), str(chapters), "argument")]
            or promotions != ["0"]):
        return [f"{surface} expected {chapters} chapter-core claims, {expected}/{chapters} at argument "
                "and zero promoted cores in the current status block"]
    return []


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def validate_against_schema(value: Any, schema: dict[str, Any], path: str = "status") -> list[str]:
    """Compatibility entrypoint; share standards validation, not domain policy."""
    return validate_value(value, schema, path)


def run_git(*args: str) -> str:
    from repository_custody import offline_git_environment
    completed = subprocess.run(
        ["git", *args],
        env=offline_git_environment(),
        cwd=ROOT,
        check=True,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=30,
    )
    return completed.stdout.strip()


def source_commit() -> str:
    candidate = os.environ.get("GITHUB_SHA") or run_git("rev-parse", "HEAD")
    value = candidate.strip().lower()
    if len(value) != 40 or any(ch not in "0123456789abcdef" for ch in value):
        raise ValueError(f"source commit must be a full 40-character SHA: {candidate!r}")
    return value


def source_tree_state() -> str:
    return "dirty" if run_git("status", "--porcelain", "--untracked-files=all") else "clean"


def build_timestamp() -> str:
    configured = os.environ.get("CANONICAL_STATUS_BUILD_TIMESTAMP") or os.environ.get("GITHUB_RUN_STARTED_AT")
    if configured:
        value = configured.strip()
        datetime.fromisoformat(value.replace("Z", "+00:00"))
        return value
    epoch = os.environ.get("SOURCE_DATE_EPOCH")
    if epoch:
        return datetime.fromtimestamp(int(epoch), tz=timezone.utc).isoformat().replace("+00:00", "Z")
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def public_path(source_path: str) -> str:
    path = Path(source_path)
    return str(path.with_suffix(".html"))


def identity_inputs() -> list[Path]:
    return [*(ROOT / path for path in support.inputs()), CLAIM_IDENTITY_GRAPH, ROOT / "scripts/build_claim_identity_graph.py",
            ROOT / "scripts/validate_evidence_transitions.py", transitions.SCHEMA,
            ROOT / "scripts/validate_non_core_evidence_ledger.py", *ledger.CIRCLE_SCOPE_INPUTS,
            identities.REGISTRY, *identities.ADDENDA, *identities.transition_paths()]


def verified_identity() -> tuple[dict, str, tuple[int, int]]:
    """Reject stale claim projections even when every aggregate count is unchanged."""
    raw = CLAIM_IDENTITY_GRAPH.read_bytes()
    graph = json.loads(raw, object_pairs_hook=identities.unique_fields)
    registry = identities.load(identities.REGISTRY)
    expected, accepted = identities.resolve(registry)
    if json.dumps(graph, sort_keys=True) != json.dumps(expected, sort_keys=True):
        raise ValueError("claim identity graph disagrees with current transitions or canonical claims")
    schema = transitions.load_json(transitions.SCHEMA)
    for path, row, _ in accepted:
        problems = transitions.decision_errors(row, schema, path.name)
        if problems:
            raise ValueError("; ".join(problems[:4]))
    atom, = (row for row in registry["atoms"] if row["atom_id"] == ledger.CIRCLE_ID)
    decision, = (row for _, row, _ in accepted if row["claim_id"] == ledger.CIRCLE_ID)
    ledger.check_circle_reproduction(atom, decision)
    identity_summary = graph["summary"]
    identity = {
        "review_accepted_transition_count": int(identity_summary["review_accepted_transition_count"]),
        "resolved_transition_count": int(identity_summary["resolved_transition_count"]),
        "unresolved_transition_count": int(identity_summary["unresolved_transition_count"]),
        "canonical_atom_count": int(identity_summary["canonical_atom_count"]),
        "direct_atom_relation_count": int(identity_summary["relation_counts"]["atom"]),
        "subclaim_relation_count": int(identity_summary["relation_counts"]["subclaim_of"]),
        "proxy_relation_count": int(identity_summary["relation_counts"]["proxy_for"]),
        "parent_support_movements": 0,
    }
    views = support.current_support()
    if set(views) != {row["claim_id"] for _, row, _ in accepted if row["transition_effect"] == "upward"}:
        raise ValueError("incomplete review of the upward population")
    # The historical public counters refer to the two measured collections only.
    measured = [row for path, row, _ in accepted if path.parent in TRANSITION_DIRS]
    upward = sum(row["transition_effect"] == "upward" for row in measured)
    blocks = sum(row["transition_effect"] == "no_change" and
                 row["support_state_effect"] == "blocks_promotion" for row in measured)
    return identity, sha256_bytes(raw), (upward, blocks)


def accepted_transition_counts() -> tuple[int, int]:
    return verified_identity()[2]


def check_supplied_identity(status: dict) -> None:
    identity, digest, (upward, blocks) = verified_identity()
    counts = status["transition_counts"]
    if (status["claim_identity"] != identity or status["digests"]["claim_identity_graph_sha256"] != digest
            or counts["whole_book_upward"] != support.totals(support.current_support())["upward"]
            or counts["withdrawals"] != support.totals(support.current_support())["withdrawn"]
            or status["digests"]["support_review_sha256"] != support.DIGEST
            or counts["accepted_non_core_upward_transitions"] != upward
            or counts["accepted_blocks_promotion_decisions"] != blocks):
        raise ValueError("supplied status disagrees with current claim identity or transition counts")


def build_status(
    *,
    timestamp: str | None = None,
    source_commit_override: str | None = None,
    source_tree_state_override: str | None = None,
) -> dict[str, Any]:
    config = load_json(CONFIG)
    structure = load_json(STRUCTURE)
    inventory = load_json(INVENTORY)
    dispositions = load_json(DISPOSITIONS)
    if not isinstance(config, dict) or not isinstance(structure, dict):
        raise TypeError("public status config and book structure must contain objects")
    if not isinstance(inventory, list):
        raise TypeError("source inventory must contain a list")
    if not isinstance(dispositions, dict) or not isinstance(dispositions.get("summary"), dict):
        raise TypeError("core claim dispositions must contain a summary object")

    chapters = [
        chapter
        for part in structure.get("parts", [])
        for chapter in part.get("chapters", [])
        if isinstance(chapter, dict)
    ]
    appendices = [row for row in structure.get("appendices", []) if isinstance(row, dict)]
    chapter_order = [
        {
            "position": index,
            "id": str(chapter["id"]),
            "title": str(chapter["title"]),
            "source_path": str(chapter["file"]),
            "public_path": public_path(str(chapter["file"])),
        }
        for index, chapter in enumerate(chapters, start=1)
    ]
    appendix_order = [
        {
            "position": index,
            "id": str(row.get("id") or Path(str(row["file"])).stem),
            "title": str(row["title"]),
            "source_path": str(row["file"]),
            "public_path": public_path(str(row["file"])),
        }
        for index, row in enumerate(appendices, start=1)
    ]
    positioning_rows = external_positioning_rows()
    if len(positioning_rows) != len(chapters):
        raise ValueError("external-positioning audit row count does not match manifest chapter count")
    externally_positioned = sum(1 for row in positioning_rows if row["status"] == "positioned")
    identity, identity_digest, (upward, blocks) = verified_identity()
    summary = dispositions["summary"]
    commit = source_commit_override or source_commit()
    tree_state = source_tree_state_override or source_tree_state()
    if len(commit) != 40 or any(ch not in "0123456789abcdef" for ch in commit):
        raise ValueError("source_commit_override must be a full lowercase SHA")
    if tree_state not in {"clean", "dirty"}:
        raise ValueError("source_tree_state_override must be clean or dirty")
    built_at = timestamp or build_timestamp()
    order_bytes = json.dumps(chapter_order, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode("utf-8")
    status = {
        "schema_version": str(config["schema_version"]),
        "status_id": f"{config['active_version']}:{commit[:12]}:{sha256_bytes(order_bytes)[:12]}",
        "active_version": str(config["active_version"]),
        "baseline_release": str(config["baseline_release"]),
        "release_profile": str(config["release_profile"]),
        "deployment_channel": str(config["deployment_channel"]),
        "site_url": str(config["site_url"]),
        "source_commit": commit,
        "source_tree_state": tree_state,
        "build_context": "tested_commit" if tree_state == "clean" else "local_worktree",
        "build_timestamp": built_at,
        "counts": {
            "parts": len(structure.get("parts", [])),
            "chapters": len(chapters),
            "sources": len(inventory),
            "appendices": len(appendices),
            "expected_book_pages": len(structure.get("front_matter", [])) + len(chapters) + len(appendices),
            "externally_positioned_chapters": externally_positioned,
        },
        "claim_state_distribution": {
            "claim_labels": dict(sorted(Counter(str(chapter.get("claim_label")) for chapter in chapters).items())),
            "support_states": dict(sorted(Counter(str(chapter.get("evidence_level")) for chapter in chapters).items())),
        },
        "transition_counts": {
            "whole_book_upward": support.totals(support.current_support())["upward"],
            "withdrawals": support.totals(support.current_support())["withdrawn"],
            "core_no_change_dispositions": int(summary["accepted_core_transition_dispositions"]),
            "core_no_promotion_dispositions": int(summary["accepted_no_promotion_dispositions"]),
            "promoted_core_claims": int(summary["promoted_core_claims"]),
            "accepted_non_core_upward_transitions": upward,
            "accepted_blocks_promotion_decisions": blocks,
        },
        "claim_identity": identity,
        "digests": {
            "support_review_sha256": support.DIGEST,
            "book_structure_sha256": sha256_file(STRUCTURE),
            "source_inventory_sha256": sha256_file(INVENTORY),
            "claim_dispositions_sha256": sha256_file(DISPOSITIONS),
            "release_profiles_sha256": sha256_file(RELEASE_PROFILES),
            "chapter_order_sha256": sha256_bytes(order_bytes),
            "claim_identity_graph_sha256": identity_digest,
        },
        "chapter_order": chapter_order,
        "appendix_order": appendix_order,
        "non_claims": [
            "This status record reports repository and release metadata, not a validated ASI implementation.",
            "A clean tested commit and successful render do not prove model quality, safety, security, or chapter-core claims.",
            "A dirty local-worktree record is not a release or deployment attestation.",
            "External positioning and source counts do not imply exhaustive literature coverage or reproduced results."
        ],
    }
    validate_status_shape(status)
    schema = load_json(SCHEMA)
    if not isinstance(schema, dict):
        raise TypeError("canonical public status schema must contain an object")
    schema_errors = validate_against_schema(status, schema)
    if schema_errors:
        raise ValueError("canonical public status schema validation failed:\n - " + "\n - ".join(schema_errors))
    return status


def validate_status_shape(status: dict[str, Any]) -> None:
    required = {
        "schema_version", "status_id", "active_version", "baseline_release", "release_profile",
        "deployment_channel", "site_url", "source_commit", "source_tree_state", "build_context",
        "build_timestamp", "counts", "claim_state_distribution", "transition_counts", "claim_identity", "digests",
        "chapter_order", "appendix_order", "non_claims",
    }
    missing = sorted(required - set(status))
    if missing:
        raise ValueError("canonical status missing fields: " + ", ".join(missing))
    chapters = int(status["counts"]["chapters"])
    sources = int(status["counts"]["sources"])
    if chapters != len(status["chapter_order"]):
        raise ValueError("chapter count does not match chapter order length")
    if sum(status["claim_state_distribution"]["support_states"].values()) != chapters:
        raise ValueError("support-state distribution does not match chapter count")
    if sum(status["claim_state_distribution"]["claim_labels"].values()) != chapters:
        raise ValueError("claim-label distribution does not match chapter count")
    if chapters <= 0 or sources <= 0:
        raise ValueError("chapter and source counts must be positive")
    if not 0 <= int(status["counts"]["externally_positioned_chapters"]) <= chapters:
        raise ValueError("externally positioned chapter count must be within manifest chapter bounds")
    identity = status["claim_identity"]
    if identity["resolved_transition_count"] != identity["review_accepted_transition_count"]:
        raise ValueError("accepted transition identity graph is not fully resolved")
    if identity["unresolved_transition_count"] != 0 or identity["parent_support_movements"] != 0:
        raise ValueError("claim identity graph permits unresolved identity or parent support movement")
    relation_total = (
        identity["direct_atom_relation_count"]
        + identity["subclaim_relation_count"]
        + identity["proxy_relation_count"]
    )
    if relation_total != identity["resolved_transition_count"]:
        raise ValueError("claim identity relation counts do not equal resolved transitions")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, help="Write the complete status record to this path; otherwise print JSON.")
    parser.add_argument("--timestamp", help="Explicit ISO-8601 build timestamp for deterministic tests.")
    args = parser.parse_args()
    status = build_status(timestamp=args.timestamp)
    body = json.dumps(status, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        output = args.output if args.output.is_absolute() else ROOT / args.output
        ProjectionFiles().write(output, body)
        display = output.relative_to(ROOT) if output.is_relative_to(ROOT) else output
        print(
            f"Canonical public status wrote {display}: "
            f"{status['counts']['chapters']} chapters, {status['counts']['sources']} sources, "
            f"tree={status['source_tree_state']}."
        )
    else:
        print(body, end="")


if __name__ == "__main__":
    main()
