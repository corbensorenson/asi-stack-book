"""Time complete E11 replays. Never overwrite the original run or a saved timing."""
from collections import Counter
import json
from pathlib import Path
import platform
import resource
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns

import run as e
from checker import decision, reference, require, scores
from learner import fit, predict

ORIGINAL = "cf061d49513cb7a7777f9a74a688c4f5165b0996739eef7ee6e0119bc2375654"
ORDER = [(route, fault) for fault in (False, True)
         for route in ("refit", "memory", "memory", "refit")]


class Refit:
    """Private single-reader deployment. A version is active only after install."""
    def __init__(self, folder, fixed, approved, checked):
        self.cache = Path(folder) / "index.json"
        self.fixed = fixed
        self.expected = e.digest(approved)
        self.checked = e.digest(e.encode(checked))
        self.active = None
        self.closed = False

    def install(self, raw, evaluation):
        require(self.active is None and not self.closed, "version retired or active")
        require(e.digest(raw) == self.expected and
                e.digest(e.encode(evaluation)) == self.checked, "version mismatch")
        require(decision(evaluation["refit"], e.QUALIFY)["passed"] and
                not decision(evaluation["rare"], e.QUALIFY)["passed"], "unqualified")
        self.cache.write_bytes(raw)
        require(self.cache.read_bytes() == raw, "install failure")
        self.active = self.expected
        return self.active

    def serve(self, number, q, handle=None):
        if handle is None:
            return predict(self.fixed, q)
        require(number in e.USE and self.active == handle and not self.closed, "no authority")
        raw = self.cache.read_bytes()
        require(e.digest(raw) == self.expected, "stale dependency")
        return predict(json.loads(raw), q)

    def retire(self):
        self.closed = True
        self.active = None
        self.cache.unlink()
        require(not list(self.cache.parent.iterdir()), "residual files")


def recover(service, handle, q, backup, approved):
    # The injected edit preserves size. Reusing the pre-edit approval must fail.
    old = service.cache.read_bytes()
    require(e.digest(old) == approved, "bad starting index")
    service.cache.write_bytes(b"!" + old[1:])
    start = perf_counter_ns()
    try:
        service.serve(24, q, handle)
    except ValueError as exc:
        require(str(exc) == "stale dependency", "unexpected refusal")
    else:
        raise ValueError("stale answer")
    require(e.digest(backup) == approved, "bad backup")
    service.cache.write_bytes(backup)
    require(service.cache.read_bytes() == old, "failed repair")
    reply = service.serve(24, q, handle)
    return reply, perf_counter_ns() - start


def verify_inputs():
    raw = (e.HERE / "result.json").read_bytes()
    require(e.digest(raw) == ORIGINAL, "E11 record mismatch")
    prior = json.loads(raw)
    for name, digest in prior["files"].items():
        require(e.digest((e.HERE / name).read_bytes()) == digest, "E11 source drift")
    return prior


def preflight():
    verify_inputs()
    e.controls()
    e.preflight()
    example = [["the", "boat"]]
    table = fit(example, 1)
    item = dict(memory=example, refit=table)
    raw = e.encode(table)
    audit = e.evaluate({17: example}, dict(fixed={}, memory=table, refit=table, rare=table),
                       dict(fixed=[], memory=example, refit=example, rare=example),
                       dict(fixed=1, memory=1, refit=1, rare=1))
    require(audit["memory"][17]["gained"] == 1, "qualification pipeline")
    good = scores(["boat"], ["boot"], ["boat"])
    bad = scores(["boat"], ["boat"], ["boot"])
    gate = {k: dict.fromkeys(e.QUALIFY, good if k != "rare" else bad)
            for k in ("memory", "refit", "rare")}
    for route in ("refit", "memory"):
        with TemporaryDirectory() as name:
            service = (Refit(name, {}, raw, gate) if route == "refit" else
                       e.Service(name, [], dict(fixed=1, memory=1), item, gate))
            proposal = raw if route == "refit" else item
            with e.refusal():
                service.install(proposal, {**gate, "rare": gate["refit"]})
            with e.refusal():
                service.install(raw + b" " if route == "refit" else {}, gate)
            handle = service.install(proposal, gate)
            q = [("the", "bo")]
            with e.refusal():
                service.serve(21, q, handle)
            require(recover(service, handle, q, raw, e.digest(raw))[0] == ["boat"], "failed retry")
            service.retire()
            with e.refusal():
                service.serve(24, q, handle)
            require(service.serve(24, q) == [None], "fallback failure")


def one(route, fault):
    calls = Counter()
    def count(event, args):
        if event == "subprocess.Popen":
            calls["git" if args[0] == "git" else "other"] += 1
    sys.addaudithook(count)
    t = perf_counter_ns()
    phases = {}
    def mark(name):
        nonlocal t
        now = perf_counter_ns()
        phases[name] = now - t
        t = now

    prior = verify_inputs()
    units = list(e.corpus())
    base = sum(units[:4], [])
    experience = sum(units[4:12], [])
    pooled = base + experience
    mark("load")
    settings = {}
    for key, data in (("fixed", base), ("refit", pooled), ("rare", pooled)):
        threshold, values = e.tune(data, units[12:16], key == "rare")
        require([threshold, {str(k): v for k, v in values.items()}] == prior["tuning"][key],
                "search mismatch")
        settings[key] = threshold
    settings["memory"] = settings["refit"]
    mark("tune")
    candidate = e.propose(base, experience, settings["refit"])
    require(e.digest(e.encode(candidate)) == prior["proposal"], "changed proposal")
    fixed = fit(base, settings["fixed"])
    backup = e.encode(candidate["refit"])
    approved = prior["grant"]["child"]
    require(e.digest(backup) == approved, "refit does not match original")
    models = dict(fixed=fixed, refit=candidate["refit"], rare=fit(pooled, settings["rare"], True))
    mark("fit")
    models["memory"] = fit(base + candidate["memory"], settings["memory"])
    require(models["memory"] == models["refit"], "memory differed")
    gate = e.evaluate({i: units[i-1] for i in e.QUALIFY}, models,
                      dict(fixed=base, refit=pooled, rare=pooled, memory=pooled), settings)
    for key, rows in gate.items():
        require(e.encode(rows) == e.encode(prior["qualification"][key]), "qualification drift")
    require(not decision(gate["rare"], e.QUALIFY)["passed"], "bad proposal passed")
    mark("qualify")
    outputs, times, maintenance = {}, [], []
    with TemporaryDirectory() as name:
        folder = Path(name)
        if route == "memory":
            service = e.Service(name, base, settings, candidate, gate)
            handle = service.install(candidate, gate)
        else:
            service = Refit(name, fixed, backup, gate)
            handle = service.install(backup, gate)
        installed = sum(f.stat().st_size for f in folder.iterdir())
        expected = prior["installed_bytes"] if route == "memory" else len(backup)
        require(installed == expected and e.digest(service.cache.read_bytes()) == approved,
                "published state mismatch")
        with e.refusal():
            service.serve(21, [], handle)
        mark("install")
        start = t
        for i in e.USE:
            q = e.queries(units[i-1])
            before = perf_counter_ns()
            if fault and i == 24:
                outputs[i], ns = recover(service, handle, q, backup, approved)
                maintenance.append(ns)
            else:
                outputs[i] = service.serve(i, q, handle)
            times.append(perf_counter_ns() - before)
        mark("serve")
        rows = {}
        for i in e.USE:
            batch = units[i-1]
            q = e.queries(batch)
            require(outputs[i] == reference(pooled, q, settings["refit"]), "bad prediction")
            rows[i] = scores([w for _, w in batch], reference(base, q, settings["fixed"]), outputs[i])
            require(rows[i] == prior["use"][route][str(i)], "use mismatch")
        require(decision(rows, e.USE)["passed"], "quality floor missed")
        mark("observe")
        live_ns = t - start
        service.retire()
        with e.refusal():
            service.serve(22, e.queries(units[21]), handle)
        require(not list(folder.iterdir()), "unretired dependency")
        mark("retire")
        for i in e.USE:
            q = e.queries(units[i-1])
            require(service.serve(i, q) == reference(base, q, settings["fixed"]), "fallback drift")
    mark("fallback")
    here = resource.getrusage(resource.RUSAGE_SELF)
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    require(calls == {"git": 28, "other": 1}, "tool count drift")
    return dict(route=route, fault=fault, phases_ns=phases, batch_ns=times, recovery_ns=maintenance,
                calls=calls, cpu_s=sum(r.ru_utime+r.ru_stime for r in (here, children)),
                max_rss_bytes=max(here.ru_maxrss, children.ru_maxrss)*(1 if sys.platform=="darwin" else 1024),
                bytes_installed=installed, live_byte_seconds=installed*live_ns/1e9,
                requests=sum(x["total"] for x in rows.values()),
                accepted=sum(x["correct"] for x in rows.values()),
                silent=sum(x["silent"] for x in rows.values()), outputs=e.digest(e.encode(outputs)))


def measure():
    preflight()
    print(json.dumps(dict(series=2, platform=platform.system(), arch=platform.machine(),
                          python=platform.python_version(), original=ORIGINAL,
                          code=e.digest(Path(__file__).read_bytes()),
                          design=e.digest((e.HERE/"lifecycle.md").read_bytes()))), flush=True)
    first = None
    for route, fault in ORDER:
        start = perf_counter_ns()
        raw = subprocess.check_output([sys.executable, "-S", "-B", Path(__file__).resolve(),
                                       route, str(int(fault))], timeout=90)
        elapsed = perf_counter_ns() - start
        row = json.loads(raw)
        require((row["route"], row["fault"]) == (route, fault), "pair mismatch")
        require(row["outputs"] == (first or row["outputs"]), "different service outputs")
        first = row["outputs"]
        print(json.dumps(dict(wall_ns=elapsed, **row)), flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        preflight()
        print("Preflight passed for both service implementations")
    elif sys.argv[1:] == ["--measure"]:
        measure()
    elif len(sys.argv) == 3 and sys.argv[1] in ("refit", "memory") and sys.argv[2] in ("0", "1"):
        print(json.dumps(one(sys.argv[1], sys.argv[2] == "1")))
    else:
        raise SystemExit("use --check or --measure")
