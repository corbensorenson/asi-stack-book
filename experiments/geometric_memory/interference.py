"""A public signal/background oracle, independent of the training benchmark."""

import numpy as np


def trial():
    rng = np.random.default_rng(947)
    n = 256
    # Four known, orthogonal addresses. Identity values, then key 0 changes to value 4.
    base = np.eye(16, 5)
    base[4] = 0
    edited = base.copy()
    edited[0] = np.eye(5)[4]
    states = {
        name: np.broadcast_to(base, (n, 16, 5)).copy()
        for name in ("add", "dense", "weak", "skip")
    }
    rows = {}

    def record(tag, target):
        for name, state in states.items():
            err = state[:, :4] - target[None, :4]
            scores = state[:, 0, :]
            expected = target[0].argmax()
            rows[name + "_" + tag] = [
                int(np.sum(scores.argmax(1) == expected)),
                int(np.sum(state[:, 1:4].argmax(-1) == np.arange(1, 4))),
                round(float(np.mean(err**2)), 7),
            ]

    for i in range(1025):
        if i == 512:
            record("before", base)
            for name, s in states.items():
                if name != "add":
                    s[:, 0] = 0
                s[:, 0, 4] += 1
            record("edit", edited)
            continue
        k = rng.normal(size=(n, 16))
        k /= np.linalg.norm(k, axis=1, keepdims=True)
        v = np.eye(5)[rng.integers(0, 5, n)]
        for name, beta in (("add", 0.95), ("dense", 0.95), ("weak", 0.05)):
            s = states[name]
            delta = v if name == "add" else v - np.einsum("nd,ndv->nv", k, s)
            s += beta * k[:, :, None] * delta[:, None, :]
    record("after", edited)
    return rows


if __name__ == "__main__":
    import json

    print(json.dumps(trial(), sort_keys=True, indent=1))
