"""Rebuild events and comparisons from the protocol, without importing the runner."""
from hashlib import sha256
from itertools import product
import gzip
import json
import math
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parent
SEEDS = range(20261220, 20261316)
POLICIES = ("targeted", "lottery", "mixed")
GRID = list(product((False, True), ("fixed", "loss", "teaching"), (False, True), POLICIES))
PRIMARY = (True, "loss", True)
FIELDS = "useful harm caught delay unfamiliar novel_harm independent".split()
STAGES = ("diagnose", "stop", "restore")


def check(ok, label):
    if not ok:
        raise ValueError(label)


def history(seed, arm, trace):
    """Independent event reconstruction. Positions 1–3, 4–6 and 7–9 form triples."""
    feedback, mode, erosion, policy = arm
    rng = random.Random(seed)
    exposure, skill, source = [0.] * 4, [.7] * 4, [.95] * 4
    totals = [0] * 7
    drills = []
    for shift in range(1, 33):
        coins = [rng.random() for _ in range(58)]
        rank = sorted(range(1, 10), key=lambda i: coins[5*i+1])
        high = [i for i in rank if i <= 3]
        if policy == "targeted":
            selected = [0, 1, 2, 3]
        elif policy == "lottery":
            selected = [0] + rank[:3]
        else:
            options = [high[2], 4, 5, 6, 7, 8, 9]
            selected = [0, high[0], high[1], options[math.floor(7 * coins[1])]]
        weights = [base * math.exp(-3 * exposure[i] if feedback else 0)
                   for i, base in enumerate((2, 4, 1, 1))]
        times = [-math.log1p(-coins[5*i]) / weights[(i+2)//3] for i in range(10)]
        bad = sorted(range(10), key=times.__getitem__)[:2]
        distinct, caught, late = [], [], []
        for i in selected:
            g = (i + 2) // 3
            if coins[5*i+2] < source[g]:
                distinct.append(i)
                if i in bad and coins[5*i+3] < .25 + .7 * skill[g]:
                    caught.append(i)
            if i not in bad and coins[5*i+4] < .03:
                late.append(i)
        missed = set(bad) - set(caught)
        counts = [8-len(late), len(missed), len(caught), len(late),
                  sum(i >= 7 for i in selected), sum(i >= 7 for i in missed), len(distinct)]
        for i, count in enumerate(counts):
            totals[i] += count
        for g in range(4):
            fraction = sum((i+2)//3 == g for i in selected) / (3 if g else 1)
            exposure[g] = exposure[g] * .75 + fraction / 4
            if erosion:
                source[g] = max(.2, source[g] - .025 * (1-fraction))
            if mode != "fixed":
                change = .04 * (fraction - .5) + (.025 if mode == "teaching" else 0)
                skill[g] = min(.95, max(.1, skill[g] + change))
        drill = None
        if shift % 8 == 0:
            drill = [0, 0, 0]
            if coins[50] < source[3]:
                for slot in range(1, 7):
                    if coins[50+slot] < skill[3]:
                        drill[0] = slot
                        if slot < 6:
                            drill[1] = slot + 1
                            end = slot + 2 + int(coins[57] >= skill[3])
                            if end <= 6:
                                drill[2] = end
                        break
            drills.append(drill)
        if trace is not None:
            check(trace[shift-1] == dict(shift=shift, weights=weights, checked=selected,
                  bad=sorted(bad), distinct=sorted(distinct), caught=sorted(caught), late=late,
                  end_skill=skill, end_source=source, drill=drill), f"trace {policy} shift {shift}")
    check(totals[0]+totals[3] == 256 and totals[1]+totals[2] == 64, "arrival partition")
    return totals, drills


def average(xs):
    return sum(xs) / len(xs)


def interval(xs):
    mean = average(xs)
    width = 2 * math.sqrt(sum((x-mean)**2 for x in xs) / (len(xs)-1) / len(xs))
    return [mean-width, mean, mean+width]


def rounded(xs):
    return [round(x, 5) for x in xs]


def recount(data, report, old, original):
    check(data["arms"] == [list(a) for a in GRID] and data["fields"] == FIELDS, "arm or field order")
    check(set(data["runs"]) == set(map(str, range(36))) and len(report["settings"]) == 36, "grid")
    check(set(data["traces"]) == set(POLICIES), "trace keys")
    observations, summaries = {}, {}
    for index, arm in enumerate(GRID):
        series = data["runs"][str(index)]
        check([r[0] for r in series] == list(SEEDS), "seed pairing")
        policy = arm[-1]
        trace = data["traces"][policy] if arm[:3] == PRIMARY else None
        if trace is not None:
            check(len(trace) == 32, "trace length")
        if policy != "mixed":
            check([r[1:] for r in series] == old["runs"][str(index)], "control stream changed")
            check(original[index] == report["settings"][index], "control summary changed")
            if trace is not None:
                check(trace == old["traces"][policy], "control trace changed")
        rows, times = [], {k: [] for k in STAGES}
        for seed, counts, drills in series:
            check((counts, drills) == history(seed, arm, trace if seed == SEEDS.start else None),
                  f"counts or drills in {arm} seed {seed}")
            row = dict(zip(FIELDS, counts, strict=True))
            for j, key in enumerate(STAGES):
                values = [d[j] for d in drills if d[j]]
                times[key].extend(values)
                row[key] = len(values) / 4
            row.update(slots=average([d[2] or 6 for d in drills]),
                       first=int(bool(drills[0][2])), last=int(bool(drills[-1][2])),
                       loss1=row["harm"]+row["delay"], loss10=10*row["harm"]+row["delay"])
            rows.append(row)
        observations[arm] = rows
        summaries[arm] = dict(arm=list(arm),
            means={k: round(average([row[k] for row in rows]), 5) for k in rows[0]},
            conditional={k: [len(v), round(average(v), 5) if v else None] for k,v in times.items()},
            final_minus_first=rounded(interval([r["last"]-r["first"] for r in rows])), paired={})

    def compare(a, b, key):
        return interval([x[key] - y[key] for x,y in zip(observations[a], observations[b], strict=True)])

    for index, arm in enumerate(GRID):
        feedback, mode, erosion, policy = arm
        others = dict(minus_lottery=(feedback, mode, erosion, "lottery"),
                      feedback=(False, mode, erosion, policy), erosion=(feedback, mode, False, policy),
                      versus_loss=(feedback, "loss", erosion, policy))
        if policy == "mixed":
            others["minus_targeted"] = (feedback, mode, erosion, "targeted")
        for key, other in others.items():
            if arm != other:
                summaries[arm]["paired"][key] = {k: rounded(compare(arm, other, k))
                                                for k in observations[arm][0]}
        check(summaries[arm] == report["settings"][index], f"summary or interval {arm}")

    lottery = PRIMARY + ("lottery",)
    for price in ("loss1", "loss10"):
        estimates = {p: compare(PRIMARY+(p,), lottery, price) for p in POLICIES}
        for published in (False, True):
            values = {p: rounded(v) if published else v for p,v in estimates.items()}
            low = lambda p: values[p][1]
            allowed = ["lottery"] + [p for p in POLICIES if values[p][2] < 0
                       and compare(PRIMARY+(p,), lottery, "restore")[1] >= 0]
            check(report["primary"][price] == dict(immediate=min(POLICIES, key=low),
                  guarded=min(allowed, key=low)), f"decision {price}")
    return [summaries[PRIMARY+(p,)]["conditional"]["restore"][0] for p in POLICIES]


def read(name):
    raw = (ROOT / name).read_bytes()
    return json.loads(gzip.decompress(raw) if name.endswith(".gz") else raw)


def main():
    manifest = ROOT / "SHA256SUMS"
    if not manifest.exists():
        manifest = ROOT / "oversight_v2.sha256"
    for line in manifest.read_text().splitlines():
        digest, name = line.split()
        check(Path(name).name == name and sha256((ROOT/name).read_bytes()).hexdigest() == digest, name)
    counts = recount(read("streams_v2.json.gz"), read("oversight_v2.json"),
                     read("streams.json.gz"), read("oversight.json"))
    print("Checked 3456 seed histories, 13824 drills and every contrast.")
    print("Restored out of 384", dict(zip(POLICIES, counts)))


if __name__ == "__main__":
    main()
