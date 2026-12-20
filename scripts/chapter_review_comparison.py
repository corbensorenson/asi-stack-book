"""Compare live projections with retained packets plus explicit editorial decisions.

The projections reuse historical schemas in memory. Never serialize them as
renewed reviews or treat any historical reviewer as signing current text.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from repository_custody import historical_bytes
from retained_chapter_reviews import compare_chapters
from visual_chapter_source import canonical_chapter_sha256, canonicalize_chapter_source

ROOT = Path(__file__).resolve().parents[1]
REVIEW = ROOT / "evidence_quality/chapter_review_comparison_2026_12_13.json"
REVIEW_SHA256 = "63c19a0a2d5d6a6ff5b103bbe591ebc604cb6f818ff6d5e77a6b7039bb9cc2c3"
JULY = "332434e58144fe971cda7f380e8df9b7c5ebb29b"
WORLD = "governed-world-models-and-reality-grounding"
WORLD_VERSION = "5fc3ddd7ec4e424ecfe8a454d3845b3c99742790"


def december_19_readings() -> dict:
    raw = (REVIEW.parent / "chapter_review_comparison_2026_12_19.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != "1299ab510075610fd50ed3ee265d1c7d4322578e54eb82146952dbfb916cd7f3":
        raise ValueError("December 19 comparison changed. Review the new decisions.")
    return json.loads(raw)["chapters"]


def editorial_review() -> dict:
    raw = REVIEW.read_bytes()
    if hashlib.sha256(raw).hexdigest() != REVIEW_SHA256:
        raise ValueError("Editorial comparison changed. Review the decisions before accepting new text.")
    review = json.loads(raw)
    # Keep December 13 attribution on the original bytes. This later reading
    # covers the same five sections, with no new atom or proof decision.
    training = review["chapters"]["governed-model-training-distributed-optimization-and-scaling"]
    training["chapter_sha256"] = "8e37f5174bad09cf899e8b0fe44d9b93232ccbb460127780e5b6ed8837102e6c"
    training["reading"] += (
        " December 15 source correction. EGGROLL §4.2 shares base weights across"
        " different input rows. The arithmetic example gives no throughput evidence."
    )
    for owner, later in december_19_readings().items():
        for group in ("chapters", "owner_repairs"):
            if owner in review[group]:
                item = review[group][owner]
                item["chapter_sha256"] = later["chapter_sha256"]
                item["reading"] += " December 19 review. " + " ".join(later["basis"])
    # December 20 editorial comparisons. Each addition is a teaching
    # exercise. Keep all original packet identities and dispositions.
    training["chapter_sha256"] = "a229e62505a613c213e57378b244496555368dc4eba0cddf29c50a32fcba3ad5"
    training["reading"] += (
        " December 20. The two-desk curriculum varies a query order and"
        " supplies the mapping. Its 180-question tie leaves the checkpoint"
        " restart boundary and all optimizer claims unchanged."
        " The added comparison separates candidate availability, hidden-grade"
        " selection, delivery and scoring. These are proposed measurements."
        " They add no evidence for faithful checkpoint resume."
    )
    envelope = review["owner_repairs"]["executable-specifications-and-lean-proof-envelope"]
    envelope["chapter_sha256"] = "4b0e8734a4c2041c4d382f3546d6f00ac2919710e28b4a779e67ccea0bf35e74"
    envelope["reading"] += (
        " December 20. The standalone choice theorem assumes feasibility."
        " It issues no evidence about the adapter, runtime or service and"
        " adds no manifest target. The original adapter objection stands."
    )
    return review


def require_projection(expected: dict, candidate: dict) -> None:
    # Compare JSON types too. Python equality accepts False for 0.
    if json.dumps(expected, sort_keys=True) != json.dumps(candidate, sort_keys=True):
        raise ValueError("Unreviewed change outside the recorded chapter and field comparisons.")


def verify_claims(packet: Path, candidate: dict, *, packet_digest: str, packet_commit: str,
                  round22: bool = False) -> None:
    raw = packet.read_bytes()
    comparison = compare_chapters(
        raw, candidate, packet_path=packet.relative_to(ROOT).as_posix(),
        packet_digest=packet_digest, packet_commit=packet_commit,
        exceptions={} if round22 else {WORLD: WORLD_VERSION},
    )
    review = editorial_review()
    expected = json.loads(raw)
    for row in expected["chapter_reviews"]:
        owner = row["chapter_id"]
        digest = review["chapters"][owner]["chapter_sha256"]
        if canonical_chapter_sha256(ROOT / "chapters" / f"{owner}.qmd") != digest:
            raise ValueError(f"{owner}: chapter has changed since editorial review")
        row["chapter_sha256"] = digest

    decisions = review["field_reviews"] if round22 else []
    if comparison["changed_claims"] != [
        {"id": item["id"], "changed_fields": [item["field"]]} for item in decisions
    ]:
        raise ValueError("Changed claim identities or fields differ from the editorial review.")
    approved = {item["id"]: item for item in decisions}
    for old, new in zip(expected["atoms"], candidate["atoms"], strict=True):
        item = approved.get(old["id"])
        if item:
            field = item["field"]
            value = new[field]
            if hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest() != item["current_value_sha256"]:
                raise ValueError(f"{old['id']}: reviewed {field} changed again")
            old[field] = value
    require_projection(expected, candidate)


def verify_maturity(packet: Path, report: Path, candidate: dict) -> None:
    for path in (packet, report):
        if historical_bytes(JULY, path.relative_to(ROOT).as_posix()) != path.read_bytes():
            raise ValueError(f"Retained July file changed: {path.name}")
    expected = json.loads(packet.read_bytes())
    review = editorial_review()
    replacement = review["specificity_review"]
    for group, decisions, path_key in (
        ("chapter_records", review["chapters"], "chapter_path"),
        ("accepted_existing_owner_repairs", review["owner_repairs"], "path"),
    ):
        for row in expected[group]:
            owner, path = row["chapter_id"], row[path_key]
            original = historical_bytes(WORLD_VERSION if owner == WORLD else JULY, path)
            text = canonicalize_chapter_source(original.decode())
            if hashlib.sha256(text.encode()).hexdigest() != row["chapter_sha256"]:
                raise ValueError(f"{owner}: cannot reproduce July maturity input")
            digest = decisions[owner]["chapter_sha256"]
            if canonical_chapter_sha256(ROOT / path) != digest:
                raise ValueError(f"{owner}: maturity input changed since editorial review")
            row["chapter_sha256"] = digest
            if owner == replacement["chapter_id"]:
                anchor, = (item for item in row["chapter_specificity_evidence"]
                           if item["anchor"] == replacement["retained_anchor"])
                anchor["anchor"] = replacement["current_anchor"]
    require_projection(expected, candidate)
