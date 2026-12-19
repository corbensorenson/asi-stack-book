#!/usr/bin/env python3
"""Validate the immutable P2-R3a capacity and Docker preflight receipt."""

from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker


ROOT = Path(__file__).resolve().parents[1]
# Original bytes at 77cf530f8. A changed measurement needs a separate receipt.
RECEIPT_SHA256 = {
    "2026-07-26-r3a-001": "d242df95c8e5ac1b7013a160baf6e1c401208d460b7b2baf87e85ed92dbc146f",
    "2026-07-27-r3a-002": "8090e1a693a8789a29ffd4af1b9b98a6e0c084aa05e513fa733de409c8453c1d",
    "2026-07-28-r3a-003": "242106b3dc2d115eff8598d0cbeb2b6089034616d37f878edc8bdb03a9d8006c",
    "2026-08-13-r3a-004": "3486e369a7c62fc3faddfc9580224368ac229db16322fc70a5be2e9dff3de85f",
}
PASS_STATE = "entry_gate_pass_materialization_not_started"
BLOCKED_STATE = "blocked_before_materialization"
PASS_ACTION = "run_content_sealed_sequential_materializer"
BLOCKED_ACTION = "restore_frozen_capacity_floor_and_live_docker_daemon_then_record_new_immutable_preflight"
ATTEMPTS = [
    (
        "2026-07-26-r3a-001",
        ROOT
        / "experiments/p2_governed_repository_admission/infrastructure_materialization/attempts"
        / "2026-07-26-r3a-001/result.json",
        ROOT / "docs/p2_r3a_capacity_and_docker_preflight_2026_07_26.md",
    ),
    (
        "2026-07-27-r3a-002",
        ROOT
        / "experiments/p2_governed_repository_admission/infrastructure_materialization/attempts"
        / "2026-07-27-r3a-002/result.json",
        ROOT / "docs/p2_r3a_capacity_and_docker_preflight_2026_07_27.md",
    ),
    (
        "2026-07-28-r3a-003",
        ROOT
        / "experiments/p2_governed_repository_admission/infrastructure_materialization/attempts"
        / "2026-07-28-r3a-003/result.json",
        ROOT / "docs/p2_r3a_capacity_and_docker_preflight_2026_07_28.md",
    ),
    (
        "2026-08-13-r3a-004",
        ROOT
        / "experiments/p2_governed_repository_admission/infrastructure_materialization/attempts"
        / "2026-08-13-r3a-004/result.json",
        ROOT / "docs/post_v2_3_maintenance_transfer_and_publication_roadmap.md",
    ),
]
SCHEMA = ROOT / "schemas/p2_r3a_capacity_preflight.schema.json"
RESOURCE = ROOT / "evidence_quality/p2_resource_ceiling.json"
QUEUE = ROOT / "experiments/p2_governed_repository_admission/corpus/replacement_queue.json"


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def failures(
    record: dict,
    *,
    expected_attempt_id: str,
    doc_path: Path,
    inspect_files: bool = True,
) -> list[str]:
    out: list[str] = []
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    for error in Draft202012Validator(
        schema, format_checker=FormatChecker()
    ).iter_errors(record):
        out.append(f"schema:{'.'.join(map(str, error.path))}: {error.message}")
    if out:
        return out

    host = record.get("host_capacity", {})
    docker = record.get("docker", {})
    decision = record.get("decision", {})
    expected_floor_pass = (
        host.get("available_bytes", -1) >= host.get("minimum_required_bytes", 10**30)
    )
    receipts = record["command_receipts"]
    # df reports the filesystem separately. Only the three daemon probes
    # contribute to the Docker result in the frozen runner.
    expected_docker_pass = all(
        row["exit_code"] == 0 and not row["timed_out"] for row in receipts[1:]
    )
    expected_entry = expected_floor_pass and expected_docker_pass
    checks = [
        (record.get("attempt_id") == expected_attempt_id, "attempt identity drifted"),
        (record["state"] == (PASS_STATE if expected_entry else BLOCKED_STATE),
         "state contradicts measured entry decision"),
        (decision["next_legal_action"] == (PASS_ACTION if expected_entry else BLOCKED_ACTION),
         "next action contradicts measured entry decision"),
        (docker["daemon_reachable"] == expected_docker_pass,
         "daemon summary contradicts command results"),
        (host.get("floor_pass") == expected_floor_pass, "host floor decision is inconsistent"),
        (
            host.get("shortfall_bytes")
            == max(0, host.get("minimum_required_bytes", 0) - host.get("available_bytes", 0)),
            "host shortfall arithmetic is inconsistent",
        ),
        (
            decision.get("entry_gate_pass") == expected_entry,
            "combined entry decision is inconsistent",
        ),
        (
            docker.get("all_diagnostic_commands_exit_zero")
            == docker.get("daemon_reachable"),
            "Docker command and daemon states disagree",
        ),
        (
            docker.get("reclaimable_bytes_known") == docker.get("daemon_reachable"),
            "Docker reclaimable-byte knowledge is overstated",
        ),
        (
            decision.get("pool_materialization_started") is False,
            "pool materialization was claimed",
        ),
        (
            decision.get("protected_task_content_opened") is False,
            "protected task content was opened",
        ),
        (
            decision.get("candidate_outcome_opened") is False,
            "candidate outcome was opened",
        ),
        (record.get("negative_inference_level") == "N0", "negative inference exceeded N0"),
        (record.get("support_state_effect") == "none", "support state moved"),
        (record.get("release_effect") == "none", "release state moved"),
    ]
    out.extend(message for passed, message in checks if not passed)

    recorded_path = host.get("measured_path")
    expected_commands = [
        ["df", "-k", recorded_path],
        ["docker", "version", "--format", "{{json .}}"],
        ["docker", "info", "--format", "{{json .}}"],
        ["docker", "system", "df", "--format", "{{json .}}"],
    ]
    if not isinstance(recorded_path, str) or not Path(recorded_path).is_absolute():
        out.append("recorded measurement path is not absolute")
    if [row.get("argv") for row in receipts] != expected_commands:
        out.append("diagnostic command set or order drifted")
    for index, row in enumerate(receipts):
        if row["timed_out"] and row["exit_code"] != 124:
            out.append(f"command {index} timeout contradicts captured exit code")
        if row.get("stdout_sha256") != sha256_bytes(row.get("stdout", "").encode()):
            out.append(f"command {index} stdout digest mismatch")
        if row.get("stderr_sha256") != sha256_bytes(row.get("stderr", "").encode()):
            out.append(f"command {index} stderr digest mismatch")

    if expected_entry:
        if decision.get("blockers"):
            out.append("passing entry receipt retained blockers")
    else:
        expected_blockers = []
        if not expected_floor_pass:
            expected_blockers.append("host_free_bytes_below_frozen_50_gib_floor")
        if not expected_docker_pass:
            expected_blockers.append("docker_daemon_unreachable")
        if decision.get("blockers") != expected_blockers:
            out.append("blocking causes do not match measured entry failures")

    if inspect_files:
        resource = json.loads(RESOURCE.read_text(encoding="utf-8"))
        queue = json.loads(QUEUE.read_text(encoding="utf-8"))
        inputs = record.get("inputs", {})
        if inputs.get("resource_ceiling_sha256") != sha256_bytes(RESOURCE.read_bytes()):
            out.append("resource ceiling digest drifted")
        if inputs.get("replacement_queue_sha256") != sha256_bytes(QUEUE.read_bytes()):
            out.append("replacement queue digest drifted")
        if inputs.get("frozen_candidate_count") != queue.get("candidate_count"):
            out.append("candidate count drifted")
        if host.get("minimum_required_bytes") != resource["task_acceptance_ceilings"][
            "minimum_host_free_bytes_before_task"
        ]:
            out.append("frozen host floor drifted")
        doc = " ".join(doc_path.read_text(encoding="utf-8").split())
        for phrase in [
            "No protected task content was opened",
            "N0 infrastructure disposition",
            "does not count as a candidate attempt",
            "non-Docker user data",
            "30-candidate",
        ]:
            if phrase not in doc:
                out.append(f"human receipt missing boundary: {phrase}")
    return out


def main() -> None:
    out: list[str] = []
    mutation_count = 0
    for attempt_id, attempt_path, doc_path in ATTEMPTS:
        raw = attempt_path.read_bytes()
        if sha256_bytes(raw) != RECEIPT_SHA256.get(attempt_id):
            out.append(f"{attempt_id}: immutable receipt bytes changed")
            continue
        record = json.loads(raw)
        out.extend(
            f"{attempt_id}: {message}"
            for message in failures(
                record,
                expected_attempt_id=attempt_id,
                doc_path=doc_path,
            )
        )
        mutations: list[tuple[str, dict]] = []

        def add(label: str, edit) -> None:
            candidate = copy.deepcopy(record)
            edit(candidate)
            mutations.append((label, candidate))

        def contradict_daemon(r: dict) -> None:
            # Keep all three summary flags, the blockers and the action
            # mutually consistent while leaving command evidence untouched.
            reachable = not r["docker"]["daemon_reachable"]
            r["docker"].update(daemon_reachable=reachable,
                               all_diagnostic_commands_exit_zero=reachable,
                               reclaimable_bytes_known=reachable)
            floor = r["host_capacity"]["floor_pass"]
            entry = floor and reachable
            blockers = [] if floor else ["host_free_bytes_below_frozen_50_gib_floor"]
            if not reachable:
                blockers.append("docker_daemon_unreachable")
            r["state"] = PASS_STATE if entry else BLOCKED_STATE
            r["decision"].update(entry_gate_pass=entry, blockers=blockers,
                                 next_legal_action=PASS_ACTION if entry else BLOCKED_ACTION)

        host = record["host_capacity"]
        passed = record["decision"]["entry_gate_pass"]
        add("floor pass forged", lambda r: r["host_capacity"].update(floor_pass=not host["floor_pass"]))
        add("shortfall forged", lambda r: r["host_capacity"].update(shortfall_bytes=host["shortfall_bytes"] + 1))
        add("entry pass forged", lambda r: r["decision"].update(entry_gate_pass=not passed))
        add("materialization forged", lambda r: r["decision"].__setitem__("pool_materialization_started", True))
        add("content opened", lambda r: r["decision"].__setitem__("protected_task_content_opened", True))
        add("N-level inflated", lambda r: r.__setitem__("negative_inference_level", "N2"))
        add("support promoted", lambda r: r.__setitem__("support_state_effect", "promotion"))
        add("command output edited", lambda r: r["command_receipts"][0].__setitem__("stdout", "edited"))
        add("queue shrank", lambda r: r["inputs"].__setitem__("frozen_candidate_count", 29))
        add("Docker knowledge forged", lambda r: r["docker"].update(
            reclaimable_bytes_known=not record["docker"]["reclaimable_bytes_known"]))
        add("state contradicted", lambda r: r.update(state=BLOCKED_STATE if passed else PASS_STATE))
        add("next action contradicted", lambda r: r["decision"].update(
            next_legal_action=BLOCKED_ACTION if passed else PASS_ACTION))
        add("daemon summary contradicted", contradict_daemon)
        add("timeout with successful exit", lambda r: r["command_receipts"][1].update(
            timed_out=True, exit_code=0))
        mutation_count += len(mutations)
        for label, candidate in mutations:
            if not failures(
                candidate,
                expected_attempt_id=attempt_id,
                doc_path=doc_path,
                inspect_files=False,
            ):
                out.append(f"{attempt_id}: negative mutation accepted: {label}")
    if out:
        raise SystemExit("P2-R3a capacity preflight failed:\n - " + "\n - ".join(out))
    print(
        f"P2-R3a capacity preflight passed: {len(ATTEMPTS)} immutable receipts, "
        "exact entry decisions, 30-candidate custody, N0 boundaries, and "
        f"{mutation_count}/{mutation_count} mutations rejected."
    )


if __name__ == "__main__":
    main()
