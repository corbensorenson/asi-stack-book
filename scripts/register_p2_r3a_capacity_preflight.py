#!/usr/bin/env python3
"""Refresh the reviewed P2-R3a capacity and Docker preflight registration."""

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "validation/registry.json"
SCRIPT = "validate_p2_r3a_capacity_preflight.py"
ARTIFACTS = [
    "experiments/p2_governed_repository_admission/infrastructure_materialization/attempts/2026-07-26-r3a-001/result.json",
    "experiments/p2_governed_repository_admission/infrastructure_materialization/attempts/2026-07-27-r3a-002/result.json",
    "experiments/p2_governed_repository_admission/infrastructure_materialization/attempts/2026-07-28-r3a-003/result.json",
    "schemas/p2_r3a_capacity_preflight.schema.json",
    "docs/p2_r3a_capacity_and_docker_preflight_2026_07_26.md",
    "docs/p2_r3a_capacity_and_docker_preflight_2026_07_27.md",
    "docs/p2_r3a_capacity_and_docker_preflight_2026_07_28.md",
    "scripts/run_p2_r3a_capacity_preflight.py",
    "scripts/validate_p2_r3a_capacity_preflight.py",
    "scripts/register_p2_r3a_capacity_preflight.py",
    "evidence_quality/p2_resource_ceiling.json",
    "experiments/p2_governed_repository_admission/corpus/replacement_queue.json",
    "docs/post_v2_3_maintenance_transfer_and_publication_roadmap.md",
    "experiments/p2_governed_repository_admission/infrastructure_materialization/attempts/2026-08-13-r3a-004/result.json",
]


def main() -> None:
    original = REGISTRY.read_text(encoding="utf-8")
    registry = json.loads(original)
    # Keep the reviewed execution contract and stable identity on refresh.
    [unit] = [row for row in registry["units"] if row.get("script") == SCRIPT]
    unit.update(
        {
            "script": SCRIPT,
            "args": [],
            "execution_tier": "pr",
            "validation_class": "proof_or_evidence_gate",
            "input_contract": "Exact host-free-byte and Docker-daemon diagnostics bound to the frozen 30-candidate queue and 50 GiB resource floor before protected content opens.",
            "input_artifacts": ARTIFACTS,
            "output_contract": "Admit pool materialization only when host and daemon gates both pass; otherwise retain an immutable N0 receipt with no candidate, support, or release effect.",
            "output_assertions": [
                "30-candidate denominator retained",
                "50 GiB floor derived from frozen resource ceiling",
                "four exact command receipts digest-bound",
                "no image pull or dependency materialization",
                "no protected content or outcome opened",
                "N0 and no support/release movement",
                "56 mutations rejected across four byte-pinned receipts",
            ],
            "claim_scope": "Infrastructure entry competence only; the receipt neither materializes the pool nor tests governed repository admission.",
            "negative_controls": "four_receipt_validator_owned_host_daemon_state_action_timeout_and_scope_mutations",
            "negative_control_cases": [
                "floor pass forged",
                "shortfall forged",
                "entry pass forged",
                "materialization forged",
                "content opened",
                "N-level inflated",
                "support promoted",
                "command output edited",
                "queue shrank",
                "Docker knowledge forged",
                "state contradicted",
                "next action contradicted",
                "daemon summary contradicted",
                "timeout with successful exit",
            ],
            "prohibited_inference": "Capacity or daemon failure does not establish or refute model competence, governed admission, usefulness, safety, transfer, SOTA, AGI, or ASI.",
            "contract_precision": "exact",
            "semantic_review_state": "capacity_daemon_queue_custody_and_noninference_boundaries_reviewed",
        }
    )
    registry["required_artifacts"] = sorted(set(registry["required_artifacts"]).union(ARTIFACTS))
    registry["summary"] = {
        "required_artifact_count": len(registry["required_artifacts"]),
        "unit_count": len(registry["units"]),
    }
    if registry != json.loads(original):
        if REGISTRY.read_text(encoding="utf-8") != original:
            raise SystemExit("Registry changed during P2 refresh")
        REGISTRY.write_text(json.dumps(registry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        f"Registered {SCRIPT}: {registry['summary']['unit_count']} units, "
        f"{registry['summary']['required_artifact_count']} artifacts."
    )


if __name__ == "__main__":
    main()
