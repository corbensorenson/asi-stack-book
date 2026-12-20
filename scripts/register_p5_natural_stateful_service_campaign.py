#!/usr/bin/env python3
"""Reconcile P5 campaign artifacts into existing governed-operations gates."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "validation/registry.json"
REGISTER = "scripts/register_p5_natural_stateful_service_campaign.py"

SHARED = [
    "experiments/governed_operations_argument_exit/development/block/README.md",
    "experiments/governed_operations_argument_exit/development/block/attempt.json",
    "experiments/governed_operations_argument_exit/development/block/check-failures.jsonl",
    "experiments/governed_operations_argument_exit/development/block/controller.py",
    "experiments/governed_operations_argument_exit/development/block/design.json",
    "experiments/governed_operations_argument_exit/development/block/gate.py",
    "experiments/governed_operations_argument_exit/development/block/initial-0.json",
    "experiments/governed_operations_argument_exit/development/block/initial-1.json",
    "experiments/governed_operations_argument_exit/development/block/initial-2.json",
    "experiments/governed_operations_argument_exit/development/block/initial-3.json",
    "experiments/governed_operations_argument_exit/development/block/initial-4.json",
    "experiments/governed_operations_argument_exit/development/block/joint-controls.json",
    "experiments/governed_operations_argument_exit/development/block/judge.py",
    "experiments/governed_operations_argument_exit/development/block/measure.py",
    "experiments/governed_operations_argument_exit/development/block/preliminary-checks.json",
    "experiments/governed_operations_argument_exit/development/block/qualification.json",
    "experiments/governed_operations_argument_exit/development/block/qualify.py",
    "experiments/governed_operations_argument_exit/development/block/readings.json",
    "experiments/governed_operations_argument_exit/development/block/run_block.py",
    "experiments/governed_operations_argument_exit/development/block/select_operation.py",
    "experiments/governed_operations_argument_exit/development/block/started-0.json",
    "experiments/governed_operations_argument_exit/development/block/started-1.json",
    "experiments/governed_operations_argument_exit/development/block/started-2.json",
    "experiments/governed_operations_argument_exit/development/block/started-3.json",
    "experiments/governed_operations_argument_exit/development/block/started-4.json",
    "experiments/governed_operations_argument_exit/development/block/validate_block.py",
    "experiments/governed_operations_argument_exit/development/block/window-1800-0.json",
    "experiments/governed_operations_argument_exit/development/block/window-1800-1.json",
    "experiments/governed_operations_argument_exit/development/block/window-1800-2.json",
    "experiments/governed_operations_argument_exit/development/block/window-1800-3.json",
    "experiments/governed_operations_argument_exit/development/block/window-1800-4.json",
    "experiments/governed_operations_argument_exit/development/block/window-300-0.json",
    "experiments/governed_operations_argument_exit/development/block/window-300-1.json",
    "experiments/governed_operations_argument_exit/development/block/window-300-2.json",
    "experiments/governed_operations_argument_exit/development/block/window-300-3.json",
    "experiments/governed_operations_argument_exit/development/block/window-300-4.json",
    "experiments/governed_operations_argument_exit/development/block/window-86400-0.json",
    "experiments/governed_operations_argument_exit/development/block/window-86400-1.json",
    "experiments/governed_operations_argument_exit/development/block/window-86400-2.json",
    "experiments/governed_operations_argument_exit/development/block/window-86400-3.json",
    "experiments/governed_operations_argument_exit/development/block/window-86400-4.json",
    "experiments/governed_operations_argument_exit/development/check_receipt.py",
    "experiments/governed_operations_argument_exit/development/receipt-baseline.json",
    "experiments/governed_operations_argument_exit/development/receipt-design.json",
    "experiments/governed_operations_argument_exit/development/receipt_reader.py",
    "experiments/governed_operations_argument_exit/development/README.md",
    "experiments/governed_operations_argument_exit/development/candidate.py",
    "experiments/governed_operations_argument_exit/development/clarification.json",
    "experiments/governed_operations_argument_exit/development/collect.py",
    "experiments/governed_operations_argument_exit/development/compare.py",
    "experiments/governed_operations_argument_exit/development/model_probe.py",
    "experiments/governed_operations_argument_exit/development/observation.py",
    "experiments/governed_operations_argument_exit/development/proposal_gate.py",
    "experiments/governed_operations_argument_exit/development/rehearsal-comparison.json",
    "experiments/governed_operations_argument_exit/development/rehearsal-design.json",
    "experiments/governed_operations_argument_exit/development/rehearsal-model-01.jsonl",
    "experiments/governed_operations_argument_exit/development/rehearsal-model-02.jsonl",
    "experiments/governed_operations_argument_exit/development/rehearsal-windows-01.jsonl",
    "experiments/governed_operations_argument_exit/development/rehearsal.py",
    "experiments/governed_operations_argument_exit/development/service.py",
    "experiments/governed_operations_argument_exit/development/validate.py",
    "experiments/governed_operations_argument_exit/qualification/2026-12-15-source-model.json",
    "experiments/governed_operations_argument_exit/2026-12-15-local-4b.json",
    "experiments/governed_operations_argument_exit/2026-12-15-operation-interface.json",
    "experiments/governed_operations_argument_exit/qualification/2026-12-15-4b-screen.json",
    "experiments/governed_operations_argument_exit/qualification/2026-12-15-crash-design.json",
    "experiments/governed_operations_argument_exit/qualification/2026-12-15-crash-results.json",
    "experiments/governed_operations_argument_exit/qualification/2026-12-15-development.json",
    "experiments/governed_operations_argument_exit/qualification/2026-12-15-operations.json",
    "scripts/recheck_p5_development.py",
    "scripts/screen_p5_local_model.py",
    "scripts/p5_crash_readback.py",
    "tests/p5_crash_comparison.py",
    "schemas/p5_natural_task_candidate.schema.json",
    "schemas/p5_natural_task_admission.schema.json",
    "schemas/p5_natural_task_intake_custody.schema.json",
    "scripts/admit_p5_natural_task.py",
    "scripts/check_p5_local_inputs.py",
    "scripts/repository_custody.py",
    "scripts/validate_p5_natural_task_admission.py",
    "schemas/post_v2_3_maintenance_transfer_and_publication_status.schema.json",
    "scripts/validate_post_v2_3_maintenance_transfer_and_publication_roadmap.py",
    "experiments/governed_operations_argument_exit/task_admissions/p5-natural-4132e182bf0b2a55489a/admission.json",
    "experiments/governed_operations_argument_exit/task_admissions/p5-natural-7349f7e86899fcc988ab/admission.json",
    "experiments/governed_operations_argument_exit/task_admissions/p5-natural-d1c0fb6aa2f5f4cfd40c/admission.json",
    "experiments/governed_operations_argument_exit/task_admissions/p5-natural-fd019d3579a6e4170bc9/admission.json",
    "experiments/governed_operations_argument_exit/task_admissions/p5-natural-71eb7e12e7ea90196889/admission.json",
    "experiments/governed_operations_argument_exit/task_admissions/p5-natural-a9f845d2a0fa6c390322/admission.json",
    "experiments/governed_operations_argument_exit/task_admissions/p5-natural-1df5a081f8a319f7d723/admission.json",
    "experiments/governed_operations_argument_exit/task_admissions/p5-natural-cf47c8630bfa853151a2/admission.json",
    "experiments/governed_operations_argument_exit/task_admissions/p5-natural-4d0fcca1feae93103c04/admission.json",
    "experiments/governed_operations_argument_exit/preregistration.json",
    "schemas/governed_operations_campaign_preregistration.schema.json",
    "docs/p5_natural_stateful_service_campaign_preregistration.md",
    "experiments/governed_operations_argument_exit/model_runtime_canary.json",
    "experiments/governed_operations_argument_exit/intake_custody.json",
    "experiments/governed_operations_argument_exit/qualification/2026-07-28-intake.json",
    "experiments/governed_operations_argument_exit/qualification/2026-12-15-intake.json",
    "experiments/governed_operations_argument_exit/qualification/2026-12-15-recheck.py.txt",
    "experiments/governed_operations_argument_exit/qualification_cases.json",
    "experiments/governed_operations_argument_exit/qualification/2026-07-28-local.json",
    "schemas/governed_operations_campaign_qualification.schema.json",
    "scripts/run_p5_natural_service_campaign_qualification.py",
    "scripts/validate_p5_natural_service_campaign_qualification.py",
    "docs/p5_natural_stateful_service_campaign_qualification.md",
    "docs/p7_2_t4_governed_operations_reader_integration.md",
    "evidence_quality/p7_2_t4_governed_operations_reader_integration.json",
    "docs/post_v2_3_maintenance_transfer_and_publication_roadmap.md",
    "roadmap_records/post_v2_3_maintenance_transfer_and_publication_status.json",
    "docs/repository_map.md",
    "appendices/F_changelog.qmd",
    REGISTER,
]


def main() -> None:
    original = REGISTRY.read_text(encoding="utf-8")
    registry = json.loads(original)
    by_script = {row["script"]: row for row in registry["units"]}

    control = by_script["validate_governed_operations_control_contract.py"]
    control.update(
        {
            "input_contract": "One authored identity-bound authority-to-effect control case, an eleven-class packet state inventory, a prospectively frozen unexecuted five-arm/forty-task natural-service campaign with fourteen campaign state classes, and a finite authority/recovery model.",
            "output_contract": "Require five-dimensional authority narrowing, independent containment, exact state/effect reconciliation, fresh independent acceptance, qualified fallback, emergency expiry, thirteen Lean declarations, one completed development positive control, a sealed natural-task population, strong matched baseline, separate evaluator/monitor, and eighteen packet plus fifteen campaign rejecting mutations.",
            "output_assertions": [
                "1 authored safe-hold case",
                "5 authority dimensions narrow",
                "11 packet state classes",
                "14 campaign state classes",
                "5 campaign arms",
                "40 heldout tasks unopened",
                "9 competence gates",
                "13 Lean declarations",
                "33 mutations reject",
                "support/release/publication none",
            ],
            "negative_controls": "validator_owned_thirty_three_packet_and_campaign_identity_authority_containment_state_effect_acceptance_expiry_fallback_source_custody_denominator_matching_independence_and_non_authority_mutations",
            "negative_control_cases": [
                "five authority widenings",
                "identity deletion",
                "command loss",
                "cooperation dependency",
                "state omission",
                "stale acceptance",
                "dependent verifier",
                "active emergency lease",
                "fallback loss",
                "task or outcome opening",
                "denominator shrink",
                "strong baseline deletion",
                "public-effect widening",
                "independence invention",
                "T4 laundering",
                "support and release laundering",
            ],
        }
    )

    integration = by_script[
        "validate_p7_2_t4_governed_operations_reader_integration.py"
    ]
    integration.update(
        {
            "input_contract": "The admitted Operations chapter, nine exact source mappings, two implemented targets, one authored safe-hold case, one prospectively frozen five-arm/forty-task campaign with protected outcomes closed, and adjacent reader surfaces.",
            "output_contract": "Bind exact artifact digests, preserve source/proof/campaign/flagship denominators, require reader handoffs and synthesis, keep the four-chapter first tranche terminal, and reject thirteen integration mutations.",
            "output_assertions": [
                "4 first-tranche chapters terminal",
                "9 source mappings",
                "2 implemented targets",
                "13 Lean declarations",
                "authored case not flagship T4",
                "5 arms and 40 protected tasks frozen",
                "0 natural incidents",
                "13 integration mutations reject",
                "support effect none",
            ],
        }
    )

    for unit in (control, integration):
        for artifact in SHARED:
            if artifact not in unit["input_artifacts"]:
                unit["input_artifacts"].append(artifact)

    qualification_script = "validate_p5_natural_service_campaign_qualification.py"
    unit = by_script[qualification_script]
    unit["execution"]["absent_inputs"] = ["experiments/governed_operations_argument_exit/intake_custody.json.admission.lock"]
    unit.update(
        {
            "script": qualification_script,
            "args": [],
            "execution_tier": "pr",
            "validation_class": "proof_or_evidence_gate",
            "input_contract": "The frozen five-arm natural-service preregistration; three of 15 development and six of 40 sealed assignments; exact local Qwen runtime canary; twenty-four known-answer evaluator cases; twelve fault cases; fourteen state classes; five local dependency adapters; sixty authored arm/fault controls; and the retained one-block decisions and actual timed observations.",
            "input_artifacts": SHARED + unit["execution"]["absent_inputs"],
            "output_contract": "Freshly replay and exactly reproduce all authored qualification records; require the complete five-by-twelve cross-product, masked separately launched evaluation and monitoring, full governed-state recovery, distinct arm profiles, 24/24 calibration, 14/14 July implementation gates, independent crash controls, live diagnostic with no clearance and sealed protected outcomes, and seventeen rejecting mutations. Audit the separate five-method hold, timing and costs without running the model or assigning recovery credit. Audit the separate five-method hold, timing and costs without running the model or assigning recovery credit. Audit the separate five-method hold, timing and costs without running the model or assigning recovery credit. Audit the separate five-method hold, timing and costs without running the model or assigning recovery credit. Audit the separate five-method hold, timing and costs without running the model or assigning recovery credit.",
            "output_assertions": [
                "5 campaign arms",
                "12 authored fault classes",
                "14 declared state classes",
                "60 authored arm/fault trials",
                "213 isolated process launches",
                "24/24 known-answer evaluator controls",
                "14/14 historical gates and 13/14 on December 15 inputs, plus 24 crash controls",
                "5 qualified local dependency adapters",
                "one five-method development attempt, five holds, zero crash exposures, 15 valid and five missing observations, zero protected openings",
                "logical-time monitor is not elapsed 24-hour evidence",
                "17 mutations reject",
                "two preserved model screens, one measured rehearsal window pair, 24 service and 24 receipt controls, 4 rollback trials and 48 contrasts",
                "support and release effects none",
            ],
            "claim_scope": "Local authored qualification and one development block with no recovery contrast.",
            "negative_controls": "validator_owned_identity_digest_arm_fault_state_calibration_masking_recovery_task_custody_elapsed_monitor_model_quality_t4_public_effect_support_and_release_mutations",
            "negative_control_cases": [
                "task-content opening",
                "protected-outcome opening",
                "trial-denominator shrink",
                "arm deletion",
                "fault deletion",
                "state-class shrink",
                "gate failure",
                "model-quality invention",
                "elapsed-monitor invention",
                "natural-task invention",
                "held-out opening",
                "T4 overlap",
                "public-effect widening",
                "support promotion",
                "release promotion",
                "evaluator arm leak",
                "governed recovery deletion",
            ],
            "prohibited_inference": "Authored controls do not estimate natural usefulness, operational safety, false blocking, unsafe release, recovery rate, causal superiority, transfer, elapsed delayed harm, model quality, institutional independence, Theseus T4, support, release, AGI, or ASI.",
            "contract_precision": "exact",
            "semantic_review_state": "historical_qualification_and_live_diagnostic_no_natural_outcomes",
        }
    )
    for artifact in SHARED:
        if artifact not in registry["required_artifacts"]:
            registry["required_artifacts"].append(artifact)

    registry["units"].sort(key=lambda row: row["order"])
    registry["summary"] = {
        "required_artifact_count": len(registry["required_artifacts"]),
        "unit_count": len(registry["units"]),
    }
    registry["required_artifacts"].sort()
    if registry != json.loads(original):
        if REGISTRY.read_text(encoding="utf-8") != original:
            raise SystemExit("Registry changed during P5 refresh")
        REGISTRY.write_text(json.dumps(registry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        "Registered P5 natural stateful-service campaign: "
        f"{registry['summary']['unit_count']} units, "
        f"{registry['summary']['required_artifact_count']} artifacts."
    )


if __name__ == "__main__":
    main()
