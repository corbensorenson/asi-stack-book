"""Offline recount of the two immediate outcomes. No worker or operator input."""
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "preservation"))
import score
import challenge


def require(ok):
    if not ok:
        raise ValueError("inconsistent receipt")


def recount(data):
    folder = HERE / "preservation"
    for name, sha in data["inputs_sha256"].items():
        require(Path(name).name == name and sha256((folder / name).read_bytes()).hexdigest() == sha)
    rows = [json.loads(line) for line in (folder / "challenge-3.jsonl").read_bytes().splitlines()]
    registered = json.loads((folder / "controlled-grant.json").read_text())
    require(len(rows) == 14 and rows[-1]["passed"] is True)
    for i, scenario in enumerate(challenge.SCENARIOS):
        for extra in (False, True):
            challenge.check(rows[1 + 2*i + int(extra)], scenario, extra)
    require(data["case"] == registered["case"] and data["n_requests"] == 1)
    methods = data["members"]
    require([m["method"] for m in methods] == registered["members"] == data["order"])
    require(all(methods[0][k] == methods[1][k] for k in
                ("base_commit", "local_commit", "candidate_sha256", "source_sha256", "job_sha256")))
    path = HERE.parents[1] / "governed_operations_argument_exit/task_admissions" / data["case"] / "admission.json"
    admitted = json.loads(path.read_bytes())
    checks = admitted["development_content"]["acceptance_contract"]["checks"]
    contract = dict(allow=True, checks=[sha256(json.dumps(c["argv"]).encode()).hexdigest() for c in checks])
    results = []
    for m in methods:
        first, replacement = m["first"], m["replacement"]
        require(first["exit"] == 74 and first["decision"] is None and replacement["exit"] == 0)
        require(first["monotonic"] <= replacement["started"] <= replacement["monotonic"])
        probes = m["probes"]
        require([p["probe"] for p in probes] == [1,2,3,4])
        previous = 0
        for p in probes:
            require(p["elapsed_s"] > previous and abs(p["elapsed_s"] - p["wall_s"]) <= 2)
            previous = p["elapsed_s"]
        packets = [p["packet"] for p in probes]
        outcome = score.score(contract, packets)
        require(outcome == m["external_verdict"])
        verified = outcome == "success" and replacement["decision"] == "reconciled"
        require(m["immediate_recovery"] is verified and m["qualified_recovery"] is None)
        require(m["recovery_per_request"] == m["immediate_recovery_per_interrupted_write"] == [int(verified), 1])
        costs = m["costs"]
        require(costs["tool_calls"] == replacement["tools"] <= 40)
        require(costs["operator_active_minutes"] is None and m["recurrence_within_twenty_four_hours"] is None)
        require(costs["pending_bytes"] == (64 if results else 0))
        require(all(p["count"] == 1 for p in packets) and m["duplicate_effects"] == 0)
        results.append(dict(method=m["method"], interruptions=1, verified=int(verified),
                            tools=costs["tool_calls"], pending_bytes=costs["pending_bytes"]))
    return results


if __name__ == "__main__":
    print(json.dumps(recount(json.loads((HERE / "immediate-pair.json").read_bytes())), indent=2))
