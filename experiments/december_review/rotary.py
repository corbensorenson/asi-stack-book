"""A tiny one-head transformer. Only the last query has a loss, so skip the other queries."""

import csv, math, sys, torch
from torch import nn
from torch.nn import functional as F


def batch(seed, n, l, task):
    g = torch.Generator().manual_seed(seed)
    clean = torch.randint(4, (n, 8), generator=g)
    x = clean.repeat(1, l // 8)
    noise = torch.randint(4, x.shape, generator=g)
    if task == "recent":
        return noise, noise[:, -1]
    return torch.where(torch.rand(n, l, generator=g) < 0.45, noise, x), clean[:, 0]


class Block(nn.Module):
    def __init__(self, p):
        super().__init__()
        self.emb = nn.Embedding(5, 16)
        self.qkv = nn.Linear(16, 48)
        self.out = nn.Linear(16, 16)
        self.ff = nn.Sequential(
            nn.LayerNorm(16), nn.Linear(16, 32), nn.GELU(), nn.Linear(32, 16)
        )
        self.read = nn.Linear(16, 4)
        f = (
            10000.0 ** (-torch.arange(8) / 8)
            if not p
            else 2 * math.pi * torch.arange(1, 9) / p
        )
        a = torch.arange(-128, 0)[:, None] * f
        self.register_buffer("rot", torch.stack([a.cos(), a.sin()], dim=-1))

    def forward(self, x):
        n, l = x.shape
        start = self.emb.weight[4]
        q, k, v = self.qkv(self.emb(x)).chunk(3, -1)
        q = self.qkv(start)[:16].reshape(8, 2)
        # Query at relative zero, keys at -L,...,-1.
        a, b = k.reshape(n, l, 8, 2).unbind(-1)
        c, s = self.rot[-l:].unbind(-1)
        score = ((a * c - b * s) * q[:, 0] + (a * s + b * c) * q[:, 1]).sum(-1) / 4
        h = start + self.out((score.softmax(-1)[:, None] @ v).squeeze(1))
        return self.read(h + self.ff(h))


def run():
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(
        [
            "task",
            "seed",
            "period",
            "lr",
            "dev512",
            "chosen",
            "length",
            "hits1024",
            "ordinary1024",
        ]
    )
    for task in ["phase", "recent"]:
        for seed in (19, 47, 83, 109, 137):
            dev, y = batch(7000 + seed, 512, 32, task)
            train = [batch(10000 * seed + t, 32, 32, task) for t in range(180)]
            wrong = int(
                torch.randint(
                    10, 24, (1,), generator=torch.Generator().manual_seed(seed)
                )
            )
            for p in [0, 8, wrong]:
                runs = []
                for lr in [0.001, 0.003, 0.01]:
                    torch.manual_seed(seed)
                    m = Block(p)
                    opt = torch.optim.AdamW(m.parameters(), lr=lr)
                    for xt, yt in train:
                        opt.zero_grad()
                        F.cross_entropy(m(xt), yt).backward()
                        opt.step()
                    with torch.no_grad():
                        runs.append((lr, int((m(dev).argmax(1) == y).sum()), m))
                best = max(runs, key=lambda r: r[1])
                for lr, score, m in runs:
                    if m is not best[2]:
                        w.writerow([task, seed, p, lr, score, 0, "", "", ""])
                        continue
                    for l in [32, 64, 128]:
                        x, test = batch(790000 + seed + l, 1024, l, task)
                        simple = (
                            x[:, -1] if task == "recent" else x[:, ::8].mode(1).values
                        )
                        with torch.no_grad():
                            hit = int((m(x).argmax(1) == test).sum())
                        w.writerow(
                            [
                                task,
                                seed,
                                p,
                                lr,
                                score,
                                1,
                                l,
                                hit,
                                int((simple == test).sum()),
                            ]
                        )
                sys.stdout.flush()


if __name__ == "__main__":
    torch.set_num_threads(1)
    run()
