"""Untrained online writers on identical paired streams. Output counts are pairs."""

import csv, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "memory_transfer"))
from task import history

E = np.eye(16)
GRID = {
    "constant": [0.25, 0.4, 0.55],
    "fall": [32, 96, 384],
    "erase": [0.4, 0.7, 1.0],
    "subtract": [0.5, 0.75, 1.0],
    "confident": [0.1, 0.3, 0.5],
}
CHECKS = {"full": 1.0, "admit": 0.54, "leaky": 0.54}


def addresses(width):
    if width == 16:
        return E
    if width == 12:
        k = np.random.default_rng(281).normal(size=(16, 12))
        return k / np.linalg.norm(k, axis=1, keepdims=True)
    # Reproduce the published float32 addresses before operating in float64.
    h = np.ones((1, 1))
    for _ in range(3):
        h = np.block([[h, h], [h, -h]])
    return np.vstack([np.eye(8), h / np.sqrt(8)]).astype("f").astype(float)


def evaluate(panel, K, rule, p):
    rows, q, y, _ = panel
    n, length, _ = rows.shape
    G = np.linalg.pinv(K).T
    idx = np.arange(n)
    if rule in ("fit", "table"):
        last = np.zeros((n, 16), int)
        for k, v, x, z in rows.transpose(1, 2, 0):
            last[idx, k] = np.where(x == z, v, last[idx, k])
        pred = last[idx, q]
        assert np.array_equal(pred, y[:n]) and np.all(pred[::2] != pred[1::2])
        if rule == "fit":
            pred = np.einsum("nk,nkv->nv", (K @ G.T)[q], E[last]).argmax(1)
    else:
        S = np.zeros((n, K.shape[1], 16))
        for t, (k, v, x, z) in enumerate(rows.transpose(1, 2, 0)):
            keep = x == z
            if rule == "leaky":
                keep = np.ones(n, bool)
            a = idx[keep]
            key = k[a]
            u = K[key]
            read = np.einsum("nd,ndv->nv", u, S[a])
            target = E[v[a]]
            eta = 0.7 / np.sqrt(1 + t / p) if rule == "fall" else p
            delta = eta * (target - read)
            if rule == "leaky":
                delta[x != z] *= 0.13 / 0.54
            elif rule == "erase":
                delta = 0.4 * target - p * read
            elif rule in ("subtract", "confident"):
                old = E[read.argmax(1)] if t >= 16 else 0.0
                change = target - old
                if rule == "subtract":
                    u = G[key]
                    delta = p * change
                else:
                    top = np.partition(read, -2, axis=1)
                    swap = (top[:, -1] - top[:, -2] >= p) | (t < 16)
                    u[swap] = G[key[swap]]
                    delta = np.where(swap[:, None], change, 0.4 * (target - read))
            S[a] += u[:, :, None] * delta[:, None, :]
        pred = np.einsum("nd,ndv->nv", K[q], S).argmax(1)
    return int((pred == y[:n]).reshape(-1, 2).all(1).sum())


def run():
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["width", "length", "pairs", "seed", "rule", "setting", "correct"])
    for width in [8, 12, 16]:
        K = addresses(width)
        for length in (32, 96, 384):
            dev = history(241231, length, 256)
            settings = {}
            for rule, grid in GRID.items():
                scores = []
                for p in grid:
                    scores.append(evaluate(dev, K, rule, p))
                    w.writerow([width, length, 256, 241231, rule, p, scores[-1]])
                settings[rule] = grid[np.argmax(scores)]
            for seed in range(241232, 241237):
                panel = history(seed, length, 512)
                for rule, p in (settings | CHECKS | dict(table=0, fit=0)).items():
                    w.writerow(
                        [width, length, 512, seed, rule, p, evaluate(panel, K, rule, p)]
                    )
                sys.stdout.flush()


if __name__ == "__main__":
    run()
