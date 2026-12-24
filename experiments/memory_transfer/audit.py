"""Dependency-free regrade of the recorded decisions (Python 3.12)."""

from pathlib import Path
from statistics import median, mean
import sys
import json
import gzip
import hashlib
import math

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "build/memory_transfer"
PACK = HERE / "study.json.gz"
ARMS = "memory local mean fusion scalar all oracle damp llg free precess".split()
SEEDS = (19, 47, 83, 109, 137)
POLICIES = ("three", "six", "random", "movement", "entropy", "margin")
FILES = "protocol.md core.py task.py train.py measure.py route_cost.py head.cpp native.py".split()


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def digest(b):
    return hashlib.sha256(b).hexdigest()


def valid(s, n=2048, vocab="0123456789abcdef"):
    require(len(s) == n and set(s) <= set(vocab), "invalid choices")


def pairs(s, g, start=0):
    valid(s, len(s))
    return [s[i : i + 2] == g[i : i + 2] for i in range(start, start + 1024, 2)]


def correct(s, g):
    return [x == y for x, y in zip(s, g, strict=True)]


def change(old, new):
    surprise = sum(b and not a for a, b in zip(old, new, strict=True))
    loss = sum(a and not b for a, b in zip(old, new, strict=True))
    return [sum(new), surprise, loss]


def score(s, g):
    valid(s)
    p = pairs(s, g)
    ok = correct(s, g)
    return dict(
        pairs=sum(p),
        recent=sum(p[::2]),
        old=sum(p[1::2]),
        first=sum(ok[:1024]),
        second=sum(ok[1024:]),
        chain_pairs=sum(pairs(s, g, 1024)),
        changing_chain=sum(
            s[i : i + 2] == g[i : i + 2]
            for i in range(1024, 2048, 2)
            if g[i] != g[i + 1]
        ),
    )


def collapse(data):
    require(set(data["sources"]) == set(FILES), "source list")
    for k, v in data["sources"].items():
        require(digest((HERE / k).read_bytes()) == v, "source drift " + k)
    expected = {
        (w, a, i)
        for w in (96, 384)
        for a in ARMS
        if w == 96 or a != "precess"
        for i in SEEDS
    }
    require(len(data["runs"]) == len(expected), "missing run")
    seen = set()
    counts = {}
    ops = {}
    weights = set()
    info = {}
    for length in ("32", "96"):
        panel = data["cases"][length]
        g = panel["gold"]
        valid(g)
        require(all(g[i] != g[i + 1] for i in range(0, 1024, 2)), "unpaired")
        require(
            len(panel["lag"]) == 512
            and all((a < 8) == (i % 2 == 0) for i, a in enumerate(panel["lag"])),
            "wrong ages",
        )
        info[length] = {
            "changed_links": sum(g[i] != g[i + 1] for i in range(1024, 2048, 2))
        }
        for key in ("latest", "matching", "positional"):
            s = panel[key]
            valid(s, 1024, "0123456789abcdef?")
            info[length][key] = [
                sum(correct(s, g[:1024])),
                sum(s[i : i + 2] == g[i : i + 2] for i in range(0, 1024, 2)),
            ]
    rows = {}
    raw = {}
    for row in data["runs"]:
        r = row["meta"]
        w, a, i = r["width"], r["arm"], r["seed"]
        require((w, a, i) in expected - seen, "unknown or duplicate")
        seen.add((w, a, i))
        key = f"{w}-{a}-{i}"
        raw[key] = row
        require(
            r["source"] == {k: data["sources"][k] for k in FILES[:4]}
            and row["evaluation"] == data["sources"]["measure.py"],
            "provenance",
        )
        require(r["weights"] not in weights, "duplicate model")
        weights.add(r["weights"])
        require(set(r["loss"]) == set("1 100 200 300 400 500 600".split()), "updates")
        require(
            counts.setdefault(i, r["batch_hash"]) == r["batch_hash"], "unmatched draws"
        )
        budget = (r["ops"], r["profile_flops"], r["params"])
        require(
            ops.setdefault(w, budget) == budget and budget[1] > 0,
            "training work mismatch",
        )
        t = rows[key] = {"beta": row["beta"], "seconds": r["seconds"]}
        for length in ("32", "96"):
            g = data["cases"][length]["gold"]
            z = row["scores"][length]
            require(0 <= z["diff"] <= 2e-4, "stream drift")
            t[length] = score(z["pred"]["3"], g)
            if length == "32":
                continue
            pred = z["pred"]
            valid(z["kick"])
            base = correct(pred["3"], g)
            for tick in ("1", "6", "9"):
                valid(pred[tick])
                t["k" + tick] = change(base, correct(pred[tick], g))
            t["kick"] = change(base, correct(z["kick"], g))
            t["ratio"] = z["ratio"]
            t["closer"] = z["closer"]
            t["mix"] = [z["recent_weight"], z["old_weight"]]
            if a in ("fusion", "llg"):
                t["forced"] = {}
                for k in (
                    "memory",
                    "local",
                    "mean",
                    "admit_all",
                    "admit_exact",
                    "flip_gate",
                ):
                    s = z["forced"][k]
                    valid(s, 1024)
                    t["forced"][k] = change(pairs(pred["3"], g), pairs(s, g))
            if a in ("fusion", "llg", "damp", "precess", "free"):
                t["route"] = {}
                for k in POLICIES:
                    s, mask = z["online"][k]
                    valid(s)
                    valid(mask, 2048, "01")
                    if k in ("three", "six"):
                        require(
                            mask == ("0" if k == "three" else "1") * 2048,
                            "wrong fixed steps",
                        )
                    require(
                        s
                        == "".join(
                            p if b == "1" else q
                            for p, q, b in zip(pred["6"], pred["3"], mask)
                        ),
                        "routing mismatch",
                    )
                    t["route"][k] = [mask.count("1")] + change(base, correct(s, g))
    g = data["cases"]["96"]["gold"]
    for w in (96, 384):
        for seed in SEEDS:
            name = f"{w}-fusion-{seed}"
            base = pairs(raw[name]["scores"]["96"]["pred"]["3"], g)
            for a in ("memory", "mean", "local", "oracle", "all", "llg", "damp"):
                other = raw[f"{w}-{a}-{seed}"]["scores"]["96"]["pred"]["3"]
                rows[name].setdefault("retrained", {})[a] = change(
                    pairs(other, g), base
                )
    require(data["native"]["source"] == data["sources"]["head.cpp"], "wrong kernel")
    expected_order = [
        (w, a, b)
        for w in (96, 384)
        for a in ("fusion", "llg")
        for b in (32, 8, 4, 4, 8, 32)
    ]
    require(
        [(r["width"], r["arm"], r["bits"]) for r in data["native"]["runs"]]
        == expected_order,
        "sweep order",
    )
    native = {}
    for run in data["native"]["runs"]:
        w, a, b = run["width"], run["arm"], run["bits"]
        arm = raw[f"{w}-{a}-19"]
        require(run["weight"] == arm["meta"]["weights"], "wrong native weights")
        for name in ("pred", "ref"):
            valid(run[name])
        mismatches = sum(x != y for x, y in zip(run["pred"], run["ref"]))
        require(
            mismatches <= 4 and math.isfinite(run["max_error"]), "native discrepancy"
        )
        if b == 32:
            require(run["max_error"] < 0.001, "native float drift")
        trials = run["trials"]
        require(len(trials) == 5, "timing trials")
        size = (w * w + 48 * w) * b // 8 + 4 * (
            2 * w + 16 + (3 * w + 16 if b != 32 else 0)
        )
        require(
            all(
                len(t) == 6
                and t[0] == size
                and t[2] >= 0
                and min(t[1], *t[3:]) > 0
                and t[5] == (i + 2) * sum(int(c, 16) for c in run["pred"])
                for i, t in enumerate(trials)
            ),
            "byte or hardware field mismatch",
        )
        reference = arm["scores"]["96"]["pred"]["3"]
        gold = data["cases"]["96"]["gold"]
        entry = dict(
            bytes=size,
            match=2048 - mismatches,
            flips=sum(x != y for x, y in zip(reference, run["pred"])),
            correct=sum(correct(run["pred"], gold)),
            repairs=change(correct(reference, gold), correct(run["pred"], gold))[1],
            losses=change(correct(reference, gold), correct(run["pred"], gold))[2],
        )
        key = f"{w}-{a}-{b}"
        if key in native:
            require(
                native[key]["pred"] == run["pred"] and native[key]["metrics"] == entry,
                "native repeat",
            )
            native[key]["trials"].extend(trials)
        else:
            native[key] = dict(metrics=entry, pred=run["pred"], trials=trials[:])
    require(len(native) == 12, "missing configurations")
    stats = {}
    for k, n in native.items():
        trials = n["trials"]
        require(len(trials) == 10, "missing reverse pass")
        stats[k] = dict(
            n["metrics"],
            us=median(t[1] for t in trials) / 2048000,
            microjoules=mean(t[2] for t in trials) / 2048000,
            zero_deltas=sum(t[2] == 0 for t in trials),
            footprint=median(t[3] for t in trials),
        )
    cost = data["cost"]
    repeat = cost["repeat"]
    original = raw["96-fusion-47"]
    require(
        all(repeat[k] == v for k, v in original["meta"].items() if k != "seconds")
        and cost["pred"] == original["scores"]["96"]["pred"]["3"],
        "repeat",
    )
    for bench in cost["costs"]:
        name = "{width}-{arm}-{seed}".format(**bench)
        require(
            bench["arm"] in ("fusion", "llg")
            and all(
                0 < v < math.inf
                for v in [*bench["times"].values(), bench["stream"]["ms"]]
            ),
            "timing values",
        )
        require(
            bench["stream"]["pred"] == raw[name]["scores"]["96"]["pred"]["3"],
            "streaming outputs",
        )
        require(
            "timing" not in rows[name] and set(bench["times"]) == set(POLICIES),
            "timing keys",
        )
        rows[name]["timing"] = dict(bench["times"], stream=bench["stream"]["ms"])
    require(sum("timing" in r for r in rows.values()) == 20, "missing timings")
    return dict(controls=info, rows=rows, hardware=stats, budgets=ops)


def compare(rows, a, b):
    diffs = [
        [
            rows[f"{w}-{a}-{s}"]["96"]["pairs"] - rows[f"{w}-{b}-{s}"]["96"]["pairs"]
            for s in SEEDS
        ]
        for w in (96, 384)
    ]
    return dict(
        differences=diffs,
        mean_pp=[round(mean(d) * 100 / 512, 4) for d in diffs],
        passes=all(mean(d) >= 25.6 and sum(x > 0 for x in d) >= 4 for d in diffs),
    )


def collect():
    def get(file):
        return json.loads((OUT / file).read_bytes())

    data = dict(
        cases=get("cases.json"),
        runs=[get(f.name) for f in sorted(OUT.glob("*.row"))],
        native=get("native.json"),
        cost=get("cost.json"),
        sources={f: digest((HERE / f).read_bytes()) for f in FILES},
    )
    return data


def assemble():
    data = collect()
    result = collapse(data)
    packed = gzip.compress(
        json.dumps(
            data, sort_keys=True, allow_nan=False, separators=(",", ":")
        ).encode(),
        mtime=0,
    )
    require(len(packed) < 4 * 2**20, "accounting bound")
    PACK.write_bytes(packed)
    (HERE / "study.sha256").write_text(digest(packed) + "  study.json.gz\n")
    return result


def read():
    require(
        digest(PACK.read_bytes()) == (HERE / "study.sha256").read_text().split()[0],
        "archive integrity",
    )
    return collapse(json.loads(gzip.decompress(PACK.read_bytes())))


if __name__ == "__main__":
    out = assemble() if "--pack" in sys.argv else read()
    if "--replay" in sys.argv:
        new = collect()
        collapse(new)
        ref = json.loads(gzip.decompress(PACK.read_bytes()))
        for d in [new, ref]:
            d["runs"].sort(
                key=lambda z: tuple(z["meta"][k] for k in ("width", "arm", "seed"))
            )
            for r in d["runs"]:
                r["meta"].pop("seconds")
            d["cost"]["repeat"].pop("seconds")
            for t in d["cost"]["costs"]:
                t.pop("times")
                t["stream"].pop("ms")
            for r in d["native"]["runs"]:
                r.pop("trials")
        require(new == ref, "recomputed records differ outside timing and counters")
        print("Recomputed records match")
    print(out["controls"], out["budgets"])
    for a, b in [
        ("fusion", "memory"),
        ("fusion", "all"),
        ("llg", "fusion"),
        ("llg", "damp"),
    ]:
        print(a, b, compare(out["rows"], a, b))
