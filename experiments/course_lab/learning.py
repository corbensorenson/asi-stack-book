"""Learning investigations for The ASI Stack. Python 3.12.

Put this file and learning.json beside check.py in the unpacked course v1.
python3 -ISB learning.py       recount without packages
python3 -B learning.py --fresh repeat on CPU with PyTorch and NumPy
"""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
LABS = HERE / "experiments" if (HERE / "experiments").is_dir() else HERE.parent
sys.path[:0] = [str(LABS / path) for path in ("training_journeys", "inference_lab")]
import journeys as rail  # noqa: E402 - course archive layout

STEPS = (0, 1, 5, 25, 50, 100)
DATA = HERE / "learning.json"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def archive():
    return json.loads((LABS / "training_journeys/results.json").read_bytes())["runs"]["13"]


def panel(torch, tr):
    """Instrument supervised training without calling the original test evaluator."""
    cfg, groups = rail.protocol(), rail.partition()
    torch.manual_seed(13)
    model, _ = tr.update(tr.Model(), "pretrain", groups, cfg, 13)
    run = archive()
    require(tr.identity(model) == run["pretrain"]["weights"], "Pretraining endpoint differs")
    opt = torch.optim.AdamW(model.parameters(), lr=cfg["learning_rate"], weight_decay=0.0)
    rng = torch.Generator().manual_seed(13001)
    x, y = tr.batch(groups["validation"], "ask")
    records = []
    for step in range(cfg["steps"]["sft"] + 1):
        if step in STEPS:
            with torch.no_grad():
                probs = model(x).softmax(-1)
                correct = probs.gather(1, y[:, None]).flatten()
                records.append(
                    dict(
                        step=step,
                        tokens=probs.argmax(1).tolist(),
                        p=[round(v, 7) for v in correct.tolist()],
                    )
                )
        if step == cfg["steps"]["sft"]:
            break
        idx = torch.randint(len(groups["train"]), (cfg["batch"],), generator=rng)
        a, b = tr.batch([groups["train"][i] for i in idx.tolist()], "ask")
        opt.zero_grad(set_to_none=True)
        torch.nn.functional.cross_entropy(model(a), b).backward()
        opt.step()
    require(tr.identity(model) == run["sft"]["weights"], "Supervised endpoint differs")
    return dict(
        parent=run["pretrain"]["weights"], endpoint=tr.identity(model), observations=records
    )


def diagnose(torch, tr):
    """Plant one error at a time. Work on separate embedding occurrences."""
    torch.manual_seed(13)
    model = tr.Model().double()
    rows = rail.partition()["train"][:2]
    x, y = tr.batch(rows, "ask")
    uniform = torch.nn.functional.cross_entropy(
        torch.zeros(2, len(rail.VOCAB), dtype=torch.float64), y
    )
    import math

    require(abs(uniform.item() - math.log(len(rail.VOCAB))) < 1e-12, "Uniform loss")
    print(
        "Batch",
        [
            ([rail.VOCAB[i] for i in row], rail.VOCAB[label])
            for row, label in zip(x.tolist(), y.tolist())
        ],
    )

    def aligned(labels):
        return all(rail.accepts(r, rail.VOCAB[i]) for r, i in zip(rows, labels.tolist()))

    require(aligned(y) and not aligned(y.flip(0)), "Target swap escaped")

    def cross_row(mix):
        words = model.words(x)
        hidden = words.flatten(1)
        if mix:
            hidden = hidden.reshape(2, 2, 40).transpose(0, 1).reshape(2, 80)
        score = model.head(model.hidden(hidden).tanh())[0, y[0]]
        (grad,) = torch.autograd.grad(score, words)
        return grad[1].norm().item()

    clean, mixed = cross_row(False), cross_row(True)
    require(clean == 0 < mixed, "Row mixing escaped")
    return [clean, round(mixed, 7)]


def cache(torch):
    import itinerary as lab

    cfg = lab.PLAN["target"]
    torch.manual_seed(cfg["seed"])
    model = lab.Machine(cfg["width"], cfg["heads"], cfg["layers"]).double().eval()
    row = lab.inputs("train")[0]
    x = torch.tensor([row])
    target = torch.tensor([lab.rule(row)[0]])

    def run(mode):
        model.zero_grad(set_to_none=True)
        if mode == "full":
            scores, _ = model(x)
        else:
            _, state = model(x[:, :-1])
            if mode == "detached":
                state = tuple((k.detach(), v.detach()) for k, v in state)
            scores, _ = model(x[:, -1:], state)
        logits = scores[:, -1]
        loss = torch.nn.functional.cross_entropy(logits, target)
        loss.backward()
        grad = torch.cat([p.grad.flatten() for p in model.parameters()])
        return logits.detach(), loss.item(), grad, model.pos.weight.grad[:4].norm().item()

    full = run("full")
    records = {}
    for mode in ("full", "connected", "detached"):
        z, loss, g, prefix = full if mode == "full" else run(mode)
        dz, dg = (z - full[0]).abs().max().item(), (g - full[2]).norm().item()
        require(dz < 1e-10, "Scores changed")
        if mode == "detached":
            require(prefix == 0 and dg > 1e-6, "Detachment escaped")
        else:
            require(prefix > 0 and dg < 1e-10, "Gradient mismatch")
        records[mode] = dict(
            loss=round(loss, 7), prefix=round(prefix, 7), score_error=dz, gradient_error=dg
        )
    return records


def treatments():
    from itertools import product

    return product((45, 135), ("tanh", "relu"), ("SGD", "AdamW"), (13, 37, 73))


def compare_recipes(torch, tr):
    """Two budgets in each of 24 paired runs. No pretraining or selection."""
    import random

    groups = rail.partition()
    random.Random(19).shuffle(groups["train"])
    a, _ = tr.batch(groups["validation"], "ask")
    results = {}
    for size, activation, recipe, seed in treatments():
        torch.manual_seed(seed)
        model = tr.Model()
        activation_fn = torch.tanh if activation == "tanh" else torch.relu
        opt = (
            torch.optim.SGD(model.parameters(), lr=0.1)
            if recipe == "SGD"
            else torch.optim.AdamW(model.parameters(), lr=0.003, weight_decay=0.0)
        )
        stream = torch.Generator().manual_seed(seed + 1000)

        def forward(x):
            latent = model.hidden(model.words(x).flatten(1))
            return model.head(activation_fn(latent))

        for step in range(1, 101):
            index = (torch.rand(45, generator=stream, dtype=torch.float64) * size).long()
            x, y = tr.batch([groups["train"][i] for i in index.tolist()], "ask")
            opt.zero_grad(set_to_none=True)
            loss = torch.nn.functional.cross_entropy(forward(x), y)
            require(torch.isfinite(loss).item(), "Nonfinite recipe loss")
            loss.backward()
            opt.step()
            if step in (25, 100):
                with torch.no_grad():
                    key = f"{size}-{activation}-{recipe}-{step}-{seed}"
                    results[key] = forward(a).argmax(1).tolist()
    return results


def scores(saved):
    rows = rail.partition()["validation"]
    expected = {f"{n}-{a}-{r}-{t}-{s}" for n, a, r, s in treatments() for t in (25, 100)}
    require(set(saved) == expected, "Unpaired recipe")
    results = {}
    for key in sorted(saved):
        ids = saved[key]
        require(
            len(ids) == len(rows) and all(type(i) is int and 0 <= i < len(rail.VOCAB) for i in ids),
            "Bad recipe row",
        )
        results[key] = {
            i for i, (r, token) in enumerate(zip(rows, ids)) if rail.accepts(r, rail.VOCAB[token])
        }
    return results


def recipe_table(saved):
    results = scores(saved)
    for n, a, r, seed in treatments():
        if seed == 13:
            cells = [
                " / ".join(str(len(results[f"{n}-{a}-{r}-{t}-{s}"])) for s in (13, 37, 73))
                for t in (25, 100)
            ]
            yield f"| {n} | {a} | {r} | {cells[0]} | {cells[1]} |"


def compare_pairs(saved):
    """Vary one factor at a time. Multiple contrasts reuse the same requests."""
    runs = scores(saved)
    for axis, low, high in (
        (0, "45", "135"),
        (1, "tanh", "relu"),
        (2, "SGD", "AdamW"),
        (3, "25", "100"),
    ):
        totals = Counter()
        for key, before in runs.items():
            labels = key.split("-")
            if labels[axis] != low:
                continue
            labels[axis] = high
            after = runs["-".join(labels)]
            totals.update(
                dict(
                    kept=len(before & after),
                    gained=len(after - before),
                    lost=len(before - after),
                    better=int(len(after) > len(before)),
                    tied=int(len(after) == len(before)),
                    worse=int(len(after) < len(before)),
                )
            )
        yield low, high, totals


REVIEW = {
    ("New", 10): ("100T11TT", "111100TT"),
    ("New", 60): ("1101110T", "1111100T"),
    ("Practiced", 10): ("1011110T", "1111011T"),
    ("Practiced", 60): ("10111111", "11110110"),
}


def reviewers(before, after):
    model = "11110000"
    require(all(len(s) == 8 and set(s) <= set("10T") for s in (before, after)), "Lost review row")
    solo = {i for i, v in enumerate(before) if v == "1"}
    team = {i for i, v in enumerate(after) if v == "1"}
    machine = {i for i, v in enumerate(model) if v == "1"}
    return dict(
        alone=len(solo),
        assisted=len(team),
        rescued=len(team - solo),
        lost=len(solo - team),
        timeouts=(before.count("T"), after.count("T")),
        human_only=len(solo - machine),
        machine_only=len(machine - solo),
        both_missed=8 - len(solo | machine),
    )


def fresh():
    import torch
    import train

    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    return dict(
        torch=str(torch.__version__),
        panel=panel(torch, train),
        mixing=diagnose(torch, train),
        cache=cache(torch),
        recipes=compare_recipes(torch, train),
    )


def recount(data):
    p = data["panel"]
    ref = archive()
    require(
        (p["parent"], p["endpoint"]) == (ref["pretrain"]["weights"], ref["sft"]["weights"]),
        "Wrong lineage",
    )
    require([r["step"] for r in p["observations"]] == list(STEPS), "Missing step")
    rows = rail.partition()["validation"]
    constant = Counter(rail.destination(r) for r in rail.partition()["train"]).most_common(1)[0][0]
    print(
        "Training majority",
        constant,
        "validation hits",
        sum(rail.accepts(r, "@" + constant) for r in rows),
    )
    print("Step, formatted, exact, retained, gained, lost, still wrong")
    previous = None
    report = []
    for row in p["observations"]:
        ids, probs = row["tokens"], row["p"]
        require(len(ids) == len(probs) == len(rows) == 27, "Incomplete panel")
        require(all(type(i) is int and 0 <= i < len(rail.VOCAB) for i in ids), "Invalid token")
        answers = [rail.VOCAB[i] for i in ids]
        hits = {i for i, (r, a) in enumerate(zip(rows, answers)) if rail.accepts(r, a)}
        require(
            all(
                0 <= prob <= 1 and (prob >= 1 / 22 - 1e-7 if i in hits else prob <= 0.5000001)
                for i, prob in enumerate(probs)
            ),
            "Impossible correct probability",
        )
        line = [row["step"], sum(a in rail.TICKETS for a in answers), len(hits)]
        if previous is not None:
            line += [
                len(previous & hits),
                len(hits - previous),
                len(previous - hits),
                27 - len(hits | previous),
            ]
        print(*line)
        report.append(line)
        previous = hits
    c = data["cache"]
    require(
        all(0 <= r["score_error"] < 1e-10 and r["loss"] == c["full"]["loss"] for r in c.values()),
        "Cache forward",
    )
    require(
        c["full"]["prefix"] == c["connected"]["prefix"] > 0 == c["detached"]["prefix"]
        and c["connected"]["gradient_error"] < 1e-10 < 1e-6 < c["detached"]["gradient_error"],
        "Cache backward",
    )
    require(data["mixing"][0] == 0 < data["mixing"][1], "Mixing control")
    return report


def route_ceiling():
    """Give one deterministic answer for each indistinguishable group."""
    groups = {}
    for start, *moves in rail.partition()["train"]:
        position = int(start)
        stops = []
        for move in moves:
            position = (position + {"east": 1, "stay": 0, "west": -1}[move]) % 7
            stops.append(position)
        key = start, tuple(sorted(moves))
        require(rail.accepts((start, *moves), "@" + str(position)), "Wrong walk")
        require(int(rail.destination((start, *key[1]))) == position, "Counts disagree")
        groups.setdefault(key, []).append(tuple(stops))

    def ceiling(label):
        return sum(max(Counter(map(label, paths)).values()) for paths in groups.values())

    return (
        len(groups),
        sum(len(set(v)) > 1 for v in groups.values()),
        ceiling(lambda y: y[-1]),
        ceiling(tuple),
    )


def platform(hits):
    """Balanced true platform. Of four equally likely draws, hits report it."""
    require(0 <= hits <= 4, "Invalid reliability")
    values = Counter()
    # Work in tenths of a point. The prospective policy cannot see the draw.
    for true in (0, 1):
        for draw in range(4):
            signal = true if draw < hits else 1 - true
            for rule, choice in (
                ("skip", 0),
                ("ignore", 0),
                ("follow", signal),
                ("invert", 1 - signal),
            ):
                values[rule] += 9 * int(choice == true) - int(rule != "skip")
    return {rule: score / 80 for rule, score in values.items()}


def cropping(digit, fresh):
    """A window spans one or more adjacent, equal-width tiles."""
    tiles = ["margin", "rail", digit, "margin"]
    choices = {}
    for lo in range(4):
        for hi in range(lo + 1, 5):
            window = tiles[lo:hi]
            score = int("rail" in window) / len(window)
            readable = fresh and "rail" in window and "7" in window
            choices[lo, hi] = score, readable
    admitted = [row for row in choices.values() if row[1]]
    return choices[0, 4], max(choices.values()), max(admitted, default=None)


def decisions():
    limits = route_ceiling()
    require(limits == (64, 41, 135, 64), "Route grouping changed")
    print("Groups, ambiguous, best destinations and best paths", *limits)
    for hits in range(5):
        record = platform(hits)
        require(
            record
            == dict(
                skip=0.45, ignore=0.35, follow=(9 * hits - 4) / 40, invert=(9 * (4 - hits) - 4) / 40
            ),
            "Wrong return",
        )
        print("Signal accuracy", hits / 4, record)
    for digit in ("7", "missing"):
        for fresh in (True, False):
            full, best, safe = cropping(digit, fresh)
            ok = digit == "7" and fresh
            require(
                full == (0.25, ok) and best == (1, False) and safe == ((0.5, True) if ok else None),
                "Crop failed",
            )
    print("Checked ten crops on each of four signs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fresh", action="store_true")
    args = parser.parse_args()
    raw = DATA.read_bytes()
    require(
        hashlib.sha256(raw).hexdigest()
        == "999ec4c5dd405dc770640f6d6cc24b25ae7840a1b36a7e4e8ef7f36aa39ef1f6",
        "The saved teaching record has changed",
    )
    saved = json.loads(raw)
    recount(saved)
    print("Saved cache (loss, early position norm, total gradient difference)")
    for mode, row in saved["cache"].items():
        print(mode, row["loss"], row["prefix"], row["gradient_error"])
    print("Cross-row norms for clean and mixed inputs", *saved["mixing"])
    decisions()
    for line in recipe_table(saved["recipes"]):
        print(line)
    for low, high, totals in compare_pairs(saved["recipes"]):
        print(low, "to", high, dict(totals))
    for condition, pair in REVIEW.items():
        print("Illustration", condition, reviewers(*pair))
    if args.fresh:
        actual = fresh()
        require(actual == saved, "Different runtime or observations. Compare before reuse.")
        print("Fresh CPU observations match the saved record")


if __name__ == "__main__":
    main()
