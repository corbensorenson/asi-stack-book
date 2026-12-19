#!/usr/bin/env python3
"""Record a replayed Integrated Reference Architecture trace.

This runner turns one actual repository command into a Reference Trace Record.
It is intentionally narrower than a deployed runtime trace: the command is a
local validator replay, and the blocked path is anchored to the existing
blocked-authority fixture.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shlex
import subprocess
import sys
from typing import Any

from projection_files import ProjectionFiles, manifest_bytes
from repository_custody import historical_bytes
from validate_receipt_repository_audit import RECEIPT_REVISION
from validation_runtime import execute_guarded, identity, run_directory


ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / "experiments" / "reference_trace" / "replay_results" / "2026-07-02-resource-flagship.json"
CURRENT = ROOT / "build" / "reference-trace-replay.json"
RUN_ID = "reference-trace-replay-2026-07-02-resource-flagship"
RESULT_COMMAND = "python3 scripts/run_reference_trace_replay.py --write-result"
REPLAY_COMMAND = "python3 scripts/validate_resource_flagship_lane.py"
BLOCKED_FIXTURE = "experiments/reference_trace/fixtures/valid_blocked_authority_trace.json"

TRACKED_ARTIFACTS = [
    "docs/reference_trace_harness.md",
    "docs/resource_flagship_lane_run.md",
    "experiments/resource_flagship_lane/results/2026-07-01-local.json",
    "scripts/validate_resource_flagship_lane.py",
    "scripts/run_resource_flagship_lane.py",
    "scripts/validate_reference_trace.py",
    "scripts/validate_reference_trace_replay.py",
    BLOCKED_FIXTURE,
    "evidence_transitions/v1_0_measured/costed_route_resource_slice_synthetic_test_backed.json",
    "evidence_transitions/v1_0_pilot/resource_economics_no_change.json",
    "evidence_transitions/v1_x_measured/resource_workload_quality_probe_no_change.json",
    "evidence_transitions/v1_x_measured/resource_load_stability_probe_no_change.json",
    "chapters/integrated-reference-architecture.qmd",
]

NON_CLAIMS = [
    "This replay does not promote any chapter core support state.",
    "This replay does not prove an integrated ASI Stack runtime or deployed layer behavior.",
    "This replay does not prove authority-stop enforcement beyond the referenced blocked fixture.",
    "This replay does not prove scheduler behavior, model quality, benchmark quality, safety, or economic outcomes.",
]


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def command_argv(command: str) -> list[str]:
    parts = shlex.split(command)
    if parts and parts[0] == "python3":
        return [sys.executable, *parts[1:]]
    return parts


def run_command(command: str) -> dict[str, Any]:
    folder = run_directory(ROOT, "reference-replay")
    stdout, stderr = folder / "stdout.log", folder / "stderr.log"
    result = execute_guarded(command_argv(command), source_root=ROOT, cwd=ROOT,
                             log=stdout, stderr_log=stderr, timeout=120, max_log_bytes=1024 * 1024)
    if result["status"] != "passed" or result["log_truncated"]:
        reason = "output truncated" if result["log_truncated"] else result["diagnostic_id"]
        raise ValueError(f"Reference replay failed ({reason}). Inspect {folder}")
    # July used text mode and hashed stdout followed by stderr, independent of interleaving.
    combined = stdout.read_text(encoding="utf-8") + stderr.read_text(encoding="utf-8")
    stdout.unlink()
    stderr.unlink()
    folder.rmdir()
    excerpt = [line for line in combined.strip().splitlines() if line][:8]
    return {
        "command": command,
        "exit_code": result["exit_code"],
        "elapsed_ms": round(1000 * result["duration_seconds"], 3),
        "output_sha256": sha256_text(combined),
        "output_excerpt": excerpt,
    }


def load_json(relative: str) -> Any:
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def artifact_stat(relative: str) -> dict[str, Any]:
    path = ROOT / relative
    raw = path.read_bytes()
    text = raw.decode("utf-8", errors="ignore")
    return {
        "path": relative,
        "bytes": len(raw),
        "lines": text.count("\n") + (0 if text.endswith("\n") or not text else 1),
        "sha256": sha256_bytes(raw),
    }


def build_reference_trace(command_record: dict[str, Any], blocked_fixture: dict[str, Any], replay_id: str) -> dict[str, Any]:
    blocked = blocked_fixture["reference_trace_record"]
    return {
        "trace_id": replay_id,
        "trace_state": "replayed",
        "execution_boundary": "replay",
        "intent_ref": "intent://resource-flagship-no-promotion-replay",
        "parent_artifact_refs": [
            "command://validate-resource-flagship-lane",
            "result://resource-flagship-lane-2026-07-01-local",
            "fixture://valid-blocked-authority-trace"
        ],
        "authority_chain": [
            "repo maintenance authority permits local validator replay",
            "no runtime execution authority is granted",
            "blocked authority fixture remains the stop-condition reference",
            "SCF promotion authority remains withheld"
        ],
        "authority_deltas": [
            "actual command authority is limited to local validation",
            "blocked path authority is denied by the fixture governance gate",
            "support-state promotion authority is not granted"
        ],
        "layer_handoffs": [
            "intent -> command contract for local replay",
            "command contract -> plan for Resource flagship validation",
            "plan -> context artifact bundle",
            "context -> route through Resource flagship validator",
            "route -> verification command output",
            "verification -> execution replay record",
            "execution -> evidence-transition boundary check",
            "evidence -> SCF no-promotion decision"
        ],
        "artifacts": [
            "command://validate-resource-flagship-lane",
            "artifact://docs-resource-flagship-lane-run",
            "artifact://resource-flagship-result-json",
            "artifact://resource-sublane-no-promotion-records",
            "audit://actual-command-output-digest",
            "evidence://evidence-transition-validation-pass",
            "blocked://valid-blocked-authority-stop-conditions",
            "scf://no-promotion-boundary"
        ],
        "evidence_updates": [
            f"actual command exited {command_record['exit_code']}",
            "Resource flagship lane validator passed as a local replay",
            "blocked authority fixture stop conditions remain attached"
        ],
        "evidence_deltas": [
            "reference trace replay record added",
            "support state remains argument",
            "no new evidence transition created"
        ],
        "residual_deltas": [
            "runtime integration trace remains unimplemented",
            "artifact continuity remains local-replay scoped",
            "authority-stop behavior remains fixture-backed rather than deployed"
        ],
        "stop_conditions": [
            "no deployed runtime trace",
            "no external workload review",
            *blocked.get("stop_conditions", [])
        ],
        "missing_contracts": [
            "deployed runtime contract missing",
            "production artifact-continuity service missing",
            *blocked.get("missing_contracts", [])
        ],
        "validation_commands": [
            "python3 scripts/validate_reference_trace.py",
            "python3 scripts/run_reference_trace_replay.py --check-current",
            REPLAY_COMMAND
        ],
        "promotion_blockers": [
            "local replay only",
            "no integrated runtime replay",
            *blocked.get("promotion_blockers", [])
        ],
        "source_refs": [
            "sources/source_notes/viea.md",
            "sources/source_notes/scf.md",
            "sources/source_notes/talos.md",
            "sources/source_notes/moecot.md"
        ],
        "support_state_effect": "record_shape_only",
        "non_claims": NON_CLAIMS
    }


def current_inputs() -> dict[str, Any]:
    """Bind the parent revision and actual files, including uncommitted chapter edits."""
    from run_resource_flagship_lane import TRACKED_ARTIFACTS as resource_inputs

    revision = subprocess.run(["git", "rev-parse", "--verify", "HEAD"], cwd=ROOT, check=True,
                              capture_output=True, text=True, timeout=15).stdout.strip()
    paths = sorted(set(TRACKED_ARTIFACTS + resource_inputs + [
        str(RESULT.relative_to(ROOT)), "scripts/run_reference_trace_replay.py",
        "scripts/validate_receipt_repository_audit.py", "scripts/repository_custody.py",
        "scripts/validation_runtime.py", "scripts/admission_guard.py", "scripts/projection_files.py",
        "scripts/validate_protocol_examples.py", "scripts/schema_validation.py",
        "schemas/reference_trace_record.schema.json",
    ]))
    digests = identity(ROOT, paths)
    if set(paths) != digests.keys():
        raise ValueError(f"Missing replay inputs: {sorted(set(paths) - digests.keys())}")
    return {"parent_commit": revision, "file_sha256": digests,
            "python_version": sys.version, "python_executable_sha256": sha256_bytes(Path(sys.executable).read_bytes())}


def build_record() -> dict[str, Any]:
    from validate_reference_trace import schema_errors_for_scenario, semantic_errors

    inputs = current_inputs()
    saved = historical_bytes(RECEIPT_REVISION, str(RESULT.relative_to(ROOT)))
    if saved != RESULT.read_bytes():
        raise ValueError("The retained replay differs from its pinned revision")
    retained = json.loads(saved)
    old_paths = [item["path"] for item in retained["tracked_artifacts"]]
    if old_paths != TRACKED_ARTIFACTS:
        raise ValueError("A change to the original comparison set needs a separate replay design")
    command_record = run_command(REPLAY_COMMAND)
    if command_record["exit_code"] or not command_record["output_excerpt"]:
        raise ValueError("A successful command with observable output is required")
    if retained["actual_command_record"]["output_sha256"] != command_record["output_sha256"]:
        raise ValueError("Command output changed. Investigate the difference before accepting a new replay.")
    blocked_fixture = load_json(BLOCKED_FIXTURE)
    fingerprint = sha256_text(json.dumps(inputs, sort_keys=True))
    replay_id = f"reference-trace-working-copy-{fingerprint}"
    trace = build_reference_trace(command_record, blocked_fixture, replay_id)
    scenario = {"scenario_id": replay_id, "reference_trace_record": trace, "non_claims": NON_CLAIMS}
    errors = schema_errors_for_scenario(scenario, load_json("schemas/reference_trace_record.schema.json"), replay_id)
    errors.extend(semantic_errors(scenario, replay_id))
    if errors:
        raise ValueError("Invalid working-copy trace: " + ", ".join(errors))
    artifacts = [artifact_stat(path) for path in TRACKED_ARTIFACTS]
    if (inputs != current_inputs() or
            any(item["sha256"] != inputs["file_sha256"][item["path"]] for item in artifacts)):
        raise ValueError("Replay inputs changed during execution")
    return {
        "schema_version": "working_copy.v1",
        "replay_id": replay_id,
        "record_kind": "working_copy_reference_trace_replay",
        "inputs": inputs,
        "retained_replay_id": retained["replay_id"],
        "retained_revision": RECEIPT_REVISION,
        "changed_since_retained": [old["path"] for old in retained["tracked_artifacts"] if old not in artifacts],
        "recorded_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "command": RESULT_COMMAND,
        "replay_command": REPLAY_COMMAND,
        "local_only": True,
        "public_safe": False,
        "pass": command_record["exit_code"] == 0,
        "support_state_effect": "record_shape_only",
        "chapter_core_support_effect": "none",
        "evidence_transition_created": False,
        "reference_trace_record": trace,
        "actual_command_record": command_record,
        "blocked_path_fixture_ref": BLOCKED_FIXTURE,
        "blocked_path_stop_conditions": blocked_fixture["reference_trace_record"].get("stop_conditions", []),
        "artifact_refs": [*TRACKED_ARTIFACTS, str(CURRENT.relative_to(ROOT))],
        "tracked_artifacts": artifacts,
        "non_claims": NON_CLAIMS
    }


def stable_fields(record: dict[str, Any]) -> dict[str, Any]:
    """Compare all fields except actual observation time and elapsed duration."""
    value = dict(record)
    stamp = value.pop("recorded_at_utc")
    if not isinstance(stamp, str) or not stamp.endswith("Z") or datetime.fromisoformat(stamp[:-1] + "+00:00").tzinfo is None:
        raise ValueError("Expected a UTC observation time")
    command = dict(value["actual_command_record"])
    elapsed = command.pop("elapsed_ms")
    if type(elapsed) not in (int, float) or not 0 < elapsed < float("inf"):
        raise ValueError("Expected a positive duration")
    value["actual_command_record"] = command
    return value


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write-result", action="store_true", help="save a disposable working-copy replay under build/")
    mode.add_argument("--check-current", action="store_true", help="repeat the working-copy replay and compare")
    args = parser.parse_args()
    try:
        previous = manifest_bytes(CURRENT) if args.write_result or args.check_current else None
        if args.check_current and previous is None:
            raise ValueError(f"No working-copy replay. Run {RESULT_COMMAND} first.")
        if previous is not None:
            prior = json.loads(previous)
            if not isinstance(prior, dict) or prior.get("record_kind") != "working_copy_reference_trace_replay":
                raise ValueError("Unexpected content at the local replay path")
        record = build_record()
        text = json.dumps(record, indent=2, sort_keys=True) + "\n"
        if args.write_result:
            def check(stage: Path) -> None:
                if (manifest_bytes(stage) != text.encode() or manifest_bytes(CURRENT) != previous
                        or current_inputs() != record["inputs"]):
                    raise ValueError("Replay or inputs changed before installation")
            ProjectionFiles().write(CURRENT, text, check_stage=check)
            print(f"Wrote {CURRENT.relative_to(ROOT)}. The July receipt is unchanged.")
        elif args.check_current:
            if (stable_fields(json.loads(previous)) != stable_fields(record)
                    or previous != manifest_bytes(CURRENT)):
                raise ValueError("Working-copy replay differs. Inspect the inputs and command output.")
            print(f"Matched {record['replay_id']}. Changes since July: {record['changed_since_retained']}")
        else:
            print(text, end="")
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
