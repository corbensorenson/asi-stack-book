"""No arguments checks the record offline. --measure prints a fresh run to stdout."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import platform
from statistics import median
import sys
from time import perf_counter_ns as clock

ROOT = Path(__file__).resolve().parent
COURSE = ROOT.parent / "training_journeys"
PLAN = "96b5c76e99ac57cc036bb7056873984217333b00bcdda794b745e4fd5477e680"


def design():
    raw = (ROOT / "protocol.json").read_bytes()
    if sha256(raw).hexdigest() != PLAN:
        raise ValueError("Changed plan")
    plan = json.loads(raw)
    for name, digest in plan["inputs"].items():
        if sha256((COURSE / name).read_bytes()).hexdigest() != digest:
            raise ValueError("Changed training input " + name)
    groups = dict(train=[], validation=[], test=[])
    for i, moves in enumerate(product(("east", "stay", "west"), repeat=3)):
        start = plan["test_starts"][i]
        for place in range(7):
            role = {0: "test", 1: "validation"}.get((place - start) % 7, "train")
            groups[role].append((str(place), *moves))
    return plan, groups


def arithmetic(request):
    start, *moves = request
    return "@" + str((int(start) + moves.count("east") - moves.count("west")) % 7)


def walk(request):
    place = int(request[0])
    for move in request[1:]:
        if move == "west":
            place = (6, 0, 1, 2, 3, 4, 5)[place]
        elif move == "east":
            place = (1, 2, 3, 4, 5, 6, 0)[place]
    return f"@{place}"


def score(data):
    plan, groups = design()
    methods = plan["methods"]
    if (data["plan"] != PLAN or len(data["requests"]) != 27
            or data["setup_ns"] <= 0 or len(data["weights"]) != 64):
        raise ValueError("Incorrect design or incomplete record")
    counts = {key: Counter() for key in methods}
    for case, journey in zip(data["requests"], groups["test"], strict=True):
        if case["journey"] != list(journey) or set(case["arms"]) != set(methods):
            raise ValueError("Missing or displaced request")
        for method, arm in case["arms"].items():
            answer, times = arm["answer"], arm["ns"]
            if len(times) != plan["repetitions"] or any(type(t) is not int or t <= 0 for t in times):
                raise ValueError("Bad clock record")
            valid = answer in {f"@{n}" for n in range(7)}
            if (method == "arithmetic" and answer != arithmetic(journey)) or (method == "tickets" and not valid):
                raise ValueError("Impossible output")
            if method == "full" and valid and answer != case["arms"]["tickets"]["answer"]:
                raise ValueError("Restricting a valid argmax changed the answer")
            correct = answer == walk(journey)
            latency = median(times)
            late = latency > plan["deadline_ns"]
            counts[method].update(parsed=valid, correct=correct, late=late, useful=correct and not late,
                                  total_ns=latency, late_calls=sum(t > plan["deadline_ns"] for t in times))
    return counts


def measure():
    plan, groups = design()
    sys.path.insert(0, str(COURSE))
    import torch
    import train
    from journeys import ID, VOCAB, TICKETS, protocol

    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    seed = plan["seed"]
    torch.manual_seed(seed)
    start = clock()
    model = train.Model()
    for stage in plan["stages"]:
        model, _ = train.update(model, stage, {"train": groups["train"]}, protocol(), seed)
    model.eval()
    setup = clock() - start
    data = dict(plan=PLAN, python=platform.python_version(), torch=torch.__version__,
                machine=platform.machine(), weights=train.identity(model), setup_ns=setup, requests=[])
    base = ID[TICKETS[0]]
    if tuple(VOCAB[base:]) != TICKETS:
        raise ValueError("Ticket positions changed")

    def predict(request, restricted=False):
        x = torch.tensor([[ID["ask"], *(ID[t] for t in request)]])
        scores = model(x)[0]
        if restricted:
            return TICKETS[scores[base:].argmax().item()]
        return VOCAB[scores.argmax().item()]

    policies = dict(arithmetic=arithmetic, full=predict, tickets=lambda request: predict(request, True))
    methods = plan["methods"]
    with torch.inference_mode():
        for _ in range(plan["warmup_rounds"]):
            for journey in groups["validation"]:
                for fn in policies.values():
                    fn(journey)
        for i, journey in enumerate(groups["test"]):
            arms = {key: {"ns": []} for key in methods}
            for r in range(plan["repetitions"]):
                offset = (i + r) % len(methods)
                for method in methods[offset:] + methods[:offset]:
                    fn = policies[method]
                    start = clock()
                    answer = fn(journey)
                    elapsed = clock() - start
                    if arms[method].setdefault("answer", answer) != answer:
                        raise ValueError("Unstable answer")
                    arms[method]["ns"].append(elapsed)
            data["requests"].append(dict(journey=list(journey), arms=arms))
    data["scores"] = score(data)
    return data


def check(data):
    totals = score(data)
    if json.dumps(totals, sort_keys=True) != json.dumps(data["scores"], sort_keys=True):
        raise ValueError("Incorrect totals")
    return totals


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--measure", action="store_true")
    if parser.parse_args().measure:
        print(json.dumps(measure(), separators=(",", ":")))
    else:
        print(json.dumps(check(json.loads((ROOT / "run.json").read_bytes())), indent=2))
