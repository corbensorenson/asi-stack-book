"""Recompute exact acceptance and workload summaries from the retained serving trials."""
from hashlib import sha256
from pathlib import Path
import json

from run import ENGINE_REVISION, MODEL_REVISION, MODEL_SHA, questions, summarize


def audit(path):
    result = json.loads(path.read_bytes())
    expected = {row["id"]: row for row in questions()}
    paired = {(row["id"], row["depth"]): row for row in result["trials"]}
    required = {(identity, depth) for identity in expected for depth in (1, 2, 4)}
    if set(paired) != required or len(result["trials"]) != len(required):
        raise ValueError("Missing or duplicate task and depth pairs")
    for (identity, _), row in paired.items():
        if any(row[key] != value for key, value in expected[identity].items()):
            raise ValueError(f"Retained prompt or expected answer differs for {identity}")
        if row["seconds"] <= 0:
            raise ValueError(f"Invalid measured duration for {identity}")
    if result["model_sha256"] != MODEL_SHA or result["model_revision"] != MODEL_REVISION or result["engine_revision"] != ENGINE_REVISION:
        raise ValueError("Retained model or engine identity differs from the protocol")
    if result["protocol_sha256"] != sha256(path.with_name("protocol.md").read_bytes()).hexdigest():
        raise ValueError("Retained protocol differs")
    allocations = {(row["block"], row["depth"]): row for row in result["allocations"]}
    if set(allocations) != {(block, depth) for block in (0, 1) for depth in (1, 2, 4)}:
        raise ValueError("Each launch must have a retained allocation")
    for block in (0, 1):
        memory = [allocations[block, depth]["peak_reserved_kv_mib"] for depth in (1, 2, 4)]
        if not 0 < memory[0] < memory[1] < memory[2]:
            raise ValueError("The per-loop allocations do not establish distinct serving depths")
    summary = summarize(result["trials"], result["allocations"])
    if summary != result["summary"]:
        raise ValueError("Retained serving score does not reproduce")
    return summary


if __name__ == "__main__":
    print(json.dumps(audit(Path(__file__).with_name("results.json")), indent=2))
