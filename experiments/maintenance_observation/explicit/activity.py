"""Time the owner's activity separately from worker runtime. No execution authority."""
import argparse
import fcntl
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
from time import monotonic_ns, time_ns

ROOT = Path(__file__).resolve().parents[3]
LANES = ("entry", "ordinary", "handoff")
PHASES = ("request", "setup", "operation", "intervention", "recovery", "upkeep",
          "verification", "waiting")
MODES = ("operator", "automatic", "unknown")
FINAL = ("attested", "incomplete")


def require(value, message):
    if not value:
        raise ValueError(message)


def line(row):
    return (json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n").encode()


def stamp(rows, phase, mode):
    return dict(phase=phase, mode=mode, wall_ns=time_ns(), monotonic_ns=monotonic_ns(),
                previous=sha256(line(rows[-1])).hexdigest() if rows else None)


def summarize(rows):
    """No silent zero, backfill or inferred human activity from a process clock."""
    require(len(rows) >= 2, "no start")
    meta = rows[0]
    require(set(meta) == {"lane", "event_sha256", "version"} and meta["version"] == "M5-activity-1"
            and meta["lane"] in LANES and re.fullmatch("[0-9a-f]{64}", meta["event_sha256"]),
            "invalid session")
    lane = meta["lane"]
    require(rows[1]["phase"] == ("request" if lane == "entry" else "setup"), "wrong opening")
    totals = {mode: {} for mode in MODES}
    interventions = 0
    human = []
    drift = 0
    for i in range(1, len(rows)):
        r, previous = rows[i], rows[i-1]
        require(set(r) == {"phase", "mode", "wall_ns", "monotonic_ns", "previous"}
                and r["previous"] == sha256(line(previous)).hexdigest(), "broken event chain")
        require(all(type(r[k]) is int and r[k] > 0 for k in ("wall_ns", "monotonic_ns")), "clock")
        if r["phase"] == "end":
            require(i == len(rows)-1 and r["mode"] in FINAL, "invalid end")
        else:
            require(r["phase"] in PHASES and r["mode"] in MODES, "unrecognized interval")
            require((r["phase"] == "request") == (lane == "entry"), "entry charged twice")
            require(r["phase"] != "waiting" or r["mode"] != "operator", "record active work separately")
        if i == 1:
            continue
        duration = r["monotonic_ns"] - previous["monotonic_ns"]
        require(duration > 0 and r["wall_ns"] >= previous["wall_ns"], "clock reversed")
        drift = max(drift, abs(r["wall_ns"] - rows[1]["wall_ns"]
                               - (r["monotonic_ns"] - rows[1]["monotonic_ns"])))
        category = totals[previous["mode"]]
        phase = previous["phase"]
        category[phase] = category.get(phase, 0) + duration
        if previous["mode"] == "operator":
            human.append([previous["monotonic_ns"], r["monotonic_ns"]])
            if phase == "intervention":
                interventions += 1
    closed = rows[-1]["phase"] == "end"
    complete = closed and rows[-1]["mode"] == "attested" and not totals["unknown"]
    return dict(**meta, operator_intervals=human, closed=closed, coverage_complete=complete, completed_intervals_ns=totals,
                active_ns=sum(totals["operator"].values()) if complete else None,
                operator_intervention_count=interventions if complete else None,
                max_clock_difference_ns=drift, receipt_sha256=sha256(line(rows[-1])).hexdigest())


def record(path, action, *values):
    path = Path(path)
    require(not path.resolve().is_relative_to(ROOT), "use a private folder outside the checkout")
    parent = path.parent.stat()
    require(parent.st_uid == os.getuid() and not parent.st_mode & 0o077, "private directory required")
    flags = os.O_NOFOLLOW | os.O_NONBLOCK
    if action == "begin":
        lane, event, mode = values
        require(lane in LANES and mode in MODES and re.fullmatch("[0-9a-f]{64}", event),
                "expected a lane, SHA-256 event digest and mode")
        flags |= os.O_RDWR | os.O_CREAT | os.O_EXCL
    else:
        flags |= os.O_RDONLY if action == "report" else os.O_RDWR | os.O_APPEND
    with os.fdopen(os.open(path, flags, 0o600), "rb" if action == "report" else "r+b") as f:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        info = os.fstat(f.fileno())
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_uid == os.getuid()
                and not info.st_mode & 0o077, "unsafe log")
        raw = f.read()
        rows = [json.loads(b) for b in raw.splitlines()]
        require(raw == b"".join(map(line, rows)), "truncated or noncanonical log")
        old = len(rows)
        if action == "begin":
            rows.append(dict(lane=lane, event_sha256=event, version="M5-activity-1"))
            rows.append(stamp(rows, "request" if lane == "entry" else "setup", mode))
        else:
            result = summarize(rows)
            if action == "report":
                return result
            require(not result["closed"] and action in ("mark", "end"), "closed or invalid operation")
            rows.append(stamp(rows, *values) if action == "mark" else stamp(rows, "end", values[0]))
        result = summarize(rows)
        f.write(b"".join(map(line, rows[old:])))
        f.flush()
        os.fsync(f.fileno())
        return result


def pair(paths):
    """Count shared entry once for the study and show its full burden per standalone option."""
    reports = [record(path, "report") for path in paths]
    require([r["lane"] for r in reports] == list(LANES)
            and len({r["event_sha256"] for r in reports}) == 1, "unmatched request or method")
    entry, ordinary, handoff = reports
    human = sorted(span for r in reports for span in r["operator_intervals"])
    require(all(x[1] <= y[0] for x, y in zip(human, human[1:])), "single-owner intervals overlap")
    active = [r["active_ns"] for r in reports]
    valid = all(r["coverage_complete"] for r in reports)
    return dict(receipts=reports, study_active_minutes=sum(active) / 60e9 if valid else None,
                standalone_active_minutes={
                    r["lane"]: (entry["active_ns"] + r["active_ns"]) / 60e9
                    if entry["coverage_complete"] and r["coverage_complete"] else None
                    for r in (ordinary, handoff)},
                no_extra_operator_time=active[2] <= active[1] if valid else None)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for verb, fields in (("begin", (("lane", LANES), ("digest", None), ("mode", MODES))),
                         ("mark", (("phase", PHASES), ("mode", MODES))),
                         ("end", (("coverage", FINAL),)), ("report", ())):
        cmd = commands.add_parser(verb)
        cmd.add_argument("path")
        for name, choices in fields:
            cmd.add_argument(name, choices=choices)
    commands.add_parser("pair").add_argument("paths", nargs=3, metavar="LOG")
    args = vars(parser.parse_args())
    action = args.pop("action")
    try:
        if action == "pair":
            result = pair(args["paths"])
        else:
            path = args.pop("path")
            result = record(path, action, *args.values())
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))
