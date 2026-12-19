"""Post hoc decomposition of the fixed run, with no fitting on evaluation data."""
import json
from math import exp, log
from pathlib import Path
import sys

from journeys import HERE, partition, protocol
from verify import saved, verify, require

LABELS = ("start", "move1", "move2", "move3", "destination", "end")


def grammar():
    # Uniform on the legal next tokens at each position. No fitted probabilities.
    return [log(count) for count in (7, 3, 3, 3, 7, 1)]


def summarize():
    import torch
    from train import Model, batch, identity, update

    record = saved()
    verify(record)
    cfg, groups = protocol(), partition()
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    result = {"positions": list(LABELS), "grammar": [round(n, 6) for n in grammar()], "runs": {}}
    for seed in cfg["seeds"]:
        torch.manual_seed(seed)
        model, _ = update(Model(), "pretrain", groups, cfg, seed)
        original = record["runs"][str(seed)]["pretrain"]
        require(identity(model) == original["weights"], "Pretraining replay diverged")
        runs = result["runs"][str(seed)] = {}
        for group, items in groups.items():
            with torch.no_grad():
                x, y = batch(items, "route")
                # Score each output separately, then give each journey equal weight.
                logits = model(x)
                loss = -logits.log_softmax(-1).gather(1, y[:, None]).view(-1, 6).double()
                hits = (logits.argmax(-1) == y).view(-1, 6).sum(0).tolist()
            runs[group] = dict(n=len(items), nats=[round(v, 6) for v in loss.mean(0).tolist()],
                               hits=hits)
    check(result, record)
    return result


def check(data, original):
    require(data["positions"] == list(LABELS) and data["grammar"] == [round(v, 6) for v in grammar()],
            "Wrong grammar")
    require(set(data["runs"]) == set(original["runs"]), "Seed set changed")
    for seed, groups in data["runs"].items():
        require(set(groups) == {"train", "validation", "test"}, "Incomplete split")
        for key, row in groups.items():
            require(len(row["nats"]) == len(row["hits"]) == 6, "Target missing")
            require(row["n"] == (135 if key == "train" else 27), "Wrong denominator")
            require(all(0 <= n <= row["n"] for n in row["hits"]), "Invalid count")
            require(all(0 <= n < float("inf") for n in row["nats"]), "Invalid loss")
        metrics = original["runs"][seed]["pretrain"]["metrics"]
        require(abs(sum(groups["test"]["nats"])/6 - metrics["route_nats"]) < 2e-6,
                "Position losses fail to reproduce the saved mean")
        require(groups["test"]["hits"][4] == metrics["raw"], "Destination count changed")


def main(args):
    if args == ["--replay"]:
        require(summarize() == json.loads((HERE/"positions.json").read_bytes()), "Positions changed")
    elif args:
        raise SystemExit("Only --replay is supported")
    data = json.loads((HERE/"positions.json").read_bytes())
    original = saved()
    verify(original)
    check(data, original)
    print("Mean loss in nats per target. Grammar only:", round(sum(grammar())/6, 4))
    for seed, groups in data["runs"].items():
        row = groups["test"]
        avg = sum(row["nats"])/6
        print(seed, "mean", round(avg, 4), "perplexity", round(exp(avg), 3),
              "hits", row["hits"], "of", row["n"])


if __name__ == "__main__":
    main(sys.argv[1:])
