"""Freeze new cases with the prior independent fixture generator."""

from copy import deepcopy
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location(
    "prior_fixtures", ROOT.parent / "downstream-release-2026-11-29" / "freeze_inputs.py"
)
FIXTURES = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(FIXTURES)
FIXTURES.ROOT = ROOT

# For each matched burst: callers, verified/false in each route,
# request/byte totals in each route, and base elapsed times.
DESIGNS = {
    "packages": {
        "regional-isolated": [
            (7, (7, 0), (7, 0), (14, 10920), (9, 5840), 11, 10),
            (8, (7, 0), (8, 0), (16, 12940), (10, 7230), 11, 13),
        ],
        "rollback-window": [
            (5, (4, 0), (4, 1), (10, 8320), (7, 4510), 5, 5),
            (6, (5, 1), (5, 0), (12, 9200), (8, 4875), 5, 6),
        ],
    },
    "maps": {
        "downtown-coalesced": [
            (7, (7, 0), (7, 0), (2, 2390), (9, 18850), 5, 7),
            (7, (7, 0), (7, 0), (2, 2210), (9, 18200), 5, 7),
        ],
        "mountain-byte-gap": [
            (6, (6, 0), (6, 0), (12, 12975), (8, 8040), 9, 8),
            (8, (8, 0), (8, 0), (16, 14780), (10, None), 10, 8),
        ],
    },
    "datasets": {
        "paired-shards": [
            (7, (7, 0), (6, 0), (14, 7680), (9, 5870), 6, 8),
            (8, (6, 0), (7, 0), (16, 9110), (10, 7025), 6, 8),
        ],
        "batch-wait": [
            (8, (8, 0), (8, 0), (16, 8390), (10, 7230), 8, 13),
            (9, (9, 0), (9, 0), (18, 9750), (11, 7140), 9, 10),
        ],
    },
}
FIXTURES.CHOICES = {
    "packages": {"regional-isolated": "gateway", "rollback-window": "unresolved"},
    "maps": {"downtown-coalesced": "direct", "mountain-byte-gap": "unresolved"},
    "datasets": {"paired-shards": "unresolved", "batch-wait": "unresolved"},
}


def main():
    oracle = {}
    for panel, design in DESIGNS.items():
        rows, expected = FIXTURES.rows_for(panel, design)
        first = next(iter(design))
        hidden = deepcopy(rows)
        stronger = [row for row in hidden if row["stratum"] == first and row["arm"] == "gateway"]
        # Lose the original sample at the caller and hide just one transport counter.
        held = stronger[-1]["calls"][0]
        assert held["observed_digest"] == held["expected_digest"]
        held["observed_digest"] = None
        stronger[0]["http_bytes"] = None
        gold = deepcopy(expected)
        gateway = gold[first]["arms"]["gateway"]
        gateway["verified"] -= 1
        gateway["held"] += 1
        gateway["http_bytes"] = None
        gold[first]["decision"] = "unresolved"
        FIXTURES.write_rows(f"{panel}.jsonl", rows)
        FIXTURES.write_rows(f"{panel}-concealed.jsonl", hidden[1:] + hidden[:1])
        # Both arms remain present. One omits a required caller.
        invalid = deepcopy(rows)
        invalid[0]["calls"].pop()
        FIXTURES.write_rows(f"{panel}-unpaired.jsonl", invalid)
        oracle[panel] = {"visible": expected, "concealed": gold}
    (ROOT / "oracle.json").write_text(json.dumps(oracle, indent=2)+"\n")


if __name__ == "__main__":
    main()
