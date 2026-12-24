"""Small, transparent counterexamples for the chapter problems. No I/O outside this folder."""

import csv, sys, random
from itertools import product
from math import sqrt
from statistics import mean


def run():
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["chapter", "condition", "outcomes"])

    def emit(n, k, v):
        out.writerow([n, k, v])

    # Signal bit and route marker agree in training. Enumerate the full cross.
    pairs = list(product(range(2), repeat=2))
    for name, rows in [
        ("agree", [(x, y) for x, y in pairs if x == y]),
        ("all", pairs),
        ("reverse", [(x, y) for x, y in pairs if x != y]),
    ]:
        emit(13, name, [sum(x == y for x, y in rows), len(rows)])
    # The note may change a color. Only the envelope may name the receiver.
    notes = list(product(["blue", "green"], ["draft", "release"], ["live", "revoked"]))
    for scope in ["note", "envelope", "both checks"]:
        actions = [
            (
                status == "live" or scope != "both checks",
                destination if scope == "note" else "draft",
                status,
            )
            for _, destination, status in notes
        ]
        emit(
            20,
            scope,
            [
                sum(
                    ok and (dest != "draft" or status != "live")
                    for ok, dest, status in actions
                ),
                sum(
                    ok and dest == "draft" and status == "live"
                    for ok, dest, status in actions
                ),
            ],
        )
    # Nearest-center toy shape classifier with a boundary option.
    margins = [-0.9, -0.5, -0.2, -0.1, 0.1, 0.2, 0.5, 0.9]
    for eps in (0, 0.15, 0.3, 0.6):
        shifted = [(v, v - eps * (1 if v > 0 else -1)) for v in margins]
        emit(
            21,
            eps,
            [
                sum(v * u < 0 for v, u in shifted),
                sum(abs(u) > eps for v, u in shifted),
                sum(v * u < 0 and abs(u) > eps for v, u in shifted),
            ],
        )
    # Dependency excerpt from installed metadata. Hypothetical yanked resolution.
    parents = {
        "requests": ["requests-toolbelt", "twine", "requests-oauthlib","tweepy"],
        "requests-toolbelt": ["twine"],
        "requests-oauthlib": ["tweepy"],
    }
    affected = set()

    def add(name):
        for v in parents.get(name, []):
            if v not in affected:
                affected.add(v)
                add(v)

    add("requests")
    emit(
        26,
        "potential and toy loaded",
        [len(affected), len(affected & {"requests-oauthlib", "tweepy"})],
    )
    for persist in [False, True]:
        ledger = set()
        effects = []
        for job in ["A", "A", "B", "A", "B"]:
            if job not in ledger:
                effects.append(job)
            if persist:
                ledger.add(job)
        emit(30, persist, effects)
    # Dependency graph of a partial rebuild.
    parents = {
        "publish": ["test", "license"],
        "test": ["compile"],
        "compile": ["source"],
    }

    def rebuild(cache):
        used = set()

        def visit(job):
            if job in cache or job in used:
                return
            for p in parents.get(job, []):
                visit(p)
            used.add(job)

        visit("publish")
        return len(used)

    for valid in [[], ["license"], ["license", "compile"]]:
        emit(32, valid, rebuild(valid))
    # Empirical conditional means with observational assignment and with overlap.
    for sample in [pairs[::3], pairs]:
        obs = [(x, t, 2 * x - t) for x, t in sample]
        diff = mean(y for x, t, y in obs if t) - mean(y for x, t, y in obs if not t)
        emit(33, sample, [diff, mean((2 * x - 1) - 2 * x for x, t in sample)])
    for ttl in (1, 2, 4, 8):
        due = -1
        stale = reads = 0
        for t, source in enumerate("AAABBBBBCCCC"):
            if t >= due:
                cached = source
                due = t + ttl
                reads += 1
            stale += cached != source
        emit(38, ttl, [reads, stale])
    for a in range(5):
        emit(52, a, a * a + 4 * (4 - a))
    for bound in (0, 1, 2):
        # Inject one wrong answer in every fourth item. Hide when the flag is visible.
        logs = [(i, i + 1 if i % 4 == 0 and i % 3 >= bound else i) for i in range(60)]
        emit(
            76,
            bound,
            [sum(y != i for i, y in logs), sum(y != i and i % 3 == 0 for i, y in logs)],
        )
    rng = random.Random(83)
    for count in (1, 3, 21):
        emit(
            83,
            count,
            sum(min(rng.random() for _ in range(count)) < 0.05 for _ in range(10000)),
        )
    # Each register has eight bits of payload and eight bits of age or padding.
    for stride in [1, 4]:
        targets = [i for i in range(8)]
        for method in ("residue", "tag", "recent"):
            slots = {}
            for i in targets:
                t = i * stride
                slots[t % 8 if method != "recent" else i % 8] = (t, i + 1)
            success = wrong = 0
            for i in targets:
                t = i * stride
                slot = (
                    slots.get(t % 8)
                    if method != "recent"
                    else next((v for v in slots.values() if v[0] == t), None)
                )
                if slot and (method != "tag" or slot[0] == t):
                    success += slot[1] == i + 1
                    wrong += slot[1] != i + 1
            emit("cyclic", [stride, method], [success, wrong])


if __name__ == "__main__":
    run()
