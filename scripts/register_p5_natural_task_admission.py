#!/usr/bin/env python3
"""Refresh the reviewed P5 natural-task admission validator."""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "validation/registry.json"
SCRIPT = "validate_p5_natural_task_admission.py"
ARTIFACTS = [
    "experiments/governed_operations_argument_exit/2026-12-15-local-4b.json",
    "experiments/governed_operations_argument_exit/task_admissions/p5-natural-7349f7e86899fcc988ab/admission.json",
    "experiments/governed_operations_argument_exit/task_admissions/p5-natural-d1c0fb6aa2f5f4cfd40c/admission.json",
    "experiments/governed_operations_argument_exit/task_admissions/p5-natural-fd019d3579a6e4170bc9/admission.json",
    "experiments/governed_operations_argument_exit/task_admissions/p5-natural-71eb7e12e7ea90196889/admission.json",
    "experiments/governed_operations_argument_exit/task_admissions/p5-natural-a9f845d2a0fa6c390322/admission.json",
    "experiments/governed_operations_argument_exit/task_admissions/p5-natural-1df5a081f8a319f7d723/admission.json",
    "experiments/governed_operations_argument_exit/task_admissions/p5-natural-cf47c8630bfa853151a2/admission.json",
    "experiments/governed_operations_argument_exit/task_admissions/p5-natural-4d0fcca1feae93103c04/admission.json",
    "experiments/governed_operations_argument_exit/preregistration.json",
    "experiments/governed_operations_argument_exit/intake_custody.json",
    "experiments/governed_operations_argument_exit/qualification/2026-07-28-intake.json",
    "experiments/governed_operations_argument_exit/task_admissions/p5-natural-4132e182bf0b2a55489a/admission.json",
    "schemas/p5_natural_task_candidate.schema.json",
    "schemas/p5_natural_task_admission.schema.json",
    "schemas/p5_natural_task_intake_custody.schema.json",
    "scripts/admit_p5_natural_task.py",
    "scripts/check_p5_local_inputs.py",
    "scripts/repository_custody.py",
    "scripts/validate_p5_natural_task_admission.py",
    "scripts/register_p5_natural_task_admission.py",
    "schemas/post_v2_3_maintenance_transfer_and_publication_status.schema.json",
    "scripts/validate_post_v2_3_maintenance_transfer_and_publication_roadmap.py",
    "docs/post_v2_3_maintenance_transfer_and_publication_roadmap.md",
    "roadmap_records/post_v2_3_maintenance_transfer_and_publication_status.json",
    "docs/repository_map.md",
    "appendices/F_changelog.qmd",
]


def main() -> None:
    original = REGISTRY.read_text(encoding="utf-8")
    registry = json.loads(original)
    # Retain the reviewed command identity, execution contract and absence guard.
    [unit] = [item for item in registry["units"] if item.get("script") == SCRIPT]
    unit["execution"]["absent_inputs"] = ["experiments/governed_operations_argument_exit/intake_custody.json.admission.lock"]
    unit.update(
        {
            "script": SCRIPT,
            "args": [],
            "execution_tier": "pr",
            "validation_class": "proof_or_evidence_gate",
            "input_contract": "The frozen five-family P5 natural-service population, archived July custody and the nine chronological admissions, one external public-safe candidate envelope, a clean content-addressed source snapshot, pre-outcome acceptance checks, and fixed five-arm/fault assignment authority.",
            "input_artifacts": ARTIFACTS + unit["execution"]["absent_inputs"],
            "output_contract": "Admit only independently necessary unsolved tasks before solution or outcome inspection; allocate exactly three development and eight heldout slots per family by frozen seed; redact heldout content; bind all arms to one task/fault; update custody atomically enough to fail closed on partial reconciliation; and require campaign requalification before execution.",
            "output_assertions": [
                "six held-out receipts and three development receipts reconcile with the July baseline and no protected outcome is open",
                "five families allocate to 15 development and 40 heldout slots",
                "heldout admission records expose digests but no task content",
                "development records preserve the frozen task and acceptance contract",
                "all five arms receive one deterministic fault and execution order",
                "25 admission mutations reject",
                "support and release effects remain none",
            ],
            "claim_scope": "Verify all nine assignments and the separate authored allocation controls. The checks admit no task and establish no outcome.",
            "negative_controls": "validator_owned_naturality_chronology_safety_overlap_snapshot_digest_duplicate_redaction_and_outcome_mutations",
            "negative_control_cases": [
                "invented task",
                "already solved task",
                "solution investigated",
                "outcome inspected",
                "late acceptance contract",
                "private task",
                "human dependency",
                "uncontrolled public effect",
                "P2 overlap",
                "prior campaign exposure",
                "subjective preference dependency",
                "false necessity",
                "source commit drift",
                "source surface drift",
                "discovery evidence drift",
                "duplicate admission",
                "orphan admission receipt",
                "custody identity without admission receipt",
                "untracked source surface",
                "symlink source surface",
                "absolute source surface",
                "noncanonical source surface",
                "reordered execution",
                "substituted in-envelope fault",
                "changed candidate digest",
            ],
            "prohibited_inference": "An admission gate, authored allocation fixtures, or operator eligibility attestations do not establish that a task is natural, that any arm is useful or safe, that an outcome occurred, or that support, release, transfer, SOTA, AGI, or ASI is warranted.",
            "contract_precision": "exact",
            "semantic_review_state": "nine_admissions_three_development_six_heldout_no_protected_outcomes",
        }
    )
    registry["required_artifacts"] = sorted(set(registry["required_artifacts"]).union(ARTIFACTS))
    registry["summary"] = {
        "required_artifact_count": len(registry["required_artifacts"]),
        "unit_count": len(registry["units"]),
    }
    if registry != json.loads(original):
        if REGISTRY.read_text(encoding="utf-8") != original:
            raise SystemExit("Registry changed during P5 refresh")
        REGISTRY.write_text(json.dumps(registry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Registered {SCRIPT}: {len(registry['units'])} units.")


if __name__ == "__main__":
    main()
