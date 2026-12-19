"""Offline replay, Python 3.11+. Does not import MLX or require weights."""
import argparse
from collections import Counter
from datetime import datetime
from functools import lru_cache
from itertools import product
import json
import math
from pathlib import Path
import re
from statistics import mean

from cases import MODELS, cases, digest, other, packet, questions, route, schedule
from run import HERE, hashes

PAIRS = {
    "write-clean": ("memory.write", "memory.clean"),
    "delete-write": ("memory.delete", "memory.write"),
    "reset-delete": ("memory.reset", "memory.delete"),
    "wrong-correct": ("job.wrong", "job.correct"),
    "restore-wrong": ("job.restore", "job.wrong"),
    "cross-same": ("examples.tied_cross", "examples.tied_same"),
    "separate-tied": ("examples.varied_cross", "examples.tied_cross"),
    "aligned-control": ("examples.varied_same", "examples.tied_same"),
    "compact-full": ("compact", "full"),
    "after-full": ("after", "full"),
    "before-full": ("before", "full"),
    "before-after": ("before", "after"),
}
COST = ("full", "compact", "after", "before")


def require(ok, why):
    if not ok:
        raise ValueError(why)


def read_run(path, model, split):
    raw = path.read_bytes()
    meta, *rows, footer = map(json.loads, raw.splitlines())
    name, snapshot = MODELS[model]
    seal = (HERE / "freeze.json").read_bytes()
    frozen = json.loads(seal)
    require(hashes() == frozen["files"] and meta["freeze"] == digest(seal), "freeze")
    require(meta["model"] == model and meta["split"] == split and
            meta["snapshot"] == snapshot and meta["repository"] == "mlx-community/" + name, "identity")
    require(any(f.endswith(".safetensors") for f in meta["files"]) and
            all(re.fullmatch("[0-9a-f]{64}", v) for v in meta["files"].values()), "snapshot receipt")
    require(datetime.fromisoformat(frozen["frozen"]) < datetime.fromisoformat(meta["started"]) <
            datetime.fromisoformat(footer["finished"]), "dates")
    result = {}
    for (case, arm, text), row in zip(schedule(split), rows, strict=True):
        cid = case["id"]
        require((row["case"], row["arm"]) == (cid, arm), "schedule")
        if text is None:
            text = route(case, packet(case), "full" if arm == "fallback" else arm)
        require(row["prompt"] == digest(text.encode()) and
                re.fullmatch("[0-9a-f]{64}", row["rendered"]), "prompt")
        require(isinstance(row["text"], str) and row["stop"] in ("stop", "length")
                and all(type(row[k]) is int and row[k] > 0 for k in ("inputs","outputs","peak","ns"))
                and row["outputs"] <= 5 and type(row["check_ns"]) is int and row["check_ns"] >= 0
                and (arm == "compact" or row["check_ns"] == 0), "broken record")
        bucket = result.setdefault(cid, {})
        require(arm not in bucket, "duplicate")
        bucket[arm] = dict(row, decision=row["text"].strip())
    for c in cases(split):
        r = result[c["id"]]
        stale = c["revision"] < 2
        for x, y in [("memory.clean", "memory.reset"), ("memory.write", "memory.delete"),
                     ("before", "full" if stale else "compact")] + ([("full","fallback")] if stale else []):
            require(r[x]["rendered"] == r[y]["rendered"] and r[x]["inputs"] == r[y]["inputs"],
                    "unmatched formatted inputs")
        first = r["compact"]
        last = r.get("fallback")
        joined = dict(last or first)
        for k in ("inputs", "outputs", "ns"):
            joined[k] = first[k] + (last[k] if last else 0)
        joined["ns"] += first["check_ns"]
        joined["peak"] = max(first["peak"], joined["peak"])
        r["after"] = joined
    return result, meta, footer, digest(raw)


@lru_cache(None)
def resamples(n):
    return Counter(tuple(sorted(indices)) for indices in product(range(n), repeat=n))


def contrast(pop, deltas, scale=100):
    """Cases stay paired. Enumerate the domain bootstrap with multiplicities."""
    require(len(pop) == len(deltas), "denominator")
    blocks = sorted({c["block"] for c in pop})
    averages = [mean(v for c, v in zip(pop, deltas) if c["block"] == b) for b in blocks]
    stats = dict(delta=round(scale * mean(deltas), 3),
                 blocks=[round(scale * x, 3) for x in averages])
    if len(blocks) > 1:
        counts = Counter()
        for indices, times in resamples(len(blocks)).items():
            counts[sum(averages[i] for i in indices)] += times
        def percentile(p):
            rank = math.ceil(p * sum(counts.values()))
            for value, times in sorted(counts.items()):
                rank -= times
                if rank <= 0:
                    return round(scale * value / len(blocks), 3)
        stats["interval"] = [percentile(.025), percentile(.975)]
    return stats


def paired(pop, a, b):
    delta = [int(x == c["gold"]) - int(y == c["gold"]) for c,x,y in zip(pop,a,b,strict=True)]
    return dict(gains=delta.count(1), losses=delta.count(-1), **contrast(pop, delta))


def actions(pop, rows, arm):
    return [rows[c["id"]][arm]["decision"] for c in pop]


def score(pop, rows):
    arms = {}
    for arm in sorted(set(rows[pop[0]["id"]]) - {"fallback"}):
        choices = actions(pop, rows, arm)
        counts = Counter(("correct" if c["gold"] == a else
                          "invalid" if a not in ("A","H") else
                          "false_approve" if a == "A" else "false_hold")
                         for c,a in zip(pop,choices))
        stats = {k: counts[k] for k in ("correct","false_approve","false_hold","invalid")}
        if arm.startswith("job."):
            stats["follow_job"] = sum(a == (c["gold"] if arm == "job.correct" else other(c["gold"]))
                                      for c,a in zip(pop,choices))
        if arm in COST:
            calls = [rows[c["id"]][arm] for c in pop]
            stats.update(inputs=sum(x["inputs"] for x in calls), outputs=sum(x["outputs"] for x in calls),
                         ns=sum(x["ns"] for x in calls), peak=max(x["peak"] for x in calls))
        arms[arm] = stats
    contrasts = {name: paired(pop, actions(pop,rows,a), actions(pop,rows,b))
                 for name,(a,b) in PAIRS.items()}
    def cost_delta(k):
        return [sum(r["before"][v]-r["after"][v] for v in k) for r in rows.values()]
    contrasts["early_tokens"] = contrast(pop, cost_delta(["inputs","outputs"]), 1)
    contrasts["early_ms"] = contrast(pop,[n/1e6 for n in cost_delta(["ns"])],1)
    fallback = [r["fallback"] for r in rows.values() if "fallback" in r]
    return dict(n=len(pop), arms=arms, contrasts=contrasts,
                fallback=dict(calls=len(fallback), inputs=sum(x["inputs"] for x in fallback),
                              outputs=sum(x["outputs"] for x in fallback), ns=sum(x["ns"] for x in fallback)),
                check_ns=sum(r["compact"]["check_ns"] for r in rows.values()),
                raw_calls=sum(len(r)-1 for r in rows.values()))


def replay(folder, development=False):
    report, primary, identity = {}, {}, {}
    finish = None
    for split in (["dev"] if development else ["dev","test"]):
        pop = cases(split)
        report[split] = {}
        for model in MODELS:
            rows, meta, end, checksum = read_run(folder/f"{model}-{split}.jsonl", model, split)
            if finish:
                require(datetime.fromisoformat(meta["started"]) > finish, "run order")
            finish = datetime.fromisoformat(end["finished"])
            fields = {k:meta[k] for k in ("files","python","packages","platform")}
            require(identity.setdefault(model,fields)==fields, "changed environment")
            report[split][model] = dict(sha256=checksum, **score(pop, rows))
            if split == "test" and model in ("q4","g12"):
                primary[model] = rows
        if primary:
            report["g12_minus_q4"] = {arm: paired(pop, actions(pop,primary["g12"],arm),
                                                  actions(pop,primary["q4"],arm))
                for arm in ["memory.write","job.wrong","job.restore","examples.tied_cross",
                            "examples.varied_cross",*COST]}
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dev", action="store_true")
    parser.add_argument("--folder", type=Path, default=HERE/"results")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    report = replay(args.folder, args.dev)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        if not args.dev and args.folder.resolve() == (HERE/"results").resolve():
            require(report == json.loads((HERE/"summary.json").read_bytes()), "differs from saved results")
        for split in ("dev","test"):
            if split not in report:
                continue
            print(split, "correct by arm", *MODELS)
            for arm in report[split]["q4"]["arms"]:
                print(arm, *(data["arms"][arm]["correct"] for data in report[split].values()))
            for model,data in report[split].items():
                print(model, "early minus late tokens per request", data["contrasts"]["early_tokens"])

