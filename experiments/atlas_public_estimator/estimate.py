"""Compute paired-world headroom for the public synthetic Atlas example."""
from collections import Counter
from math import floor, ceil
from pathlib import Path
from random import Random
from statistics import mean
import json


def quantile(values, probability):
    ordered = sorted(values)
    at = probability * (len(ordered) - 1)
    low, high = floor(at), ceil(at)
    return ordered[low] + (at - low) * (ordered[high] - ordered[low])


def estimate(data):
    budgets = data["budgets"]
    old, new = tuple(data["original_pool"]), tuple(data["completed_pool"])
    if not old or not set(old) < set(new) or data["provenance"] != "synthetic":
        raise ValueError("Expected synthetic data with a strictly expanded comparator pool")
    worlds = data["worlds"]
    if len({world["id"] for world in worlds}) != len(worlds):
        raise ValueError("World identities must be unique")
    means = {}
    for budget in budgets:
        cohorts = [world["scores"][str(budget)] for world in worlds]
        if any(set(cohort) != {"paid_four", *new} or any(len(rep) != 2 for rep in cohort.values()) for cohort in cohorts):
            raise ValueError(f"Incomplete paired scores at budget {budget}")
        means[budget] = {method: [mean(cohort[method]) for cohort in cohorts] for method in cohorts[0]}
    rng = Random(2026102532)
    draws = [rng.choices(range(len(worlds)), k=len(worlds)) for _ in range(20_000)]
    results = []
    for budget, scores in means.items():
        methods = old, new
        samples = [[], []]
        winners = [Counter(), Counter()]
        for draw in draws:
            values = {method: mean(col[i] for i in draw) for method, col in scores.items()}
            for pool, sample, count in zip(methods, samples, winners, strict=True):
                best = max(pool, key=values.__getitem__)
                sample.append(values["paid_four"] - values[best])
                count[best] += 1
        if any(after > before for before, after in zip(*samples, strict=True)):
            raise AssertionError("Larger comparator pool raised a retained headroom")
        point = {method: mean(col) for method, col in scores.items()}
        row = {"budget": budget}
        for label, pool, sample, count in zip(("original", "completed"), methods, samples, winners, strict=True):
            best = max(pool, key=point.__getitem__)
            value = point["paid_four"] - point[best]
            ordinary = [quantile(sample, .025), quantile(sample, .975)]
            adjusted = [.025 / len(budgets), 1 - .025 / len(budgets)]
            row[label] = dict(best=best, h4=round(value, 8),
                              ordinary=[round(v, 8) for v in ordinary],
                              bonferroni=[round(quantile(sample, p), 8) for p in adjusted],
                              reselected=dict(count), passes=value >= .04 and ordinary[0] > .02)
        results.append(row)
    return dict(provenance="synthetic", worlds=len(worlds), draws=len(draws), seed=2026102532,
                rows=results, decision={label:"proceed" if any(r[label]["passes"] for r in results) else "stop"
                                        for label in ("original", "completed")})


if __name__ == "__main__":
    source = Path(__file__).with_name("worlds.json")
    print(json.dumps(estimate(json.loads(source.read_bytes())), indent=2))
