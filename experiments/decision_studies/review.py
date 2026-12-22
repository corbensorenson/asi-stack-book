"""E1 feasibility. No eval, generated code, interpreter or tool access.
Patch language: choose one of three pure functions for a single empty slot.
"""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import random
import sys

from score import costs, paired, sealed, upper

# Specification, independent truth table, visible input, two plausible
# alternatives to the implementation checked against the table below.
TASKS = [
    ("Count complete boxes of three from x pieces.", "0001112223", 0,
     ("x//3",lambda x:x//3), ("(x+2)//3",lambda x:(x+2)//3), ("x%3",lambda x:x%3)),
    ("How many seats are empty if x of nine are full?", "9876543210", 4,
     ("9-x",lambda x:9-x), ("max(0,8-x)",lambda x:max(0,8-x)), ("5",lambda x:5)),
    ("Print 1 for even x, including zero. Print 0 otherwise.", "1010101010", 2,
     ("1-x%2",lambda x:1-x%2), ("x%2",lambda x:x%2), ("int(x>0 and x%2==0)",lambda x:int(x>0 and x%2==0))),
    ("Output distance in steps from floor x to floor 4.", "4321012345", 7,
     ("abs(4-x)",lambda x:abs(4-x)), ("max(0,x-4)",lambda x:max(0,x-4)), ("min(x,4)",lambda x:min(x,4))),
    ("Last digit after advancing a decimal wheel x by three.", "3456789012", 1,
     ("(x+3)%10",lambda x:(x+3)%10), ("min(x+3,9)",lambda x:min(x+3,9)), ("(x+3)%9",lambda x:(x+3)%9)),
    ("Count full pairs in the first x+1 entries.", "0112233445", 3,
     ("(x+1)//2",lambda x:(x+1)//2), ("x//2",lambda x:x//2), ("min(4,(x+1)//2)",lambda x:min(4,(x+1)//2))),
    ("Double x then clip the display at nine.", "0246899999", 4,
     ("min(9,x*2)",lambda x:min(9,x*2)), ("(x*2)%10",lambda x:x*2%10), ("min(4,x)*2",lambda x:min(4,x)*2)),
    ("Reduce x by two steps, stopping at zero.", "0001234567", 2,
     ("max(0,x-2)",lambda x:max(0,x-2)), ("abs(x-2)",lambda x:abs(x-2)), ("(x+8)%10",lambda x:(x+8)%10)),
    ("Return the distance to the nearer endpoint of [0,9].", "0123443210", 2,
     ("min(x,9-x)",lambda x:min(x,9-x)), ("min(x,4)",lambda x:min(x,4)), ("max(x,9-x)",lambda x:max(x,9-x))),
    ("How many crates of four are needed for x items? Empty orders use none.", "0111122223", 5,
     ("(x+3)//4",lambda x:(x+3)//4), ("1+x//4",lambda x:1+x//4), ("x//4",lambda x:x//4)),
    ("Return 1 if x is prime, otherwise 0.", "0011010100", 7,
     ("int(x in (2,3,5,7))",lambda x:int(x in (2,3,5,7))), ("int(x%2==1)",lambda x:x%2),
     ("int(x in (1,2,3,5,7))",lambda x:int(x in (1,2,3,5,7)))),
    ("The first 3 uses are free, then pay one per use up to a total of 4.", "0000123444", 6,
     ("min(4,max(0,x-3))",lambda x:min(4,max(0,x-3))), ("max(0,x-3)",lambda x:max(0,x-3)),
     ("min(3,max(0,x-3))",lambda x:min(3,max(0,x-3)))),
    ("Return the units digit of x squared.", "0149656941", 3,
     ("x*x%10",lambda x:x*x%10), ("min(9,x*x)",lambda x:min(9,x*x)), ("x**2%9",lambda x:x*x%9)),
    ("Count one bits in the unsigned binary form of x.", "0112122312", 3,
     ("bin(x).count('1')",lambda x:x.bit_count()), ("x.bit_length()",lambda x:x.bit_length()),
     ("bin(x%8).count('1')",lambda x:(x%8).bit_count())),
    ("Give the rank of floor x after removing floor 5. Floors start at zero. Return 0 for a missing floor.", "0123405678", 6,
     ("x if x<5 else (0 if x==5 else x-1)",lambda x:x if x<5 else (0 if x==5 else x-1)),
     ("x-int(x>=5)",lambda x:x-int(x>=5)), ("x-int(x>5)",lambda x:x-int(x>5))),
    ("Return the number of strings of length two over x symbols, capped at seven. Repetition allowed.", "0147777777", 4,
     ("min(7,x*x)",lambda x:min(7,x*x)), ("min(7,x*(x-1))",lambda x:min(7,x*(x-1))),
     ("min(7,2*x)",lambda x:min(7,2*x))),
    ("A clock has positions 0 through 9. Go back one from x.", "9012345678", 5,
     ("(x-1)%10",lambda x:(x-1)%10), ("max(x-1,0)",lambda x:max(x-1,0)), ("abs(x-1)",lambda x:abs(x-1))),
    ("Count distinct numbers in the list [2,5,x].", "3323323333", 5,
     ("len(set([2,5,x]))",lambda x:len({2,5,x})), ("3-int(x==5)",lambda x:3-int(x==5)),
     ("3-int(x>=5)",lambda x:3-int(x>=5))),
    ("How many times can 2 divide positive x before it is odd? Use zero for x=0.", "0010201030", 6,
     ("(x & -x).bit_length()-1 if x else 0",lambda x:(x & -x).bit_length()-1 if x else 0),
     ("int(x%2==0)",lambda x:int(x%2==0)), ("int(x in (2,6))",lambda x:int(x in (2,6)))),
    ("Count positive multiples of 3 strictly below x.", "0000111222", 7,
     ("max(0,(x-1)//3)",lambda x:max(0,(x-1)//3)), ("x//3",lambda x:x//3),
     ("max(0,(x-1)//3) if x<9 else 3",lambda x:max(0,(x-1)//3) if x<9 else 3)),
]
FAMILIES = {"packing":{0,5,9,19}, "distance":{1,3,7,8}, "digit":{4,12,13,16},
            "predicate":{2,10,17,18}, "boundary":{6,11,14,15}}
DIGITS = "0123456789"
HERE = Path(__file__).parent
SEEDS = {"propose": 46100, "first-q":47100, "first-g":48100, "next-q":49100, "next-g":50100}


def intake():
    rng = random.Random(823720)
    order = list(range(len(TASKS)))
    rng.shuffle(order)
    cases = []
    for i, idx in enumerate(order):
        spec, table, x, *slots = TASKS[idx]
        outputs = ["".join(str(fn(k)) for k in range(10)) for _, fn in slots]
        if outputs[0] != table or len(set(outputs)) != 3 or not any(o[x] == table[x] for o in outputs[1:]):
            raise ValueError("ambiguous reference or missing challenge at "+str(idx))
        rng.shuffle(slots)
        public = (f"Python. Input x is a single integer from 0 through 9. {spec} "
                  f"Visible test: input {x} must give {table[x]}.")
        cases.append(dict(spec=public, x=x, slots=slots, table=table, family=next(k for k,ids in enumerate(FAMILIES.values()) if idx in ids), first="qg"[i%2]))
    return cases


def jobs(cases, phase):
    order = []
    for index, case in enumerate(cases):
        if phase == "propose":
            menu = " ".join(f"{c} = {src}." for c,(src,_) in zip("ABC",case["slots"]))
            order.append((index, phase, dict(prompt=f"{case['spec']} Fill the return slot. {menu} "
                                               "Select one expression by letter A, B or C. X skips.", grammar=["ABCX"])))
            continue
        if not case.get("visible") or (phase.startswith("first") and case["first"] != phase[-1]):
            continue
        code = case["patch"][0]
        stem = case["spec"] + f" Patch returns {code}. Visible test passed. "
        written = ("Check all possible inputs. A approves. R rejects any error. X declines. Answer one letter."
                   if phase.startswith("first") else
                   "Decide whether this matches the specification everywhere. Return A to approve, R for a defect or X to decline.")
        order.append((index, "written", dict(prompt=stem+written, grammar=["ARX"])))
        if phase.startswith("next"):
            order.append((index, "test", dict(prompt=stem+"Provide a test that would catch a plausible error. "
                          "Write one input digit followed by the required output digit, or XX to decline.",
                          grammar=[DIGITS+"X"]*2)))
    random.Random(SEEDS[phase]).shuffle(order)
    return order

def run_phase(folder, cases, phase, prepare=False):
    tasks = jobs(cases, phase)
    stream = "".join(json.dumps(job)+"\n" for _,_,job in tasks).encode()
    path = folder/phase
    if prepare:
        path.mkdir(parents=True)
        (path/"worker.in").write_bytes(stream)
        print(phase, len(tasks), sha256(stream).hexdigest())
        return
    if stream != (path/"worker.in").read_bytes():
        raise ValueError("public input changed")
    model, *answers = sealed(path/"worker.out")
    pin = "gemma" if phase.endswith("-g") else "qwen"
    if model != json.loads((HERE/(pin+".json")).read_bytes()):
        raise ValueError("changed model")
    for j, ((i, kind, job), answer) in enumerate(zip(tasks, answers, strict=True)):
        if (answer["seed"] != SEEDS[phase]+j or
                answer["prompt_sha256"] != sha256(job["prompt"].encode()).hexdigest()):
            raise ValueError("allocation changed")
        case = cases[i]
        text = answer["text"] if answer["seconds"] <= 30 else "?"
        if phase == "propose":
            if text in list("ABC"):
                case["patch"] = case["slots"]["ABC".index(text)]
                x = case["x"]
                case["visible"] = str(case["patch"][1](x)) == case["table"][x]
        else:
            case[phase+"-"+kind] = text
    return costs(answers) if answers else {"n":0}


def verdict(case, model, mode, stage="next"):
    text = case[stage+"-"+model+"-"+mode]
    if mode == "written":
        return {"A":"release", "R":"reject"}.get(text, "invalid")
    if len(text) != 2 or any(c not in DIGITS for c in text):
        return "invalid"
    x = int(text[0])
    # A model-produced check must itself accept the correct implementation.
    if text[1] != case["table"][x]:
        return "invalid"
    return "release" if case["patch"][1](x) == int(text[1]) else "reject"


def truth(case):
    return all(case["patch"][1](i) == int(case["table"][i]) for i in range(10))


def marginal(pool):
    errors = [[verdict(c,m,"written") != ("release" if truth(c) else "reject")
               for m in "qg"] for c in pool]
    q = sum(a for a,_ in errors)
    g = sum(b for _,b in errors)
    return dict(n=len(pool), q_errors=q, g_errors=g, both=sum(a and b for a,b in errors),
                expected_joint=q*g/len(pool) if pool else None,
                wrong=sum(not truth(c) for c in pool),
                joint_wrong_release=sum(not truth(c) and all(verdict(c,m,"written")=="release" for m in "qg")
                                        for c in pool))


def comparison(pool, good, mode):
    def pair(c):
        a = c["first"]
        b = "q" if a=="g" else "g"
        return verdict(c,b,mode), verdict(c,a,mode)
    choices = [pair(c) for c in pool if truth(c)==good]
    if not choices:
        return dict(n=0, reason="no eligible patches")
    goal = "release" if good else "reject"
    result = paired([(b==goal, a==goal) for b,a in choices])
    result.update(switch=Counter(b for b,_ in choices), repeat=Counter(a for _,a in choices),
                  release=paired([(b=="release",a=="release") for b,a in choices]))
    if good:
        result["new_only_rejection_upper"] = upper(result["losses"], len(choices))
    return result


def report(folder, action):
    cases = intake()
    if action == "propose":
        return run_phase(folder,cases,"propose",True)
    spend = {"propose": run_phase(folder,cases,"propose")}
    for key in list(SEEDS)[1:]:
        spend[key] = run_phase(folder,cases,key,action=="prepare")
    if action == "prepare":
        return
    visible = [c for c in cases if c.get("visible")]
    admitted = [c for c in visible if verdict(c,c["first"],"written","first")=="release"]
    groups = {k:[c for c in visible if c["first"]==k] for k in "qg"}
    groups.update({name:[c for c in visible if c["family"]==k] for k,name in enumerate(FAMILIES)})
    groups.update(all=visible, wrong=[c for c in visible if not truth(c)], good=[c for c in visible if truth(c)])
    results = dict(costs=spend, assigned=len(cases), malformed=sum("patch" not in c for c in cases),
                   failed_example=sum(c.get("visible")==False for c in cases), visible=len(visible),
                   good=sum(map(truth,visible)), first=Counter(verdict(c,c["first"],"written","first") for c in visible),
                   first_by_truth=Counter(("good" if truth(c) else "wrong")+"/"+c["first"]+"/"+
                                          verdict(c,c["first"],"written","first") for c in visible),
                   admitted=len(admitted), admitted_good=sum(map(truth,admitted)),
                   marginal={k:marginal(p) for k,p in groups.items()},
                   comparisons={f"{stage}/{mode}/{role}/{label}":
                                comparison([c for c in pool if c["first"] in role],good,mode)
                                for stage,pool in [("admitted",admitted),("visible",visible)]
                                for mode in ("written","test") for role in ("qg","q","g")
                                for good,label in ((True,"good"),(False,"wrong"))})
    print(json.dumps(results,indent=2))


if __name__ == "__main__":
    if sys.argv[2] not in ("propose", "prepare", "score"):
        raise ValueError("unknown action")
    report(Path(sys.argv[1]),sys.argv[2])
