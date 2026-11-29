"""Check recorded outcomes and HTTP charges, then rederive the decision table."""

import itertools
import json
from pathlib import Path

from analyze import ARMS, compare

HERE = Path(__file__).resolve().parent


def audit():
    rows = [json.loads(line) for line in (HERE / "observations.jsonl").read_text().splitlines()]
    expected = set(itertools.product(
        (f"crossover-release-{index:02d}" for index in range(1, 9)),
        ("-".join(cell) for cell in itertools.product(
            ("02", "08", "16"), ("shared", "isolated"), ("simultaneous", "spread"), ("stable", "update")
        )),
        ARMS,
    ))
    actual = {(row["lineage"], row["stratum"], row["arm"]) for row in rows}
    if len(rows) != len(expected) or actual != expected:
        raise ValueError("recorded arms do not cover the frozen design")

    for row in rows:
        spans = row["direct_or_outer_http"] + row["gateway_upstream_http"]
        if (row["requests"], row["http_bytes"]) != (len(spans), sum(span["bytes"] for span in spans)):
            raise ValueError(f"HTTP charges disagree in {row['pair']}/{row['arm']}")
        if len(row["calls"]) != int(row["stratum"][:2]):
            raise ValueError(f"attempts missing in {row['pair']}/{row['arm']}")
        for call in row["calls"]:
            expected_digest = next(
                digest for when, digest in reversed(row["commit_timeline"]) if when <= call["decision_ns"]
            )
            if call["expected_digest"] != expected_digest:
                raise ValueError(f"commit digest mismatch in {row['pair']}/{call['id']}")
            if call["observed_digest"] is not None and not 0 <= call["decision_ns"] - call["sample_ns"] <= 35_000_000:
                raise ValueError(f"expired sample accepted in {row['pair']}/{call['id']}")
            if call["decision_ms"] != (call["decision_ns"] - call["due_ns"]) / 1e6:
                raise ValueError(f"elapsed time mismatch in {row['pair']}/{call['id']}")
    analysis = compare(rows)
    if analysis != json.loads((HERE / "analysis.json").read_text()):
        raise ValueError("saved decision table differs from the verified replay")
    print(json.dumps(analysis, indent=2))


if __name__ == "__main__":
    audit()
