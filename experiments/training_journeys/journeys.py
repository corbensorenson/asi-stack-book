"""A finite language, independent answer checker and inspectable training examples."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLAN_HASH = "fd012cf7fc1209e8c463beba992cc80d5aebaa54ca633a7451a3f298f2073d7f"
MOVES = ("east", "stay", "west")
NUMBERS = tuple(map(str, range(7)))
TICKETS = tuple("@" + n for n in NUMBERS)
VOCAB = ("<pad>", "<end>", "route", "ask", "detour") + MOVES + NUMBERS + TICKETS
ID = {word: i for i, word in enumerate(VOCAB)}


def protocol():
    raw = (HERE / "protocol.json").read_bytes()
    if sha256(raw).hexdigest() != PLAN_HASH:
        raise ValueError("Design changed. Preserve the original run and version the replacement.")
    return json.loads(raw)


def partition():
    splits = {"train": [], "validation": [], "test": []}
    for i, moves in enumerate(product(MOVES, repeat=3)):
        for start in range(7):
            split = {0: "test", 1: "validation"}.get((start - i) % 7, "train")
            splits[split].append((str(start), *moves))
    require_partition(splits)
    return splits


def require_partition(groups):
    items = [item for rows in groups.values() for item in rows]
    universe = set(product(NUMBERS, MOVES, MOVES, MOVES))
    if (len(items) != len(universe) or set(items) != universe or
            {k: len(v) for k, v in groups.items()} != {"train": 135, "validation": 27, "test": 27}):
        raise ValueError("Duplicate, missing or misallocated journey")


def destination(journey, reverse=False):
    start, *moves = journey
    delta = moves.count("east") - moves.count("west")
    return str((int(start) + (-delta if reverse else delta)) % 7)


def accepts(journey, response, reverse=False):
    """Traverse the ring instead of trusting the label calculation."""
    if response not in TICKETS:
        return False
    place = int(journey[0])
    for action in journey[1:]:
        if action != "stay":
            forward = (action == "east") != reverse
            place = ((1, 2, 3, 4, 5, 6, 0) if forward else (6, 0, 1, 2, 3, 4, 5))[place]
    return response == TICKETS[place]


def examples(journey, mode):
    """Yield the five preceding tokens and one supervised target."""
    if mode not in ("route", "ask", "detour"):
        raise ValueError("Unknown prompt")
    answer = destination(journey, mode == "detour")
    if mode == "route":
        words = (mode, *journey, answer, "<end>")
        positions = range(1, len(words))
    else:
        words = (mode, *journey, "@" + answer)
        positions = (5,)
    for pos in positions:
        before = (("<pad>",) * 5 + words[:pos])[-5:]
        yield [ID[t] for t in before], ID[words[pos]]


def baselines(groups):
    def mode(rows):
        counts = Counter(destination(x) for x in rows)
        return "@" + max(NUMBERS, key=lambda n: counts[n])

    train = groups["train"]
    common = mode(train)
    conditional = {n: mode([x for x in train if x[0] == n]) for n in NUMBERS}
    return {rule: sum(accepts(x, predict(x)) for x in groups["test"])
            for rule, predict in (("majority", lambda x: common),
                                  ("given_start", lambda x: conditional[x[0]]),
                                  ("arithmetic", lambda x: "@" + destination(x)))}
