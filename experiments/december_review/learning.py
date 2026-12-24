"""Runnable teaching runs. CPU only. Independent splits, no checkpoints."""

import csv, sys, math
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F


def grok(emit):
    torch.manual_seed(27)
    p = 31
    a, b = torch.cartesian_prod(torch.arange(p), torch.arange(p)).T
    x = F.one_hot(torch.stack((a, b), 1), p).float().flatten(1)
    y = (a + b) % p
    order = torch.randperm(len(y))
    train, test = order[:480], order[480:]
    m = nn.Sequential(nn.Linear(2 * p, 128), nn.ReLU(), nn.Linear(128, p))
    opt = torch.optim.AdamW(m.parameters(), lr=0.01, weight_decay=0.5)
    for t in range(8001):
        if t in [0, 25, 50, 100, 200, 400, 800, 1600, 3200, 6400, 8000]:
            right = (m(x).argmax(1) == y).int()
            emit("modular", t, int(right[train].sum()), int(right[test].sum()))
        if t == 8000:
            break
        opt.zero_grad()
        F.cross_entropy(m(x[train]), y[train]).backward()
        opt.step()


def descent(emit):
    # Minimum norm, nested independent features. Fixed signal in the first eight.
    rng = np.random.default_rng(61)
    for d in (2, 8, 16, 32, 56, 63, 64, 65, 72, 96, 128, 256):
        errors = []
        for seed in range(21):
            g = np.random.default_rng(seed)
            x = g.normal(size=(576, 256))
            y = x[:, :8].sum(1) / math.sqrt(8) + g.normal(size=576) * 0.5
            u, s, v = np.linalg.svd(x[:64, :d], full_matrices=False)
            errs = []
            for lam in [0, 16]:
                beta = v.T @ ((s / (s * s + lam)) * (u.T @ y[:64]))
                errs.append(np.mean((x[64:, :d] @ beta - y[64:]) ** 2))
            errors.append(errs)
        emit("descent", d, *np.round(np.median(errors, 0), 5))


def patch(emit):
    torch.manual_seed(3)

    # Two independent attributes. Only the first determines the label.
    def data():
        x = torch.randn(1024, 6)
        return x, (x[:, :2] > 0).float()

    x, y = data()
    t, z = data()
    enc = nn.Sequential(nn.Linear(6, 12), nn.ReLU())
    read = nn.Linear(12, 1)

    def fit(model, a, b, steps, loss):
        opt = torch.optim.Adam(model.parameters(), lr=0.025)
        for _ in range(steps):
            opt.zero_grad()
            loss(model(a), b).backward()
            opt.step()

    fit(nn.Sequential(enc, read), x, y[:, :1], 300, F.binary_cross_entropy_with_logits)
    h = enc(x).detach()
    held = enc(t).detach()
    sae = nn.Sequential(nn.Linear(12, 24), nn.ReLU(), nn.Linear(24, 12))
    fit(sae, h, h, 600, lambda a, b: F.mse_loss(a, b) + 0.02 * sae[:2](h).mean())
    emit(
        "sae",
        "nonzero and mse",
        round(float((sae[:2](held) > 0).sum(1).float().mean()), 3),
        round(F.mse_loss(sae(held), held).item(), 5),
    )
    base = (read(held) > 0).flatten()
    emit("patch", "original", int((base == z[:, 0]).sum()), len(base))
    for i in (0, 1):
        probe = nn.Linear(12, 1)
        fit(probe, h, y[:, i : i + 1], 250, F.binary_cross_entropy_with_logits)
        hit = int(((probe(held) > 0).flatten() == z[:, i]).sum())
        u = t.clone()
        u[:, i] *= -1
        changed = enc(u)
        emit("patch", i, hit, int(((read(changed) > 0).flatten() != base).sum()))
        # Hold the reconstruction residual fixed, replace one selected coordinate.
        features = sae[:2](h)
        k = int(((features - features.mean(0)).T @ (y[:, i] - 0.5)).abs().argmax())
        delta = (sae[:2](changed) - sae[:2](held))[:, k : k + 1] * sae[2].weight[:, k]
        emit("feature", i, k, int(((read(held + delta) > 0).flatten() != base).sum()))


def forget(emit):
    # Closed-form ridge regressor on random labels. Receipt of deletion
    # changes only the dataset until the fitted coefficients are changed.
    rng = np.random.default_rng(20)
    x = rng.normal(size=(384, 160))
    y = rng.choice([-1, 1], size=384)
    for start in [0, 128]:
        a = x[start:256]
        beta = np.linalg.solve(a.T @ a + np.eye(160), a.T @ y[start:256])
        err = np.abs(x @ beta - y)
        emit(
            "membership",
            start,
            int((err[:128] < 0.5).sum()),
            int((err[256:] < 0.5).sum()),
        )
        emit("retained", start, int((err[128:256] < 0.5).sum()), 128)


if __name__ == "__main__":
    torch.set_num_threads(1)
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["trial", "setting", "first", "second"])
    for fn in [descent, patch, forget, grok]:
        fn(lambda *args: w.writerow(args))
