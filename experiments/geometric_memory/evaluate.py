"""Evaluation only. No parameter updates or selection on held-out labels."""

import math
import statistics
import time
from unittest.mock import patch

import torch
from torch.nn import functional as F
from scipy.stats import spearmanr
from models import REFINE
from panels import VALUE, panels, text_panel


def digits(t):
    return "".join(map(str, t.long().tolist()))


def choice(logits):
    return logits[:, VALUE : VALUE + 5].argmax(-1)


def fake(x, bits):
    lim = 2 ** (bits - 1) - 1
    s = x.abs().max().clamp_min(1e-9) / lim
    return (x / s).round().clamp(-lim, lim) * s


def quantized(m, x, bits):
    linear = F.linear

    def apply(a, w, b=None):
        return linear(fake(a, 8), fake(w, bits), b)

    with patch.object(F, "linear", apply):
        return torch.cat([choice(m(a)[:, -1]) for a in x.split(32)])


def measure(m, x):
    # Fixed prompt batch, full scoring including output projection.
    for _ in range(3):
        m(x)
    times = []
    for _ in range(15):
        start = time.perf_counter_ns()
        m(x)
        times.append((time.perf_counter_ns() - start) / 1e6)
    return round(statistics.median(times), 4)


def adaptive(m, x, y):
    def run(k, kick=False):
        return tuple(
            torch.cat(a) for a in zip(*(m(z, k, kick, probe=True) for z in x.split(32)))
        )

    logits, tension, initial, end = run(3)
    after, _, start_k, end_k = run(3, True)
    p = choice(logits)
    ratio = (end - end_k).flatten(1).norm(dim=1) / (initial - start_k).flatten(1).norm(
        dim=1
    ).clamp_min(1e-9)
    late = choice(run(5)[0])
    rank = tension.argsort(descending=True, stable=True)[: len(p) // 2]
    random = torch.randperm(len(p), generator=torch.Generator().manual_seed(71))[
        : len(rank)
    ]

    def route(ids):
        mask = torch.zeros_like(p, dtype=torch.bool)
        mask[ids] = True
        return digits(mask)

    error = p.ne(y).float()
    rho = (
        spearmanr(tension.numpy(), error.numpy()).statistic
        if error.std() > 0 and tension.std() > 0
        else None
    )
    return dict(
        one=digits(choice(run(1)[0])),
        three=digits(p),
        five=digits(late),
        kick=digits(choice(after)),
        tension=route(rank),
        random=route(random),
        rho=None if rho is None else round(float(rho), 6),
        median_ratio=round(ratio.median().item(), 6),
        closer=int((ratio < 1).sum()),
    )


@torch.no_grad()
def evaluate(model):
    scores = {}
    for name, (xs, ys, old) in panels():
        x = torch.tensor(xs)
        y = torch.tensor(ys) - VALUE
        pred = torch.cat([choice(model(z)[:, -1]) for z in x.split(32)])
        scores[name] = digits(pred)
        if name == "recall32":
            h = torch.cat([model(z, return_hidden=True) for z in x.split(32)])
            scores["peak_rms"] = round(
                float(h.abs().max() / h.square().mean().sqrt()), 6
            )
            scores["ms32"] = measure(model, x[:16])
            scores["w8"] = digits(quantized(model, x, 8))
            scores["w4"] = digits(quantized(model, x, 4))
            if model.arm in REFINE:
                scores["adaptive"] = adaptive(model, x, y)
                assert scores["adaptive"]["three"] == digits(pred)
        if name == "recall128":
            scores["ms128"] = measure(model, x[:16])
    x, y = text_panel()
    swapped = torch.cat((x[:, :-32].roll(1, 0), x[:, -32:]), 1)
    for name, inputs in [
        ("short_bpb", x[:, -32:]),
        ("long_bpb", x),
        ("swap_bpb", swapped),
    ]:
        logits = torch.cat([model(z)[:, -4:, :256] for z in inputs.split(16)])
        bits = F.cross_entropy(
            logits.flatten(0, 1), y.flatten(), reduction="none"
        ) / math.log(2)
        scores[name] = [round(a, 6) for a in bits.view(-1, 4).mean(-1).tolist()]
    return scores
