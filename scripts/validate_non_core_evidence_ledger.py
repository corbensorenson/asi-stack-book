#!/usr/bin/env python3
"""Validate the public non-core evidence ledger.

The ledger is intentionally narrow: it makes accepted non-core transitions
visible without letting them read as chapter-core support-state promotions.
"""

from __future__ import annotations

import hashlib
import current_support as support
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "docs" / "non_core_evidence_ledger.md"
BOOK_STRUCTURE = ROOT / "book_structure.json"
CLAIM_REVISION = ROOT / "claim_revisions" / "v1_x" / "manifest_core_claim_count_narrowing.json"
APPENDIX_C = ROOT / "appendices" / "C_claim_evidence_matrix.qmd"
README = ROOT / "README.md"
INDEX = ROOT / "index.qmd"

EXPECTED = {
    "circle-calculus-and-proof-carrying-ai-contracts.mechanism.003": {"state": "prototype-backed", "transition": "evidence_transitions/post_v2_3/p5_circle_named_target_receipt_prototype_backed.json"},
    "system-boundaries-and-authority.invariant.001": {"state": "synthetic-test-backed", "transition": "evidence_transitions/post_v2_3/p5_authority_no_silent_expansion_synthetic_test_backed.json"},
    "kerc.protected_exact_handle_preservation": {
        "state": "synthetic-test-backed",
        "transition": "evidence_transitions/post_v2_3/kerc_protected_exact_handle_synthetic_test_backed.json",
    },
    "kerc.interaction_shared_glossary_break_even": {
        "state": "synthetic-test-backed",
        "transition": "evidence_transitions/post_v2_3/kerc_shared_glossary_break_even_synthetic_test_backed.json",
    },
    "situated-world-model.finite-pomdp-governed-acquisition-and-consolidation": {
        "state": "synthetic-test-backed",
        "transition": "evidence_transitions/post_v2_3/situated_world_model_finite_pomdp_synthetic_test_backed.json",
    },
    "governed-usefulness.held-out-local-policy-effect": {
        "state": "synthetic-test-backed",
        "transition": "evidence_transitions/post_v2_3/governed_usefulness_held_out_local_promote.json",
    },
    "living-book-methodology.phase5_harness_registry_runner": {
        "state": "synthetic-test-backed",
        "transition": "evidence_transitions/v1_0_measured/phase5_harness_runner_synthetic_test_backed.json",
    },
    "resource-economics.costed_route_budget_slice": {
        "state": "synthetic-test-backed",
        "transition": "evidence_transitions/v1_0_measured/costed_route_resource_slice_synthetic_test_backed.json",
    },
    "resource-economics.finite_burst_load_smoothing_selector": {
        "state": "synthetic-test-backed",
        "transition": "evidence_transitions/v1_x_measured/resource_load_stability_selector_synthetic_test_backed.json",
    },
    "resource-economics.scoped_workflow_trace_route_selector": {
        "state": "empirical-test-backed",
        "transition": "evidence_transitions/v1_x_measured/resource_workload_quality_selector_empirical_test_backed.json",
    },
    "circle-calculus.external_rope_receipt_replay": {
        "state": "prototype-backed",
        "transition": "evidence_transitions/v1_0_measured/circle_external_rope_receipt_prototype_backed.json",
    },
    "compact-generative-systems.compact_gvr_receipt_slice": {
        "state": "synthetic-test-backed",
        "transition": "evidence_transitions/v1_x_measured/compact_gvr_slice_synthetic_test_backed.json",
    },
    "project-theseus-as-report-first-implementation-reference.artifact_retention_replay_gate_import": {
        "state": "prototype-backed",
        "transition": "evidence_transitions/v1_x_measured/theseus_artifact_retention_replay_import_prototype_backed.json",
    },
    "moral-uncertainty-and-value-conflict.theseus_governance_rights_receipt_suite_import": {
        "state": "prototype-backed",
        "transition": "evidence_transitions/v1_x_measured/theseus_governance_rights_receipt_suite_import_prototype_backed.json",
    },
    "resource-economics.simulation_fidelity_receipt_suite_import": {
        "state": "prototype-backed",
        "transition": "evidence_transitions/v1_x_measured/theseus_simulation_fidelity_receipt_suite_import_prototype_backed.json",
    },
    "resource-economics.theseus_rlds_minari_trace_export_import": {
        "state": "prototype-backed",
        "transition": "evidence_transitions/v1_x_measured/theseus_rlds_minari_trace_export_import_prototype_backed.json",
    },
    "project-theseus-as-report-first-implementation-reference.module_definition_of_done_gate_import": {
        "state": "prototype-backed",
        "transition": "evidence_transitions/v1_x_measured/theseus_module_definition_of_done_import_prototype_backed.json",
    },
    "project-theseus-as-report-first-implementation-reference.project_registry_reality_import": {
        "state": "prototype-backed",
        "transition": "evidence_transitions/v1_x_measured/theseus_project_registry_import_prototype_backed.json",
    },
    "project-theseus-as-report-first-implementation-reference.assistant_reference_trace_import": {
        "state": "prototype-backed",
        "transition": "evidence_transitions/v1_x_measured/theseus_assistant_reference_trace_import_prototype_backed.json",
    },
    "project-theseus-as-report-first-implementation-reference.accelerator_parity_manifest_import": {
        "state": "prototype-backed",
        "transition": "evidence_transitions/v1_x_measured/theseus_accelerator_parity_manifest_import_prototype_backed.json",
    },
    "qcsa.plural_facets_exact_fixture_value": {
        "state": "synthetic-test-backed",
        "transition": "evidence_transitions/post_v2_3/qcsa_plural_facets_exact_fixture_value_promote.json",
    },
    "qcsa.identity_indirection_exact_migration_value": {
        "state": "synthetic-test-backed",
        "transition": "evidence_transitions/post_v2_3/qcsa_identity_indirection_exact_migration_value_promote.json",
    },
    "qcsa.certificate_authority_fields_exact_value": {
        "state": "synthetic-test-backed",
        "transition": "evidence_transitions/post_v2_3/qcsa_certificate_authority_fields_exact_value_promote.json",
    },
    "qcsa.migration_compatibility_exact_value": {
        "state": "synthetic-test-backed",
        "transition": "evidence_transitions/post_v2_3/qcsa_migration_compatibility_exact_value_promote.json",
    },
    "qcsa.task_calibration_exact_result": {
        "state": "synthetic-test-backed",
        "transition": "evidence_transitions/post_v2_3/qcsa_task_calibration_exact_result_promote.json",
    },
}

NO_PROMOTION_DIRS = [
    ROOT / "evidence_transitions" / "v1_x_measured",
    ROOT / "evidence_transitions" / "post_v2",
    ROOT / "evidence_transitions" / "post_v2_1",
    ROOT / "evidence_transitions" / "post_v2_3",
]

REQUIRED_LEDGER_STRINGS = [
    "Accepted non-core upward transitions | 25 narrow transitions.",
    "Accepted live claim-surface narrowing records | 1 count-surface correction; no support-state movement.",
    "claim_revisions/v1_x/manifest_core_claim_count_narrowing.json",
    "Accepted No-Promotion Side-Lane Decisions",
    "Chapter-core promotion effect | None.",
    "No independent external-human review was requested, required, or claimed",
    "does not promote any chapter core claim above `argument`",
    "does not demote, deprecate, or refute any chapter core claim",
]

FORBIDDEN_LEDGER_STRINGS = [
    "chapter core claims are synthetic-test-backed",
    "chapter core claims are prototype-backed",
    "chapter core claims are external-literature-backed",
    "proves ASI",
    "guarantees safety",
    "proves alignment",
]


def fail(errors: list[str]) -> None:
    print("Non-core evidence ledger validation failed:")
    for error in errors:
        print(f" - {error}")
    sys.exit(1)


def load_transition(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        fail([f"missing transition record: {path.relative_to(ROOT)}"])
    if not isinstance(data, dict):
        fail([f"transition record must be an object: {path.relative_to(ROOT)}"])
    return data


def manifest_chapter_count() -> int:
    structure = json.loads(BOOK_STRUCTURE.read_text(encoding="utf-8"))
    if not isinstance(structure, dict):
        raise TypeError("book_structure.json must contain an object")
    return sum(
        len(part.get("chapters", []))
        for part in structure.get("parts", [])
        if isinstance(part, dict)
    )


def accepted_no_promotion_records(errors: list[str]) -> dict[str, dict[str, object]]:
    records: dict[str, dict[str, object]] = {}
    for directory in NO_PROMOTION_DIRS:
      for path in sorted(directory.glob("*.json")):
        record = load_transition(path)
        if (
            record.get("transition_effect") == "no_change"
            and record.get("support_state_effect") == "blocks_promotion"
        ):
            claim_id = record.get("claim_id")
            if not isinstance(claim_id, str) or not claim_id:
                errors.append(f"{path.relative_to(ROOT)} missing non-empty claim_id")
                continue
            relative = str(path.relative_to(ROOT))
            if claim_id in records:
                errors.append(f"duplicate no-promotion claim_id {claim_id!r}")
            records[claim_id] = {"transition": relative, "record": record}
    if not records:
        errors.append("no accepted blocks_promotion records found in governed transition directories")
    return records


CIRCLE_OWNER = "circle-calculus-and-proof-carrying-ai-contracts"
CIRCLE_ID = CIRCLE_OWNER + ".mechanism.003"
CIRCLE_SCOPE_INPUTS = (
    ROOT / f"evidence_quality/claim_reviews/{CIRCLE_OWNER}.json",
    ROOT / f"evidence_quality/claim_dossiers/{CIRCLE_OWNER}.md",
    LEDGER, ROOT / "docs/p5_mandatory_terminal_batch.md",
    ROOT / "docs/accepted_transition_review_audit.md",
    ROOT / "experiments/p5_terminal_batch/results/result.json",
)


def check_circle_reproduction(atom: dict, transition: dict, inputs: tuple = CIRCLE_SCOPE_INPUTS) -> None:
    """Bind the current July reproduction scope without rewriting its historical receipt."""
    packet, dossier, ledger, batch, audit, result = inputs
    review = json.loads(packet.read_bytes())
    item, = (q for q in review["scope_challenges"] if q["id"] == "circle-replay-and-transport")
    scope = ("The June record reports a build of one pinned Circle target. "
             "The July audit built the book’s local proof target. The batch validator checks a saved result. "
             "The local consumer accepted one receipt and rejected four altered examples.")
    if (item["atom_id"] != CIRCLE_ID or transition["claim_id"] != CIRCLE_ID
            or item["transition_id"] != transition["transition_id"]
            or atom["atom_id"] != CIRCLE_ID or atom["support_state"] != "prototype-backed"
            or item["proposition_sha256"] != hashlib.sha256(atom["proposition"].encode()).hexdigest()):
        raise ValueError("Circle July receipt must stay on its reviewed subordinate claim")
    if (item["accepted_scope"] != scope or item["support_state_effect"] != "none"
            or not atom["promotion_ceiling"].endswith("_saved_check_cannot_certify_a_fresh_build")
            or atom["reproduction"]["command"] != "python3 scripts/validate_p5_terminal_batch.py"
            or atom["reproduction"]["environment_lock"] !=
            "The July audit built the book’s local proof target. The batch validator checks a saved result. July 16, 2026."
            or any(atom[k] != v for k,v in review["atom_reviews"][CIRCLE_ID].items())
            or hashlib.sha256(result.read_bytes()).hexdigest() !=
            "c8ce628ade662d9b3d56ceb43b62141de1e86a73ec3b64a8af8f93453564e16f"):
        raise ValueError("Circle reproduction exceeds the reviewed saved-result boundary")
    for path in (dossier, ledger, batch, audit):
        if path.read_text().count(scope) != 1:
            raise ValueError(f"stale Circle reproduction scope in {path.name}")


def main() -> None:
    from build_claim_identity_graph import load, REGISTRY
    atom, = (row for row in load(REGISTRY)["atoms"] if row["atom_id"] == CIRCLE_ID)
    check_circle_reproduction(atom, load(ROOT / EXPECTED[CIRCLE_ID]["transition"]))
    errors: list[str] = []
    ledger = LEDGER.read_text(encoding="utf-8", errors="ignore")
    appendix_c = APPENDIX_C.read_text(encoding="utf-8", errors="ignore")
    readme = README.read_text(encoding="utf-8", errors="ignore")
    index = INDEX.read_text(encoding="utf-8", errors="ignore")
    no_promotion_expected = accepted_no_promotion_records(errors)

    dynamic_required_ledger_strings = [
        f"All {manifest_chapter_count()} remain at `argument`.",
        (
            "Accepted no-promotion side-lane decisions | "
            f"{len(no_promotion_expected)} accepted `blocks_promotion` decisions; "
            "no support-state movement."
        )
    ]

    for required in REQUIRED_LEDGER_STRINGS + dynamic_required_ledger_strings:
        if required not in ledger:
            errors.append(f"ledger missing required boundary text: {required}")
    for forbidden in FORBIDDEN_LEDGER_STRINGS:
        if forbidden in ledger:
            errors.append(f"ledger contains forbidden overclaim: {forbidden}")

    revision = load_transition(CLAIM_REVISION)
    revision_record = revision.get("claim_ledger_record") if isinstance(revision, dict) else None
    if not isinstance(revision_record, dict):
        errors.append(f"{CLAIM_REVISION.relative_to(ROOT)} missing claim_ledger_record")
    else:
        if revision_record.get("claim_id") != "non-core-evidence-ledger.chapter-core-count-surface":
            errors.append(f"{CLAIM_REVISION.relative_to(ROOT)} has unexpected claim_id")
        if revision_record.get("support_state_before") != revision_record.get("support_state_after"):
            errors.append(f"{CLAIM_REVISION.relative_to(ROOT)} must not move support state")
        if revision_record.get("accepted_evidence_transition_refs"):
            errors.append(f"{CLAIM_REVISION.relative_to(ROOT)} must not cite accepted transitions")

    for claim_id, expected in EXPECTED.items():
        record_path = ROOT / expected["transition"]
        record = load_transition(record_path)
        if record.get("claim_id") != claim_id:
            errors.append(
                f"{record_path.relative_to(ROOT)} claim_id {record.get('claim_id')!r} "
                f"does not match {claim_id!r}"
            )
        if record.get("new_support_state") != expected["state"]:
            errors.append(
                f"{record_path.relative_to(ROOT)} support state "
                f"{record.get('new_support_state')!r} does not match {expected['state']!r}"
            )
        if record.get("transition_validity_state") != "review_accepted":
            errors.append(f"{record_path.relative_to(ROOT)} is not review_accepted")
        non_claims = " ".join(str(item) for item in record.get("non_claims", []))
        limitations = " ".join(str(item) for item in record.get("limitations", []))
        boundary = f"{non_claims} {limitations}".replace("chapter-core", "chapter core")
        if "does not promote any chapter core claim" not in boundary:
            errors.append(f"{record_path.relative_to(ROOT)} lacks chapter-core non-claim text")

        if claim_id not in ledger:
            errors.append(f"ledger does not list claim id {claim_id}")
        if expected["state"] not in ledger:
            errors.append(f"ledger does not list support state {expected['state']}")
        if expected["transition"] not in ledger:
            errors.append(f"ledger does not link transition record {expected['transition']}")

    for claim_id, expected in no_promotion_expected.items():
        transition = str(expected["transition"])
        record_path = ROOT / transition
        record = expected["record"]
        if not isinstance(record, dict):
            errors.append(f"{transition} did not load as a transition record")
            continue
        if record.get("claim_id") != claim_id:
            errors.append(
                f"{record_path.relative_to(ROOT)} claim_id {record.get('claim_id')!r} "
                f"does not match {claim_id!r}"
            )
        if record.get("old_support_state") != "argument" or record.get("new_support_state") != "argument":
            errors.append(f"{record_path.relative_to(ROOT)} must keep support state at argument")
        if record.get("transition_effect") != "no_change":
            errors.append(f"{record_path.relative_to(ROOT)} must be a no_change transition")
        if record.get("transition_validity_state") != "review_accepted":
            errors.append(f"{record_path.relative_to(ROOT)} is not review_accepted")
        if record.get("review_status") != "accepted":
            errors.append(f"{record_path.relative_to(ROOT)} review_status is not accepted")
        if record.get("support_state_effect") != "blocks_promotion":
            errors.append(f"{record_path.relative_to(ROOT)} must block promotion")
        boundary_text = " ".join(
            str(item)
            for item in (
                list(record.get("non_claims", []))
                + list(record.get("limitations", []))
                + [
                    record.get("scope_boundary", ""),
                    record.get("transition_reason", ""),
                    record.get("promotion_burden", ""),
                ]
            )
        ).lower()
        if (
            "chapter core" not in boundary_text
            and "chapter-core" not in boundary_text
            and "above argument" not in boundary_text
        ):
            errors.append(f"{record_path.relative_to(ROOT)} lacks chapter-core or above-argument boundary text")
        if claim_id not in ledger:
            errors.append(f"ledger does not list no-promotion claim id {claim_id}")
        if transition not in ledger:
            errors.append(f"ledger does not link no-promotion transition record {transition}")
        if "blocks_promotion" not in ledger:
            errors.append("ledger does not expose blocks_promotion for side-lane no-promotion decisions")

    ledger_refs = [
        ("README.md", readme, "docs/non_core_evidence_ledger.md"),
        ("index.qmd", index, "docs/non_core_evidence_ledger.md"),
        ("appendices/C_claim_evidence_matrix.qmd", appendix_c, "docs/non_core_evidence_ledger.md"),
    ]
    for name, text, ref in ledger_refs:
        if ref not in text:
            errors.append(f"{name} does not reference {ref}")

    surface_counts = [
        ("README.md", readme, "25 accepted non-core upward evidence transitions"),
        ("index.qmd", index, "25 accepted non-core upward evidence transitions are recorded in"),
    ]
    for name, text, required in surface_counts:
        if required.lower() not in text.lower():
            errors.append(f"{name} does not expose the current transition count: {required}")

    reviews = support.current_support()
    if support.summary(reviews) not in LEDGER.read_text() or any(
            review["scope"] not in LEDGER.read_text() for review in reviews.values() if review["decision"] != "retain"):
        errors.append("ledger missing a current decision")
    if set(reviews) != set(EXPECTED):
        errors.append("unreviewed upward transition")
    print(support.summary(reviews))
    if errors:
        fail(errors)

    print(
        f"Non-core evidence ledger validation passed: {len(EXPECTED)} accepted non-core upward transitions, "
        f"{len(no_promotion_expected)} accepted side-lane no-promotion decisions, "
        "0 chapter-core promotions."
    )


if __name__ == "__main__":
    main()
