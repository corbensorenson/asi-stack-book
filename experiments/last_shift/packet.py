"""Public practice series. Inputs, traces and grades have distinct files."""
from itertools import product
from pathlib import Path
import json

from cases import PLAN, canonical, fingerprint, roster
from policies import acquisition
from service import simulate
from judge import validate, reconcile, contrasts


def assignments(reference):
    for key in reference:
        for arm in PLAN["arms"] + PLAN["controls"]:
            yield key+"/"+arm, key, arm, {}
    key = PLAN["cross"]["case"]
    for source, card in product(PLAN["cross"]["source"], PLAN["cross"]["format"]):
        name = source + ("-card" if card else "-plain")
        yield "cross/"+name, key, "ordinary", dict(source=source, formatted=card)
    for ability in PLAN["withdraw"]:
        yield "cross/"+ability, key, "ordinary", dict(withdraw=ability)


def visible(rows):
    return [r["data"] for r in rows if r["event"] in ("prepare","observation")]


def grade(reference, traces):
    schedule = list(assignments(reference))
    if list(traces) != [name for name, *_ in schedule]:
        raise ValueError("A practice case was dropped, duplicated or reordered")
    results, extra, grades = {}, {}, {}
    for name, key, arm, flags in schedule:
        rows = traces[name]
        score = validate(reference[key], rows, flags.get("source","default"), flags.get("withdraw"))
        grades[name] = score
        if flags:
            extra[name.partition("/")[2]] = score
        else:
            results[key, arm] = score
    report = reconcile(reference, results)
    report["source_and_format"] = contrasts(extra)
    report["acquisition"] = [acquisition(v) for v in ("v1","v2")]
    return grades, report


def build():
    reference = roster()
    traces = {name: simulate(reference[key], arm, **flags)
              for name, key, arm, flags in assignments(reference)}
    grades, report = grade(reference, traces)
    return traces, grades, report


def manifest(traces, grades, report):
    return dict(version=PLAN["version"], count=len(traces), seed=PLAN["seed"], plan=fingerprint(PLAN),
                traces=fingerprint(traces), grades=fingerprint(grades), summary=fingerprint(report),
                classification=PLAN["class"])


def write(target, traces, grades, report):
    target.mkdir(parents=True,exist_ok=False)
    # Use opaque transport IDs for the input stream. The evaluation index
    # is never an argument to the policy.
    with (target/"visible.jsonl").open("x") as inputs, (target/"events.jsonl").open("x") as events:
        for name, rows in traces.items():
            inputs.write(canonical(visible(rows))+"\n")
            for row in rows:
                events.write(canonical({"trial":name,"row":row})+"\n")
    for filename, data in [("grades",grades),("summary",report),("manifest",manifest(traces, grades, report))]:
        (target/(filename+".json")).write_text(json.dumps(data,sort_keys=True,indent=2)+"\n")
