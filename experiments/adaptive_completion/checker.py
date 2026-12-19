"""Independent prediction reconstruction and qualification. No learner imports."""
from collections import defaultdict
from fractions import Fraction
from statistics import mean


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def reference(examples, queries, minimum, rare=False):
    # Build sorted lists instead of a count table. First tied word wins.
    from itertools import groupby
    bins = defaultdict(list)
    for prior, target in examples:
        bins[(None, target[:2])].append(target)
        if prior:
            bins[(prior, target[:2])].append(target)
    choices = {}
    for key, words in bins.items():
        if key[0] is not None and (not minimum or len(words) < minimum):
            continue
        pairs = [(len(list(group)), w) for w, group in groupby(sorted(words))]
        choices[key] = (min if rare else max)(pairs, key=lambda x: x[0])[1]
    return [choices.get((prev, stem), choices.get((None, stem))) for prev, stem in queries]


def scores(targets, baseline, guesses):
    require(len(targets) == len(baseline) == len(guesses) > 0, "missing predictions")
    old = {i for i, x in enumerate(baseline) if x == targets[i]}
    new = {i for i, x in enumerate(guesses) if x == targets[i]}
    return dict(total=len(targets), correct=len(new), silent=guesses.count(None),
                gained=len(new - old), lost=len(old - new))


def decision(rows, units):
    require(len(units) == 5 and sorted(rows) == list(units), "missing units")
    changes = [Fraction(100 * (r["gained"] - r["lost"]), r["total"]) for r in rows.values()]
    leave = [mean(changes[:i] + changes[i+1:]) for i in range(5)]
    return dict(mean_pp=round(float(mean(changes)), 5),
                unit_pp=[round(float(x), 5) for x in changes],
                omit_one_pp=[round(float(x), 5) for x in (min(leave), max(leave))],
                passed=mean(changes) >= 1 and min(changes) >= -1 and sum(x > 0 for x in changes) >= 4)
