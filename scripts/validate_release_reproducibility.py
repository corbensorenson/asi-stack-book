#!/usr/bin/env python3
"""Validate release reproducibility and v1.0.0 citation metadata."""

from __future__ import annotations

import re
import shlex
import sys
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
BUILD_WORKFLOW = ROOT / ".github" / "workflows" / "build-pages-artifact.yml"
DEPLOY_WORKFLOW = ROOT / ".github" / "workflows" / "publish.yml"
CURRENT_CITATION = ROOT / "CITATION.cff"
HISTORICAL_CITATION = ROOT / "citations" / "v1.0.0.cff"
DOC = ROOT / "docs" / "release_reproducibility.md"
LEAN_TOOLCHAIN = ROOT / "lean" / "lean-toolchain"
RUNTIME_ACTION = ROOT / ".github/actions/validation-runtime/action.yml"
TIER_WORKFLOWS = {
    "pr": ROOT / ".github/workflows/validate-pr.yml",
    "deep": ROOT / ".github/workflows/deep-validation.yml",
    "release": ROOT / ".github/workflows/major-release-validation.yml",
}


REQUIRED_WORKFLOW_FRAGMENTS = [
    "uses: actions/setup-python@ece7cb06caefa5fff74198d8649806c4678c61a1 # v6.3.0",
    'python-version: "3.11"',
    "uses: actions/setup-node@48b55a011bda9f5d6aeb4c2d9c7362e8dae4041e # v6.4.0",
    'node-version: "22"',
    "uses: quarto-dev/quarto-actions/setup@8a96df13519ee81fd526f2dfca5962811136661b # v2",
    'version: "1.9.38"',
    "LANG: C.UTF-8",
    "LC_ALL: C.UTF-8",
]

REQUIRED_CITATION_FRAGMENTS = [
    "cff-version: 1.2.0",
    'version: "1.0.0"',
    'date-released: "2026-06-29"',
    "No DOI has been issued yet",
    'url: "https://corbensorenson.github.io/asi-stack-book/"',
    'repository-code: "https://github.com/corbensorenson/asi-stack-book"',
]

REQUIRED_DOC_FRAGMENTS = [
    "# Release Reproducibility",
    "| Quarto | `1.9.38` |",
    "| Python | `3.11` in CI; Python `3.9.23` was the July 13 local observation |",
    "| Node | `22` in CI; `v22.15.0` was the July 13 local observation |",
    "| Lean | `leanprover/lean4:v4.31.0` |",
    "| `libreoffice` | not found on `PATH` in the current shell during this audit |",
    "The current shell reports `LANG=C.UTF-8` and `LC_ALL=C`.",
    "LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8",
    "version `1.0.0`",
    "tag `v1.0.0` at commit `96d0ca3c6b62f3530202535573941b1f6e50a83d`",
    "release_records/2026-06-29-v1.0.0-living-book-96d0ca3c.json",
    "citations/v1.0.0.cff",
    "no DOI or Zenodo archive has been issued",
    "Include tag `v1.0.0` and source commit `96d0ca3c6b62f3530202535573941b1f6e50a83d`.",
    "This file does not claim that a DOI exists",
]


def fail(errors: list[str]) -> None:
    print("Release reproducibility validation failed:")
    for error in errors:
        print(f" - {error}")
    sys.exit(1)


def missing_fragments(text: str, fragments: list[str], label: str) -> list[str]:
    return [f"{label} is missing required text: {fragment}" for fragment in fragments if fragment not in text]


def mandatory(step: dict) -> bool:
    return "if" not in step and step.get("continue-on-error", "false") == "false"


def check_runtime(action: dict) -> list[str]:
    """Pin setup inputs and executable lines in the shared composite itself."""
    if action["runs"]["using"] != "composite":
        return ["expected the shared runtime composite"]
    ordered = []
    versions = {
        "actions/setup-python": ("python-version", "3.11"),
        "actions/setup-node": ("node-version", "22"),
        "quarto-dev/quarto-actions/setup": ("version", "1.9.38"),
    }
    errors = []
    for step in action["runs"]["steps"]:
        if not mandatory(step):
            errors.append(f"optional runtime step: {step.get('name')}")
        if "uses" in step:
            tool = step["uses"].split("@")[0]
            if tool in versions:
                key, expected = versions[tool]
                if step.get("with", {}).get(key) != expected:
                    errors.append(f"{tool}: require {key} {expected}")
                ordered.append(tool)
        elif step.get("shell") == "bash":
            ordered.extend(line.strip() for line in step["run"].replace("\\\n", "").splitlines()
                           if line.strip() and not line.lstrip().startswith("#"))
    expected = [
        "actions/setup-python",
        "python3 -m pip install --disable-pip-version-check --no-cache-dir --only-binary :all: --require-hashes -r ci/linux_cpu_requirements.lock",
        "python3 -m pip check",
        "actions/setup-node", "quarto-dev/quarto-actions/setup",
        'python3 scripts/install_lean_runtime.py --install --elan-home "$HOME/.elan"',
        'echo "$HOME/.elan/bin" >> "$GITHUB_PATH"',
        'python3 -m unittest discover -s tests -p "test_*.py"',
    ]
    if [" ".join(command.split()) for command in ordered] != expected:
        errors.append("require Python, CPU and evidence dependencies, Node, Quarto and Lean on PATH before tests")
    return errors


def check_tier(tier: str, workflow: dict) -> list[str]:
    """Require provisioning and execution in order within the same job."""
    errors = []
    found = 0
    for job in workflow["jobs"].values():
        checkout = ready = False
        for step in job.get("steps", []):
            required = mandatory(step) and mandatory(job) and job.get("runs-on") == "ubuntu-latest"
            uses = step.get("uses", "")
            if uses.startswith("actions/checkout@"):
                checkout = required and step.get("with", {}).get("fetch-depth") == "0"
                ready = False
            elif uses == "./.github/actions/validation-runtime":
                ready = required and checkout
            elif "scripts/run_validation_registry.py" in step.get("run", ""):
                found += 1
                expected = ["python3", "scripts/run_validation_registry.py", "--tier", tier, "--ci-runtime"]
                if not ready or not required or shlex.split(step["run"]) != expected:
                    errors.append(f"{tier}: require full checkout and runtime setup before the mandatory {tier} gate")
                if step.get("env", {}).get("PYTHONPATH") != "${{ github.workspace }}/ci/linux_mlx_preflight_stubs":
                    errors.append(f"{tier}: expected scoped Linux MLX preflight imports")
    if found != 1:
        errors.append(f"{tier}: expected one registry command, got {found}")
    return errors


def main() -> None:
    errors: list[str] = []

    for path in [BUILD_WORKFLOW, DEPLOY_WORKFLOW, RUNTIME_ACTION, *TIER_WORKFLOWS.values(), CURRENT_CITATION, HISTORICAL_CITATION, DOC, LEAN_TOOLCHAIN]:
        if not path.exists():
            errors.append(f"Missing required release reproducibility file: {path.relative_to(ROOT)}")

    if errors:
        fail(errors)

    from run_validation_registry import ci_package_pins
    try:
        ci_package_pins(ROOT)
    except (OSError, ValueError) as error:
        errors.append(f"invalid Linux runtime lock: {error}")
    workflow_text = BUILD_WORKFLOW.read_text(encoding="utf-8")
    try:
        errors.extend(check_runtime(yaml.load(RUNTIME_ACTION.read_text(encoding="utf-8"), Loader=yaml.BaseLoader)))
    except (yaml.YAMLError, KeyError, TypeError, ValueError, AttributeError) as error:
        errors.append(f"invalid shared validation runtime: {error}")
    for tier, path in TIER_WORKFLOWS.items():
        try:
            workflow = yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.BaseLoader)
            errors.extend(check_tier(tier, workflow))
        except (yaml.YAMLError, KeyError, TypeError, ValueError, AttributeError) as error:
            errors.append(f"{tier}: invalid registry workflow: {error}")
    if "python3 -m pip install --disable-pip-version-check -r ci/publication_requirements.txt" not in BUILD_WORKFLOW.read_text(encoding="utf-8"):
        errors.append("publication build does not install its pinned publication runtime")
    citation_text = HISTORICAL_CITATION.read_text(encoding="utf-8", errors="ignore")
    current_citation_text = CURRENT_CITATION.read_text(encoding="utf-8", errors="ignore")
    doc_text = DOC.read_text(encoding="utf-8", errors="ignore")
    lean_toolchain = LEAN_TOOLCHAIN.read_text(encoding="utf-8").strip()

    errors.extend(missing_fragments(workflow_text, REQUIRED_WORKFLOW_FRAGMENTS, ".github/workflows/build-pages-artifact.yml"))
    if "python3 -m pip install --disable-pip-version-check -r ci/publication_requirements.txt" not in DEPLOY_WORKFLOW.read_text(encoding="utf-8"):
        errors.append("deployment checks do not install the pinned publication runtime")
    errors.extend(missing_fragments(citation_text, REQUIRED_CITATION_FRAGMENTS, "citations/v1.0.0.cff"))
    if 'title: "The ASI Stack: A Governed Systems Architecture for Advanced AI, with ASI as the Stress Case"' not in current_citation_text:
        errors.append("CITATION.cff does not carry the active reframed title")
    errors.extend(missing_fragments(doc_text, REQUIRED_DOC_FRAGMENTS, "docs/release_reproducibility.md"))

    if lean_toolchain != "leanprover/lean4:v4.31.0":
        errors.append(f"lean/lean-toolchain is {lean_toolchain!r}, expected 'leanprover/lean4:v4.31.0'.")
    if f"| Lean | `{lean_toolchain}` |" not in doc_text:
        errors.append("docs/release_reproducibility.md does not mirror lean/lean-toolchain.")
    if re.search(r"\bDOI\s*:\s*10\.", doc_text, re.IGNORECASE):
        errors.append("docs/release_reproducibility.md appears to claim a DOI.")
    if "doi:" in citation_text.lower() or "doi:" in current_citation_text.lower():
        errors.append("Citation metadata must not include a DOI until one exists.")

    if errors:
        fail(errors)

    print("Release reproducibility validation passed.")


if __name__ == "__main__":
    main()
