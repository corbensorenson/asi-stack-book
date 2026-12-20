"""Replay the public adapters against current custody, without running a natural task."""
import argparse
import subprocess
import json
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_p5_natural_service_campaign_qualification as harness
from check_p5_local_inputs import (BASE, DESIGN, AMENDMENT_HASH, INTERFACE_HASH,
                                   effective_protocol, amendment, interface)
from validate_p5_natural_task_admission import live_custody, sha, load

QUAL = BASE / "qualification"
SCREEN = QUAL / "2026-12-15-4b-screen.json"
OPERATIONS = QUAL / "2026-12-15-operations.json"
EXPECTED = QUAL / "2026-12-15-development.json"
REPLAY_REGISTER = QUAL / "2026-12-15-intake.json"


def verify_probes():
    change, menu = amendment(), interface()
    model = effective_protocol()["service"]["model_custody"]
    if (menu["amendment_sha256"] != AMENDMENT_HASH or REPLAY_REGISTER.is_symlink()
            or sha(REPLAY_REGISTER) != menu["intake_sha256"]
            or sha(SCREEN) != menu["original_screen_sha256"]
            or sha(OPERATIONS) != "27646c175c4bf99bfc6a489410a19d49c01a2c09878bf5d8c7825778da8ca5b6"):
        raise ValueError("screen or register drift")
    first, second = load(SCREEN), load(OPERATIONS)
    if (first["model_repository"] != model["repository"] or first["snapshot_commit"] != model["snapshot_commit"]
            or first["files_verified"] != len(model["file_sha256"])
            or first["mlx_version"] != change["mlx_version"] or first["implementation"] != model["implementation"]
            or second["interface_sha256"] != INTERFACE_HASH):
        raise ValueError("screen identity drift")
    counts = []
    for spec, result in [(change["screen"], first), (menu, second)]:
        hits = [r["output"].strip() == expected for (_, expected), r in zip(spec["cases"], result["rows"], strict=True)]
        if (result["amendment_sha256"] != AMENDMENT_HASH or result["natural_tasks_run"] != 0
                or result["development_execution_authorized"] or all(hits) != result["screen_passed"]
                or hits != [r["matched"] for r in result["rows"]]):
            raise ValueError("misreported probe")
        counts.append(sum(hits))
    return counts


def replay():
    # Validate the current chain separately. The older diagnostic measured
    # a specific earlier population, pinned by the operation interface.
    live_custody()
    design = effective_protocol()
    counts = verify_probes()
    intake = load(REPLAY_REGISTER)
    with tempfile.TemporaryDirectory(prefix="p5-development-") as temp:
        root = Path(temp)
        protocol = root / "effective.json"
        protocol.write_text(json.dumps(design, sort_keys=True))
        output = root / "result.json"
        harness.run_campaign(output, preregistration=protocol, register=REPLAY_REGISTER, runtime=SCREEN)
        raw = load(output)
    gates = raw["qualification_gates"]
    failed = sorted(k for k, v in gates.items() if not v)
    cal = raw["evaluator_calibration"]
    if (failed != ["natural_task_content_closed"] or raw["trial_count"] != 60
            or raw["development_opening_gate_passed"] or raw["natural_tasks_run"] != 0
            or not raw["logical_time_monitor_only"] or raw["actual_twenty_four_hour_elapsed_monitor_evidence"]
            or cal["passed_case_count"] != 24 or counts != [3, 6]):
        raise ValueError("diagnostic result changed, review before use")
    return dict(scope="authored_adapter_replay_only", original_sha256=DESIGN, amendment_sha256=AMENDMENT_HASH,
                interface_sha256=INTERFACE_HASH, effective_sha256=raw["preregistration_sha256"],
                intake_sha256=raw["intake_custody_sha256"], screen_sha256=raw["model_runtime_canary_sha256"],
                operation_screen_sha256=sha(OPERATIONS), qualification_cases_sha256=raw["qualification_cases_sha256"],
                development_admissions=len(intake["development_task_ids"]), sealed_admissions=len(intake["heldout_task_ids"]),
                first_screen_hits=counts[0], operation_hits=counts[1], authored_trials=raw["trial_count"],
                calibration={k:v for k,v in cal.items() if k!="records"}, legacy_gates=gates,
                logical_time_only=True, natural_tasks_run=0, live_execution_clearance=False,
                protected_outcomes_opened=False, support_state_effect="none", release_effect="none")


def check_source(root, envelope, interpreter):
    """Bind the development-only brief to its original evidence and clean source."""
    import admit_p5_natural_task as admission
    from validate_p5_natural_task_admission import ADMISSIONS, CANDIDATE_SCHEMA
    intake = live_custody()
    verify_probes()
    # This helper can verify only the original case, even as intake grows.
    task_id, = load(REPLAY_REGISTER)["development_task_ids"]
    if task_id not in intake["development_task_ids"] or intake["protected_outcomes_opened"]:
        raise ValueError("unexpected development custody")
    record = load(ADMISSIONS / task_id / "admission.json")
    if record["assignment"] != "development" or record["heldout_content_redacted"]:
        raise ValueError("not a development assignment")
    # Never decode an unrecognized operator file. The public receipt uses
    # canonical JSON. This additional pin covers the original file encoding.
    raw = envelope.read_bytes()
    if admission.sha_bytes(raw) != "138cbebad9ba54fbb5285eed20d2b984078293cc26eddb1e10b29331db6d4310":
        raise ValueError("wrong development envelope")
    candidate = json.loads(raw)
    if admission.sha_bytes(admission.canonical_bytes(candidate)) != record["candidate_sha256"]:
        raise ValueError("development candidate changed")
    root = root.resolve()
    if Path(admission.git(root, "rev-parse", "--show-toplevel")).resolve() != root:
        raise ValueError("expected checkout root")
    admission.verify_candidate(root=root, candidate_path=envelope.resolve(), candidate=candidate,
                               candidate_schema=CANDIDATE_SCHEMA)
    surfaces = candidate["source_snapshot"]["surfaces"]
    snapshot = record["source_snapshot"]
    if (len(surfaces) != snapshot["surface_count"]
            or admission.sha_bytes(admission.canonical_bytes(surfaces)) != snapshot["surfaces_sha256"]
            or any(candidate["source_snapshot"][k] != snapshot[k] for k in ("commit", "tree"))
            or any(candidate[k] != v for k, v in record["development_content"].items())):
        raise ValueError("receipt differs from operator envelope")
    result = subprocess.run([str(interpreter), "-I", "-B", Path(__file__).with_name("check_p5_local_inputs.py"),
                             "--source", root], capture_output=True, check=True, timeout=90)
    local = json.loads(result.stdout)
    if local["issues"] or local["intake_counts"] != {
            key: len(intake[key + "_task_ids"]) for key in ("development", "heldout")}:
        raise ValueError("source or model gate failed")
    return dict(task_id=task_id, source=snapshot, verified_files=len(local["files"]),
                unverified_bytes=local["unverified_pinned_file_bytes"], snapshot=local["snapshot"],
                development_source_and_model_matched=True, natural_trials_run=0,
                live_execution_clearance=False, protected_outcomes_opened=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--source", type=Path)
    parser.add_argument("--envelope", type=Path)
    parser.add_argument("--mlx-python", type=Path)
    args = parser.parse_args()
    paths = args.source, args.envelope, args.mlx_python
    if any(paths):
        if not all(paths) or args.check:
            parser.error("source checks require --source, --envelope and --mlx-python together")
        print(json.dumps(check_source(*paths), indent=2))
    elif args.check:
        if replay() != load(EXPECTED):
            raise SystemExit("Development diagnostic changed")
        print("P5 authored replay reproduced. No natural execution clearance.")
    else:
        print(json.dumps(replay(), indent=2))
