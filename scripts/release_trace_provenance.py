"""CLI extension projected into the self-contained public trace analyzer."""

import hashlib


def read_ledger(data, rows):
    """Reconstruct expected outcomes from separate scheduler and commit exports."""
    sources = data["sources"]
    if any(not isinstance(sources[key], str) or not sources[key].strip()
           for key in ("schedule", "commits")):
        raise ValueError("name the scheduler and commit history sources")
    recorded = {}
    for item in data["bursts"]:
        key = (item["pair"], item["arm"])
        if key in recorded:
            raise ValueError(f"duplicate ledger burst {key}")
        recorded[key] = item
    keys = {(row["pair"], row["arm"]) for row in rows}
    if keys != recorded.keys():
        raise ValueError("trace and ledger burst/arm coverage differs")

    checked = []
    for row in rows:
        key = (row["pair"], row["arm"])
        entry = recorded[key]
        if any(row[field] != entry[field] for field in ("stratum", "lineage")):
            raise ValueError(f"ledger stratum or lineage mismatch for {key}")
        schedule = entry["scheduled_ns"]
        if set(schedule) != {call["id"] for call in row["calls"]}:
            raise ValueError(f"caller coverage differs from schedule for {key}")
        timeline = entry["commit_timeline"]
        if not timeline:
            raise ValueError(f"missing commit history for {key}")
        last = -1
        for when, digest in timeline:
            nonnegative(when, "commit time", integer=True)
            if when <= last:
                raise ValueError(f"commit times must increase for {key}")
            if not isinstance(digest, str) or len(digest) != 64 or any(
                letter not in "0123456789abcdef" for letter in digest
            ):
                raise ValueError(f"invalid commit digest for {key}")
            last = when
        calls = []
        decisions = entry["decision_window_ns"]
        if len(decisions) != 2:
            raise ValueError(f"expected two ledger decision window endpoints for {key}")
        start, end = (nonnegative(value, "decision window", integer=True) for value in decisions)
        if start > end:
            raise ValueError(f"reversed ledger decision window for {key}")
        for call in row["calls"]:
            due = nonnegative(schedule[call["id"]], "scheduled time", integer=True)
            decision = nonnegative(call["decision_ns"], "decision time", integer=True)
            if not start <= due <= decision <= end:
                raise ValueError(f"attempt outside the captured decision window for {key}/{call['id']}")
            expected = next((digest for when, digest in reversed(timeline) if when <= decision), None)
            if expected is None:
                raise ValueError(f"no prior commit for {key}/{call['id']}")
            if call.get("expected_digest", expected) != expected:
                raise ValueError(f"expected digest disagrees with commit history for {key}/{call['id']}")
            elapsed = (decision - due) / 1_000_000
            if "decision_ms" in call and abs(nonnegative(call["decision_ms"], "decision_ms") - elapsed) > 0.000001:
                raise ValueError(f"elapsed time disagrees with scheduled arrival for {key}/{call['id']}")
            calls.append(dict(call, expected_digest=expected, decision_ms=elapsed))
        checked.append(dict(row, calls=calls))
    return checked


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("trace", type=Path)
    parser.add_argument("--ledger", type=Path, help="separate scheduler roster and commit history JSON")
    parser.add_argument("--latency-margin-ms", type=float, default=3,
                        help="prespecified maximum increase in p95 (default: 3)")
    args = parser.parse_args()
    try:
        trace_bytes = args.trace.read_bytes()
        rows = [json.loads(line) for line in trace_bytes.splitlines() if line.strip()]
        margin = nonnegative(args.latency_margin_ms, "latency margin")
        provenance = {"basis": "trace_only", "sha256": hashlib.sha256(trace_bytes).hexdigest()}
        if args.ledger:
            ledger_bytes = args.ledger.read_bytes()
            ledger = json.loads(ledger_bytes)
            rows = read_ledger(ledger, rows)
            provenance.update(basis="ledger_checked", ledger_sha256=hashlib.sha256(ledger_bytes).hexdigest(),
                              ledger_sources=ledger["sources"])
        result = compare(rows, margin)
        if not args.ledger:
            for stratum in result["strata"].values():
                stratum.update(descriptive_decision=stratum["decision"], decision="unresolved")
        result["provenance"] = provenance
        print(json.dumps(result, indent=2, allow_nan=False))
    except (OSError, KeyError, TypeError, ValueError, OverflowError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
