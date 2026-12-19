#!/usr/bin/env python3
"""Synchronize the Human Reader gate with the reviewed contract, preserving other units."""

from __future__ import annotations

from admission_guard import canonical_access
from build_validation_registry import OUTPUT as REGISTRY, OVERRIDES, ROOT, reader_gate_candidate
from projection_files import install_manifest, manifest_bytes

SCRIPT = "validate_human_reader_current.py"


def candidate() -> dict:
    return reader_gate_candidate(REGISTRY, OVERRIDES, SCRIPT, "human-reader-current")


def main() -> None:
    with canonical_access(ROOT, write=True):
        previous = manifest_bytes(REGISTRY)
        value = candidate()
        install_manifest(REGISTRY, previous, value, candidate, ensure_ascii=False)
    print(f"Registered {SCRIPT} from the reviewed contract.")


if __name__ == "__main__":
    try:
        main()
    except (KeyError, OSError, TypeError, ValueError) as error:
        raise SystemExit(str(error)) from error
