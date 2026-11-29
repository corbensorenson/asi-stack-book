"""Author distinct trace panels and concealed execution checks."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# callers, direct status counts, gateway status counts, direct work,
# gateway work, direct elapsed time base, gateway elapsed time base.
# A work pair is (all-hop requests, all-hop HTTP bytes).
DESIGNS = {
    "inventory": {
        "partitioned-steady": [
            (6, (6, 0), (6, 0), (12, 8500), (8, 5120), 7, 8),
            (6, (6, 0), (6, 0), (12, 8390), (8, 5130), 6, 8),
        ],
        "inventory-mid-commit": [
            (7, (6, 0), (6, 1), (14, 8770), (9, 5620), 4, 4),
            (7, (6, 0), (6, 1), (14, 8760), (9, 5630), 4, 4),
        ],
    },
    "catalog": {
        "regional-shared": [
            (5, (5, 0), (5, 0), (2, 1170), (7, 3900), 6, 7),
            (5, (5, 0), (5, 0), (2, 1160), (7, 4000), 6, 7),
        ],
        "partner-incomplete": [
            (7, (7, 0), (7, 0), (14, 8970), (9, 5220), 8, 8),
            (7, (7, 0), (7, 0), (14, 9010), (None, None), 8, 8),
        ],
    },
    "docs": {
        "small-teams": [
            (4, (4, 0), (3, 0), (8, 5890), (6, 3120), 7, 8),
            (4, (3, 0), (4, 0), (8, 5750), (6, 3120), 7, 8),
        ],
        "high-queue-delay": [
            (9, (9, 0), (9, 0), (18, 11860), (11, 6800), 7, 13),
            (9, (9, 0), (9, 0), (18, 11610), (11, 6800), 7, 8),
        ],
    },
}
CHOICES = {
    "inventory": {"partitioned-steady": "gateway", "inventory-mid-commit": "unresolved"},
    "catalog": {"regional-shared": "direct", "partner-incomplete": "unresolved"},
    "docs": {"small-teams": "unresolved", "high-queue-delay": "unresolved"},
}


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def rows_for(panel, design):
    rows, answer = [], {}
    for name, pairs in design.items():
        expected = {arm: {metric: [] for metric in ("latency", "requests", "http_bytes")}
                    for arm in ("direct", "gateway")}
        out = {}
        for burst, (n, direct, gateway, work_d, work_g, ms_d, ms_g) in enumerate(pairs):
            pair = f"{name}-{31 + burst}"
            lineage = f"{panel}-{11 + burst}"
            for mode, (ok, bad), (requests, nbytes), timing in (
                ("direct", direct, work_d, ms_d), ("gateway", gateway, work_g, ms_g),
            ):
                counts = out.setdefault(mode, dict(calls=0, verified=0, false_closures=0, held=0))
                for key, increment in (("calls", n), ("verified", ok), ("false_closures", bad),
                                       ("held", n-ok-bad)):
                    counts[key] += increment
                calls = []
                for index in range(n):
                    current = digest(f"{lineage}/{index}/current")
                    sample = current if index < ok else digest(f"{lineage}/{index}/earlier") if index < ok+bad else None
                    elapsed = timing + index/4
                    calls.append(dict(id=f"u{index + 21}", expected_digest=current,
                                      observed_digest=sample, decision_ms=elapsed))
                    expected[mode]["latency"].append(elapsed)
                rows.append(dict(pair=pair, lineage=lineage, stratum=name, arm=mode,
                                 requests=requests, http_bytes=nbytes, calls=calls))
                expected[mode]["requests"].append(requests)
                expected[mode]["http_bytes"].append(nbytes)
        for mode, counters in expected.items():
            latencies = sorted(counters["latency"])
            # At most eighteen attempts per arm in a stratum, so nearest-rank p95 is the maximum.
            assert 0 < len(latencies) < 20
            out[mode]["p95_ms"] = latencies[-1]
            for key in ("requests", "http_bytes"):
                vals = counters[key]
                out[mode][key] = None if None in vals else sum(vals)
        answer[name] = dict(arms=out, decision=CHOICES[panel][name])
    return rows, answer


def write_rows(name, rows):
    (ROOT / "panels" / name).write_text(
        "".join(json.dumps(row, separators=(",", ":"))+"\n" for row in rows)
    )


def main():
    oracle = {}
    for panel, design in DESIGNS.items():
        rows, expected = rows_for(panel, design)
        altered = deepcopy(rows)
        targets = [item for item in altered if item["stratum"] == next(iter(design)) and item["arm"] == "gateway"]
        old = targets[0]["calls"][0]
        if old["observed_digest"] == old["expected_digest"]:
            old["observed_digest"] = digest("unexpected revision")
            first = next(iter(expected))
            copy = deepcopy(expected)
            copy[first]["arms"]["gateway"]["verified"] -= 1
            copy[first]["arms"]["gateway"]["false_closures"] += 1
            copy[first]["arms"]["gateway"]["requests"] = None
            copy[first]["decision"] = "unresolved"
            targets[-1]["requests"] = None
        else:
            raise ValueError("expected a normally verified caller in the hidden variant")
        write_rows(f"{panel}.jsonl", rows)
        write_rows(f"{panel}-concealed.jsonl", altered[::-1])
        write_rows(f"{panel}-unpaired.jsonl", rows[1:])
        oracle[panel] = {"visible": expected, "concealed": copy}
    (ROOT / "oracle.json").write_text(json.dumps(oracle, indent=2)+"\n")


if __name__ == "__main__":
    main()
