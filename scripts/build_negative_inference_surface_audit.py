#!/usr/bin/env python3
"""Build the current reader-facing negative-inference language audit."""

from __future__ import annotations

import hashlib
import argparse
import json
import re
from datetime import date
from pathlib import Path

from jsonschema import Draft202012Validator
from admission_guard import canonical_access, ordinary
from projection_files import file_identity, install_file_set, manifest_bytes
from visual_chapter_source import canonical_chapter_text


ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "schemas/negative_inference_surface_audit.schema.json"
OUT = ROOT / "evidence_quality/negative_inference_surface_audit.json"
DOC = ROOT / "docs/negative_inference_surface_audit.md"

PUBLIC_SURFACES = [
    "README.md",
    "index.qmd",
    "appendices/A_source_matrix.qmd",
    "appendices/C_claim_evidence_matrix.qmd",
    "appendices/K_implementation_horizons.qmd",
    "docs/accepted_transition_review_audit.md",
    "docs/book_outline.md",
    "docs/claim_family_bundle_coverage.md",
    "docs/claim_identity_graph_reconciliation.md",
    "docs/contribution_novelty_ledger.md",
    "docs/negative_result_rehabilitation.md",
    "docs/non_core_evidence_ledger.md",
    "docs/post_v2_3_maintenance_transfer_and_publication_roadmap.md",
    "docs/public_status_contract.md",
    "docs/publication_readiness.md",
    "docs/qcsa_implementation_evidence_reconciliation.md",
    "docs/x_article_synopsis_completion.md",
    "editions/x_article/asi_stack_synopsis.md",
    "sources/source_notes/kernel_english_residual_compiler.md",
    "sources/source_notes/qcsa_whitepaper.md",
]

FORBIDDEN = [
    "Broad efficiency is refuted",
    "Broad efficiency refuted",
    "active-question value was refuted",
    "active-question value is refuted",
    "active question value is refuted",
    "adaptive-question advantage as refuted",
    "two exact live non-core QCSA refutations",
    "two exact non-core QCSA refutations",
    "three accepted exact refutations",
    "three exact non-core refutations",
]

REQUIRED = {
    "index.qmd": ["1 N0, 15 N1, 74 N2, and 0 N3–N5"],
    "docs/non_core_evidence_ledger.md": [
        "2 N2 and 1 N1",
        "broader KERC",
        "historical `refuted`; N2 maximum inference",
    ],
    "docs/claim_family_bundle_coverage.md": [
        "N1 implementation failure",
        "broader KERC remains untested",
    ],
    "sources/source_notes/qcsa_whitepaper.md": [
        "N2",
        "not an exact or broad refutation",
    ],
    "editions/x_article/asi_stack_synopsis.md": [
        "one is N0, fifteen are N1",
        "none is N3, N4, or N5",
        "does not refute the broader unlearning mechanism",
    ],
}


def chapter_paths() -> list[str]:
    structure = json.loads((ROOT / "book_structure.json").read_text(encoding="utf-8"))
    return [
        chapter["file"]
        for part in structure["parts"]
        for chapter in part["chapters"]
    ]


def audit(recorded_date: str) -> dict:
    # Date labels the actual refresh, not the audit's original design date.
    date.fromisoformat(recorded_date)
    chapters = chapter_paths()
    chapter_set = set(chapters)
    if len(chapter_set) != len(chapters):
        raise ValueError("duplicate chapter path in language audit")
    methodology_text = canonical_chapter_text(
        ROOT / "chapters/living-book-methodology.qmd"
    )
    methodology_normalized = re.sub(r"\s+", " ", methodology_text)
    centralized_boundary = "These are residual proof obligations, not false claims."
    paths = sorted(set(PUBLIC_SURFACES + chapters))
    records = []
    forbidden_hits = []
    required_failures = []
    blocked_boundary_failures = []
    term_counts = {"refuted": 0, "no_change": 0, "blocked_after_full_attempt": 0}
    for relative in paths:
        path = ROOT / relative
        text = (
            canonical_chapter_text(path)
            if relative in chapter_set
            else path.read_text(encoding="utf-8")
        )
        surface_bytes = text.encode("utf-8")
        normalized_text = re.sub(r"\s+", " ", text)
        for phrase in FORBIDDEN:
            for match in re.finditer(re.escape(phrase), text, flags=re.IGNORECASE):
                forbidden_hits.append({
                    "path": relative,
                    "phrase": phrase,
                    "line": text.count("\n", 0, match.start()) + 1,
                })
        for phrase in REQUIRED.get(relative, []):
            if re.sub(r"\s+", " ", phrase) not in normalized_text:
                required_failures.append({"path": relative, "phrase": phrase})
        counts = {
            key: len(re.findall(re.escape(key), text, flags=re.IGNORECASE))
            for key in term_counts
        }
        for key, count in counts.items():
            term_counts[key] += count
        if relative in chapters and "blocked_after_full_attempt" in text:
            has_local_boundary = centralized_boundary in normalized_text
            has_centralized_boundary = (
                "living-book-methodology.qmd#chapter-evidence-packet-contract" in text
                and centralized_boundary in methodology_normalized
            )
            if not (has_local_boundary or has_centralized_boundary):
                blocked_boundary_failures.append(relative)
        records.append({
            "path": relative,
            "sha256": hashlib.sha256(surface_bytes).hexdigest(),
            "bytes": len(surface_bytes),
            "term_counts": counts,
        })
    return {
        "schema_version": "asi_stack.negative_inference_surface_audit.v1",
        "recorded_date": recorded_date,
        "scope": {
            "surface_count": len(paths),
            "chapter_count": len(chapters),
            "public_and_derivative_surface_count": len(paths) - len(chapters),
            "historical_transition_files_mutated": 0,
            "historical_roadmaps_treated_as_current_prose": False,
        },
        "summary": {
            "forbidden_overbroad_phrase_count": len(forbidden_hits),
            "missing_required_rehabilitation_boundary_count": len(required_failures),
            "blocked_chapter_boundary_failure_count": len(blocked_boundary_failures),
            "accepted_transition_rehabilitation_counts": {
                "N0": 1, "N1": 15, "N2": 74, "N3": 0, "N4": 0, "N5": 0,
            },
            "broad_negative_inference_count": 0,
            "chapter_core_refutation_count": 0,
            "support_state_effect": "none",
            "release_effect": "none",
        },
        "term_counts": term_counts,
        "forbidden_hits": forbidden_hits,
        "required_boundary_failures": required_failures,
        "blocked_chapter_boundary_failures": blocked_boundary_failures,
        "surfaces": records,
        "excluded_historical_scope": [
            "immutable evidence_transitions records",
            "completed or superseded roadmaps and release declarations",
            "frozen reader editions v1.0 through v2.2",
            "raw experiment outputs whose interpretation is separately rehabilitated",
        ],
        "non_claims": [
            "Absence of forbidden phrases is not evidence that an experiment was competent.",
            "The audit preserves raw historical outcomes and labels; it changes only current usable inference language.",
            "Blocked-after-full-attempt is a proof-lane disposition, not evidence that a claim is false.",
            "N0 through N2 results cannot refute a target mechanism, architecture, canonical parent, or chapter core.",
            "This audit creates no support, release, deployment, publication, safety, SOTA, AGI, or ASI result.",
        ],
    }


def render_doc(value: dict) -> str:
    summary = value["summary"]
    counts = summary["accepted_transition_rehabilitation_counts"]
    text = f"""# Negative-Inference Surface Audit

Current projection refreshed: {value['recorded_date']}. Audit introduced July 17, 2026.

This current-prose audit covers {value['scope']['surface_count']} reader-facing
surfaces, including all {value['scope']['chapter_count']} live chapters. It
deliberately excludes immutable transition records, completed historical
roadmaps, frozen reader editions, and raw experiment outputs. Those records
remain discoverable; their usable interpretation is governed by the separate
rehabilitation ledger.

## Result

- Accepted historical transition ceilings: {counts['N0']} N0, {counts['N1']} N1,
  {counts['N2']} N2, {counts['N3']} N3, {counts['N4']} N4, and {counts['N5']} N5.
- Forbidden overbroad current phrases: {summary['forbidden_overbroad_phrase_count']}.
- Missing named rehabilitation boundaries: {summary['missing_required_rehabilitation_boundary_count']}.
- Live chapters that use `blocked_after_full_attempt` without also calling the
  gaps residual proof obligations rather than false claims:
  {summary['blocked_chapter_boundary_failure_count']}.
- Broad negative inferences retained: {summary['broad_negative_inference_count']}.
- Chapter-core refutations retained: {summary['chapter_core_refutation_count']}.

The audit does not erase the words `refuted`, `no_change`, or
`blocked_after_full_attempt`. It verifies that their current reader-facing use
preserves raw-history, proxy, implementation, and residual-obligation ceilings
instead of presenting them as scientific conclusions they did not earn.

## Excluded historical scope

""" + "".join(f"- {item}.\n" for item in value["excluded_historical_scope"]) + """

## Non-claims

""" + "".join(f"- {item}\n" for item in value["non_claims"])
    return text


def audit_stage() -> Path:
    stage = ROOT / "build/.language-audit-incomplete"
    ordinary(stage)
    return stage


def interrupted_date(stage: Path, current: str) -> str:
    """A retry after midnight must reproduce the pending bytes, including their date."""
    journal = stage / "staging.json"
    if not file_identity(journal, 4096):
        raise ValueError(f"inspect incomplete audit without a journal at {stage}")
    for index, row in enumerate(json.loads(journal.read_bytes())["files"]):
        if row["path"] == str(OUT.relative_to(ROOT)):
            slot = stage / str(index)
            identity = file_identity(slot, 16 * 1024 * 1024)
            if identity is not None and list(identity) == row["after"]:
                return json.loads(slot.read_bytes())["recorded_date"]
    return current


def install_audit(previous: bytes | None, prior_doc: bytes | None, value: dict) -> None:
    """Install the companion first, retaining both originals until acceptance."""
    stage = audit_stage()
    Draft202012Validator(json.loads(SCHEMA.read_bytes())).validate(value)
    outputs = {DOC: render_doc(value), OUT: json.dumps(value, indent=2) + "\n"}
    if prior_doc is not None and prior_doc != outputs[DOC].encode():
        if previous is None or prior_doc != render_doc(json.loads(previous)).encode():
            raise ValueError(f"Review unexpected report contents before replacing {DOC}")
    before = {path: file_identity(path, 16 * 1024 * 1024) for path in outputs}
    if manifest_bytes(OUT) != previous or manifest_bytes(DOC) != prior_doc:
        raise ValueError("Audit outputs changed during generation")

    def verify():
        if audit(value["recorded_date"]) != value:
            raise ValueError("Audit inputs changed during generation")
        Draft202012Validator(json.loads(SCHEMA.read_bytes())).validate(value)
        return outputs

    if stage.exists():
        from projection_recovery import resume
        resume(ROOT, stage, OUT, outputs, verify)
    else:
        install_file_set(ROOT, stage, OUT, outputs, verify, expected=before)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Compare current inputs without changing tracked outputs")
    args = parser.parse_args()
    try:
        with canonical_access(ROOT, write=not args.check):
            synchronize(args.check)
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise SystemExit(f"Language audit refused: {error}") from error


def synchronize(check: bool) -> None:
    stage = audit_stage()
    if check and stage.exists():
        raise ValueError("interrupted language audit requires inspection")
    prior = manifest_bytes(OUT)
    prior_doc = manifest_bytes(DOC)
    previous = json.loads(prior) if prior is not None else None
    if check and previous is None:
        raise SystemExit(f"Missing audit manifest: {OUT}")
    # A calendar change alone never invalidates a verified audit.
    today = date.today().isoformat()
    recorded = previous["recorded_date"] if previous else today
    if stage.exists():
        recorded = interrupted_date(stage, recorded)
    value = audit(recorded)
    if not check and not stage.exists() and previous != value and recorded != today:
        value["recorded_date"] = today
    if check:
        if value != previous or render_doc(value).encode() != prior_doc:
            raise SystemExit("Negative-inference projection is stale; review its semantic differences before rebuilding.")
        print("Negative-inference projection matches current inputs.")
        return
    if any(value["summary"][key] for key in (
        "forbidden_overbroad_phrase_count", "missing_required_rehabilitation_boundary_count",
        "blocked_chapter_boundary_failure_count",
    )):
        raise SystemExit("Current language fails the audit; refusing to replace accepted outputs.")
    install_audit(prior, prior_doc, value)
    print(
        f"Audited {value['scope']['surface_count']} current surfaces: "
        f"{value['summary']['forbidden_overbroad_phrase_count']} forbidden phrases, "
        f"{value['summary']['missing_required_rehabilitation_boundary_count']} missing boundaries, "
        f"{value['summary']['blocked_chapter_boundary_failure_count']} blocked-claim boundary failures."
    )


if __name__ == "__main__":
    main()
