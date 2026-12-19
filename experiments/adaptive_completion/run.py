"""Replay a bounded adaptive commit against Git blobs. Python 3.12, no packages."""
from contextlib import contextmanager
from hashlib import sha256
import json
from pathlib import Path
import re
from statistics import mean
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

from checker import decision, reference, require, scores
from learner import fit, predict

HERE = Path(__file__).resolve().parent
COMMIT = "77cf530f8aa80a93157ff55e20dd8213e5ce7846"
TREE = "d994814b721ca4877649d7109f65f2034eee91af"
READER = "editions/reader_manuscript/current/chapters"
QUALIFY, USE = range(17, 22), range(22, 27)
ARMS = ("fixed", "memory", "refit", "rare")


def encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()


def digest(data):
    return sha256(data).hexdigest()


def git(*args):
    return subprocess.check_output(["git", *args], cwd=HERE.parents[1], timeout=15)


def corpus():
    require(git("rev-parse", f"{COMMIT}:{READER}").decode().strip() == TREE, "wrong Reader")
    paths = git("ls-tree", "--name-only", TREE).decode().splitlines()
    require(len(paths) == 26, "unit count")
    seen = set()
    for i, name in enumerate(paths, 1):
        require(name.startswith(f"unit-{i:02}-") and name.endswith(".qmd"), "unit order")
        source = git("show", TREE + ":" + name).decode().split("---\n", 2)[2]
        rows, fence = [], None
        for line in source.splitlines():
            line = line.strip().casefold()
            if fence:
                if line.startswith(fence):
                    fence = None
                continue
            if line.startswith(("```", "~~~")):
                fence = line[:3]
                continue
            if (not re.match("[a-z]", line) or any(c in line for c in "/`_<>|{}")
                    or line in seen):
                continue
            seen.add(line)
            tokens = re.findall("[a-z]+", line)
            rows.extend([tokens[j-1] if j else "", w] for j, w in enumerate(tokens) if len(w) >= 4)
        require(rows and not fence, f"empty unit or unclosed fence {i}")
        yield rows


def queries(unit):
    return [(previous, word[:2]) for previous, word in unit]


def tune(examples, dev, rare=False):
    options = {}
    for minimum in (0, 4, 2, 1):
        model = fit(examples, minimum, rare)
        acc = []
        for unit in dev:
            query = queries(unit)
            output = predict(model, query)
            require(output == reference(examples, query, minimum, rare), "development mismatch")
            acc.append(sum(y == row[1] for y, row in zip(output, unit, strict=True)) / len(unit))
        options[minimum] = mean(acc)
    return max(options, key=options.get), options


def propose(base, experience, minimum):
    with TemporaryDirectory() as cwd:
        output = subprocess.check_output([sys.executable, "-I", "-B", HERE / "learner.py"],
                  input=encode(dict(base=base, experience=experience, minimum=minimum)),
                  cwd=cwd, timeout=15)
    item = json.loads(output)
    require(set(item) == {"memory", "refit"} and item["memory"] == experience and
            item["refit"] == fit(base + experience, minimum), "untrusted proposal")
    return item


@contextmanager
def refusal():
    try:
        yield
    except ValueError:
        return
    raise AssertionError("control failed to reject")


def controls():
    train = [["a", "boat"], ["a", "boat"], ["a", "boot"]]
    query = [("a", "bo"), ("a", "zz")]
    for rare, word in [(False, "boat"), (True, "boot")]:
        require(predict(fit(train, 2, rare), query) == reference(train, query, 2, rare)
                == [word, None], "learner control")
    targets = ["boat"] * 100
    misses = ["boot"] * 100
    one = scores(targets, misses, ["boat"] + misses[1:])
    no = scores(targets, misses, misses)
    require(decision(dict.fromkeys(QUALIFY, one), QUALIFY)["passed"], "threshold")
    require(not decision({**dict.fromkeys(QUALIFY, one), 17: no}, QUALIFY)["passed"], "below threshold")
    with refusal():
        decision({}, QUALIFY)
    with refusal():
        scores(targets, misses, misses[:-1])


def develop(units):
    controls()
    base = [item for _ in range(4) for item in next(units)]
    experience = [item for _ in range(8) for item in next(units)]
    dev = [next(units) for _ in range(4)]
    tuning = {arm: tune(base if arm == "fixed" else base + experience, dev, arm == "rare")
              for arm in ARMS}
    settings = {arm: v[0] for arm, v in tuning.items()}
    candidate = propose(base, experience, settings["refit"])
    return base, experience, tuning, settings, candidate


class Service:
    """Single-process controller. Candidate data never chooses a path, score or grant."""
    def __init__(self, folder, base, settings, candidate, checked_rows):
        self.base = base
        self.settings = settings.copy()
        self.fixed = fit(base, settings["fixed"])
        self.root = Path(folder)
        self.identity = digest(encode(candidate))
        self.receipt = digest(encode(checked_rows))
        self.root_file = self.root / "memory.json"
        self.cache = self.root / "index.json"
        self.lease = self.root / "lease.json"
        self.binding = None
        self.closed = False

    def install(self, candidate, evaluation):
        require(not self.closed and not self.binding and digest(encode(candidate)) == self.identity,
                "unrecognized version")
        require(digest(encode(evaluation)) == self.receipt, "substituted evaluation")
        require(decision(evaluation["memory"], QUALIFY)["passed"] and
                evaluation["memory"] == evaluation["refit"] and
                not decision(evaluation["rare"], QUALIFY)["passed"], "no qualification")
        source = encode(candidate["memory"])
        self.root_file.write_bytes(source)
        model = fit(self.base + json.loads(self.root_file.read_bytes()), self.settings["memory"])
        require(model == candidate["refit"], "cache mismatch")
        self.cache.write_bytes(encode(model))
        binding = dict(scope=list(USE), version=self.identity, parent=digest(source),
                       child=digest(self.cache.read_bytes()), receipt=digest(encode(evaluation)),
                       minimum=self.settings["memory"])
        self.lease.write_bytes(encode(binding))
        self.binding = binding
        return digest(encode(binding))

    def serve(self, unit, query, handle=None):
        if handle is None:
            return predict(self.fixed, query)
        require(self.binding is not None and not self.closed and unit in USE, "no authority")
        require(self.lease.read_bytes() == encode(self.binding) and
                digest(encode(self.binding)) == handle, "changed grant")
        table = self.cache.read_bytes()
        require(digest(self.root_file.read_bytes()) == self.binding["parent"] and
                digest(table) == self.binding["child"], "stale dependency")
        return predict(json.loads(table), query)

    def retire(self):
        self.closed = True
        self.binding = None
        for path in (self.lease, self.cache, self.root_file):
            path.unlink()
        require(not list(self.root.iterdir()), "residual files")


def preflight():
    # A sacrificial authorization, entirely separate from the actual candidate.
    example = [["the", "boat"]]
    item = dict(memory=example, refit=fit(example, 1))
    good = scores(["boat"], ["boot"], ["boat"])
    bad = scores(["boat"], ["boat"], ["boot"])
    grant = {k: dict.fromkeys(QUALIFY, good if k != "rare" else bad)
             for k in ("memory", "refit", "rare")}
    with TemporaryDirectory() as name:
        service = Service(name, [], dict(fixed=1, memory=1), item, grant)
        with refusal():
            service.install({**item, "memory": []}, grant)
        with refusal():
            service.install(item, {**grant, "memory": grant["rare"]})
        refused = {**grant, "memory": grant["rare"], "refit": grant["rare"]}
        with refusal():
            Service(name, [], dict(fixed=1, memory=1), item, refused).install(item, refused)
        handle = service.install(item, grant)
        q = [("the", "bo")]
        require(service.serve(22, q, handle) == ["boat"], "no activation")
        for file in (service.lease, service.cache, service.root_file):
            saved = file.read_bytes()
            file.write_bytes(saved + b" ")
            with refusal():
                service.serve(22, q, handle)
            file.write_bytes(saved)
        with refusal():
            service.serve(17, q, handle)
        service.retire()
        with refusal():
            service.serve(22, q, handle)
        with refusal():
            service.install(item, grant)
        require(service.serve(22, q) == [None], "rollback failed")


def evaluate(block, models, examples, settings, service=None, handle=None):
    records = {arm: {} for arm in models}
    for number, unit in block.items():
        query = queries(unit)
        gold = [word for _, word in unit]
        outputs = {}
        for arm, model in models.items():
            if service and arm == "memory":
                guesses = service.serve(number, query, handle)
            else:
                guesses = predict(model, query)
            require(guesses == reference(examples[arm], query, settings[arm], arm == "rare"),
                    f"predictor disagreement {arm} {number}")
            outputs[arm] = guesses
            record = scores(gold, outputs["fixed"], guesses)
            # Count matches directly, independently of the checker's index sets.
            pairs = [(a == y, b == y) for a, b, y in zip(outputs["fixed"], guesses, gold, strict=True)]
            require(record["correct"] == sum(b for a, b in pairs)
                    and record["gained"] == pairs.count((False, True))
                    and record["lost"] == pairs.count((True, False)), "score disagreement")
            records[arm][number] = record
        require(outputs["refit"] == outputs["memory"], "placement disagreement")
    return records


def run(dev_only):
    started = perf_counter()
    preflight()
    units = corpus()
    base, history, tuning, settings, candidate = develop(units)
    pooled = base + history
    examples = dict(fixed=base, memory=pooled, refit=pooled, rare=pooled)
    models = dict(fixed=fit(base, settings["fixed"]),
                  memory=fit(base + candidate["memory"], settings["memory"]),
                  refit=candidate["refit"], rare=fit(pooled, settings["rare"], True))
    report = dict(tree=TREE, files={p: digest((HERE/p).read_bytes()) for p in
                  ("protocol.md", "run.py", "learner.py", "checker.py")},
                  tuning=tuning, sizes={arm: len(encode(m)) for arm, m in models.items()},
                  memory_bytes=len(encode(history)), proposal=digest(encode(candidate)))
    if dev_only:
        return report
    with TemporaryDirectory() as folder, TemporaryDirectory() as comparator:
        # The conventional refit survives a complete serialization and reload.
        path = Path(comparator) / "refit.json"
        path.write_bytes(encode(models.pop("refit")))
        models["refit"] = json.loads(path.read_bytes())
        qualification = evaluate({i: next(units) for i in QUALIFY}, models, examples, settings)
        report["qualification"] = qualification
        report["gates"] = {a: decision(rows, QUALIFY) for a, rows in qualification.items()}
        require(not report["gates"]["rare"]["passed"], "adverse control qualified")
        if not report["gates"]["memory"]["passed"]:
            report["status"] = "retained fixed, subsequent block unopened"
            return report
        service = Service(folder, base, settings, candidate, qualification)
        handle = service.install(candidate, qualification)
        report["grant"] = service.binding.copy()
        report["installed_bytes"] = sum(p.stat().st_size for p in Path(folder).iterdir())
        use = {i: next(units) for i in USE}
        report["use"] = evaluate(use, {k: models[k] for k in ("fixed", "memory", "refit")},
                                 examples, settings, service, handle)
        report["monitor"] = decision(report["use"]["memory"], USE)
        service.retire()
        with refusal():
            service.serve(22, queries(use[22]), handle)
        for number, unit in use.items():
            q = queries(unit)
            require(service.serve(number, q) == reference(base, q, settings["fixed"]),
                    "fallback mismatch")
        report["fallback_checked"] = sum(map(len, use.values()))
        report["status"] = "expired" if report["monitor"]["passed"] else "retired after regression"
    print(f"Total local seconds {perf_counter()-started:.3f}", file=sys.stderr)
    return report


if __name__ == "__main__":
    require(sys.argv[1:] in (["--development"], ["--score"]), "use --development or --score")
    print(json.dumps(run(sys.argv[1] == "--development"), indent=2, sort_keys=True))
