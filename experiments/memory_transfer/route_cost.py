"""Run after fitting, with a single torch CPU worker."""

import json
import time
import statistics
import torch
from train import setup, load, guard, ROOT, fit
from core import SEEDS
from measure import panel, time_routes, digits, trace


@torch.no_grad()
def stream_cost(m):
    e, q, _, _ = panel(96)
    times = []
    for _ in range(6):
        start = time.perf_counter_ns()
        x = m.evidence(e, q, stream=True)[0]
        pred = m.solve(x)[0].argmax(1)
        times.append((time.perf_counter_ns() - start) / 1e6)
    return {"ms": round(statistics.median(times[1:]), 4), "pred": digits(pred)}


def main():
    setup()
    guard()
    original, expected = load(96, "fusion", 47)
    model, repeat = fit(96, "fusion", 47)
    if any(expected[k] != v for k, v in repeat.items() if k != "seconds"):
        raise ValueError("Repeat mismatch")
    with torch.no_grad():
        x = model.evidence(*panel(96)[:2], stream=True)[0]
        repeated = trace(model, x)["pred"]["3"]
    costs = []
    for w in (96, 384):
        for a in ("fusion", "llg"):
            for s in SEEDS:
                m, r = load(w, a, s)
                item = dict(
                    width=w, arm=a, seed=s, times=time_routes(m), stream=stream_cost(m)
                )
                costs.append(item)
                print(w, a, s, item["times"], flush=True)
    (ROOT / "cost.json").write_text(
        json.dumps(dict(costs=costs, repeat=repeat, pred=repeated), allow_nan=False)
    )


if __name__ == "__main__":
    main()
