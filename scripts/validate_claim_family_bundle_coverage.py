#!/usr/bin/env python3
import copy
import hashlib
import json
from pathlib import Path

import jsonschema
from admission_guard import ordinary
from run_validation_registry import execution_contract, nested_validators
from validation_runtime import replay_validator

ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / "experiments/claim_family_bundle_coverage/result.json"
SCHEMA = ROOT / "schemas/claim_family_bundle_coverage.schema.json"
REGISTRY = ROOT / "validation/registry.json"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def structural_errors(value: dict) -> list[str]:
    errors = []
    bundles = value.get("bundles", [])
    if len(bundles) != 8 or {row.get("family_id") for row in bundles} != {f"CF-{index:02d}" for index in range(1, 9)}:
        errors.append("family coverage")
    for row in bundles:
        result = ROOT / row.get("result_path", "missing")
        validator = ROOT / row.get("validator_path", "missing")
        receipt = ROOT / row.get("receipt_path", "missing")
        if not result.exists() or digest(result) != row.get("result_sha256"):
            errors.append(f"result digest: {row.get('family_id')}")
        if not validator.exists() or not receipt.exists():
            errors.append(f"bundle artifact: {row.get('family_id')}")
        if row.get("validator_passed") is not True or not row.get("negative_controls"):
            errors.append(f"competence boundary: {row.get('family_id')}")
    if value.get("blocked_atom_count_preserved") != 3698 or value.get("chapter_core_promotion_count") != 0:
        errors.append("gap or core boundary")
    return errors


def replay_plan(value: dict, registry: dict) -> list[tuple[str, int]]:
    """Resolve every family before starting even the first subprocess."""
    owner, = (u for u in registry["units"] if u["script"] == Path(__file__).name and u["args"] == [])
    children = {child["script"]: child for child in nested_validators(registry, owner)}
    names = owner.get("nested_validators", [])
    bundles = sorted(value["bundles"], key=lambda row: row["family_id"])
    if len(names) != 8 or len(bundles) != 8:
        raise ValueError("Expected eight reviewed family validators")
    plan = []
    for index, (name, row) in enumerate(zip(names, bundles), 1):
        child = children[name]
        if (row["family_id"] != f"CF-{index:02d}" or row["validator_path"] != f"scripts/{name}"
                or row["result_path"] not in child["input_artifacts"]
                or row["receipt_path"] not in child["input_artifacts"] + owner["input_artifacts"]):
            raise ValueError(f"Unexpected bundle binding for CF-{index:02d}")
        for key in ("validator_path", "result_path", "receipt_path"):
            path = ROOT / row[key]
            ordinary(path)
            if not path.is_file() or not path.resolve().is_relative_to(ROOT):
                raise ValueError(f"Invalid bundle artifact: {path}")
        plan.append((f"python3 scripts/{name}", execution_contract(registry, child)["timeout_seconds"]))
    return plan


def main() -> None:
    value = json.loads(RESULT.read_text())
    jsonschema.validate(value, json.loads(SCHEMA.read_text()))
    plan = replay_plan(value, json.loads(REGISTRY.read_text()))
    errors = structural_errors(value)
    if errors:
        raise SystemExit("Invalid claim-family evidence: " + ", ".join(errors))
    for command, timeout in plan:
        replay_validator(ROOT, command, timeout=timeout)
    mutations = [
        ("drop family", lambda data: data["bundles"].pop()),
        ("erase validator", lambda data: data["bundles"][0].__setitem__("validator_passed", False)),
        ("rewrite digest", lambda data: data["bundles"][0].__setitem__("result_sha256", "0" * 64)),
        ("invent core promotion", lambda data: data.__setitem__("chapter_core_promotion_count", 1)),
        ("erase blocked gaps", lambda data: data.__setitem__("blocked_atom_count_preserved", 0)),
    ]
    for label, mutate in mutations:
        candidate = copy.deepcopy(value)
        mutate(candidate)
        if not structural_errors(candidate):
            errors.append(f"mutation accepted: {label}")
    if errors:
        raise SystemExit("Claim-family bundle coverage failed:\n - " + "\n - ".join(errors))
    print("Claim-family bundle coverage passed: eight exact end-to-end or natural-work bundles, all selected validators replayed, 3,698 blocked atom gaps preserved, five mutations rejected, zero chapter-core movement.")


if __name__ == "__main__":
    main()
