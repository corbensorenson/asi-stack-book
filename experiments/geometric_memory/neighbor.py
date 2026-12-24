"""Post hoc positional control. Reconstruct the reversed lookup from its seed."""

import gzip
import json
import random
from audit import PACK, audit, require


def records():
    # Independent decoder for the fixed panel. Match the random draw order in
    # panels.draw, including the unused alternate address and filler draws.
    r = random.Random(1997)
    for _ in range(512):
        r.sample(range(8), 4)
        values = r.sample(range(5), 5)[:4]
        index = r.randrange(4)
        r.randrange(1, 4)
        r.choices(range(16), k=118)
        yield str(values[index]), str(values[index + 1]) if index < 3 else None


def counts(data, arm):
    pairs = list(records())
    require(
        "".join(y for y, _ in pairs) == data["gold"]["reverse128"], "labels drifted"
    )
    for r in data["runs"]:
        if r["arm"] != arm:
            continue
        pred = r["scores"]["reverse128"]
        cases = list(zip(pred, pairs, strict=True))
        yield dict(
            arm=arm,
            seed=r["seed"],
            eligible=sum(n is not None for _, n in pairs),
            neighbor=sum(p == n for p, (_, n) in cases),
            correct_with_neighbor=sum(p == y and n is not None for p, (y, n) in cases),
            correct_without_neighbor=sum(p == y and n is None for p, (y, n) in cases),
        )


if __name__ == "__main__":
    data = json.loads(gzip.decompress(PACK.read_bytes()))
    for name in audit(data):
        for row in counts(data, name):
            print(json.dumps(row))
