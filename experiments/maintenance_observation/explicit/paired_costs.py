"""Read-only accounting for the two isolated copies, without reading the book or handoff."""
import json
from pathlib import Path
import sys

if __package__:
    from .activity import summarize
else:
    from activity import summarize


def difference(first, last):
    if (first["pid"] != last["pid"] or last["cpu"] < first["cpu"]
            or any(a > b for a, b in zip(first["clock"], last["clock"]))):
        raise ValueError("unmatched or reversed resource readings")
    return last["cpu"] - first["cpu"]


def phases(first, final):
    """Intervals inside an invocation are components, never additional elapsed cost."""
    records = [first, final] if first["exit"] == 74 else [first]
    if len(records) == 1 and first != final:
        raise ValueError("unexplained restart")
    totals = {}
    previous = 0
    for record in records:
        if not previous <= record["started"] <= record["monotonic"]:
            raise ValueError("worker order")
        previous = record["started"]
        for stamp in record["timings"]:
            if not previous <= stamp["start"] <= stamp["end"] <= record["monotonic"]:
                raise ValueError("invalid component interval")
            previous = stamp["end"]
            key = stamp["phase"]
            totals[key] = totals.get(key, 0) + stamp["end"] - stamp["start"]
        previous = record["monotonic"]
    return totals


def read(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 131072:
        raise ValueError("missing or unsafe receipt " + path.name)
    return path.read_bytes()


def lane(root, event):
    def get(name):
        return json.loads(read(root / name))
    setup, first, decision, accounting, verdict = map(get, ("setup", "first", "decision", "accounting", "score"))
    monitor = verdict["initial"]["pid"]
    supervisor = setup["before"]["pid"]
    active = decision["before"]["pid"]
    if monitor in (supervisor, active):
        raise ValueError("observer accounting not isolated")
    if supervisor != active:
        # Only the first setup finished before moving both directories.
        # Authenticate the split. No CPU subtraction crosses a process.
        old = json.loads(read(root.parent / "continuation"))["time"]
        new = json.loads(read(root.parent / "placement"))["time"]
        if (root.name != "ordinary" or supervisor != old["pid"] or active != new["pid"]
                or not all(old["clock"][i] <= setup["before"]["clock"][i] <= setup["after"]["clock"][i]
                           <= new["clock"][i] <= decision["before"]["clock"][i] for i in (0, 1))):
            raise ValueError("unbound setup interruption")
    meter = summarize([json.loads(line) for line in read(root / "meter").splitlines()])
    if not meter["closed"] or meter["lane"] != root.name or meter["event_sha256"] != event:
        raise ValueError("wrong activity record")
    cpu = dict(setup=difference(setup["before"], setup["after"]),
               active=difference(decision["before"], accounting["finish"]),
               observation=difference(verdict["initial"], verdict["finish"]))
    samples = {}
    for t in (1, 2, 3, 4):
        path = root / f"probe-{t}"
        if not path.exists():
            samples[t] = None
            continue
        sample = get(path.name)
        if (sample["probe"] != t or sample["before"]["pid"] != monitor
                or sample["after"]["pid"] != monitor):
            raise ValueError("mismatched observation")
        samples[t] = sample.get("storage_bytes")
    final = decision["final"]
    elapsed = verdict["finish"]["clock"][0] - setup["before"]["clock"][0]
    if elapsed <= 0:
        raise ValueError("elapsed order")
    return monitor, dict(
        setup_process_changed=supervisor != active,
        elapsed_from_setup_through_score_s=elapsed, cpu_by_phase_s=cpu,
        measured_cpu_subtotal_s=sum(cpu.values()), worker_intervals_ns=phases(first, final),
        tool_calls=final["tools"], model_generation_calls=0, model_input_and_output_tokens=0,
        pending_bytes=accounting["pending_bytes"], setup_bytes=setup["bytes"],
        post_decision_bytes=accounting["bytes"], sampled_bytes=samples,
        completed_intervals_ns=meter["completed_intervals_ns"],
        operator_intervention_count=meter["operator_intervention_count"],
        operator_active_minutes=None if meter["active_ns"] is None else meter["active_ns"] / 60e9,
        cpu_seconds=None, peak_memory_bytes=None, storage_byte_seconds=None, network_bytes=None,
        service_unavailable_seconds=None, rehearsal_and_development_hours=None)


def report(folder):
    expected = Path(__file__).resolve().parents[4] / "AI_book-research-intake" / "2026-12-19-deployed-record-preservation"
    if folder.resolve() != expected or folder.is_symlink():
        raise ValueError("expected the admitted development folder")
    pair = folder / "pair"
    if pair.is_symlink() or not (pair / "end").is_file() or any((pair / n).is_symlink() for n in ("ordinary", "handoff")):
        raise ValueError("incomplete pair")
    entry = summarize([json.loads(line) for line in read(folder / "entry").splitlines()])
    result = {}
    schedulers = set()
    for name in ("ordinary", "handoff"):
        pid, result[name] = lane(pair / name, entry["event_sha256"])
        schedulers.add(pid)
    if len(schedulers) != 2:
        raise ValueError("overlapping monitor counters")
    return dict(entry_intervals_ns=entry["completed_intervals_ns"],
                entry_complete=entry["coverage_complete"], members=result,
                total_cost_comparison="unresolved")


if __name__ == "__main__":
    print(json.dumps(report(Path(sys.argv[1])), indent=2))
