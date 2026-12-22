"""Reproduce the model of reviewer capacity. No model inference or network access."""
from collections import Counter
import gzip
from itertools import combinations
import json
from math import fsum, sqrt
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from model import (METHODS, PRICES, SEEDS, SHIFTS, Setting, arrivals, cost, exposure,
                   loss, operating, require, settings, simulate)

PRIMARY = Setting(90, 80, 2, 4, True, False)
LOADED = PRIMARY._replace(rate=4)
QUIET = PRIMARY._replace(convincing=10)
PAIRS = list(combinations(METHODS, 2))


def ratio(n, d):
    return round(n / d, 6) if d else None


def interval(values):
    n = len(values)
    # Pair differences include prices represented as floats. Keep the rounded
    # bounds independent of the interpreter's built-in sum implementation.
    mean = fsum(values) / n
    width = 2 * sqrt(fsum((x - mean)**2 for x in values) / (n * (n - 1)))
    return [round(v, 6) for v in (mean-width, mean, mean+width)]


def sign(bounds):
    low, _, high = bounds
    return "tie" if low == high == 0 else "lower" if high < 0 else "higher" if low > 0 else "open"


def summarize(rows, price):
    totals = Counter()
    for row in rows:
        totals.update(row)
    shifts = SEEDS * SHIFTS
    return dict(counts=dict(totals), useful_per_shift=ratio(totals["useful"], shifts),
                harmful_per_shift=ratio(totals["harmful"], shifts),
                pending_per_stream=ratio(totals["pending"], SEEDS),
                recovered_per_stream=ratio(totals["restored"], SEEDS),
                verdict_delay=ratio(totals["verdict_wait"], totals["verdicts"]),
                queued_per_offer=ratio(totals["queued"], totals["offered"]),
                cost_per_useful=ratio(cost(totals, price), totals["useful"]),
                operating_per_shift=ratio(operating(totals), shifts),
                loss_per_shift=ratio(loss(totals, price), shifts))


def differences(a, b, field):
    return interval([(field(x) - field(y)) / SHIFTS for x, y in zip(a, b, strict=True)])


def contrast(a, b, price):
    result = {name: differences(a, b, lambda r: r[name]) for name in ("useful", "harmful")}
    result["loss"] = differences(a, b, lambda r: loss(r, price))
    result["direction"] = sign(result["loss"])
    return result


def check_pair(rows):
    for a,b in (("record","transaction"), ("handoff","routed")):
        left, right = rows[a], rows[b]
        require(left["records"] == left["initiated"], "Missing handoff")
        require({**left, "records": 0} == right, "Unexpected information benefit")
        require(loss(left, 4, 0) == loss(right, 4, 0), "Free record should tie")


def runs(config, burst, blind=False):
    out = {p: [] for p in METHODS}
    for seed in range(SEEDS):
        batch = list(arrivals(config, seed, burst, blind))
        result = {p: simulate(config, batch, p) for p in METHODS}
        check_pair(result)
        if not config.shared:
            require(result["routed"] == result["transaction"], "Direct source should tie")
        if blind:
            require(all(result[p]["extra"] == 0 for p in ("transaction", "limit")), "Control lookup")
            require(result["routed"]["harmful"] == result["transaction"]["harmful"],
                    "Blind lookup changed confirmed high-capacity outcomes")
        for name in METHODS:
            out[name].append(result[name])
    return out


def price_sweep(out):
    ordinary = out["transaction"]
    result = {}
    for method in ("routed", "handoff"):
        rows = out[method]
        fixed = sum(loss(r, 0) for r in rows) - sum(loss(r, 0) for r in ordinary)
        avoided = sum(map(exposure, ordinary)) - sum(map(exposure, rows))
        result[method] = dict(switch_price=ratio(fixed, avoided) if avoided > 0 and fixed > 0 else None,
                              points=[differences(rows, ordinary, lambda r: loss(r, p)) for p in range(61)])
    return result


def run(burst):
    cells, selected = {}, {}
    for config in settings():
        rows = runs(config, burst)
        if config in (PRIMARY, LOADED, QUIET):
            selected[config] = rows
        for price in PRICES:
            key = config.label() + "-" + str(price)
            cells[key] = dict(arms={p: summarize(rows[p], price) for p in METHODS},
                              paired={a + "-" + b: contrast(rows[a], rows[b], price) for a,b in PAIRS})
    focus = selected[PRIMARY]
    main = focus["transaction"]
    blind = runs(PRIMARY, burst, blind=True)
    trace = []
    simulate(PRIMARY, list(arrivals(PRIMARY, 0, burst)), "handoff", trace)
    return dict(workload="bursts" if burst else "constant", cells=cells,
                conviction=differences(main, selected[QUIET]["transaction"], lambda r: r["harmful"]),
                reroute=differences(focus["routed"], main, lambda r: r["harmful"]),
                free_record=differences(focus["handoff"], focus["routed"], lambda r: loss(r, 40, 0)),
                blind={p: summarize(blind[p], 40) for p in METHODS},
                prices={config.label(): price_sweep(selected[config]) for config in (PRIMARY, LOADED)},
                trace=trace)


def controls():
    for reversible in (False, True):
        c = PRIMARY._replace(reversible=reversible)
        perfect = [(t, True, True, True) for t in range(SHIFTS) for _ in range(2)]
        for p in METHODS:
            r = simulate(c, perfect, p)
            require(r["useful"] == len(perfect) and not r["harmful"], "Perfect proposals failed")
        bad = [(t, False, True, False) for t in range(SHIFTS) for _ in range(2)]
        r = simulate(c, bad, "routed")
        require(r["harmful"] == 0 and r["rejected"] == len(bad), "Missed direct contradictions")
        require(summarize([r] * SEEDS, 4)["cost_per_useful"] is None, "Empty denominator")
        if reversible:
            r = simulate(c, bad, "transaction")
            require((r["harmful"], r["restored"], r["outstanding"]) == (42, 42, 0) and r["pending"] == 22
                    and r["repair_slots"] == 84, "Repair shifts with backlog")
            tail = perfect[:-1] + [(SHIFTS - 1, False, True, False)]
            r = simulate(c, tail, "transaction")
            require((r["harmful"], r["restored"], r["outstanding"]) == (1, 0, 1), "Recovery horizon")
    require(sign(interval([1,-1])) == "open", "Uncertainty")
    for p in METHODS:
        two = [(t, True, True, True) for t in range(SHIFTS) for _ in range(2)]
        last = simulate(PRIMARY._replace(slots=1), two, p)
        require(last["dropped"] == (32 if p == "limit" else 0), "Limited intake")
        require(last["pending"] == (0 if p == "limit" else 48 if p in ("handoff","routed") else 32),
                "Ending queue")


def archive(burst):
    return ROOT / ("bursts.json.gz" if burst else "constant.json.gz")


def load(burst):
    return json.loads(gzip.decompress(archive(burst).read_bytes()))


def main():
    args = sys.argv[1:]
    if args not in ([], ["record-constant"], ["record-bursts"]):
        raise SystemExit("Run without arguments to replay both workloads")
    controls()
    for burst in ([args == ["record-bursts"]] if args else [False, True]):
        path = archive(burst)
        if args and path.exists():
            raise FileExistsError(path)
        result = run(burst)
        if args:
            raw = json.dumps(result, separators=(",", ":"), sort_keys=True).encode()
            with path.open("xb") as out:
                out.write(gzip.compress(raw, mtime=0))
        require(result == load(burst), "Changed conclusions or counts")
        print(result["workload"], len(result["cells"]), "cells. Harm differences per shift:",
              result["conviction"], result["reroute"])


if __name__ == "__main__":
    main()
