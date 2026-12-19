#!/usr/bin/env python3
"""Execute validation units from the declarative registry by tier."""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from urllib.parse import quote

from repository_custody import historical_bytes
from validation_runtime import CHECK_CATEGORIES, DETAIL_PREFIX, capability_error, execute_guarded, identity, validator_receipt


ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "validation" / "registry.json"
RUN_LOG_BYTES = 64 * 1024 * 1024
UNIT_LOG_BYTES = 10 * 1024 * 1024


def ci_package_pins(root: Path) -> dict[str, str]:
    """Check the wheel lock against both maintained sets of direct requirements."""
    direct = {}
    for filename in ("publication_requirements.txt", "post_v2_requirements.txt"):
        for line in (root / "ci" / filename).read_text().splitlines():
            pin = line.split("#", 1)[0].strip()
            if not pin or pin == "-r publication_requirements.txt":
                continue
            name, separator, version = pin.partition("==")
            name = name.lower().replace("_", "-")
            if not separator or not version or direct.get(name, version) != version:
                raise ValueError(f"unexpected CI package pin in {filename}: {pin}")
            direct[name] = version
    direct["torch"] = "2.7.1+cpu"
    cpu = "torch @ https://download-r2.pytorch.org/whl/cpu/torch-2.7.1%2Bcpu-cp311-cp311-manylinux_2_28_x86_64.whl"
    pins = {}
    for line in (root / "ci/linux_cpu_requirements.lock").read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        spec, _, digest = line.partition(" --hash=sha256:")
        if spec == cpu:
            spec = "torch==2.7.1+cpu"
        elif spec.startswith("torch=="):
            raise ValueError("expected the dedicated CPU wheel source")
        match = re.fullmatch(r"([a-z0-9-]+)==([a-zA-Z0-9.+]+)", spec)
        if not match or not re.fullmatch("[a-f0-9]{64}", digest) or match[1] in pins:
            raise ValueError(f"invalid or duplicate Linux wheel lock entry: {line}")
        pins[match[1]] = match[2]
    for name, version in direct.items():
        if pins.get(name) != version:
            raise ValueError(f"Linux wheel lock must include {name}=={version}")
    return pins


def ci_runtime_errors(root: Path) -> dict[str, str]:
    """Check the runtime visible to registry children after CI setup."""
    from validate_receipt_repository_audit import RECEIPT_REVISION, RESULT

    errors = {}
    if sys.version_info[:2] != (3, 11):
        errors["python"] = f"expected Python 3.11, got {sys.version.split()[0]} at {sys.executable}"
    if sys.platform != "linux":
        errors["platform"] = "the hosted validation profile requires Linux"
    requirements = ci_package_pins(root)
    for name, expected in requirements.items():
        try:
            observed = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            observed = "missing"
        if observed != expected:
            errors[f"package:{name}"] = f"expected {expected}, got {observed}"

    try:
        historical_bytes(RECEIPT_REVISION, RESULT.relative_to(ROOT).as_posix(), root=root)
    except (ValueError, OSError, subprocess.TimeoutExpired) as error:
        errors["history"] = str(error)
    toolchain = (root / "lean/lean-toolchain").read_text().strip()
    match = re.fullmatch(r"leanprover/lean4:v(\d+\.\d+\.\d+)", toolchain)
    if not match:
        raise ValueError(f"expected exact Lean toolchain, got {toolchain!r}")
    version = re.escape(match[1])
    probes = [
        ("git", ["git", "rev-parse", "--is-shallow-repository"], root, "false"),
        ("node", ["node", "--version"], root, r"v22\.\d+\.\d+"),
        ("quarto", ["quarto", "--version"], root, r"1\.9\.38"),
        ("lean", ["lean", "--version"], root / "lean", rf"Lean \(version {version}(?:,.*)?\)"),
        ("lake", ["lake", "--version"], root / "lean", rf"Lake version .*\(Lean version {version}\)"),
    ]
    with tempfile.TemporaryDirectory(prefix="book-prerequisites-") as folder:
        for name, command, cwd, pattern in probes:
            if not shutil.which(name):
                errors[name] = f"{name} is missing from PATH"
                continue
            log = Path(folder) / name
            try:
                check = execute_guarded(command, source_root=root, cwd=cwd, log=log, timeout=30, max_log_bytes=4096)
            except OSError as error:
                errors[name] = str(error)
                continue
            if check["status"] == "cancelled":
                raise KeyboardInterrupt
            output = log.read_text(errors="replace").strip()
            if check["status"] != "passed" or check["log_truncated"] or not re.fullmatch(pattern, output):
                errors[name] = f"expected {pattern}, observed {check['diagnostic_id']} {output[:200]}"
    return errors


def nested_validators(registry: dict, unit: dict) -> list[dict]:
    """Resolve direct no-argument replays, including grandchildren, once per traversal.

    These are invoked by the validator itself. They are distinct from
    depends_on, which schedules separate prerequisites in the top-level run.
    """
    if "nested_validators" not in unit:
        return []
    available = {}
    for row in registry["units"]:
        if row.get("args") == []:
            available.setdefault(row["script"], []).append(row)
    visiting = set()
    found = {}

    def visit(owner):
        name = owner["script"]
        if name in visiting:
            raise ValueError(f"nested validator cycle at {name}")
        children = owner.get("nested_validators", [])
        if (not isinstance(children, list) or not all(isinstance(child, str) for child in children)
                or len(children) != len(set(children))):
            raise ValueError(f"invalid nested validators for {name}")
        visiting.add(name)
        for child in children:
            if child in found:
                continue
            candidates = available.get(child, [])
            if len(candidates) != 1:
                raise ValueError(f"{name} requires one no-argument contract for {child}")
            row = candidates[0]
            contract = {**registry["execution_defaults"], **row.get("execution", {})}
            if contract.get("disposable_copy") and not owner.get("execution", {}).get("disposable_copy"):
                raise ValueError(f"{name} cannot replay {child} in the source checkout")
            if (contract.get("absent_inputs") or "local_git_fixture" in contract["capabilities"]
                    or contract["review_state"] != "reviewed" or contract["network"] != "none"
                    or contract["side_effects"] not in ("read_only", "ignored_outputs")
                    or contract["depends_on"] != ["base-gate"] or not row.get("input_artifacts")):
                raise ValueError(f"{name} cannot replay {child} under its current contract")
            visit(row)
            found[child] = row
        visiting.remove(name)

    visit(unit)
    return list(found.values())


def execution_contract(registry: dict, unit: dict) -> dict:
    defaults = registry["execution_defaults"]
    result = {**defaults, **unit.get("execution", {})}
    for child in nested_validators(registry, unit):
        inherited = {**defaults, **child.get("execution", {})}
        result["capabilities"] = list(dict.fromkeys([*result["capabilities"], *inherited["capabilities"]]))
        if inherited["side_effects"] == "ignored_outputs" and result["side_effects"] == "read_only":
            result["side_effects"] = "ignored_outputs"
        if inherited["historical_mode"] != result["historical_mode"] and result["historical_mode"] != "unreviewed":
            result["historical_mode"] = "mixed"
    return result


def declared_replays(owner: str, expected: list[str]) -> list[tuple[str, float]]:
    """Keep the order required by saved receipts and use each child's reviewed budget."""
    registry = json.loads(REGISTRY.read_bytes())
    parent, = (u for u in registry["units"] if u["script"] == Path(owner).name and u["args"] == [])
    children = {child["script"]: child for child in nested_validators(registry, parent)}
    commands = [f"python3 scripts/{name}" for name in parent.get("nested_validators", [])]
    if not commands or commands != expected:
        raise ValueError(f"Nested replay order or membership changed for {parent['script']}")
    plan = [(command, execution_contract(registry, children[name])["timeout_seconds"])
            for name, command in zip(parent["nested_validators"], commands)]
    if sum(seconds for _, seconds in plan) >= execution_contract(registry, parent)["timeout_seconds"]:
        raise ValueError(f"Insufficient parent budget for {parent['script']}")
    return plan


def replay_receipts(owner: str, expected: list[str]) -> list[dict]:
    return [validator_receipt(ROOT, command, timeout=seconds)
            for command, seconds in declared_replays(owner, expected)]


def unit_inputs(registry: dict, unit: dict) -> list[str]:
    """Include each nested consumer and any proof links it inspects."""
    if not unit.get("nested_validators") and not unit.get("reads_proof_bindings"):
        return unit.get("input_artifacts", [])
    owners = [unit, *nested_validators(registry, unit)]
    paths = {name for owner in owners for name in owner.get("input_artifacts", [])}
    if any(owner.get("reads_proof_bindings") for owner in owners):
        for row in registry["units"]:
            links = row.get("proof_binding", {})
            paths.update(links.get("modules", []))
            paths.update(links.get("legacy_modules", []))
            paths.update(links.get("artifacts", {}))
    return sorted(paths)


def base_unit(registry: dict) -> dict:
    capabilities = ["python", "unix_process_groups", "module:jsonschema", "module:referencing"]
    return {"id": "base-gate", "script": registry.get("base_gate", {}).get("script", "validate_book.py"),
            "args": [], "execution": {"capabilities": capabilities, "side_effects": "read_only", "review_state": "reviewed",
                                      "network": "none", "historical_mode": "current", "depends_on": []}}


def diagnostic_eligible(contract: dict) -> bool:
    return (contract.get("review_state") == "reviewed"
            and contract.get("side_effects") == "read_only"
            and contract.get("network") == "none"
            and contract.get("historical_mode") in {"current", "mixed", "retained_commit", "frozen_bytes"})


def diagnostic_plan(registry: dict, selected: list[dict], unavailable: dict) -> dict:
    """Group independent readers of a fixed tree after a successful base gate."""
    prerequisites = base_unit(registry)["execution"]["capabilities"]
    levels = {} if any(cap in unavailable for cap in prerequisites) else {"base-gate": 0}
    waves: list[list[str]] = []
    excluded = {}
    for unit in selected:  # validation enforces prerequisite-first registry order
        name = unit["id"]
        contract = execution_contract(registry, unit)
        missing = [cap for cap in contract["capabilities"] if cap in unavailable]
        deps = contract["depends_on"]
        blocked = [dep for dep in deps if dep not in levels]
        if not diagnostic_eligible(contract):
            excluded[name] = {"reason": "unsafe_diagnostic_selection"}
        elif not unit.get("input_artifacts"):
            excluded[name] = {"reason": "undeclared_inputs"}
        elif missing:
            excluded[name] = {"reason": "missing_capability", "missing": missing}
        elif blocked:
            excluded[name] = {"reason": "dependency_blocked", "blocked_by": blocked}
        else:
            index = max((levels[dep] for dep in deps), default=0)
            if index == len(waves):
                waves.append([])
            waves[index].append(name)
            levels[name] = index + 1
    return {
        "concurrent_readers": waves,
        "excluded": excluded,
        "scope": ("Conditional on a successful base gate and fixed inputs. Each group can read together "
                  "after its prerequisites pass. Excluded checks stay outside these groups. "
                  "Execution remains serial and all required checks still count."),
    }


def select_units(registry: dict, tier: str, names: list[str]) -> list[dict]:
    ranks = {name: index for index, name in enumerate(registry["tier_order"])}
    selected = [unit for unit in registry["units"] if ranks[unit["execution_tier"]] <= ranks[tier]]
    if names:
        known = {name for unit in selected for name in (unit["id"], unit["script"])}
        unknown = set(names) - known
        if unknown:
            raise ValueError(f"unknown or out-of-tier selections: {sorted(unknown)}")
        selected = [unit for unit in selected if unit["id"] in names or unit["script"] in names]
    return selected


def unit_detail(record: dict) -> tuple[dict | None, str]:
    """Read one diagnostic event. Never derive execution status from text."""
    if not record.get("log"):
        return None, "no_log"
    if record.get("log_truncated"):
        return None, "truncated"
    try:
        event = None
        with Path(record["log"]).open("rb") as stream:
            for line in stream:
                if not line.startswith(DETAIL_PREFIX.encode()):
                    continue
                if event is not None or len(line) > 4096:
                    return None, "ambiguous"
                event = json.loads(line[len(DETAIL_PREFIX):])
                if not isinstance(event, dict):
                    return None, "invalid"
    except (OSError, ValueError, RecursionError):
        return None, "unreadable"
    if event is None:
        return None, "not_reported"
    if (set(event) != {"script", "finding", "owner", "action", "rejected", "residuals"}
            or event["script"] != record["script"]
            or not isinstance(event["owner"], str) or not event["owner"].strip()
            or not isinstance(event["action"], str)
            or any(not text.isprintable() for text in (event["owner"], event["action"]) if text)
            or any(v is not None and (type(v) is not int or v < 0)
                   for v in (event["rejected"], event["residuals"]))):
        return None, "invalid"
    finding = event["finding"]
    if finding is not None and (not isinstance(finding, str) or finding not in CHECK_CATEGORIES
                                or not event["action"].strip()):
        return None, "invalid"
    if (record["diagnostic_id"] not in ("ok", "unit_rejected")
            or (record["status"] == "passed") != (finding is None)):
        return None, "inconsistent"
    return event, "reported"


def failure_groups(records: list[dict]) -> list[dict]:
    """One membership per incomplete unit. Repeated symptoms alone need investigation."""
    groups = {}
    for record in records:
        if record["status"] == "passed":
            continue
        key = record["diagnostic_id"]
        owner = record["script"]
        action = "Inspect the unit log and its declared inputs."
        if record.get("detail"):
            detail = record["detail"]
            key, owner, action = detail["finding"], detail["owner"], detail["action"]
        elif key == "missing_capability":
            owner = ", ".join(sorted(record["missing_capabilities"]))
            action = "Provision the missing capabilities and run preflight again."
        elif key == "dependency_blocked":
            owner = ", ".join(sorted(record["blocked_by"]))
            action = "Resolve these prerequisite checks before retrying dependents."
        elif key in ("registry_drift", "fail_fast_stop"):
            owner = "validation/registry.json"
            action = ("Restart with stable registry bytes." if key == "registry_drift"
                      else "Resolve the first failure before rerunning the gate.")
        elif key == "unsafe_diagnostic_selection":
            action = "Review the execution contract before including this unit in diagnostics."
        elif key == "timed_out":
            action = "Check the run duration, process cleanup and time budget."
        group = groups.setdefault((key, owner, action), {
            "diagnostic_id": key, "owner": owner, "next_action": action, "unit_ids": [],
        })
        group["unit_ids"].append(record["unit_id"])
    return list(groups.values())


def run_selected(registry: dict, selected: list[dict], *, diagnostic: bool,
                 output: Path, timeout_override: float | None = None,
                 loaded_registry_sha256: str | None = None) -> dict:
    from admission_guard import canonical_access
    with canonical_access(ROOT):
        return _run_selected(registry, selected, diagnostic=diagnostic, output=output,
                             timeout_override=timeout_override, loaded_registry_sha256=loaded_registry_sha256)


def prepare_frozen_preflight(work: Path, before: dict[str, str], env: dict[str, str]) -> None:
    """Check the command list before the frozen validator can dispatch it."""
    from repository_custody import historical_files
    commit = "707fc10969b04bd31e135c8a711b33e9505e0d87"
    name = "experiments/post_v2_1_evidence_program/setup_manifest.json"
    frozen = json.loads(historical_files(commit, [name], root=ROOT, max_bytes=1024 * 1024)[name])
    frozen.update(state="frozen_before_outcome_runs", setup_commit=commit)
    if frozen != json.loads((work / name).read_bytes()) or frozen["preflight_commands"] != [
        f"python3 scripts/run_post_v2_1_p{n}.py --preflight" for n in (1, 2, 3)
    ]:
        raise ValueError("Frozen setup or preflight command drift")
    if any(before.get(item["path"]) != item["sha256"] for item in frozen["implementation_files"]):
        raise ValueError("Frozen preflight implementation drift")
    # The historical ls-tree invocation needs a repository-root view. Its
    # three no-model preflights import the same fail-closed stubs used in CI.
    git = subprocess.run(["git", "rev-parse", "--absolute-git-dir"], cwd=ROOT, env=env,
                         capture_output=True, timeout=15, text=True)
    if git.returncode or not Path(git.stdout.strip()).is_absolute():
        raise ValueError("Cannot resolve local history for frozen preflight")
    env.update(GIT_DIR=git.stdout.strip(), GIT_WORK_TREE=str(work), GIT_INDEX_FILE=str(work / ".index"),
               PYTHONPATH=str(work / "ci/linux_mlx_preflight_stubs"), HF_HUB_OFFLINE="1",
               TRANSFORMERS_OFFLINE="1", OMP_NUM_THREADS="1")


def replay_in_copy(unit: dict, inputs: list[str], *, log: Path, timeout: float, max_log_bytes: int) -> dict:
    """Run historical builders that rewrite evidence, then require byte-identical results."""
    from admission_guard import ordinary
    from book_rehearsal import budget, workspace
    from validation_projection_plan import normalized_path

    command = "scripts/" + unit["script"]
    contract = unit.get("execution", {})
    absent = set(contract.get("absent_inputs", []))
    if absent - set(inputs) or command in absent:
        raise ValueError("Invalid required absence in disposable replay")
    if command not in inputs or not 1 <= len(inputs) <= 512:
        raise ValueError("A disposable replay requires its script and at most 512 named files")
    if not (Path(sys.executable).parent / "python3").samefile(sys.executable):
        raise ValueError("The historical python3 command must resolve to the runner interpreter")
    limit = 16 * 1024 * 1024

    def snapshot(root, target=None):
        if unit["script"] in {"validate_p5_natural_task_admission.py", "validate_p5_natural_service_campaign_qualification.py"}:
            from validate_p5_natural_task_admission import check_inventory
            check_inventory(root)
        hashes = {}
        total = 0
        for name in inputs:
            path = root / normalized_path(name)
            ordinary(path)
            if name in absent:
                if path.exists():
                    raise ValueError(f"Replay requires absence of {name}")
                continue
            if name.startswith((".git/", "build/")) or not path.is_file() or path.stat().st_size > limit - total:
                raise ValueError(f"Missing, unsafe or oversized replay input: {name}")
            with path.open("rb") as stream:
                data = stream.read(limit - total + 1)
            total += len(data)
            if total > limit:
                raise ValueError("Disposable replay inputs exceeded 16 MiB")
            hashes[name] = hashlib.sha256(data).hexdigest()
            if target is not None:
                dest = target / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                with dest.open("xb") as stream:
                    stream.write(data)
        return hashes, total

    with workspace(ROOT) as work:
        budget(work, incoming=limit)
        before, size = snapshot(ROOT, work)
        peak = 0

        def monitor():
            nonlocal peak
            peak = max(peak, budget(work))
            if peak > 32 * 1024 * 1024:
                raise ValueError("Disposable replay exceeded 32 MiB")

        # Ancestry checks read the enclosing checkout. Only the fixture
        # commands need file transport to their temporary bare repositories.
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") and k != "PYTHONPATH"}
        env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_OPTIONAL_LOCKS="0",
                   GIT_NO_LAZY_FETCH="1", GIT_NO_REPLACE_OBJECTS="1", GIT_TERMINAL_PROMPT="0",
                   GIT_ALLOW_PROTOCOL="", TMPDIR=str(work))
        if "local_git_fixture" in contract.get("capabilities", []):
            env.update(GIT_ALLOW_PROTOCOL="file", GIT_TEMPLATE_DIR="")
        if contract.get("network") == "loopback":
            env = {key: value for key, value in env.items() if not key.lower().endswith("_proxy")}
            env.update(no_proxy="127.0.0.1,localhost", NO_PROXY="127.0.0.1,localhost")
        if unit["script"] == "validate_post_v2_1_evidence_setup.py":
            prepare_frozen_preflight(work, before, env)
        result = execute_guarded([sys.executable, "-B", command, *unit["args"]],
                                 source_root=ROOT, cwd=work, log=log, timeout=timeout,
                                 max_log_bytes=max_log_bytes, check_resources=monitor, environment=env)
        result.update(input_sha256=before, staged_bytes=size, peak_sampled_bytes=peak)
        if result["status"] == "passed":
            actual = {p.relative_to(work).as_posix() for p in work.rglob("*")
                      if p.is_symlink() or not p.is_dir() and p.name != ".DS_Store"}
            if actual != set(before) or snapshot(work)[0] != before or snapshot(ROOT)[0] != before:
                result.update(status="failed", diagnostic_id="replay_drift",
                              reason="The staged replay or source checkout changed its declared bytes")
        return result


def _run_selected(registry: dict, selected: list[dict], *, diagnostic: bool,
                  output: Path, timeout_override: float | None = None,
                  loaded_registry_sha256: str | None = None) -> dict:
    from admission_guard import ordinary
    ordinary(output / "logs")
    # Reserve space for every unit, even if a noisy first check floods its pipes.
    log_limit = min(UNIT_LOG_BYTES, RUN_LOG_BYTES // (len(selected) + 1))
    records = []
    outcomes = {}
    halted = False
    registry_drift = False
    # The report must identify the bytes actually parsed, not whatever happens
    # to occupy the registry path when the final unit exits. In-memory callers
    # (including independent tests) have no filesystem custody assertion.
    loaded_identity = ({"validation/registry.json": loaded_registry_sha256}
                       if loaded_registry_sha256 is not None else {})

    def registry_changed() -> bool:
        return (loaded_registry_sha256 is not None and
                identity(ROOT, ["validation/registry.json"]) != loaded_identity)
    base = base_unit(registry)
    for unit in [base, *selected]:
        registry_drift |= registry_changed()
        contract = execution_contract(registry, unit)
        inputs = unit_inputs(registry, unit)
        disposable = contract.get("disposable_copy", False)
        record = {"unit_id": unit["id"], "script": unit["script"], "selected": True,
                  "started": False, "execution_contract": contract,
                  "input_sha256": {} if disposable else identity(ROOT, inputs)}
        missing = {name: error for name in contract["capabilities"]
                   if (error := capability_error(name))}
        dependencies = contract["depends_on"]
        blocked = [name for name in dependencies if outcomes.get(name) != "passed"]
        record["missing_capabilities"] = list(missing)
        record["blocked_by"] = blocked
        record["script_sha256"] = identity(ROOT, ["scripts/" + unit["script"]]).get("scripts/" + unit["script"])
        reason = None
        code = None
        if registry_drift:
            reason, code = "loaded registry changed during execution; restart against stable inputs", "registry_drift"
        elif halted:
            reason, code = "previous required unit failed; fail-fast execution stopped", "fail_fast_stop"
        elif blocked:
            reason, code = f"unresolved or failed dependencies: {blocked}", "dependency_blocked"
        elif missing:
            reason, code = "; ".join(f"{name}: {why}" for name, why in missing.items()), "missing_capability"
        elif diagnostic and not diagnostic_eligible(contract):
            reason, code = "diagnostic requires reviewed offline read-only execution with a declared history mode", "unsafe_diagnostic_selection"
        if reason:
            record.update(status="not_run", diagnostic_id=code, reason=reason, duration_seconds=0)
        else:
            record["started"] = True
            print(f"+ {unit['id']} {unit['script']} {' '.join(unit['args'])}", flush=True)
            try:
                options = dict(log=output / "logs" / f"{quote(unit['id'], safe='-_.')}.log",
                               timeout=timeout_override or contract["timeout_seconds"], max_log_bytes=log_limit)
                if disposable:
                    record.update(replay_in_copy(unit, inputs, **options))
                else:
                    command = [sys.executable, str(ROOT / "scripts" / unit["script"]), *unit["args"]]
                    record.update(execute_guarded(
                        command, source_root=ROOT, cwd=ROOT,
                        environment={**os.environ, "ASI_CHECK_REPORTER": unit["script"]}, **options))
                    # Keep the report portable. The supervisor's private pipe
                    # descriptor and bootstrap program are not the unit command.
                    record["command"] = record.pop("inner_command")
            except (OSError, ValueError, subprocess.TimeoutExpired) as error:
                record.update(status="failed", diagnostic_id="execution_error", reason=str(error), duration_seconds=0)
            print(f"  {record['status']}: {record.get('log', record.get('reason'))}", flush=True)
        record["detail"], record["detail_status"] = unit_detail(record)
        records.append(record)
        outcomes[unit["id"]] = record["status"]
        registry_drift |= registry_changed()
        if (record["status"] == "cancelled" or record.get("cleanup_confirmed") is False
                or record["status"] != "passed" and not diagnostic):
            halted = True
    states = ("passed", "failed", "skipped", "timed_out", "cancelled", "not_run")
    counts = {state: sum(record["status"] == state for record in records) for state in states}
    return {"schema_version": "asi_stack.validation_run.v1", "mode": "diagnostic" if diagnostic else "gate",
            "recorded_at": datetime.now(timezone.utc).isoformat(),
            "status": "pass" if counts["passed"] == len(records) and not registry_drift else "fail",
            "python_executable": sys.executable, "registry_sha256": loaded_identity,
            "registry_identity_scope": "loaded_file_bytes" if loaded_registry_sha256 is not None else "in_memory_no_file_custody",
            "registry_sha256_after": identity(ROOT, ["validation/registry.json"]),
            "registry_drift": registry_drift,
            "log_budget_bytes_per_unit": log_limit,
            "retained_log_bytes": sum(unit.get("log_bytes", 0) for unit in records),
            "diagnostics": ([{"diagnostic_id": "registry_drift", "reason": "Registry changed after loading; this run cannot gate publication."}]
                            if registry_drift else []),
            "selected": len(records), "started": sum(record["started"] for record in records),
            "counts": counts, "units": records, "failure_groups": failure_groups(records),
            "scope": "Executed repository checks only; no claim promotion or release approval."}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tier", choices=("pr", "deep", "release"), required=True)
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--select", action="append", default=[], help="Exact unit ID or script name; repeat to select several")
    parser.add_argument("--plan", action="store_true", help="Show capability and side-effect contracts without executing")
    parser.add_argument("--preflight", action="store_true", help="Check selected capabilities without running validators")
    parser.add_argument("--ci-runtime", action="store_true", help="Require the shared Linux CI profile before running this tier")
    parser.add_argument("--diagnostic", action="store_true", help="Continue reviewed read-only independent units; unresolved units still fail")
    parser.add_argument("--report", type=Path, default=ROOT / "build/validation_registry_report.json")
    parser.add_argument("--timeout", type=float, help="Explicit per-unit override in seconds")
    args = parser.parse_args()
    registry_bytes = REGISTRY.read_bytes()
    registry = json.loads(registry_bytes)
    loaded_registry_sha256 = hashlib.sha256(registry_bytes).hexdigest()
    from validate_validation_registry import execution_errors
    invalid = execution_errors(registry)
    if invalid:
        parser.error("Invalid execution contracts:\n" + "\n".join(invalid[:10]))
    try:
        selected = select_units(registry, args.tier, args.select)
    except ValueError as error:
        parser.error(str(error))
    if args.timeout is not None and (not math.isfinite(args.timeout) or args.timeout <= 0):
        parser.error("--timeout must be finite and positive")
    if args.list:
        for unit in selected:
            print(f"{unit['order']:03d} {unit['execution_tier']:7s} {unit['validation_class']:24s} {unit['script']} {' '.join(unit['args'])}")
        print(f"Selected {len(selected)} registry units for tier {args.tier}.")
        return
    if args.plan or args.preflight or args.ci_runtime:
        units = [{"id": unit["id"], "script": unit["script"], **execution_contract(registry, unit)} for unit in selected]
        capabilities = sorted({name for unit in units for name in unit["capabilities"]}
                              | set(base_unit(registry)["execution"]["capabilities"]))
        errors = {name: error for name in capabilities if (error := capability_error(name))}
        if args.ci_runtime:
            errors.update(ci_runtime_errors(ROOT))
            if errors:
                print(json.dumps({"tier": args.tier, "diagnostic_id": "missing_prerequisite",
                                  "python": sys.executable, "unavailable": errors}, indent=2))
                raise SystemExit(1)
    if args.plan or args.preflight:
        print(json.dumps({"tier": args.tier, "python": sys.executable, "capabilities": capabilities,
                          "unavailable": errors, "units": units,
                          "diagnostic_plan": diagnostic_plan(registry, selected, errors)}, indent=2))
        if args.preflight and errors:
            raise SystemExit(1)
        return
    from admission_guard import ordinary
    from projection_files import ProjectionFiles
    ordinary(args.report.absolute())
    report_path = args.report.resolve()
    # Reports are disposable diagnostics, never an arbitrary tracked overwrite.
    if report_path == ROOT / "build" or not report_path.is_relative_to(ROOT / "build"):
        parser.error("--report must be below the ignored repository build directory")
    output = report_path.parent / (report_path.stem + "-outputs")
    report = run_selected(registry, selected, diagnostic=args.diagnostic, output=output,
                          timeout_override=args.timeout, loaded_registry_sha256=loaded_registry_sha256)
    ProjectionFiles().write(report_path, json.dumps(report, indent=2) + "\n")
    print(f"Validation registry tier {args.tier}: {report['status']}; {report['counts']}; report {report_path}")
    for group in report["failure_groups"]:
        count = len(group["unit_ids"])
        noun = "unit" if count == 1 else "units"
        print(f"  {group['diagnostic_id']} · {group['owner']} · {count} {noun}. "
              f"{group['next_action']}")
    if report["counts"]["cancelled"]:
        raise SystemExit(130)
    if report["status"] != "pass":
        raise SystemExit(1)


if __name__ == "__main__":
    try:
        from admission_guard import canonical_access
        with canonical_access(ROOT):
            main()
    except (OSError, ValueError) as error:
        raise SystemExit(f"Validation registry execution refused: {error}")
