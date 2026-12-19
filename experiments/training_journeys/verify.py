"""Read the saved observations or compare a fresh CPU rerun. Python standard library."""
from hashlib import sha256
import json
import math
from pathlib import Path
import sys

from journeys import HERE, PLAN_HASH, VOCAB, TICKETS, accepts, baselines, destination, partition, protocol

RESULT = "a144d8de9a02a97258d8dca46312a0c7c6a03af398334f617c5b210ae730a628"
PARENTS = dict(random=None, pretrain="random", sft="pretrain", adapter="pretrain",
               preference="sft", imitation="sft", rl="preference", new_only="rl", replay="rl")


def require(check, msg):
    if not check:
        raise ValueError(msg)


def saved():
    raw = (HERE/"results.json").read_bytes()
    require(sha256(raw).hexdigest() == RESULT, "Original results changed")
    return json.loads(raw)


def verify(record):
    cfg, groups = protocol(), partition()
    require(record["protocol"] == PLAN_HASH, "Protocol drift")
    require(record["source"] == {f: sha256((HERE / f).read_bytes()).hexdigest()
                                for f in ("train.py", "journeys.py")}, "Program changed")
    require(record["controls"] == baselines(groups), "Wrong controls")
    require(set(record["runs"]) == set(map(str, cfg["seeds"])), "Seed coverage")
    for seed, rows in record["runs"].items():
        require(set(rows) == set(PARENTS), "Missing control")
        for name, row in rows.items():
            require(row["parent"] == PARENTS[name], "Parent mismatch")
            require(len(bytes.fromhex(row["weights"])) == 32, "Weight identity")
            metrics = row["metrics"]
            predictions = metrics["answers"]
            require(len(predictions) == len(groups["test"]) and all(a in VOCAB for a in predictions),
                    "Unscored journey")
            paired = list(zip(groups["test"], predictions))
            require(metrics["exact"] == sum(accepts(x, a) for x, a in paired), "Invalid success count")
            require(metrics["formatted"] == sum(a in TICKETS for a in predictions), "Format count")
            require(metrics["destination"] == sum(destination(x) == a.lstrip("@") for x, a in paired),
                    "Destination count")
            require(all(0 <= metrics[key] <= 27 for key in ("raw", "valid", "pair_wins", "detour")),
                    "Denominator")
            require(0 <= metrics["route_nats"] < math.inf, "Nonfinite score")
            require(row["parameters"] == (344 if name == "adapter" else 6966), "Parameter count")
            require(row["weight_bytes"] == 4 * (6966 + 344 * (name == "adapter")), "Weight budget")
            if name != "random":
                steps = cfg["steps"][name]
                require(row["rows"] == steps * 45 and row["targets"] == row["rows"] *
                        (6 if name == "pretrain" else 1), "Training budget")
                require([x[0] for x in row["loss"]] == [1, steps // 2, steps] and
                        all(math.isfinite(x[1]) for x in row["loss"]), "Incomplete training trace")
            require(record["cost"]["stage_seconds"][seed][name] > 0, "Timing omitted")


def main(args):
    original = saved()
    verify(original)
    print("Exact tickets in 27 tests. Columns follow seed order 13, 37, 73.")
    for name in PARENTS:
        print(f"{name:12}", *(row[name]["metrics"]["exact"] for row in original["runs"].values()))
    if len(args) > 1:
        raise SystemExit("Pass at most one fresh run")
    if args:
        path = Path(args[0])
        require(not path.samefile(HERE / "results.json"), "Expected a new result file")
        new = json.loads(path.read_bytes())
        verify(new)
        old_cost, new_cost = original.pop("cost"), new.pop("cost")
        require(original == new, "Numerical or identity mismatch. Keep both records and inspect differences.")
        print("Matched all deterministic fields. Run seconds:", old_cost["seconds"], new_cost["seconds"])


if __name__ == "__main__":
    main(sys.argv[1:])
