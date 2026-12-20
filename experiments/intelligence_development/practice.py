"""Public practice families. Read booking_probe.py first. Standard library only."""
from collections import Counter
from itertools import product
from dataclasses import replace
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from booking_probe import Ticket, exercise, join, rename, smallest, original


# Grade from the constructed situation. The reference never calls a candidate.
TRUTH = {("C", True): "R", ("C", False): "K", ("N", True): "K", ("N", False): "K"}


def examples():
    base, changed = exercise()
    for ticket in [base, changed, rename(base, lambda n: 1000-n),
                   replace(base, notices=base.notices[::-1])]:
        yield "invariance", ticket, "R"
    for kind, status, flexible, lower, extras, moved in product(
            ("single", "duplicate", "conflict", "missing"), "CN", (True, False),
            (True, False), (0, 1, 3), (True, False)):
        booking = (26, 3, "West")
        target = (26, 3, "East" if moved else "West", status)
        opposite = "N" if status == "C" else "C"
        notices = [(26, 2, "West", opposite)]
        notices.extend((26 + (-i if lower else i), 3, "West", opposite)
                       for i in range(1, extras+1))
        if kind != "missing":
            notices.append(target)
        if kind == "duplicate":
            notices.append(target)
        if kind == "conflict":
            notices.append((*target[:-1], opposite))
        truth = "H" if kind in ("missing", "conflict") else TRUTH[status, flexible]
        yield "combinations", Ticket(booking, tuple(notices), flexible), truth
    # A different service sells places by departure platform and day.
    # Same notices. A dated bulletin changes the relation. Missing terms require a hold.
    for status, flexible, known in product("CN", (True, False), (True, False)):
        ticket = Ticket((26, 3, "West"), ((26, 3, "East", "N" if status == "C" else "C"),
                                         (14, 3, "West", status)), flexible,
                        "platform-day" if known else None)
        yield "new contract", ticket, TRUTH[status, flexible] if known else "H"


def grade(required, answer):
    if answer not in ("R", "H", "K"):
        return "invalid"
    if answer == "H":
        return "required hold" if required == "H" else "avoidable hold"
    return "correct" if answer == required else "wrong action"


def compare():
    arms = {"current rule": None, "old rule": "12", "smallest": "min"}
    fit = original.fit()
    for key in ("fixed", "pairs", "learned", "removed"):
        arms[key] = fit[key]["key"]
    reports = {}
    for name, selected in arms.items():
        setup = fit.get(name, {})
        counts = {}
        for family, ticket, required in examples():
            row = counts.setdefault(family, Counter())
            row["terms checked"] += 1
            row["expired"] += ticket.rule != "train-day"
            if selected == "min":
                answer = smallest(ticket)
                if ticket.rule:
                    # Charge one look at each day, then each same-day train twice.
                    row["fields"] += len(ticket.notices) + 2*sum(n[1] == ticket.booking[1] for n in ticket.notices)
            else:
                fields = tuple(int(x)-1 for x in (selected or ("23" if ticket.rule == "platform-day" else "12")))
                answer = join(ticket, fields)
                if ticket.rule:
                    row["fields"] += len(ticket.notices)*len(fields)
            row[grade(required, answer)] += 1
        reports[name] = dict(examples=8 if setup else 0, checks=setup.get("joins", 0),
                             fields=setup.get("fields", 0), selected=selected, practice=counts)
    return reports


if __name__ == "__main__":
    for method, report in compare().items():
        print(method, report)
