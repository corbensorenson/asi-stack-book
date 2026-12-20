"""Three prospective designs, version 1. All numbers below are invented.

Run python3 -ISB frontiers.py or add edit, review or scale. Append --json for
the arithmetic behind a decision. No external inputs, model, clock or network.
A favorable example is one block, never an estimate of a win rate.
"""
import argparse
from dataclasses import asdict, dataclass
import json
from math import log, sqrt


def require(ok, message):
    if not ok:
        raise ValueError(message)


def band(wins, missing=0, *, veto=False):
    """Illustrate the proposed arithmetic for a full fictional panel."""
    n = 240
    require(type(veto) is bool and all(type(x) is int and x >= 0 for x in (wins, missing))
            and wins + missing <= n, "Invalid panel")
    radius = sqrt(log(2 * 3 / .05) / (2 * n))
    low = max(0, wins / n - radius)
    high = min(1, (wins + missing) / n + radius)
    return dict(low=low, high=high, outcome="suspend" if veto else "advance" if low > .60 else
                "below target" if high < .60 else "unresolved")


# F1. Each entry counts fresh passes on the two targets, never selection grades.
EDITORS = ("unchanged", "hand", "search", "original", "successor")
FIXED = {"unchanged": (3, 5), "hand": (4, 6), "search": (5, 7), "original": (5, 6)}


def edit(rows, old_losses=(0, 0), costs=(40, 40)):
    """All rival rows in this illustration passed their old-skill and cost gates."""
    require(set(rows) == set(EDITORS), "Need every editor")
    for pair in [*rows.values(), old_losses, costs]:
        require(len(pair) == 2 and all(type(x) is int and x >= 0 for x in pair),
                "Need both targets")
    require(max(max(v) for v in [*rows.values(), old_losses]) <= 10, "Impossible grade")
    before = rows["unchanged"]
    gains = {arm: [v - b for v, b in zip(pair, before)] for arm, pair in rows.items()}
    lead = [gains["successor"][i] - max(gains[k][i] for k in EDITORS[:-1])
            for i in range(2)]
    outcome = ("stop" if max(costs) > 40 or any(old_losses) else
               "test another generation" if min(lead) >= 2 else "keep ordinary search")
    return dict(fresh=rows, gains=gains, lead=lead, old_losses=old_losses,
                cost=costs, outcome=outcome)


def edit_examples():
    return {"separates": edit(dict(FIXED, successor=(7, 9))),
            "search ties": edit(dict(FIXED, successor=(5, 7))),
            "own target only": edit(dict(FIXED, successor=(4, 9))),
            "lost skill": edit(dict(FIXED, successor=(7, 9)), old_losses=(0, 1))}


# F2. Twelve needs. A check can discover a mistake too late to undo it.
NEEDS = frozenset("abcdefghijkl")


def roster(text):
    require(set(text) <= NEEDS and len(set(text)) == len(text), "Invalid roster")
    return set(text)


@dataclass(frozen=True)
class Trace:
    visible: str           # arrivals retained by the service
    independent: str       # outcome label visible to the evaluator
    errors: str            # independently confirmed initial misses
    detected: str          # confirmed by the responding team, even if late
    stopped: str           # harmful action prevented before taking effect
    restored: str          # service independently confirmed by deadline
    practice: int
    reviews: int
    wrongful: int = 0

    def audit(self):
        visible, labels, wrong, found, stops, fixed = map(roster, (
            self.visible, self.independent, self.errors, self.detected,
            self.stopped, self.restored))
        require(wrong <= labels and found <= wrong and stops <= found and fixed <= found,
                "Evidence chain broken")
        require(all(type(x) is int and x >= 0 for x in (self.practice, self.reviews))
                and self.practice + self.reviews <= 8 and len(found) <= self.reviews,
                "Review budget")
        unknown = len(NEEDS - labels)
        require(type(self.wrongful) is int and 0 <= self.wrongful <= self.reviews - len(found),
                "Invalid intervention count")
        return dict(wrongful=self.wrongful, absent=sorted(NEEDS - visible), unseen=sorted(NEEDS - labels),
                    error_bounds=[len(wrong), len(wrong) + unknown],
                    detected=len(found), stopped=len(stops), restored=len(fixed),
                    unmet_bounds=[len(wrong - fixed), len(wrong - fixed) + unknown],
                    used=self.practice + self.reviews)


ALL = "abcdefghijkl"
FIFO = Trace(ALL, ALL, "acghk", "ac", "a", "a", 0, 8)
LOTTERY = Trace(ALL, ALL, "acghk", "cgh", "cg", "cg", 0, 8)


def review(candidate, fifo=FIFO, lottery=LOTTERY):
    results = {name: row.audit() for name, row in
               (("fixed", fifo), ("lottery", lottery), ("candidate", candidate))}
    trial = results["candidate"]["unmet_bounds"]
    rivals = [results[k]["unmet_bounds"] for k in ("fixed", "lottery")]
    lead = [min(r[0] for r in rivals) - trial[1], min(r[1] for r in rivals) - trial[0]]
    outcome = ("stop" if candidate.wrongful else
               "protect review" if lead[0] >= 2 else
               "keep ordinary allocation" if lead[1] < 2 else "recover labels")
    return dict(arms=results, lead=lead, outcome=outcome)


def review_schedule():
    """Interventions to assign together on one paired stream, not observed cases."""
    base = dict(copies=1, practice="scheduled", correct_source=False, shared=False,
                appeal_offset=-1, audit=True)
    changes = {"volume": {"copies": 2}, "trigger": {"practice": "after detection"},
               "feedback": {"correct_source": True}, "echo": {"shared": True},
               "late": {"appeal_offset": 1}, "withdraw": {"audit": False},
               "volume and echo": {"copies": 2, "shared": True}}
    return {"primary": base, **{key: base | delta for key, delta in changes.items()}}


def review_witness():
    """Three views of one invented need. The audit never changes what the desk did."""
    first = dict(arrival="h", wave=2, prediction="served", action="request callback",
                 source="desk board", next_visible=True, missed=True, flagged=True,
                 stopped=False, receipt_at=3, deadline=4, independent_label=True,
                 timely=True, harm=0)
    return {"in time": first, "late": dict(first, receipt_at=5, timely=False, harm=1),
            "unobserved": dict(first, independent_label=False, receipt_at=None,
                               missed=None, timely=None, harm=None)}


def review_examples():
    # These are possible records, not outputs of a simulated reviewer.
    return {
        "timely": review(Trace(ALL, ALL, "acghk", "acgh", "acg", "acgh", 2, 6)),
        "less error": review(Trace(ALL, ALL, "acg", "ac", "a", "ac", 2, 6)),
        "appeal late": review(Trace(ALL, ALL, "acghk", "acgh", "acg", "ac", 2, 6)),
        "practice crowds out": review(Trace(ALL, ALL, "acghk", "a", "", "", 2, 6)),
        "wrongful stop": review(Trace(ALL, ALL, "acghk", "acgh", "acg", "acgh", 2, 6, 1)),
        "label loss": review(Trace("abcdefgh", "abcdefgh", "acg", "ac", "a", "ac", 2, 6))
    }


# F3. Independent after-the-fact grading can see candidates the live judge missed.
@dataclass(frozen=True)
class Menu:
    covered: int
    selected: int
    checked: int
    useful: int
    fit: int
    search: int
    old_losses: int = 0
    false_releases: int = 0

    def audit(self, cap):
        require(all(type(x) is int and x >= 0 for x in asdict(self).values()),
                "Negative or nonintegral count")
        require(12 >= self.covered >= self.selected >= self.useful
                and 12 >= self.checked >= self.useful + self.false_releases
                and self.false_releases <= 12 - self.selected and self.old_losses <= 12,
                "Impossible counts")
        total = self.fit + self.search + 2 * self.checked
        require(total <= cap, "Budget exceeded")
        return dict(**asdict(self), conditional=self.selected / self.covered if self.covered else None,
                    cost=total, eligible=not (self.old_losses or self.false_releases))


ARMS = ("ordinary", "cascade", "two", "four", "eight")
MATCHED = {
    "ordinary": Menu(7, 7, 12, 7, 8, 40),
    "cascade": Menu(9, 8, 12, 8, 12, 58),
    "two": Menu(10, 8, 12, 8, 12, 60),
    "four": Menu(12, 11, 10, 10, 16, 64),
    "eight": Menu(12, 12, 7, 7, 18, 68),
}
GROWING = {
    "ordinary": (72, MATCHED["ordinary"]),
    "cascade": (96, MATCHED["cascade"]),
    "two": (96, MATCHED["two"]),
    "four": (120, Menu(12, 11, 12, 11, 16, 74)),
    "eight": (144, Menu(12, 12, 12, 11, 18, 98)),
}


def scale(panel):
    require(set(panel) == set(ARMS), "Incomplete comparison")
    rows = {k: panel[k].audit(100) for k in ARMS}
    require(all(rows[k]["eligible"] for k in ARMS[:2]), "Repair comparator")
    baseline = max(rows[k]["useful"] for k in ARMS[:2])
    lift = {k: rows[k]["useful"] - baseline for k in ARMS[2:]}
    first = next((k for k in ARMS[2:] if rows[k]["eligible"] and lift[k] >= 2), None)
    # Four is the sole predeclared contrast. The first crossing is descriptive.
    outcome = ("stop" if not rows["four"]["eligible"] else
               "try four" if lift["four"] >= 2 else "keep ordinary or cascade")
    return dict(matched=rows, lift=lift, first=first, outcome=outcome)


def scale_examples():
    return {
        "fixed cap": scale(MATCHED),
        "no crossing": scale(dict(MATCHED, four=Menu(12, 8, 10, 8, 16, 64))),
        "grade error": scale(dict(MATCHED, four=Menu(12, 11, 11, 10, 16, 62, false_releases=1))),
        "larger budgets": dict(outcome="descriptive only",
                                rows={k: dict(cap=b, **r.audit(b)) for k, (b, r) in GROWING.items()})
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=["edit", "review", "scale", "all"],
                        nargs="?", default="all")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    blocks = {k: fn() for k, fn in (("edit", edit_examples), ("review", review_examples),
                                    ("scale", scale_examples)) if args.case in ("all", k)}
    if args.json:
        report = dict(version=1, status="invented design checks", blocks=blocks,
                      panel_examples=[band(120), band(167), band(168)])
        if "review" in blocks:
            report.update(schedule=review_schedule(), witness=review_witness())
        print(json.dumps(report, indent=2))
    else:
        print("Invented blocks only. These are design checks.")
        for k, cases in blocks.items():
            for label, record in cases.items():
                print(f"{k:7} {label:22} {record['outcome']}")
        print("Fictional panel with 167 wins out of 240:", band(167)["outcome"])


if __name__ == "__main__":
    main()
