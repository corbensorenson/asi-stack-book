#!/usr/bin/env python3
"""Register the current negative-inference surface audit."""

from admission_guard import canonical_access
from build_validation_registry import OUTPUT as REGISTRY, ROOT
from projection_files import install_manifest, manifest_bytes
from validate_validation_registry import load, semantic_errors


SCRIPT = "validate_negative_inference_surface_audit.py"
ARTIFACTS = [
    "evidence_quality/negative_inference_surface_audit.json",
    "schemas/negative_inference_surface_audit.schema.json",
    "docs/negative_inference_surface_audit.md",
    "scripts/build_negative_inference_surface_audit.py",
    "scripts/validate_negative_inference_surface_audit.py",
    "scripts/register_negative_inference_surface_audit.py",
    "evidence_quality/negative_result_rehabilitation.json",
    "docs/claim_bearing_experiment_competence_standard.md",
]


def candidate() -> dict:
    from build_negative_inference_surface_audit import PUBLIC_SURFACES

    registry = load(REGISTRY)
    owner, = [row for row in registry["current_projections"] if row["id"] == "negative-inference-audit"]
    gate, = owner["checks"]
    matches = [row for row in registry["units"] if row["script"] == SCRIPT and row["args"] == []]
    if matches:
        unit, = matches
        if unit["id"] != gate:
            raise ValueError("language audit ID does not match its current owner")
    else:
        unit = {
            "id": gate, "order": len(registry["units"]) + 1, "script": SCRIPT, "args": [],
            "execution_tier": "pr", "validation_class": "proof_or_evidence_gate",
            "execution": {"capabilities": ["python", "unix_process_groups", "module:jsonschema", "module:referencing"],
                          "side_effects": "read_only", "review_state": "reviewed", "network": "none",
                          "historical_mode": "mixed", "timeout_seconds": 120},
        }
        registry["units"].append(unit)
    shared = {"book_structure.json", "chapters/*.qmd", "scripts/projection_files.py", "scripts/admission_guard.py",
              "scripts/visual_chapter_source.py", "scripts/build_negative_inference_surface_audit.py",
              "schemas/negative_inference_surface_audit.schema.json", "evidence_quality/negative_result_rehabilitation.json",
              *PUBLIC_SURFACES}
    owner["inputs"] = sorted(set(owner["inputs"]) | shared | {"scripts/validation_runtime.py", "scripts/projection_recovery.py",
                                                              "scripts/build_tested_site_bundle.py"})
    unit.update({
        "input_contract": "All manifest chapters and current public surfaces declared by the audit builder, the immutable 90-record N0-N5 rehabilitation ledger, and the historical and derivative boundaries.",
        "input_artifacts": sorted(set(unit.get("input_artifacts", [])) | shared | set(ARTIFACTS)),
        "output_contract": "Reject current reader-facing language that turns N0-N2 records or blocked proof lanes into exact, mechanism, architecture, parent, or chapter-core refutation while preserving immutable historical records and explicit derivative staleness.",
        "output_assertions": [
            "all declared current surfaces audited",
            "each live chapter audited exactly once",
            "zero forbidden overbroad phrases",
            "zero missing rehabilitation boundaries",
            "zero blocked-claim boundary failures",
            "zero broad or chapter-core refutations",
            "eight mutations reject",
        ],
        "claim_scope": "Current reader-facing negative-inference language only; immutable histories retain raw labels and outcomes.",
        "negative_controls": "validator_owned_eight_surface_scope_inference_and_digest_mutations",
        "negative_control_cases": [
            "surface deletion", "N3 invention", "broad inference", "core refutation",
            "forbidden-hit erasure", "surface digest rewrite", "historical mutation", "support promotion",
        ],
        "prohibited_inference": "A clean prose audit does not establish experiment competence, claim truth, support, reproduction, transfer, safety, SOTA, AGI, ASI, publication, deployment, or release readiness.",
        "contract_precision": "exact",
        "semantic_review_state": "current_surface_scope_history_boundary_blocked_obligation_and_negative_inference_reviewed",
    })
    required = registry["required_artifacts"]
    required[:] = sorted(set(required) | set(ARTIFACTS))
    registry["summary"].update(unit_count=len(registry["units"]), required_artifact_count=len(required))
    if errors := semantic_errors(registry):
        raise ValueError("language audit registration refused: " + ", ".join(errors[:5]))
    return registry


def main() -> None:
    with canonical_access(ROOT, write=True):
        previous = manifest_bytes(REGISTRY)
        install_manifest(REGISTRY, previous, candidate(), candidate, ensure_ascii=False)
    print(f"Registered {SCRIPT} using the current surface list.")


if __name__ == "__main__":
    try:
        main()
    except (KeyError, OSError, TypeError, ValueError) as error:
        raise SystemExit(str(error)) from error
