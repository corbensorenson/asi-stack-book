"""Recompute placement over margins and omitted lineages from frozen observations."""

from collections import Counter
import json

OBSERVATIONS = "experiments/matched_publication_boundary/crossover/observations.jsonl"
MARGINS = (0, 1, 2, 3, 5)


def analyze(rows, original, compare):
    original_margin = original["latency_margin_ms"]
    original_strata = original["strata"]
    if compare(rows, original_margin) != original:
        raise ValueError("Sensitivity inputs differ from the frozen estimate")
    lineages = sorted({row["lineage"] for row in rows})
    omitted = {}
    for lineage in lineages:
        subset = [row for row in rows if row["lineage"] != lineage]
        omitted[lineage] = compare(subset, original_margin)["strata"]
    # This upper bound removes the latency gate while keeping closure and work gates.
    other_gates = compare(rows, max(v["p95_ms"] for s in original_strata.values() for v in s["arms"].values()))
    strata = {}
    for name, record in original_strata.items():
        delta = record["arms"]["gateway"]["p95_ms"] - record["arms"]["direct"]["p95_ms"]
        eligible = other_gates["strata"][name]["decision"]
        threshold = None if eligible == "unresolved" else round(max(0, delta if eligible == "gateway" else -delta), 6)
        strata[name] = {
            "original": record["decision"],
            "gateway_minus_direct_p95_ms": round(delta, 6),
            "eligible_without_latency": eligible,
            "minimum_margin_ms": threshold,
            "changed_after_omission": {lineage: estimates[name]["decision"] for lineage, estimates in omitted.items()
                                      if estimates[name]["decision"] != record["decision"]},
        }
    margin_counts = {}
    for margin in MARGINS:
        counts = Counter(s["decision"] for s in compare(rows, margin)["strata"].values())
        margin_counts[margin] = {choice: counts[choice] for choice in ("direct", "gateway", "unresolved")}
    return {
        "original_margin_ms": original_margin,
        "margin_counts": margin_counts,
        "strata": strata,
    }


def replay(read, original, analyzer):
    execution = {"__name__": "release_trace_sensitivity"}
    exec(compile(analyzer, "release-trace.py", "exec"), execution)
    return analyze([json.loads(line) for line in read(OBSERVATIONS).splitlines()], original, execution["compare"])
