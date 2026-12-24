import random
import torch
from corpus import corpus

KEY, VALUE, PLUS, MINUS, ASK, FILL = 256, 264, 269, 270, 271, 272


def draw(r, length, mode="mixed"):
    keys = r.sample(range(KEY, KEY + 8), 4)
    values = r.sample(range(VALUE, VALUE + 5), 5)
    i = r.randrange(4)
    other = (i + r.randrange(1, 4)) % 4
    kind = r.choice(["recall", "overwrite", "preserve"]) if mode == "mixed" else mode
    pairs = list(zip(keys, values))
    if kind in ("overwrite", "preserve"):
        pairs.append((keys[i if kind == "overwrite" else other], values[4]))
    tokens = [a for k, v in pairs for a in ((v, k) if kind == "reverse" else (k, v))]
    # All four original records and the optional edit precede the filler.
    filler = r.choices(range(FILL, FILL + 16), k=length - len(tokens) - 2)
    return (
        tokens + filler + [ASK, keys[i]],
        values[4 if kind == "overwrite" else i],
        values[i],
    )


def expr(r, n, chain=False):
    if n == 0:
        a = r.randrange(5)
        return [VALUE + a], a
    m = n - 1 if chain else r.randrange(n)
    op = r.choice([PLUS, MINUS])
    left, a = expr(r, m, chain)
    right, b = expr(r, n - 1 - m, chain)
    return [op] + left + right, (a + b if op == PLUS else a - b) % 5


def formula(r, kind):
    n = (
        10
        if kind == "chain"
        else r.randint(7, 10)
        if kind == "deep"
        else r.randint(1, 3)
    )
    x, y = expr(r, n, kind == "chain")
    return [FILL] * (31 - len(x)) + x + [ASK], VALUE + y, 0


def batches(seed):
    r = random.Random(seed)
    data = corpus("train")[1]
    while True:
        starts = [r.randrange(len(data) - 32) for _ in range(8)]
        seq = [list(data[i : i + 33]) for i in starts]
        sym = [draw(r, 32) for _ in range(16)] + [formula(r, "short") for _ in range(8)]
        yield (
            torch.tensor([s[:-1] for s in seq] + [s[0] for s in sym]),
            torch.tensor([s[1:] for s in seq]),
            torch.tensor([s[1] for s in sym]),
        )


def panels():
    for length in (32, 128):
        for mode in ("recall", "overwrite", "preserve", "reverse"):
            r = random.Random(1997)
            yield (
                mode + str(length),
                list(zip(*(draw(r, length, mode) for _ in range(512)))),
            )
    for kind in ("short", "deep", "chain"):
        r = random.Random(2001)
        yield kind, list(zip(*(formula(r, kind) for _ in range(512))))


def text_panel():
    data = corpus("test")[1]
    rows = torch.tensor(
        [
            list(data[i : i + 129])
            for i in random.Random(2002).sample(range(len(data) - 128), 256)
        ]
    )
    return rows[:, :-1], rows[:, -4:]
