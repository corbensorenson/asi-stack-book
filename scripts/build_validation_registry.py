#!/usr/bin/env python3
"""Maintain canonical formatting for the authoritative validation registry.

The registry is the inventory source. This script no longer discovers artifacts
or commands from validate_book.py; doing so would recreate the dual authority
that the registry migration removed.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

from admission_guard import canonical_access
from projection_files import install_manifest, manifest_bytes


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "validation" / "registry.json"
OVERRIDES = ROOT / "validation" / "unit_contract_overrides.json"


def distinct_fields(pairs):
    value = dict(pairs)
    if len(value) != len(pairs):
        raise ValueError("duplicate JSON field in validation registry")
    return value


def build_registry() -> dict[str, Any]:
    value = json.loads(OUTPUT.read_text(encoding="utf-8"), object_pairs_hook=distinct_fields)
    if not isinstance(value, dict):
        raise TypeError("validation/registry.json must contain an object")
    return value


def canonical_body(value: dict[str, Any]) -> str:
    return json.dumps(value, indent=2, ensure_ascii=False) + "\n"


def normalize_unit_orders(value: dict[str, Any]) -> None:
    for order, unit in enumerate(value.get("units", []), start=1):
        unit["order"] = order


def proof_binding_errors(unit: dict[str, Any], root: Path = ROOT) -> list[str]:
    """Proof associations are deliberate. Reading a file grants no evidence role."""
    if not isinstance(unit.get("reads_proof_bindings", False), bool):
        return ["reads_proof_bindings must be boolean"]
    if unit.get("reads_proof_bindings") and "proof_binding" in unit:
        return ["a proof audit cannot count itself as an implementation"]
    if "proof_binding" not in unit:
        return []
    links = unit["proof_binding"]
    if (not isinstance(links, dict) or set(links) - {"modules", "legacy_modules", "artifacts"}
            or not isinstance(links.get("modules"), list)
            or not isinstance(links.get("legacy_modules", []), list)
            or not isinstance(links.get("artifacts"), dict)):
        return ["invalid proof binding fields"]
    if unit.get("script") == "validate_proof_semantic_rationalization_ledger.py":
        return ["the proof custody audit cannot count itself as an implementation"]
    modules = links["modules"] + links.get("legacy_modules", [])
    if not modules or not all(isinstance(m, str) for m in modules) or len(set(modules)) != len(modules):
        return ["expected distinct proof modules"]
    inputs = unit.get("input_artifacts", [])
    if not isinstance(inputs, list):
        return ["invalid proof input list"]
    errors = []
    for path in modules:
        if (not re.fullmatch(r"lean/AsiStackProofs/[A-Za-z0-9_]+\.lean", path)
                or not (root / path).is_file()):
            errors.append(f"invalid or missing proof module {path!r}")
        elif path in links["modules"] and path not in inputs:
            errors.append(f"undeclared module input {path!r}")
    for path, role in links["artifacts"].items():
        if (not isinstance(path, str) or path not in inputs
                or not path.startswith(("experiments/", "tests/fixtures/", "schemas/", "docs/"))
                or ".." in Path(path).parts or Path(path).as_posix() != path
                or any(mark in path for mark in ("*", "?", "[", "\\"))
                or not (root / path).exists()):
            errors.append(f"invalid, missing or undeclared proof artifact {path!r}")
        elif role not in ("binding", "witness", "observation_contract", "witness_and_observation_contract"):
            errors.append(f"unknown proof artifact role {role!r}")
        elif role != "binding" and not path.startswith(("experiments/", "tests/fixtures/")):
            errors.append(f"schema or documentation cannot supply a witness or observation {path!r}")
    return errors


def authority_errors(value: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if value.get("schema_version") != "asi_stack.validation_registry.v1":
        errors.append("registry schema_version must be asi_stack.validation_registry.v1")
    if value.get("migration_state") != "complete_registry_is_sole_inventory_and_execution_authority":
        errors.append("registry migration_state does not declare completed sole authority")
    if value.get("inventory_authority") != "validation/registry.json":
        errors.append("registry inventory_authority must point to itself")
    if "legacy_source" in value:
        errors.append("registry must not retain a legacy validate_book authority")
    if value.get("exact_contract_source") != "validation/unit_contract_overrides.json":
        errors.append("registry exact contract source is missing or wrong")
    for unit in value.get("units", []):
        errors.extend(f"{unit.get('id')}: {error}" for error in proof_binding_errors(unit))
    return errors


def validated_registry() -> dict[str, Any]:
    # The validator also imports the authority checks from this module.
    from validate_validation_registry import semantic_errors

    value = build_registry()
    normalize_unit_orders(value)
    errors = semantic_errors(value)
    if errors:
        raise ValueError("Validation registry check failed:\n - " + "\n - ".join(errors))
    return value


def normalize(*, check: bool) -> None:
    with canonical_access(ROOT, write=not check):
        previous = manifest_bytes(OUTPUT)
        value = validated_registry()
        if check:
            if previous != canonical_body(value).encode("utf-8") or manifest_bytes(OUTPUT) != previous:
                raise ValueError(f"{OUTPUT.relative_to(ROOT)} changed or needs formatting. Run without --check")
        else:
            install_manifest(OUTPUT, previous, value, validated_registry, ensure_ascii=False)
        print("Authoritative validation registry is canonically formatted.")


def reader_gate_candidate(registry_path: Path, overrides: Path, script: str, owner_id: str) -> dict:
    """Use the reviewed Reader contract and retain the execution settings of an existing gate."""
    from validate_validation_registry import EXACT_FIELDS, load, semantic_errors

    registry = load(registry_path)
    reviewed, = [row for row in load(overrides)["contracts"]
                 if row["script"] == script and row["args"] == []]
    matches = [row for row in registry["units"] if row["script"] == script and row["args"] == []]
    if matches:
        unit, = matches
    else:
        # Reuse the stable gate ID that the projection already references.
        owner, = [row for row in registry["current_projections"] if row["id"] == owner_id]
        gate, = owner["checks"]
        unit = {"id": gate, "order": len(registry["units"]) + 1, "script": script, "args": [],
                "execution_tier": "pr", "validation_class": "proof_or_evidence_gate",
                "execution": {"capabilities": ["python", "unix_process_groups"], "side_effects": "read_only",
                              "review_state": "reviewed", "network": "none", "historical_mode": "mixed",
                              "timeout_seconds": 120}}
        registry["units"].append(unit)
        registry["summary"]["unit_count"] = len(registry["units"])
    unit.update({key: reviewed[key] for key in EXACT_FIELDS})
    errors = semantic_errors(registry)
    if errors:
        raise ValueError(f"{owner_id} registration refused:\n - " + "\n - ".join(errors))
    return registry


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    try:
        normalize(check=parser.parse_args().check)
    except (OSError, ValueError, TypeError) as error:
        raise SystemExit(str(error)) from error


if __name__ == "__main__":
    main()
