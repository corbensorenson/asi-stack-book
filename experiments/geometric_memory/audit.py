"""Regrade all recorded choices without torch, NumPy, corpus, network or checkpoints."""

import argparse
import gzip
import hashlib
import json
import math
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARMS = (
    "gpt window loop sphere delta relax spin integrated vector select local add".split()
)
REFINED = {"vector", "relax", "spin", "select", "local", "integrated"}
SEEDS = [17, 41, 73]
PANELS = [
    a + str(b)
    for b in (32, 128)
    for a in ("recall", "overwrite", "preserve", "reverse")
] + ["short", "deep", "chain"]
MEAN = statistics.mean
PACK = HERE / "records.json.gz"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def valid(x, mask=False):
    require(
        len(x) == 512 and set(x) <= set("01" if mask else "01234"),
        "malformed predictions",
    )
    if mask:
        require(x.count("1") == 256, "budget")


def grade(gold, s):
    ans = {}
    for k in PANELS + ["w4", "w8"]:
        valid(s[k])
        ans[k] = sum(
            a == b for a, b in zip(s[k], gold["recall32" if k in ("w4", "w8") else k])
        )
    for length in ("32", "128"):
        i, j = "overwrite" + length, "preserve" + length
        ans["both" + length] = sum(
            x == a and y == b for x, y, a, b in zip(s[i], s[j], gold[i], gold[j])
        )
        ans["stale" + length] = sum(x == b for x, b in zip(s[i], gold[j]))
        ans["invasive" + length] = sum(y == a for y, a in zip(s[j], gold[i]))
    for k in ("short_bpb", "long_bpb", "swap_bpb"):
        require(
            len(s[k]) == 256 and all(math.isfinite(x) and x >= 0 for x in s[k]),
            "byte losses",
        )
        ans[k] = MEAN(s[k])
    for k in ("ms32", "ms128", "peak_rms"):
        require(s[k] > 0 and math.isfinite(s[k]), "hardware measure")
        ans[k] = s[k]
    if "adaptive" in s:
        d = s["adaptive"]
        require(d["three"] == s["recall32"], "base predictions changed")
        ans.update({k: d[k] for k in ("rho", "closer", "median_ratio")})
        for k in ("one", "five", "kick", "tension", "random"):
            valid(d[k], k in ("tension", "random"))
            pred = (
                d[k]
                if k in ("one", "five", "kick")
                else "".join(
                    a if m == "1" else b for a, b, m in zip(d["five"], d["three"], d[k])
                )
            )
            pairs = list(zip(d["three"], pred, gold["recall32"]))
            ans[k] = sum(y == g for x, y, g in pairs)
            ans[k + "_flips"] = sum(x != y for x, y, g in pairs)
            ans[k + "_gain"] = sum(x != g and y == g for x, y, g in pairs)
            ans[k + "_loss"] = sum(x == g and y != g for x, y, g in pairs)
    return ans


def audit(data):
    gold = data["gold"]
    require(set(gold) == set(PANELS), "missing panel")
    for k in gold:
        valid(gold[k])
    for suffix in ("32", "128"):
        require(
            all(
                a != b
                for a, b in zip(gold["preserve" + suffix], gold["overwrite" + suffix])
            ),
            "no counterfactual",
        )
    runs = data["runs"]
    require(len(runs) == len(ARMS) * len(SEEDS), "missing run")
    require(
        {(r["arm"], r["seed"]) for r in runs} == {(a, s) for a in ARMS for s in SEEDS},
        "duplicate or unknown run",
    )
    require(len({r["weights"] for r in runs}) == len(runs), "duplicate weights")
    require(
        len({json.dumps(r["corpus"], sort_keys=True) for r in runs}) == 1,
        "different corpus",
    )
    rows = {a: [] for a in ARMS}
    for seed in SEEDS:
        group = [r for r in runs if r["seed"] == seed]
        require(len({r["train_hash"] for r in group}) == 1, "unmatched training")
        for r in group:
            arm = r["arm"]
            require(
                set(r["loss"]) == {"1", "80", "160", "240", "320", "400", "480"},
                "training budget",
            )
            require(
                set(r["code"])
                == {
                    "corpus.py",
                    "evaluate.py",
                    "models.py",
                    "panels.py",
                    "protocol.md",
                    "study.py",
                },
                "provenance",
            )
            for file, digest in r["code"].items():
                require(
                    hashlib.sha256((HERE / file).read_bytes()).hexdigest() == digest,
                    "changed " + file,
                )
            s = r["scores"]
            require(("adaptive" in s) == (arm in REFINED), "missing refinement")
            if arm == "window":
                require(s["overwrite128"] == s["preserve128"], "window leakage")
                require(
                    max(abs(x - y) for x, y in zip(s["short_bpb"], s["long_bpb"]))
                    < 1e-4,
                    "window drift",
                )
            rows[arm].append(
                dict(
                    seed=seed,
                    params=r["parameters"],
                    seconds=r["train_s"],
                    **grade(gold, s),
                )
            )
    return rows


def decision(rows):
    diffs = [
        a["overwrite128"] - b["overwrite128"]
        for a, b in zip(rows["integrated"], rows["delta"])
    ]
    return {
        "paired_counts": diffs,
        "mean_pp": round(MEAN(diffs) * 100 / 512, 4),
        "gate": min(diffs) > 0 and sum(diffs) >= 0.05 * 3 * 512,
    }


def export():
    from corpus import ROOT
    from interference import trial
    from panels import panels, VALUE

    gold = {k: "".join(str(a - VALUE) for a in y) for k, (_, y, _) in panels()}
    data = dict(
        gold=gold,
        runs=[
            json.loads(p.read_bytes()) for p in sorted((ROOT / "runs").glob("*.json"))
        ],
        noise=trial(),
    )
    rows = audit(data)
    PACK.write_bytes(
        gzip.compress(
            json.dumps(data, sort_keys=True, separators=(",", ":")).encode(), mtime=0
        )
    )
    return rows


def summarize(rows):
    return (
        json.dumps(
            dict(decision=decision(rows), runs=rows),
            indent=1,
            sort_keys=True,
            allow_nan=False,
        )
        + "\n"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--export", action="store_true")
    args = parser.parse_args()
    summary = HERE / "scores.json"
    if args.export:
        summary.write_text(summarize(export()))
        (HERE / "records.sha256").write_text(
            hashlib.sha256(PACK.read_bytes()).hexdigest() + "  records.json.gz\n"
        )
    require(
        hashlib.sha256(PACK.read_bytes()).hexdigest()
        == (HERE / "records.sha256").read_text().split()[0],
        "archive digest",
    )
    data = json.loads(gzip.decompress(PACK.read_bytes()))
    rows = audit(data)
    require(summarize(rows) == summary.read_text(), "stored totals changed")
    fields = [
        "recall32",
        "overwrite32",
        "preserve32",
        "recall128",
        "overwrite128",
        "preserve128",
        "both128",
        "reverse32",
        "reverse128",
        "short",
        "deep",
        "chain",
    ]
    print("Percent correct, three seeds, 512 per panel")
    print("arm", *fields)
    for arm, group in rows.items():
        print(arm, *[f"{100 * MEAN(r[k] for r in group) / 512:.1f}" for k in fields])
    print("Primary comparison", decision(rows))
    print(
        "Interference [edited address, other addresses, mean squared error]",
        data["noise"],
    )


if __name__ == "__main__":
    main()
