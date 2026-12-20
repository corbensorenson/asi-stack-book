"""Which perfect booking rule would you trust? Python 3.12, offline.

Put this file beside the original acquisition.py. Only the public generator
and eight-example fits are reused. Never query a model or open a new test set.
"""
from collections import Counter
from dataclasses import dataclass, replace
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acquisition as original


@dataclass(frozen=True)
class Ticket:
    booking: tuple
    notices: tuple
    flexible: bool
    # The observed rule is supplied by the office. None means a change
    # has been announced but the replacement rule is still unavailable.
    rule: str | None = "train-day"


def visible(row):
    return Ticket(tuple(row["booking"]), tuple(map(tuple, row["notices"])),
                  row["flexible"], None if row["revised"] else "train-day")


def rename(ticket, transform):
    def change(record):
        return (transform(record[0]), *record[1:])
    return replace(ticket, booking=change(ticket.booking), notices=tuple(map(change, ticket.notices)))


def decide(ticket, matching):
    states = {notice[-1] for notice in matching}
    if states == {"C"}:
        return "R" if ticket.flexible else "K"
    return "K" if states == {"N"} else "H"


def join(ticket, fields=(0, 1)):
    if ticket.rule is None:
        return "H"
    return decide(ticket, (notice for notice in ticket.notices
                           if all([notice[k] == ticket.booking[k] for k in fields])))


def smallest(ticket):
    if ticket.rule is None:
        return "H"
    today = [n for n in ticket.notices if n[1] == ticket.booking[1]]
    train = min((n[0] for n in today), default=None)
    return decide(ticket, (n for n in today if n[0] == train))


def exercise():
    ticket = Ticket((17, "Thu", "B"), ((17, "Wed", "B", "N"), (42, "Thu", "B", "N"),
                                       (17, "Thu", "C", "C")), True)
    changed = rename(ticket, lambda train: 8 if train == 42 else train)
    return ticket, changed


def recount():
    rows = {}
    for name, cases, transform in [
            ("development", original.tasks(True), lambda t: t),
            ("archived", original.tasks(), lambda t: t),
            ("reverse order", original.tasks(), lambda t: replace(t, notices=t.notices[::-1])),
            ("reflect labels", original.tasks(), lambda t: rename(t, lambda n: 1000-n))]:
        errors = Counter()
        for case in cases:
            view = transform(visible(case))
            for rule in (join, smallest):
                action = rule(view)
                if action != case["gold"]:
                    errors[rule.__name__, case["gold"], action] += 1
        rows[name] = (len(cases), errors)
    return rows


def main():
    for ticket in exercise():
        print(ticket.notices[1], "train and day", join(ticket), "smallest", smallest(ticket))
    for name, (count, errors) in recount().items():
        print(name, count, "errors by rule, required, delivered", dict(errors))
    for arm, fit in original.fit().items():
        passed = sum(join(visible(row), tuple(int(c)-1 for c in fit["key"])) == row["gold"]
                     for row in original.tasks())
        print(arm, "correct of 48", passed, "selected", fit["key"], "candidate checks", fit["joins"], "field comparisons", fit["fields"])


if __name__ == "__main__":
    main()
