"""Check the published analyzer against the example and provenance controls."""

import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent


def check(script):
    trace = HERE / "release-trace-example.jsonl"
    ledger = HERE / "release-trace-example-ledger.json"
    command = [sys.executable, str(script)]
    full = json.loads(subprocess.check_output([*command, str(trace), "--ledger", str(ledger)]))
    assert {k: s["decision"] for k, s in full["strata"].items()} == {
        "stable-isolated": "gateway", "late-revision": "unresolved", "missing-inner-hop": "unresolved",
    }
    assert full["strata"]["late-revision"]["arms"]["gateway"]["false_closures"] == 1
    old_trace = HERE.parent / "crossover" / "example.jsonl"
    partial = json.loads(subprocess.check_output([*command, str(old_trace)]))
    assert partial["provenance"]["basis"] == "trace_only"
    assert partial["strata"]["stable-isolated"]["decision"] == "unresolved"
    assert partial["strata"]["stable-isolated"]["descriptive_decision"] == "gateway"
    rows = [json.loads(line) for line in trace.read_text().splitlines()]
    with tempfile.TemporaryDirectory() as directory:
        input_file = Path(directory) / "trace.jsonl"
        for control, error in (
            ("missing", "caller coverage differs from schedule"),
            ("expected", "expected digest disagrees with commit history"),
            ("window", "attempt outside the captured decision window"),
        ):
            changed = copy.deepcopy(rows)
            for row in changed:
                if row["stratum"] != "late-revision":
                    continue
                if control == "missing":
                    row["calls"] = [call for call in row["calls"] if call["id"] != "c2"]
                for call in row["calls"]:
                    if call["id"] == "c2":
                        if control == "expected":
                            call["expected_digest"] = call["observed_digest"]
                        if control == "window":
                            call["decision_ns"] = 1_000_000_000
            input_file.write_text("".join(json.dumps(row) + "\n" for row in changed))
            replay = subprocess.run([*command, str(input_file), "--ledger", str(ledger)], capture_output=True, text=True)
            assert replay.returncode != 0 and error in replay.stderr, replay.stderr
    print("Checked ledger decisions and three provenance counterexamples")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
