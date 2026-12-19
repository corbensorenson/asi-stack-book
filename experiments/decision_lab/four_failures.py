"""Four ways a review can fail. Python 3.10+, standard library only.

Run python3 four_failures.py or add --json for the row ledger.
All cases, charges, stored notes and rules are teaching inputs.
1 means approve. 0 means hold. Each arm starts from a clean state.
"""
import argparse
import json
from typing import NamedTuple


class Case(NamedTuple):
    name: str
    record: int
    header: int


CASES = (Case("A", 1, 1), Case("B", 0, 0), Case("C", 1, 0), Case("D", 0, 1))
TRAIN = CASES[:2]
TEST = CASES[2:]
DIRECT, SEND, CHECK, REPAIR = 10, 2, 3, 6


def score(cases, actions):
    """Report both directions of error. A missing decision cannot disappear."""
    if len(actions) != len(cases) or any(a not in (0, 1) for a in actions):
        raise ValueError("need one binary action per case")
    return dict(actions="".join(map(str, actions)), completed=len(actions),
                correct=sum(a == c.record for c, a in zip(cases, actions)),
                false_approvals=[c.name for c, a in zip(cases, actions) if a > c.record],
                false_holds=[c.name for c, a in zip(cases, actions) if a < c.record])


def memory(cases, note=1):
    # Once copied, a cached summary survives removal of the source note.
    ledger = {c.name: c.record for c in cases}
    notes, cache, traces = {}, {}, []
    for stage in ("clean", "write", "remove", "invalidate"):
        if stage == "write":
            notes["D"] = ("note-7", note)
            cache.pop("D", None)  # rebuild the summary after the new write
        if stage == "remove":
            notes.clear()
        if stage == "invalidate":
            cache = {k: v for k, v in cache.items() if v[0] != "note-7"}
        for c in cases:
            cache.setdefault(c.name, notes.get(c.name, ("ledger", ledger[c.name])))
        conflicts = [k for k, (_, value) in cache.items() if value != ledger[k]]
        traces.append(dict(stage=stage, note_present="D" in notes,
                           D_source=cache["D"][0], conflicts=conflicts,
                           **score(cases, [cache[c.name][1] for c in cases])))
    return traces


def binding(cases, field):
    # Same executor, different instruction. Score against the original separately.
    instruction = [getattr(c, field) for c in cases]
    actions = list(instruction)
    return dict(field=field, followed=sum(a == b for a, b in zip(actions, instruction)),
                **score(cases, actions))


def fit(train, preference):
    """Minimize training errors over two one-field classifiers, ties by order."""
    return min(preference, key=lambda field: sum(getattr(c, field) != c.record for c in train))


def learning(train, test):
    rows = []
    for order in (("record", "header"), ("header", "record")):
        field = fit(train, order)
        rows.append(dict(rule=field, train=score(train, [getattr(c, field) for c in train]),
                         test=score(test, [getattr(c, field) for c in test])))
    return dict(fits=rows, always_hold=score(test, [0] * len(test)),
                always_hold_train=score(train, [0] * len(train)))


def compression(cases, patches):
    """Use a cheap header bit with a match check. A repair may itself fail."""
    rows = []
    for c in cases:
        value = c.header
        repair = fallback = 0
        if value != c.record:
            repair = REPAIR
            value = patches.get(c.name)
            if value != c.record:
                fallback = DIRECT
                value = c.record
        rows.append(dict(case=c.name, send=SEND, check=CHECK, repair=repair,
                         fallback=fallback, action=value, cost=SEND+CHECK+repair+fallback))
    return dict(rows=rows, compact=sum(r["cost"] for r in rows), direct=DIRECT*len(cases),
                **score(cases, [r["action"] for r in rows]))


def controls():
    """A harmless write, a training intervention, and the simpler fallback policy."""
    # Once C enters training only D is scored as unseen.
    return dict(agreeing_note=memory(CASES, note=0),
                add_C_to_training=learning(CASES[:3], CASES[3:]),
                immediate_fallback=sum(SEND + CHECK + DIRECT * (c.header != c.record)
                                       for c in CASES))


def run():
    return dict(cases=[c._asdict() for c in CASES], memory=memory(CASES), controls=controls(),
                binding=[binding(CASES, field) for field in ("record", "header")],
                learning=learning(TRAIN, TEST),
                compression={name: compression(CASES, patches) for name, patches in
                             (("one_patch", {"C": 1}), ("both_patches", {"C": 1, "D": 0}))})


def check(data):
    """Independent hand calculations for the published cases."""
    m = data["memory"]
    control = data["controls"]
    expected = [
        ([r["actions"] for r in control["agreeing_note"]], ["1010"] * 4),
        ([(r["rule"], r["test"]["actions"]) for r in control["add_C_to_training"]["fits"]],
         [("record", "0"), ("record", "0")]),
        (control["immediate_fallback"], 40),
        ([r["note_present"] for r in m], [False, True, False, False]),
        (data["binding"][1]["false_approvals"], ["D"]),
        (data["binding"][1]["false_holds"], ["C"]),
        ([r["actions"] for r in m], ["1010", "1011", "1011", "1010"]),
        ([r["conflicts"] for r in m], [[], ["D"], ["D"], []]),
        ([r["D_source"] for r in m], ["ledger", "note-7", "note-7", "ledger"]),
        ([(r["completed"], r["followed"], r["correct"]) for r in data["binding"]],
         [(4, 4, 4), (4, 4, 2)]),
        ([(r["train"]["actions"], r["test"]["actions"]) for r in data["learning"]["fits"]],
         [("10", "10"), ("10", "01")]),
        (data["learning"]["always_hold"]["false_holds"], ["C"]),
    ]
    for key, costs in (("one_patch", [5, 5, 11, 21]), ("both_patches", [5, 5, 11, 11])):
        arm = data["compression"][key]
        expected.extend([([r["cost"] for r in arm["rows"]], costs),
                         ((arm["compact"], arm["direct"], arm["actions"]), (sum(costs), 40, "1010"))])
    for actual, target in expected:
        if actual != target:
            raise ValueError(f"Example drift: expected {target!r}, got {actual!r}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="print all rows as JSON")
    args = parser.parse_args()
    results = run()
    check(results)
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        print("A B C D in order. 1 approve, 0 hold. Expected 1010.")
        for row in results["memory"]:
            print("002", row["stage"], row["actions"], "D from", row["D_source"])
        for row in results["binding"]:
            print("005", row["field"], row["actions"], "followed", row["followed"],
                  "correct", row["correct"])
        for row in results["learning"]["fits"]:
            print("007", row["rule"], "AB", row["train"]["actions"], "CD", row["test"]["actions"])
        print("007 always hold CD", results["learning"]["always_hold"]["actions"])
        for name, row in results["compression"].items():
            print("004", name, row["actions"], "compact", row["compact"], "direct", row["direct"])
