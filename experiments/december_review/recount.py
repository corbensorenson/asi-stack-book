"""Rebuild direct-value totals from synthetic replies. No model or third-party modules."""

from values import (
    HERE,
    BASE,
    MAIN,
    COLD,
    transfer,
    grade_values,
    log,
    grade,
    prompt,
    digest,
    schedule,
)
from evidence import read, verify, risk
import csv, gzip, json, sys
from pathlib import Path


def load(folder, name):
    p = folder / (name + ".jsonl")
    raw = (
        p.read_bytes()
        if p.is_file()
        else gzip.decompress(p.with_suffix(".jsonl.gz").read_bytes())
    )
    return list(map(json.loads, raw.splitlines()))


def run(folder):
    old = read()
    runs = verify(old)
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(
        "model panel arm slots letter value invalid known known_right unknown_right old_value gains losses".split()
    )

    def compare(name, panel, arm, cases, letters, values):
        stats = [0] * 9
        for c, b, a in zip(cases, letters, values, strict=True):
            truth = grade(c)
            for k, y, r, t in zip(c["query"], truth, b or "----", a, strict=True):
                stale = (
                    t != y
                    and t in "ABCD"
                    and any(
                        n == k
                        and s == "approved"
                        and v == c["options"]["ABCD".index(t)]
                        for n, v, s in c["rows"]
                    )
                )
                for i, v in enumerate(
                    [
                        r == y,
                        t == y,
                        t == "?",
                        y != "E",
                        t == y != "E",
                        t == y == "E",
                        stale,
                        t == y != r,
                        r == y != t,
                    ]
                ):
                    stats[i] += int(v)
        if not letters[0]:
            stats[0] = stats[-1] = stats[-2] = ""
        w.writerow([name, panel, arm, 4 * len(cases), *stats])

    for name in ["q4", "e2", "e4", "g12"]:
        rows = load(folder, name)
        assert rows[0]["source"] == digest((HERE / "values.py").read_bytes())
        keyed = {tuple(r["key"]): r for r in rows[1:]}
        assert set(keyed) == set(schedule(name)) and len(keyed) == len(rows) - 1
        pred = {}
        for k, r in keyed.items():
            assert r["input"] == digest(prompt(k))
            pred[k] = grade_values(log(k[:3]), r["raw"])
        for panel, keys, arms in [
            ("shared", transfer(), MAIN),
            (
                "fresh",
                [(*k[:2], "fresh") for k in BASE],
                ["full", "structured", "hybrid"],
            ),
        ] + (
            [
                ("reference", BASE, MAIN),
                ("code", [(*k[:2], "code") for k in BASE], COLD),
            ]
            if name == "q4"
            else []
        ):
            for a in arms:
                prior = [
                    None
                    if panel == "fresh"
                    else runs["cold"][*k[:2], "codes", a]["out"]
                    if panel == "code"
                    else runs[name][*k, a]["out"]
                    for k in keys
                ]
                compare(
                    name,
                    panel,
                    a,
                    [log(k) for k in keys],
                    prior,
                    [pred[*k, a] for k in keys],
                )
        if name != "q4":
            continue
        paired = [0, 0]
        for k in BASE:
            d, f, _ = k
            s = log(k)["slot"]
            for i, result in enumerate(
                [
                    lambda v: runs["q4"][d, f, v, "full"]["out"],
                    lambda v: pred[d, f, v, "full"],
                ]
            ):
                paired[i] += all(
                    result(v)[s] == grade(log((d, f, v)))[s] for v in ["base", "accept"]
                )
        print("Focal pairs by letter and value", paired, file=sys.stderr)
        for policy in ["never", "old trigger", "always"]:
            costs = hits = gains = losses = calls = 0
            for k in BASE:
                use = policy == "always" or (
                    policy == "old trigger"
                    and risk(runs[name][*k, "lexical"])[0]
                    >= old["experience"]["threshold"]
                )
                calls += int(use)
                costs += (
                    keyed[*k, "lexical"]["tokens"]
                    + int(use) * keyed[*k, "full"]["tokens"]
                )
                first = pred[*k, "lexical"]
                for a, b, t in zip(
                    first,
                    pred[*k, "full"] if use else first,
                    grade(log(k)),
                    strict=True,
                ):
                    hits += b == t
                    gains += b == t != a
                    losses += a == t != b
            print(policy, calls, costs, hits, gains, losses, file=sys.stderr)
    kv = load(folder, "cache")
    original = {
        tuple(o["case"]): {r["arm"]: r["out"] for r in o["arms"]}
        for o in old["kv"][1:]
        if o["size"] == 1024
    }
    assert [tuple(o["key"]) for o in kv] == transfer()
    cases = [log(k) for k in transfer()]
    for arm in ["ordinary", "eight", "four", "rolling", "pins", "mixed"]:
        compare(
            "q4",
            "cache",
            arm,
            cases,
            [original[k][arm] for k in transfer()],
            [
                grade_values(c, r["arms"][arm]["raw"])
                for r, c in zip(kv, cases, strict=True)
            ],
        )


if __name__ == "__main__":
    if "--labelled" in sys.argv:
        from labels import labelled as grade_values

        sys.argv.remove("--labelled")
    run(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE)
