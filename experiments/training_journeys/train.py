"""CPU-only teaching experiment. All data, model weights and draws originate locally."""
from copy import deepcopy
from hashlib import sha256
import json
import math
from pathlib import Path
import platform
import resource
import sys
import time

import torch
from torch import nn
from torch.nn import functional as F

from journeys import (HERE, PLAN_HASH, VOCAB, ID, TICKETS, accepts, baselines,
                      destination, examples, partition, protocol)


class Model(nn.Module):
    def __init__(self):
        super().__init__()
        self.words = nn.Embedding(len(VOCAB), 16, padding_idx=0)
        self.hidden = nn.Linear(80, 64)
        self.head = nn.Linear(64, len(VOCAB))

    def forward(self, tokens):
        h = self.hidden(self.words(tokens).flatten(1)).tanh()
        logits = self.head(h)
        if hasattr(self, "down"):
            logits = logits + self.up(self.down(h))
        return logits

    def adapter(self):
        self.requires_grad_(False)
        self.down = nn.Linear(64, 4, bias=False)
        self.up = nn.Linear(4, len(VOCAB), bias=False)
        nn.init.zeros_(self.up.weight)


def identity(model):
    h = sha256()
    for k, value in model.state_dict().items():
        h.update(k.encode())
        h.update(value.detach().numpy().tobytes())
    return h.hexdigest()


def batch(items, tag):
    rows = [example for j in items for example in examples(j, tag)]
    x, y = zip(*rows)
    return torch.tensor(x), torch.tensor(y)


def margin(scores, y):
    # Both responses have one token, so log-normalizers cancel.
    other = (y - ID["@0"] + 1) % 7 + ID["@0"]
    return (scores.gather(1, y[:, None]) - scores.gather(1, other[:, None])).flatten()


def reinforce(scores, items, random):
    draws = torch.multinomial(scores.softmax(-1), 1, generator=random)
    rewards = torch.tensor([float(accepts(item, VOCAB[token]))
                            for item, token in zip(items, draws.flatten().tolist())])
    baseline = (rewards.sum() - rewards) / (len(items) - 1)
    chosen = scores.log_softmax(-1).gather(1, draws).flatten()
    return -((rewards - baseline).detach() * chosen).mean(), int(rewards.sum())


@torch.no_grad()
def evaluate(model, groups):
    def predictions(items, tag):
        x, _ = batch(items, tag)
        return [VOCAB[i] for i in model(x).argmax(-1).tolist()]

    test = groups["test"]
    answers = predictions(test, "ask")
    val = groups["validation"]
    route_x, route_y = batch(test, "route")
    scores = model(route_x)
    raw = scores.argmax(-1).view(-1, 6)[:, 4]
    x, y = batch(test, "ask")
    return dict(answers=answers,
                exact=sum(accepts(j, a) for j, a in zip(test, answers)),
                formatted=sum(a in TICKETS for a in answers),
                destination=sum(a.lstrip("@") == destination(j) for j, a in zip(test, answers)),
                raw=sum(VOCAB[i] == destination(j) for j, i in zip(test, raw.tolist())),
                detour=sum(accepts(j, a, True) for j, a in zip(test, predictions(test, "detour"))),
                valid=sum(accepts(j, a) for j, a in zip(val, predictions(val, "ask"))),
                pair_wins=int((margin(model(x), y) > 0).sum()),
                route_nats=round(F.cross_entropy(scores, route_y).item(), 6))


def update(parent, name, groups, cfg, seed):
    streams = {"pretrain": 0, "sft": 1, "adapter": 1, "preference": 2,
               "imitation": 2, "rl": 3, "new_only": 4, "replay": 4}
    rng = torch.Generator().manual_seed(1000 * seed + streams[name])
    sampler = torch.Generator().manual_seed(1000 * seed + 99)
    model = deepcopy(parent)
    if name == "adapter":
        model.adapter()
    params = [w for w in model.parameters() if w.requires_grad]
    opt = torch.optim.AdamW(params, lr=cfg["learning_rate"], weight_decay=0.)
    train = groups["train"]
    steps = cfg["steps"][name]
    curve, successes = [], 0
    for t in range(1, steps + 1):
        idx = torch.randint(len(train), (cfg["batch"],), generator=rng)
        items = [train[i] for i in idx.tolist()]
        mode = {"pretrain": "route", "new_only": "detour", "replay": "detour"}.get(name, "ask")
        x, y = batch(items, mode)
        if name == "replay":
            x[::3], y[::3] = batch(items[::3], "ask")
        opt.zero_grad(set_to_none=True)
        scores = model(x)
        if name == "preference":
            with torch.no_grad():
                reference = margin(parent(x), y)
            loss = -F.logsigmoid(.5 * (margin(scores, y) - reference)).mean()
        elif name == "rl":
            loss, passed = reinforce(scores, items, sampler)
            successes += passed
        else:
            loss = F.cross_entropy(scores, y)
        if not math.isfinite(loss.item()):
            raise ValueError("Nonfinite loss")
        if t in (1, steps // 2, steps):
            curve.append([t, round(loss.item(), 7)])
        loss.backward()
        if not all(torch.isfinite(p.grad).all() for p in params):
            raise ValueError("Nonfinite gradient")
        opt.step()
    return model, dict(loss=curve, rows=steps * len(items), targets=steps * len(y),
                       responses_per_target=2 if name == "preference" else 1,
                       sampled_hits=successes if name == "rl" else None)


def run():
    cfg, groups = protocol(), partition()
    torch.set_num_threads(cfg["cpu_threads"])
    torch.use_deterministic_algorithms(True)
    graph = {"pretrain": "random", "sft": "pretrain", "adapter": "pretrain",
             "preference": "sft", "imitation": "sft", "rl": "preference",
             "new_only": "rl", "replay": "rl"}
    started = time.perf_counter()
    trials, times = {}, {}
    for seed in cfg["seeds"]:
        torch.manual_seed(seed)
        models = {}
        records = trials[str(seed)] = {}
        timing = times[str(seed)] = {}
        for name in ["random", *graph]:
            start = time.perf_counter()
            parent = graph.get(name)
            if parent is None:
                model, details = Model(), {}
            else:
                previous = records[parent]["weights"]
                model, details = update(models[parent], name, groups, cfg, seed)
                if previous != identity(models[parent]):
                    raise ValueError("Parent mutated")
            models[name] = model
            records[name] = dict(parent=parent, weights=identity(model),
                                 parameters=sum(p.numel() for p in model.parameters() if p.requires_grad),
                                 weight_bytes=sum(p.numel()*p.element_size() for p in model.parameters()),
                                 metrics=evaluate(model, groups), **details)
            timing[name] = round(time.perf_counter()-start, 5)
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    cost = dict(seconds=round(time.perf_counter()-started, 4), stage_seconds=times,
                max_rss_bytes=rss if sys.platform == "darwin" else rss*1024,
                platform=sys.platform, architecture=platform.machine(),
                python=platform.python_version(), torch=str(torch.__version__))
    files = {name: sha256((HERE/name).read_bytes()).hexdigest() for name in ("train.py", "journeys.py")}
    return dict(protocol=PLAN_HASH, source=files, controls=baselines(groups), runs=trials, cost=cost)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Specify a new JSON output file outside the source directory.")
    target = Path(sys.argv[1]).resolve()
    if target.parent == HERE or HERE in target.parents or target.exists():
        sys.exit("Choose a new output path outside the lab.")
    with target.open("x") as stream:
        json.dump(run(), stream, indent=2, allow_nan=False)
        stream.write("\n")
