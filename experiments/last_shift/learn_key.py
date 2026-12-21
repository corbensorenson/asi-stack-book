"""Three public fields. A learner may buy labels, never read the instructor's law."""
from copy import deepcopy
from itertools import combinations, product
import json
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from cases import canonical, fingerprint

MASKS = tuple(product((0, 1), repeat=3))
SINGLES = tuple(m for m in MASKS if sum(m) == 1)
KEYS = tuple("".join(k) for width in range(1,4) for k in combinations("123", width))
PAIR = dict(method="eliminate", widths=[2], order=[3,1,2], adaptive=False)
WIDE = PAIR | {"widths":[1,2,3]}
METHODS = {"table": WIDE | {"method":"table"}, "pair": PAIR, "pair adaptive": PAIR | {"adaptive":True},
           "membership": WIDE | {"method":"membership"}, "wide": WIDE,
           "wide adaptive": WIDE | {"adaptive":True}}


def instructor(law):
    """Enumerate the accepting set independently of the candidate match operation."""
    if law == "exception":
        return {m: m[0] == 0 and 0 in m[1:] for m in MASKS}
    if law not in KEYS:
        raise ValueError("Unknown teaching role")
    accepted = {(0,0,0)}
    for i in range(3):
        if str(i+1) not in law:
            accepted |= {m[:i]+(1,)+m[i+1:] for m in accepted}
    return {m:m in accepted for m in MASKS}


def validate(config):
    if (type(config) is not dict or config.keys() != PAIR.keys()
            or config["method"] not in ("table", "eliminate", "membership")
            or type(config["adaptive"]) is not bool
            or any(type(config[k]) != list or not config[k] or any(type(x) != int or x not in (1,2,3)
                   for x in config[k]) or len(set(config[k])) != len(config[k]) for k in ("widths","order"))
            or len(config["order"]) != 3 or config["method"] != "eliminate" and
            (config["adaptive"] or config["widths"] != [1,2,3])):
        raise ValueError("Check learner.json. Choose distinct widths, a field permutation and a valid strategy.")


def matches(key, mask):
    return all(mask[int(field)-1] == 0 for field in key)


def infer(config, demonstrations):
    """Public state only. Membership stores three ternary bits rather than a set of programs."""
    if len(dict(demonstrations)) != len(demonstrations):
        raise ValueError("Repeated or inconsistent demonstration")
    if config["method"] == "table":
        return dict(examples=[(list(m), y) for m,y in demonstrations])
    if config["method"] == "membership":
        if any(m not in SINGLES for m,_ in demonstrations):
            raise ValueError("Membership needs a single-field intervention")
        bits = [None]*3
        for m,y in demonstrations:
            bits[m.index(1)] = int(not y)
        return dict(bits=bits)
    return dict(keys=[k for k in KEYS if len(k) in config["widths"]
                      and all(matches(k,m)==y for m,y in demonstrations)])


def prediction(state, mask):
    if "responses" in state:
        return state["responses"][MASKS.index(mask)]
    if "examples" in state:
        return next((y for m,y in state["examples"] if tuple(m)==mask), None)
    if "bits" in state:
        bits = state["bits"]
        if bits == [0,0,0]:
            return None
        if any(b == 1 and d for b,d in zip(bits, mask)):
            return False
        if any(b is None and d for b,d in zip(bits, mask)):
            return None
        return True
    votes = {matches(k, mask) for k in state["keys"]}
    return votes.pop() if len(votes)==1 else None


def choose(config, demonstrations, remaining):
    """Return a mismatch mask or stop. Charge one comparison for each key tested."""
    state = infer(config, demonstrations)
    if not remaining or len(state.get("keys", KEYS)) <= 1:
        return None, 0
    options = [tuple(int(i==field) for i in (1,2,3)) for field in config["order"]]
    if config["adaptive"]:
        options.extend(m for m in MASKS if sum(m)>1)
    options = [m for m in options if m not in dict(demonstrations)]
    if not options:
        return None, 0
    if not config["adaptive"]:
        return options[0], 0
    keys = state["keys"]
    def imbalance(m):
        return abs(len(keys)-2*sum(matches(k,m) for k in keys))
    return min(options, key=imbalance), len(keys)*len(options)


ROLES = {"rail": ["train", "day", "platform"], "notice": ["project", "channel", "locale"]}


def contract(task, version):
    return dict(format=2, problem=task, positions=ROLES[task], role=version)


def fit(config, ask, budget, version, choose_query=choose, *, task="rail"):
    validate(config)
    if type(budget) != int or budget not in range(4) or version not in ("v1", "v2"):
        raise ValueError("Unknown version or label budget")
    demos = []
    work = 0
    history = []
    decisions = []
    for i in range(budget):
        query, price = choose_query(deepcopy(config), tuple(demos), budget-i)
        if type(price) is not int or price < 0:
            raise ValueError("Query work must be a nonnegative integer")
        if query is not None and (type(query) is not tuple or query not in MASKS
                                  or any(type(x)!=int for x in query) or query in dict(demos)):
            raise ValueError("Invalid or repeated request")
        if choose_query is not choose:
            decisions.append(dict(mask=None if query is None else list(query), work=price))
        work += price
        if query is None:
            break
        answer = ask(query)
        if type(answer) != bool:
            raise ValueError("Unknown teaching response")
        demos.append((query, answer))
        state = infer(config, demos)
        # Count the consistency comparisons executed in each recomputation.
        if config["method"] == "eliminate":
            for key in KEYS:
                if len(key) in config["widths"]:
                    for m,y in demos:
                        work += 1
                        if matches(key,m) != y:
                            break
        else:
            work += len(demos)
        history.append(dict(mask=list(query), label=answer, remaining=state))
    model = dict(application=contract(task, version), schema="three ordered mismatches v1", version=version, learner=config, budget=budget,
                lineage=history, state=infer(config,demos), labels=len(demos), fit_units=work,
                scope="Public conjunction practice only", invalidate="on changed version or contradictory evidence")

    if choose_query is not choose:
        model["choices"] = decisions
    return model


def freeze(model, predict):
    """Export a custom learner as a finite response table without serializing code."""
    frozen = deepcopy(model)
    table = [predict(tuple((tuple(row["mask"]),row["label"]) for row in model["lineage"]), mask)
             for mask in MASKS]
    if any(value is not None and type(value) is not bool for value in table):
        raise ValueError("Prediction must be true, false or None")
    frozen["state"] = {"responses":table}
    frozen["representation"] = "participant responses v1"
    return frozen


def predict_all(model, truth):
    rows = []
    trained = {tuple(r["mask"]) for r in model["lineage"]}
    for m in MASKS:
        predicted = prediction(model["state"], m)
        rows.append(dict(mask=m, target=truth[m], prediction=predicted,
                         split="same relation, renamed" if m in trained else "unqueried combination"))
    # The assessor sees the paid answers. It never takes the learner's word
    # about which hypotheses survive. The exception is outside this comparison.
    laws = {k: instructor(k) for k in KEYS}
    supported = truth in laws.values()
    possible = [k for k, table in laws.items() if all(
        table[tuple(item["mask"])] == item["label"] for item in model["lineage"])]
    for r in rows:
        votes = {laws[k][r["mask"]] for k in possible}
        r["avoidable_hold"] = (r["prediction"] is None and len(votes) == 1) if supported else None
    avoidable = sum(r["avoidable_hold"] for r in rows) if supported else None
    return dict(rows=rows, compatible_keys=possible, avoidable_holds=avoidable, tuning_calls=0,
                elapsed_label_ticks=model["labels"], charged_calls=model["labels"]+len(rows), correct=sum(r["target"]==r["prediction"] for r in rows),
                wrong=sum(r["prediction"] is not None and r["target"]!=r["prediction"] for r in rows),
                held=sum(r["prediction"] is None for r in rows), checks=len(rows))


def save(path, model):
    with Path(path).open("x", encoding="utf-8") as out:
        json.dump(dict(model=model, sha256=fingerprint(model)), out, indent=2)


def load(path, *, task="rail", version=None, legacy=False):
    raw = json.loads(Path(path).read_bytes())
    if type(raw) is not dict or set(raw)!={"model","sha256"} or type(raw["model"]) is not dict:
        raise ValueError("Malformed state envelope")
    model = raw["model"]
    if raw.get("sha256") != fingerprint(model):
        raise ValueError("Damaged state")
    if (model.get("application") != contract(task, model.get("version"))
            and not (legacy and "application" not in model)) or (
            version is not None and version != model.get("version")):
        raise ValueError("Wrong application or role. Refit for this task.")
    # Never import a saved strategy. Replay only its public actions and charges.
    def recorded(config, demos, left):
        row = model["choices"][len(demos)]
        return (None if row["mask"] is None else tuple(row["mask"])), row["work"]

    try:
        labels = {tuple(r["mask"]):r["label"] for r in model["lineage"]}
        replay = fit(model["learner"], labels.__getitem__, model["budget"], model["version"],
                     recorded if "choices" in model else choose, task=task)
        if legacy and "application" not in model:
            del replay["application"]
        if "representation" in model:
            responses = model["state"]["responses"]
            replay = freeze(replay, lambda demos, mask: responses[MASKS.index(mask)])
    except (KeyError, IndexError, TypeError) as error:
        raise ValueError("State disagrees with recorded choices") from error
    if canonical(replay) != canonical(model):
        raise ValueError("State disagrees with demonstrations")
    return model


def panel(config):
    for name, learner in {**METHODS, "participant":config}.items():
        for law in (*KEYS, "exception"):
            truth = instructor(law)
            for budget in range(4):
                model = fit(learner, truth.__getitem__, budget, "v1")
                yield dict(method=name, law=law, budget=budget, model=model, **predict_all(model,truth))


def report(config):
    rows = list(panel(config))
    print("Three labels at most. Each key has eight checks. A hold earns zero.")
    for name in [*METHODS,"participant"]:
        group = [r for r in rows if r["method"]==name and r["law"] in KEYS and r["budget"]==3]
        total = lambda k: sum(r[k] for r in group)
        print(name, "correct", total("correct"), "wrong", total("wrong"), "held", total("held"),
              "avoidable", total("avoidable_holds"), "labels", sum(r["model"]["labels"] for r in group),
              "fit units", sum(r["model"]["fit_units"] for r in group))
    # Give the assessor the true key, without spending any observations.
    disclosed = sum(prediction({"keys":[k]}, m) == y for k in KEYS for m,y in instructor(k).items())
    print("Supplied rule ceiling", disclosed, "correct. Disclosure is privileged in acquisition.")
    for law in (*KEYS,"exception"):
        group = [r for r in rows if r["method"]=="participant" and r["law"]==law]
        first = next((r["model"]["labels"] for r in group if r["correct"]==8), None)
        loss = next((r for r in group[-1]["rows"] if r["prediction"]!=r["target"]), None)
        print(law, "labels to 8/8", first, "first miss", loss)


def selected(config, law, budget, version, task="rail"):
    truth = instructor(law)
    model = fit(config, truth.__getitem__, budget, version, task=task)
    grade = predict_all(model, truth)
    first = next((dict(mask="".join(map(str,r["mask"])),
                       kind="hold" if r["prediction"] is None else "wrong")
                  for r in grade["rows"] if r["prediction"] != r["target"]), None)
    return dict(model=model, evaluator=dict(law=law, first_miss=first,
                in_prior=law in KEYS and len(law) in config["widths"], **grade))


def main():
    import argparse
    p = argparse.ArgumentParser(description="Editable conjunction exercise. No external measurements.")
    p.add_argument("config", type=Path)
    p.add_argument("--law", choices=(*KEYS, "exception"))
    p.add_argument("--budget", type=int, choices=range(4))
    p.add_argument("--version", choices=("v1", "v2"), default=None)
    p.add_argument("--save", type=Path)
    p.add_argument("--json", action="store_true")
    p.add_argument("--mode", choices=("single", "panel"))
    p.add_argument("--task", choices=ROLES)
    args = p.parse_args()
    config = json.loads(args.config.read_bytes())
    chosen = any(x is not None for x in (args.law,args.budget,args.version,args.save,args.task))
    if args.mode=="panel" and chosen:
        p.error("Use --mode single with a law, task, budget, version or save path")
    if args.mode=="panel" or (args.mode is None and args.json and not chosen):
        if args.json:
            print(canonical(list(panel(config))))
        else:
            print("Comparison panel v1. Summaries use budget 3, acquisition uses budgets 0–3.")
            report(config)
        return
    result = selected(config, args.law or "123", 3 if args.budget is None else args.budget,
                      args.version or "v1", args.task or "rail")
    if args.save:
        save(args.save, result["model"])
    if not args.json:
        g = result["evaluator"]
        print("Selected run", g["correct"], "correct", g["wrong"], "wrong",
              g["held"], "held. First miss", g["first_miss"])
    print(canonical(result))
    if args.mode is None and not args.json:
        print("Separate v1 comparison. First misses below use budget 3.")
        report(config)


if __name__ == "__main__":
    main()
