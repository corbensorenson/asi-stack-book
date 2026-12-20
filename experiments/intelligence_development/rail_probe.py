"""Public split diagnostic and recount, independent of the neural training code."""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
from statistics import median
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE if (HERE/"journeys.py").exists() else HERE.parent/"training_journeys"))
import journeys

MOVES = journeys.MOVES


def overlap(left, right):
    return (len(set(left) & set(right)), len({j[1:] for j in left} & {j[1:] for j in right}))


def fit(observations):
    table = {}
    for (start, *moves), end in observations:
        delta = (int(end)-int(start)) % 7
        if table.setdefault(tuple(moves), delta) != delta:
            raise ValueError("contradictory displacements")
    rules = []
    for offsets in product(range(7), repeat=3):
        rule = dict(zip(MOVES, offsets))
        if all(sum(rule[m] for m in moves) % 7 == delta for moves, delta in table.items()):
            rules.append(rule)
    return table, rules


def compare(train, test):
    table, rules = fit((j, journeys.destination(j)) for j in train)
    scores = Counter(total=len(test), fits=len(rules))
    for j in test:
        moves = j[1:]
        target = journeys.destination(j)
        # If fitting rules disagree on the next answer, abstain.
        possible = {sum(rule[m] for m in moves) % 7 for rule in rules}
        unique = next(iter(possible)) if len(possible) == 1 else None
        for name, delta in [("table", table.get(moves)), ("additive", unique)]:
            if delta is not None:
                scores[name + " covered"] += 1
                scores[name + " correct"] += str((int(j[0])+delta) % 7) == target
    return {name: (scores[name+" correct"], scores[name+" covered"], len(test)) for name in ("table", "additive")} | {
        "overlap": overlap(train, test), "fits": len(rules), "training": len(train)}


def panels():
    groups = journeys.partition()
    train, test = groups["train"], groups["test"]
    pure = [j for j in train if len(set(j[1:])) == 1]
    mixed = [j for j in test if len(set(j[1:])) > 1]
    # Match starts one for one. Use the first unused lexicographic mixed
    # movement string from the training split, without looking at labels.
    matched = []
    for start, *_ in pure:
        matched.append(next(j for j in train if j[0] == start and len(set(j[1:])) > 1
                            and all(j[1:] != old[1:] for old in matched)))
    return {"course": (train, test), "pure": (pure, mixed), "same size": (matched, mixed)}


def express(moves):
    station = 0
    for move in moves:
        # Express east service skips station 1 only on departure from zero.
        station = (station + (2 if station == 0 and move == "east" else
                              {"east": 1, "stay": 0, "west": -1}[move])) % 7
    return station


def timings(path):
    rows = json.loads(path.read_bytes())["requests"]
    if len({tuple(row["journey"]) for row in rows}) != len(rows) or len(rows) != 27:
        raise ValueError("incomplete or repeated request")
    result = {}
    for method in ("arithmetic", "full", "tickets"):
        counts = Counter()
        for row in rows:
            arm = row["arms"][method]
            clocks = arm["ns"]
            if len(clocks) != 31 or any(type(t) is not int or t <= 0 for t in clocks):
                raise ValueError("invalid call series")
            parsed = arm["answer"] in journeys.TICKETS
            exact = journeys.accepts(row["journey"], arm["answer"])
            timely = sum(t <= 50_000 for t in clocks)
            counts.update(requests=1, calls=len(clocks), parsed=len(clocks)*parsed, exact=len(clocks)*exact,
                          timely=timely, both=timely*exact, late=len(clocks)-timely,
                          ever_late=timely < len(clocks), median_late=median(clocks) > 50_000)
        result[method] = dict(counts)
    return result


if __name__ == "__main__":
    groups = journeys.partition()
    for a, b in combinations(groups, 2):
        print(a, b, "exact pairs, strings", overlap(groups[a], groups[b]))
    for name, (train, test) in panels().items():
        print(name, "correct, covered, total", compare(train, test))
    for moves in [("east", "west", "stay"), ("west", "east", "stay")]:
        print("express", moves, express(moves))
    folder = HERE if (HERE/"run.json").exists() else HERE.parent/"journey_capstone"
    for name in ("run", "repeat"):
        print(name, "31 calls per request", timings(folder/(name + ".json")))
