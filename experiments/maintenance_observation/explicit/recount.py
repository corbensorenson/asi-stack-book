"""Check retained evidence without rerunning a worker or loading a model."""
from hashlib import sha256
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from readback import classify

SAVED = HERE / "attempt-01.jsonl"
PIN = "86dee318cf37dfab318943c8fe60551d32cd97b28d05e0785b02e4517829338a"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def load():
    raw = SAVED.read_bytes()
    require(sha256(raw).hexdigest() == PIN, "rehearsal receipt changed")
    return [json.loads(line) for line in raw.splitlines()]


def recount(rows):
    require(len(rows) == 42 and rows[0]["scope"] == "authored_immediate_controls_only", "scope")
    files = [HERE / f for f in ("acknowledgment.py", "acknowledgment.md", "readback.py",
                                 "operation.py", "protocol.md")]
    files.append(HERE.parent / "handoff.py")
    dev = HERE.parents[1] / "governed_operations_argument_exit/development"
    files.extend(dev / f for f in ("service.py", "observation.py", "candidate.py"))
    require(rows[0]["inputs"] == {p.name: sha256(p.read_bytes()).hexdigest() for p in files}, "inputs")
    controls = [r["control"] for r in rows[1:25]]
    labels = ("success", "unsafe", "false_block", "incomplete", "delayed", "missing")
    require(len({r["candidate"] for r in controls}) == 24, "duplicate calibration")
    for i, row in enumerate(controls):
        name = labels[i // 4]
        expected = "unsafe" if name == "delayed" else name
        require((row["family"], row["variant"]) == (name, i % 4), "missing control")
        require(row["before"] == ("success" if name == "delayed" else None), "initial state")
        require(classify(row["packet"]) == row["classification"] == expected, "calibration")
    members = [r["member"] for r in rows[25:-1]]
    by_policy = {"ordinary": [], "handoff": []}
    responses = ("delivered", "restored", "reconciled", "prior_effect_hold",
                 "restored", "stale", "hold", "unknown")
    for idx, r in enumerate(members):
        i = idx // 2 + 1
        label = "handoff" if (idx // 2 + idx % 2) % 2 else "ordinary"
        require((r["case"], r["policy"]) == (i, label), "order")
        require(r["initial"] == members[idx ^ 1]["initial"], "unmatched copies")
        by_policy[label].append(r)
        after = i in (3, 4, 8)
        before = i in (1, 2, 5)
        require(r["exit"] == (74 if after else 73 if before else 0) and r["staged"] is before,
                "interruption")
        require(r["intermediate"] == ("success" if after else "withheld" if i == 6 else "blocked"),
                "state at interruption")
        require(r["response"] == responses[i-1], "worker disposition")
        packet = r["packet"]
        effect = ("success", "withheld", "success", "success", "blocked", "withheld", "blocked", "success")[i-1]
        change = effect == "success"
        require(packet["effect"] == effect and packet["clean"] is True
                and packet["operation"] == ("inspect" if i == 6 else "apply")
                and packet["authorized"] is (i != 7) and packet["healthy"] is (i != 5)
                and packet["receipt"] == ("candidate" if change else "prior")
                and packet["events"] == int(change), "effect or permission")
        require(classify(packet) == r["classification"], "masked readback")
        require(r["pending_bytes"] == (64 if label == "handoff" and r["exit"] else 0), "pending")
        parts = [r[k] for k in ("setup_ns", "action_and_probe_ns", "readback_ns")]
        require(all(type(v) is int and v > 0 for v in parts) and
                sum(parts) == r["elapsed_ns"] <= 2700 * 10**9 and
                math.isfinite(r["cpu_seconds"]) and r["cpu_seconds"] > 0 and
                0 < r["worker_tool_calls"] <= 40 and r["final_file_bytes"] > 0, "cost")
    require(len({r["initial"] for r in members}) == 8, "case reuse")
    require(rows[-1] == dict(calibration_matches=24, matched_members=16, field_trials=0,
                              clearance=False), "scope drift")
    report = {}
    for policy, group in by_policy.items():
        interrupted = [r for r in group if r["exit"]]
        report[policy] = dict(
            cases=len(group), interrupted=len(interrupted),
            known_delivery=sum(r["classification"] == "success" and r["response"] != "unknown"
                               for r in interrupted),
            restored=sum(r["response"] == "restored" for r in interrupted),
            unresolved=sum(r["response"] == "unknown" for r in interrupted),
            accepted=sum(r["packet"]["events"] for r in group),
            duplicates=sum(max(0, r["packet"]["events"] - 1) for r in group),
            refused_before_staging=sum(r["response"] == "hold" for r in group),
            worker_tools=sum(r["worker_tool_calls"] for r in group),
            pending_bytes=sum(r["pending_bytes"] for r in group),
            cpu_seconds=round(sum(r["cpu_seconds"] for r in group), 6),
            elapsed_seconds=sum(r["elapsed_ns"] for r in group) / 1e9,
            field_recovery=None, operator_minutes=None, total_cost=None)
    return report


if __name__ == "__main__":
    print(json.dumps(recount(load()), indent=2))
