"""Recheck the two closed historical snapshots, one disposable Git directory at a time."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from validation_runtime import execute, identity

# Each digest covers the complete selected input manifest before execution.
SNAPSHOTS = {
    "1fb4e23fb5208d8798b89eb9cd1fc2e65eeaea78": "8b4332dce77b47bb0fa251699f43f730370ed4ed3404a3d1ed02c9eb6508caec",
    "9794918648ab2b06375f4adbc816c6597664b448": "ee3586e5120996de11ad362dd114919b0f93cbeb8e230cdb5d2d27bf863bf567",
}
RECEIPTS = (
    "experiments/resource_flagship_lane/results/2026-07-01-local.json",
    "experiments/theseus_fast_support_lane/results/2026-07-03-local.json",
    "experiments/reference_trace/replay_results/2026-07-02-resource-flagship.json",
    "experiments/circle_external_receipt_slice/results/2026-06-29-local.json",
)
EXPERIMENTS = """
artifact_reality_refinement artifact_graph_replay artifact_graph_record_reality_sequence
receipt_faithfulness receipt_repository_audit artifact_live_attestation artifact_randomized_attestation
epistemic_tcb circle_external_receipt_slice reference_trace resource_flagship_lane theseus_fast_support_lane
authority_revocation_trace residual_honesty_conservation artifact_steward_lifecycle_probe
readiness_lifecycle_probe capability_replacement_trace capability_replacement
""".split()
VALIDATORS = """
artifact_reality_refinement artifact_graph_replay artifact_graph_record_reality_sequence
receipt_faithfulness receipt_repository_audit receipt_repository_challenge artifact_live_attestation_probe
artifact_randomized_attestation_audit epistemic_trusted_computing_base authority_revocation_trace
residual_honesty_conservation artifact_steward_lifecycle_probe readiness_lifecycle_probe
capability_replacement_trace_probe capability_replacement protocol_examples test_harness_status_ledger
""".split()
DOCUMENTS = (
    "publication_readiness", "test_harness_status", "artifact_", "receipt_", "authority_", "residual_",
    "epistemic_", "capability_", "readiness_", "contribution_novelty_", "v1_x_beyond_sota", "book_outline",
    "theseus_fast_support", "resource_flagship", "circle_external", "reference_trace",
)


def git(*args, cwd=ROOT, data=None):
    return subprocess.check_output(["git", *args], cwd=cwd, input=data, timeout=40)


def selected_inputs(revision):
    names = set(git("ls-tree", "--name-only", "-r", revision).decode().splitlines())
    selected = {"README.md", "validation/registry.json", "book_structure.json", "appendices/F_changelog.qmd",
                "lean/AsiStackProofs.lean", "lean/lake-manifest.json", "lean/lean-toolchain", "lean/lakefile.lean",
                "scripts/run_artifact_steward_lifecycle_probe.py", "scripts/schema_validation.py"}
    selected.update(f"scripts/validate_{name}.py" for name in VALIDATORS)
    folders = tuple(f"experiments/{name}/" for name in EXPERIMENTS)
    for path in names:
        if path.startswith(("tests/fixtures/protocol_records/", "schemas/", "lean/AsiStackProofs/")):
            if path.endswith((".json", ".lean")):
                selected.add(path)
        elif path.startswith(folders) and path.endswith((".json", ".md")):
            selected.add(path)
        elif path.startswith(("chapters/", "editions/reader_manuscript/v1_0/chapters/")) and path.endswith(".qmd"):
            selected.add(path)
        elif path.startswith(("docs/", "evidence_transitions/")) and Path(path).name.startswith(DOCUMENTS):
            selected.add(path)
    for path in RECEIPTS:
        record = json.loads(git("show", f"{revision}:{path}"))
        selected.update(record.get("artifact_refs", []))
        selected.update(item["path"] for item in record.get("tracked_artifacts", []))
    return sorted(path for path in names & selected if not re.search(r"private|sealed|hidden|holdout|/p2/", path, re.I))


def fingerprint(work, paths):
    manifest = identity(work, paths)
    if len(manifest) != len(paths):
        raise ValueError("missing historical file")
    return hashlib.sha256(json.dumps(manifest, sort_keys=True).encode()).hexdigest()


def replay(revision, expected, folder):
    paths = selected_inputs(revision)
    work = folder / "inputs"
    work.mkdir()
    # A private index and detached HEAD let the attestation compare files with
    # real Git objects without changing the caller's index, HEAD or references.
    git("init", "-q", "--template=", cwd=work)
    objects = git("rev-parse", "--path-format=absolute", "--git-path", "objects")
    (work / ".git/objects/info/alternates").write_bytes(objects)
    git("update-ref", "--no-deref", "HEAD", revision, cwd=work)
    git("read-tree", revision, cwd=work)
    git("checkout-index", "-u", "--stdin", data=("\n".join(paths) + "\n").encode(), cwd=work)
    if fingerprint(work, paths) != expected:
        raise ValueError(f"{revision}: input manifest differs before replay")
    log = folder / "result.log"
    result = execute([sys.executable, "-B", "scripts/validate_artifact_reality_refinement.py"],
                     cwd=work, log=log, timeout=150, max_log_bytes=200000)
    if fingerprint(work, paths) != expected or git("rev-parse", "HEAD", cwd=work).decode().strip() != revision:
        raise ValueError(f"{revision}: historical inputs changed during replay")
    print(revision, len(paths), "inputs", expected, result["status"])
    print(log.read_text(errors="replace")[-1500:].strip())
    return result["status"] == "passed"


def main():
    if any(key in os.environ for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR",
                                         "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES")):
        raise ValueError("use a normal checkout without Git directory overrides")
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    os.environ.pop("PYTHONPATH", None)
    os.environ["GIT_NO_REPLACE_OBJECTS"] = "1"
    # Some retained children invoke python3 literally. Preserve the virtual
    # environment as well as the interpreter binary when resolving that name.
    python_dir = Path(sys.executable).parent
    if not (python_dir / "python3").samefile(sys.executable):
        raise ValueError("use an environment with python3 bound to this interpreter")
    os.environ["PATH"] = str(python_dir) + os.pathsep + os.environ["PATH"]
    passed = True
    for revision, expected in SNAPSHOTS.items():
        with tempfile.TemporaryDirectory(prefix="artifact-replay-") as scratch:
            passed &= replay(revision, expected, Path(scratch))
    if not passed:
        raise SystemExit("Historical replay failed. Preserve the original results.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        sys.exit(str(error))
