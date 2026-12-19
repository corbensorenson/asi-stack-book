#!/usr/bin/env python3
"""Validate a tested Pages bundle, exact file inventory, and commit binding."""

from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path
import sys
from typing import Any

from build_canonical_public_status import ROOT, load_json, validate_against_schema
from build_tested_site_bundle import MANIFEST_NAME, STATUS_PATH, file_rows, recompute


SCHEMA = ROOT / "schemas" / "tested_site_bundle.schema.json"


def compare(expected: dict[str, Any], actual: dict[str, Any], expected_commit: str | None,
            expected_tree: str | None = None) -> list[str]:
    errors: list[str] = []
    schema = load_json(SCHEMA)
    errors.extend(validate_against_schema(expected, schema, MANIFEST_NAME))
    if expected_commit and expected.get("source_commit") != expected_commit.lower():
        errors.append(
            f"bundle source commit {expected.get('source_commit')!r} does not match requested {expected_commit.lower()!r}"
        )
    if expected_tree is not None and expected_tree != actual["site"]["tree_sha256"]:
        errors.append("recomputed site tree differs from the independently supplied SHA-256")
    for field in ("source_commit", "source_tree_state", "build_context", "canonical_status",
                  "assembly", "non_claims", "site"):
        if expected.get(field) != actual.get(field):
            errors.append(f"bundle {field} differs from recomputed site content")
    if expected.get("artifact_name") != f"asi-stack-pages-{expected.get('source_commit')}":
        errors.append("bundle artifact_name is not commit-bound")
    return errors


def negative_controls(manifest: dict[str, Any], actual: dict[str, Any]) -> list[str]:
    """Prove digest, commit, and inventory mutations are rejected."""
    failures: list[str] = []
    other = 'f' * 40 if manifest['source_commit'] != 'f' * 40 else 'e' * 40
    digest_mutation = copy.deepcopy(manifest)
    digest_mutation["site"]["files"][0]["sha256"] = "0" * 64
    controls = [
        ("file digest mutation", digest_mutation, actual, manifest["source_commit"]),
        ("wrong expected commit", manifest, actual, other),
    ]
    missing_file = copy.deepcopy(actual)
    missing_file["site"]["files"] = missing_file["site"]["files"][:-1]
    missing_file["site"]["file_count"] -= 1
    controls.append(("missing site file", manifest, missing_file, manifest["source_commit"]))
    for label, candidate, recomputed, commit in controls:
        if not compare(candidate, recomputed, commit):
            failures.append(f"negative control was incorrectly accepted: {label}")
    return failures


def deployment_record(manifest: dict[str, Any], status: dict[str, Any]) -> str:
    """Select the bytes an independent crawl must observe after upload."""
    if manifest["assembly"]["allow_local"]:
        raise ValueError("diagnostic assemblies cannot supply deployment evidence")
    rows = {row["path"]: row["sha256"] for row in manifest["site"]["files"]}
    paths = [str(STATUS_PATH), "index.html", *(row["public_path"] for row in status["chapter_order"])]
    if len(paths) <= 2 or len(paths) != len(set(paths)):
        raise ValueError("expected distinct chapter pages")
    missing = set(paths) - rows.keys()
    if missing:
        raise ValueError(f"missing from tested inventory: {sorted(missing)}")
    return json.dumps({
        "commit": manifest["source_commit"],
        "tree": manifest["site"]["tree_sha256"],
        "pages": {path: rows[path] for path in paths},
    }, separators=(",", ":"), sort_keys=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--bundle", type=Path, default=Path("build/pages-tested"))
    parser.add_argument("--expected-commit")
    parser.add_argument("--expected-tree-sha256", help="Compare with a tree digest obtained independently")
    parser.add_argument("--allow-local", action="store_true")
    parser.add_argument("--github-output", type=Path, help="Send tested page digests to the attestation job")
    args = parser.parse_args()
    if args.github_output and (args.allow_local or not args.expected_commit):
        parser.error("deployment requires a tested bundle with an expected commit")
    bundle = args.bundle if args.bundle.is_absolute() else ROOT / args.bundle
    manifest_path = bundle / MANIFEST_NAME
    site = bundle / "site"
    errors: list[str] = []
    if not manifest_path.exists() or not site.is_dir():
        raise SystemExit(f"bundle must contain {MANIFEST_NAME} and site/: {bundle}")
    try:
        before = file_rows(bundle)  # Inspect metadata and ancestry before any read.
        if {path.name for path in bundle.iterdir()} != {"site", MANIFEST_NAME}:
            raise ValueError("bundle contains unrecognized objects")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        actual = recompute(site, manifest, allow_local=args.allow_local)
        if args.github_output:
            record = deployment_record(actual, load_json(site / STATUS_PATH))
        if file_rows(bundle) != before:
            raise ValueError("tested site bundle changed during validation")
    except (KeyError, OSError, TypeError, ValueError) as exc:
        raise SystemExit(f"could not recompute tested site bundle: {exc}") from exc
    errors.extend(compare(manifest, actual, args.expected_commit, args.expected_tree_sha256))
    if not errors:
        errors.extend(negative_controls(manifest, actual))
    if not args.allow_local and (
        manifest.get("source_tree_state") != "clean" or manifest.get("build_context") != "tested_commit"
    ):
        errors.append("deployable bundle must report a clean tested commit")
    if errors:
        print("Tested site bundle validation failed:")
        for error in errors:
            print(f" - {error}")
        sys.exit(1)
    if args.github_output:
        with args.github_output.open("a", encoding="utf-8") as stream:
            print(f"observations={record}", file=stream)
    print(
        f"Tested site bundle validation passed: {manifest['site']['file_count']} files, "
        f"commit {manifest['source_commit']}, tree {actual['site']['tree_sha256']}, "
        f"assembly {'diagnostic' if actual['assembly']['allow_local'] else 'tested commit'}, "
        "3 rejecting negative controls."
    )


if __name__ == "__main__":
    main()
