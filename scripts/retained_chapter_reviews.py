"""Locate the exact chapter versions behind a retained review, without writing files."""

from __future__ import annotations

import hashlib
import json

from repository_custody import historical_bytes
from visual_chapter_source import canonicalize_chapter_source


def compare_chapters(retained: bytes, candidate: dict, *, packet_path: str, packet_digest: str,
                     packet_commit: str, exceptions: dict[str, str] | None = None) -> dict:
    if (hashlib.sha256(retained).hexdigest() != packet_digest
            or historical_bytes(packet_commit, packet_path) != retained):
        raise ValueError("Review packet differs from the retained review. Inspect the original before proceeding.")
    previous = json.loads(retained)
    reviews = previous["chapter_reviews"]
    rows = []
    for old, new in zip(reviews, candidate["chapter_reviews"], strict=True):
        if old["chapter_id"] != new["chapter_id"] or old.get("chapter_path") != new.get("chapter_path"):
            raise ValueError("Chapter identity changed. Reconcile the owner before comparing text.")
        owner = old["chapter_id"]
        path = old.get("chapter_path", f"chapters/{owner}.qmd")
        commit = (exceptions or {}).get(owner, packet_commit)
        original = historical_bytes(commit, path).decode("utf-8")
        digest = hashlib.sha256(canonicalize_chapter_source(original).encode()).hexdigest()
        if digest != old["chapter_sha256"]:
            raise ValueError(f"retained chapter does not reproduce its review digest: {path}")
        rows.append({"chapter": path, "compare_from": commit, "retained_sha256": digest,
                     "current_sha256": new["chapter_sha256"], "text_matches": digest == new["chapter_sha256"]})
    changes = []
    for old, new in zip(previous["atoms"], candidate["atoms"], strict=True):
        if old["id"] != new["id"]:
            raise ValueError("Claim identity or order changed. Reconcile before comparing claim fields.")
        fields = sorted(k for k in old.keys() | new.keys() if k not in old or k not in new or old[k] != new[k])
        if fields:
            changes.append({"id": old["id"], "changed_fields": fields})
    return {"retained_packet_commit": packet_commit, "chapter_comparisons": rows,
            "claim_rows": len(previous["atoms"]), "claims_match": not changes,
            "changed_claims": changes,
            "review_fields_match_except_digest": all(
                old == {**new, "chapter_sha256": old["chapter_sha256"]}
                for old, new in zip(reviews, candidate["chapter_reviews"], strict=True)),
            "current_projection_matches": previous == candidate,
            "scope": "Historical comparison only. No review renewal or support change."}
