"""Deterministic register streams. No model sees the paired labels."""

import numpy as np


def history(seed, length, n):
    rng = np.random.default_rng(seed)
    keys = rng.integers(16, size=(n, length))
    keys[:, :16] = rng.random((n, 16)).argsort(axis=1)
    query = rng.integers(16, size=n)
    order = np.arange(n)
    pos = rng.integers(16, length - 8, size=n)
    pos[::2] = rng.integers(length - 8, length, size=len(pos[::2]))
    keys[order, pos] = query
    value = rng.integers(16, size=keys.shape)
    a, b = rng.integers(2, size=(2, n, length))
    b[:, :16] = a[:, :16]
    later = (keys == query[:, None]) & (np.arange(length) > pos[:, None])
    b[later] = 1 - a[later]
    valid = a == b
    before = np.where(
        valid & (keys == query[:, None]) & (np.arange(length) < pos[:, None]),
        np.arange(length),
        -1,
    ).max(1)
    old = value[order, before]
    value[order, pos] = (old + rng.integers(1, 16, size=n)) % 16
    b[order, pos] = a[order, pos]
    rows = np.stack([keys, value, a, b], -1).repeat(2, axis=0)
    rows[2 * order + 1, pos, 3] ^= 1
    q = query.repeat(2)
    k, v, left, right = rows.transpose(2, 0, 1)
    i = np.arange(2 * n)

    def lookup(ask):
        j = length - 1 - ((k == ask[:, None]) & (left == right))[:, ::-1].argmax(1)
        return v[i, j]

    y = lookup(q)
    return rows, q, np.concatenate((y, lookup(y))), pos


def oracle(events, key):
    book = [None] * 16
    for k, v, x, y in events:
        if x == y:
            book[k] = v
    return book[key], book[book[key]]


def encode(row, layout):
    result = []
    for i, event in enumerate(row):
        order = ((0, 1, 2, 3), (1, 0, 3, 2), (2, 1, 3, 0))[
            layout if layout < 2 else (i + 1) % 3
        ]
        result.extend(16 * j + int(event[j]) for j in order)
        result.append(64)
    return result


def parse(tokens):
    events = []
    fields = {}
    for token in tokens:
        if token == 64:
            if set(fields) != set(range(4)):
                raise ValueError("Incomplete event")
            events.append(tuple(fields[j] for j in range(4)))
            fields = {}
        else:
            slot, value = divmod(token, 16)
            if slot in fields or slot > 3 or slot < 0 or (slot >= 2 and value >= 2):
                raise ValueError("Malformed field")
            fields[slot] = value
    if fields:
        raise ValueError("Missing delimiter")
    return events


TEST = {32: 7684, 96: 4519}
DEV = 8377
