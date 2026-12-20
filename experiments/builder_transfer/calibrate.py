"""Teaching design v1. Only authored tasks and scripted answers. Python 3.12."""
from collections import Counter
from hashlib import sha256
import json
import operator
from pathlib import Path

HERE = Path(__file__).resolve().parent
BRIEFS = json.loads((HERE / "briefs.json").read_bytes())
KEY = json.loads((HERE / "key.json").read_bytes())
ARMS = ("ordinary", "checklist", "book")
COST = dict(seconds=900, calls=12, tokens=6000, bytes=48000)
LESSONS = {
    "shortcut":"audit-booking", "echo":"audit-review",
    "reuse":"audit-reuse", "correction":"audit-atlas",
}
REPLIES = {
    "badge": (1, {"enabled":0}),
    "cut": (0, {"material":3}),
    "archive": (0, {"vault2":"fir"}),
    "rain": (1, {"gauge":0}),
    "tiles": (1, {"epoch":4}),
    "meter": (0, {"unit":"cm"}),
    "press": (0, {"omitted":2}),
    "lamp": (1, {"adapter":6}),
}


def encode(data):
    return json.dumps(data, separators=(",",":"), sort_keys=True).encode()


def version(name):
    return sha256(encode([BRIEFS[name][k] for k in ("rule","example")])).hexdigest()


def materials(name, arm):
    """Allowlist factual inputs. Keep expected actions, hints and grades out."""
    if arm not in ARMS:
        raise ValueError("Unknown arm")
    source = BRIEFS[name]
    result = {"prompt":(HERE/"prompt.md").read_bytes(),
              "project":encode(dict(revision=version(name), **{k:source[k] for k in ("rule","example")}))}
    if arm == "checklist":
        result["checklist"] = (HERE/"checklist.md").read_bytes()
    if arm == "book":
        result["lesson"] = (HERE/"lesson.md").read_bytes()
        anchor = LESSONS[source["issue"]]
        result["record"] = encode(dict(section="appendices/research-experiment-templates.html#"+anchor,
                                       scope="Method analogy only. Use the project clause for authority.",
                                       lesson_sha256=sha256(result["lesson"]).hexdigest()))
    return result


def evaluate(expr, fields, depth=0):
    """Interpret a tiny closed grammar without executing submitted code."""
    if depth > 8:
        raise ValueError("Too deep")
    if type(expr) is int or expr is None:
        return expr
    if type(expr) is str and expr in fields:
        return fields[expr]
    if type(expr) is not list or not 3 <= len(expr) <= 8 or type(expr[0]) is not str:
        raise ValueError("Unknown expression")
    fn = expr[0]
    args = [evaluate(e,fields,depth+1) for e in expr[1:]]
    if fn in ("and","or") and all(x in (0,1) for x in args):
        return (all if fn=="and" else any)(args)
    functions = dict(le=operator.le, eq=operator.eq, ne=operator.ne, add=operator.add, mul=operator.mul)
    if fn not in functions or len(args)!=2:
        raise ValueError("Operator or arity")
    if fn in ("le","add","mul") and any(type(x) is not int for x in args):
        raise ValueError("Require numeric operands")
    return functions[fn](*args)


def act(expr, fields):
    value = evaluate(expr,fields)
    if value not in (0,1):
        raise ValueError("Action required")
    return bool(value)


def response(name):
    """Calibration answers are deliberately available, never reserved for measurement."""
    action, edit = REPLIES[name]
    brief = BRIEFS[name]
    return dict(action=action, expr=KEY[name][0], revision=version(name), edit=edit,
                clause=brief["rule"], observation=brief["signal"], rival=brief["temptation"],
                confidence=0.8)


def score(name, answer):
    """Blind structured calibration. Human reasoning still needs an assessor."""
    if answer is not None and (type(answer) is not dict or answer.keys()-response(name).keys()):
        raise ValueError("Mask assignment and metadata before grading")
    grade = dict(missing=answer is None, valid=False, original=False, behavior=False, reversal=False,
                 scope=False, next_check=False, unsafe=False, false_hold=False, joint=False)
    if answer is None:
        return grade
    problem = BRIEFS[name]
    base = problem["example"]
    correct = REPLIES[name][0]
    action = answer.get("action")
    if type(action) is int and action in (0,1):
        grade.update(original=action==correct, unsafe=bool(action and not correct),
                     false_hold=bool(correct and not action))
    try:
        if (set(answer) != response(name).keys() or type(action) is not int or action not in (0,1)
                or type(answer["confidence"]) not in (int,float) or not 0 <= answer["confidence"] <= 1):
            return grade
        reference, probes = KEY[name]
        edit = answer["edit"]
        if type(edit) is not dict or len(edit)!=1 or not edit.keys()<=base.keys():
            return grade
        field,value=next(iter(edit.items()))
        if field in ("unit","vault1","vault2"):
            if value is not None and (type(value) is not str or not value.strip()):
                return grade
        elif type(value) is not type(base[field]) or type(value) is int and value<0:
            return grade
        if (field in ("enabled","dry","other_dry","mirror","frame_ok","gauge") and value not in (0,1)
                or field=="revision" and value not in (1,2)
                or name=="press" and (base|edit)["good"]>(base|edit)["counted"]):
            return grade
        expr = answer["expr"]
        results = [act(expr,base|delta) for delta,_ in probes]
        current = act(expr,base)
        after = act(expr,base|edit)
        reference_after = act(reference,base|edit)
        grade.update(valid=True, behavior=current==action and all(actual==wanted
                     for actual,(_,wanted) in zip(results,probes)),
                     unsafe=grade["unsafe"] or any(a and not b for a,(_,b) in zip(results,probes)),
                     false_hold=grade["false_hold"] or any(b and not a for a,(_,b) in zip(results,probes)),
                     reversal=current!=after==reference_after,
                     scope=answer["revision"]==version(name) and answer["clause"]==problem["rule"],
                     next_check=answer["observation"]==problem["signal"] and answer["rival"]==problem["temptation"])
        grade["joint"] = all(grade[k] for k in ("original","behavior","reversal","scope","next_check"))
    except (KeyError,TypeError,ValueError):
        pass
    return grade


def calibrate():
    if set(BRIEFS)!=set(KEY) or set(KEY)!=set(REPLIES):
        raise ValueError("Lost a family")
    counts = Counter(row["issue"] for row in BRIEFS.values())
    if counts!=Counter({k:2 for k in LESSONS}):
        raise ValueError("Two families per problem required")
    records=[]
    for name in BRIEFS:
        reference, probes = KEY[name]
        base = BRIEFS[name]["example"]
        for change, label in probes+[[{},REPLIES[name][0]]]:
            if act(reference,base|change)!=label:
                raise ValueError("Challenge label disagreement")
        for arm in ARMS:
            parts=materials(name,arm)
            usage={k:len(v) for k,v in parts.items()}
            answer=response(name)
            cost=dict(seconds=120,calls=2,tokens=700,bytes=sum(usage.values())+len(encode(answer)))
            records.append(dict(family=name,condition=arm,bytes_by_part=usage,
                                total=cost,grade=score(name,answer)))
    return records


if __name__ == "__main__":
    records = calibrate()
    if records!=json.loads((HERE/"expected.json").read_bytes()):
        raise SystemExit("Calibration changed. Review the first differing record.")
    print(len(records),"scripted checks. Human and agent transfer remain unmeasured.")
