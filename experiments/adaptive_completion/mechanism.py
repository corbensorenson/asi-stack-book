"""Retrospective table switches. No changes to the original E11 experiment."""
from collections import Counter, defaultdict
from fractions import Fraction
import json
from random import Random
from statistics import mean
import sys

from checker import reference, require, scores
from learner import fit, predict
from lifecycle import ORIGINAL, verify_inputs
import run as e


def shuffle(rows, seed):
    slots = defaultdict(list)
    for i, (_, word) in enumerate(rows):
        slots[word[:2]].append(i)
    result = list(rows)
    rng = Random(seed)
    for stem in sorted(slots):
        indices = slots[stem]
        values = [rows[i][1] for i in indices]
        rng.shuffle(values)
        for i, word in zip(indices, values, strict=True):
            result[i] = [rows[i][0], word]
    require(Counter(w for _, w in rows) == Counter(w for _, w in result), "word counts")
    require([(p, w[:2]) for p, w in rows] == [(p, w[:2]) for p, w in result], "context counts")
    return result


def switches(base, full):
    def table(pairs, fallback):
        return {**{k: v for k, v in fallback.items() if ":" not in k},
                **{k: v for k, v in pairs.items() if ":" in k}}
    return {"fixed": base, "prefix": table(base, full), "pairs": table(full, base), "full": full}


def summarize(differences, sizes):
    rates = [Fraction(100 * d, n) for d, n in zip(differences, sizes, strict=True)]
    omitted = [mean(rates[:i] + rates[i + 1:]) for i in range(len(rates))]
    return {"net": float(sum(differences)), "mean_pp": round(float(mean(rates)), 6),
            "omit_pp": [round(float(x), 6) for x in (min(omitted), max(omitted))],
            "positive_with_omissions": min(omitted + [mean(rates)]) > 0}


def run():
    require(sys.version_info[:2] == (3, 12), "use Python 3.12 for the registered shuffles")
    prior = verify_inputs()
    design = e.digest((e.HERE / "mechanism.md").read_bytes())
    require(design == "1d8a441ee95e495f4e41a9f2a055c451011564f5d2834971cfb63a4567154303", "design drift")
    require(all(prior["tuning"][k][0] == 1 for k in ("fixed", "memory", "refit")), "threshold")
    units = list(e.corpus())
    base = [row for unit in units[:4] for row in unit]
    extra = [row for unit in units[4:12] for row in unit]
    tests = [units[i - 1] for i in e.USE]
    sizes = list(map(len, tests))
    rows = [row for unit in tests for row in unit]
    questions = e.queries(rows)
    gold = [word for _, word in rows]
    old, full = fit(base, 1), fit(base + extra, 1)
    require(old.keys() <= full.keys(), "lost keys")
    models = switches(old, full)
    output = {name: predict(model, questions) for name, model in models.items()}
    for key, training in (("fixed", base), ("full", base + extra)):
        require(output[key] == reference(training, questions, 1), key)
    groups = defaultdict(list)
    for i, (prev, stem) in enumerate(questions):
        key = prev + ":" + stem
        group = "existing" if key in old else "new" if key in full else "fallback"
        groups[group].append(i)
        for arm, source in (("prefix", "fixed" if key in old else "full"),
                            ("pairs", "full" if key in full else "fixed")):
            # For new contexts the prefix-only arm still uses the updated fallback.
            if arm == "prefix" and group == "new":
                continue
            require(output[arm][i] == output[source][i], "switch mismatch")
    fallback = reference(base + extra, questions, 0)
    require(all(output["prefix"][i] == fallback[i] for i in groups["new"]), "new fallback")
    def by_unit(guesses):
        result, start = {}, 0
        for unit, size in zip(e.USE, sizes, strict=True):
            sl = slice(start, start + size)
            result[str(unit)] = scores(gold[sl], output["fixed"][sl], guesses[sl])
            start += size
        require(start == len(guesses), "missing unit")
        return result
    observed = {k: by_unit(v) for k, v in output.items()}
    for name, endpoint in (("fixed", "fixed"), ("full", "refit"), ("full", "memory")):
        require(observed[name] == prior["use"][endpoint], "changed historical endpoint")
    def hits(records):
        return [records[str(n)]["correct"] for n in e.USE]
    contrasts = {}
    for a, b in (("full", "fixed"), ("prefix", "fixed"), ("pairs", "fixed"),
                 ("full", "prefix"), ("full", "pairs")):
        contrasts[a + "-" + b] = summarize(
            [x-y for x, y in zip(hits(observed[a]), hits(observed[b]), strict=True)], sizes)
    interaction, prefix, pairs = [], [], []
    for b, x, y, f in zip(*(hits(observed[k]) for k in ("fixed", "prefix", "pairs", "full")), strict=True):
        interaction.append(f-x-y+b)
        prefix.append(Fraction(x-b+f-y, 2))
        pairs.append(Fraction(y-b+f-x, 2))
        require(prefix[-1] + pairs[-1] == f-b, "incomplete decomposition")
    contrasts.update(interaction=summarize(interaction, sizes),
                     prefix_share=summarize(prefix, sizes), pair_share=summarize(pairs, sizes))
    strata = {k: scores(*([v[i] for i in indices] for v in (gold, output["fixed"], output["full"])))
              for k, indices in groups.items()}
    for field in ("total", "gained", "lost", "correct", "silent"):
        require(sum(row[field] for row in strata.values()) ==
                sum(row[field] for row in observed["full"].values()), "stratum disagreement")
    runs = []
    for seed in range(12):
        shuffled = base + shuffle(extra, seed)
        model = fit(shuffled, 1)
        require(model.keys() == full.keys(), "coverage changed")
        require(all(model[k] == full[k] for k in full if ":" not in k), "prefix changed")
        guesses = predict(model, questions)
        require(guesses == reference(shuffled, questions, 1), "permutation mismatch")
        counts = hits(by_unit(guesses))
        differences = [x-y for x, y in zip(hits(observed["full"]), counts, strict=True)]
        runs.append(dict(seed=seed, correct=counts, full_minus_shuffle=summarize(differences, sizes)))
    return dict(design=design, original=ORIGINAL, code={p: e.digest((e.HERE / p).read_bytes())
                for p in ("mechanism.py", "lifecycle.py")}, units=list(e.USE), scores=observed,
                comparisons=contrasts, strata=strata, full_keys=len(full),
                lookups_per_variant=2*len(rows), permutations=runs)


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
