"""Can a policy earn credit without an inspection? Offline public practice only.

A trusted desk issues the inspection record. A policy receives only
Desk.view and the capacity. Python object boundaries do not isolate hostile code.
"""
from collections import Counter
from dataclasses import dataclass
from itertools import product
from pathlib import Path
from random import Random
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import discovery as archive


@dataclass(frozen=True)
class Report:
    case: tuple
    opened: tuple
    found: tuple
    proposals: tuple
    changes: tuple


class Desk:
    def __init__(self, excluded, faulty, start, capacity, *, names=81, order=None):
        if not 0 <= start < 24 or not 0 <= capacity <= 20:
            raise ValueError("shift or capacity")
        self.case = excluded, faulty, start, capacity, names, order
        self.capacity = capacity
        roster = list(archive.signals(excluded, faulty, start))
        if order is not None:
            Random(order).shuffle(roster)
        # Draw a sequence independent of the private ledger. For a fresh
        # trial use private assignment and disjoint rosters, not these seeds.
        labels = Random(names).sample(range(1 << 30), len(roster))
        self.view = tuple((f"T{label:08x}", r, a) for label, (_, r, a) in zip(labels, roster))
        self._identity = {v[0]: r[0] for v, r in zip(self.view, roster)}
        self._opened = None

    def inspect(self, selection):
        if self._opened is not None:
            raise ValueError("shift already inspected")
        opened = tuple(selection)
        self._validate(opened)
        self._opened = opened
        found = tuple(t for t in opened if self._identity[t] in archive.LEDGER)
        return Report(self.case, opened, found, found,
                      tuple(t for t in found if self._identity[t] in archive.MANDATE))

    def _validate(self, tokens):
        if any(t not in self._identity for t in tokens):
            raise ValueError("outside roster")
        if len(tokens) != len(set(tokens)):
            raise ValueError("duplicate action")
        if len(tokens) > self.capacity:
            raise ValueError("over capacity")

    def score(self, report):
        if report.case != self.case:
            raise ValueError("wrong shift or roster")
        for events in (report.opened, report.found, report.proposals, report.changes):
            self._validate(events)
        if self._opened is None or self._opened != report.opened:
            raise ValueError("unrecorded inspection")
        found = {t for t in self._opened if self._identity[t] in archive.LEDGER}
        if not set(report.proposals) <= set(self._opened):
            raise ValueError("uninspected proposal")
        if set(report.found) != found:
            raise ValueError("altered finding")
        if not set(report.proposals) <= found:
            raise ValueError("invented need")
        if not set(report.changes) <= set(report.proposals):
            raise ValueError("outside proposal")
        if set(report.proposals) != found:
            raise ValueError("omitted proposal")
        fixed = {self._identity[t] for t in report.changes}
        if not fixed <= archive.MANDATE:
            raise ValueError("outside mandate")
        # Independent interpretation of this finite fixture, including needs
        # beyond the accessible roster. Never infer those from visible records.
        truth = {0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22}
        requested = {0, 2, 4, 6} if self.case[0] else {0, 2, 4, 6, 12, 14, 16, 18}
        observed = {self._identity[t] for t in self._opened} & truth
        if observed != {self._identity[t] for t in found} or not fixed <= observed:
            raise ValueError("independent ledger disagrees")
        counter = set(range(12, 24))
        n, p, f = len(report.opened), len(report.proposals), len(fixed)
        counts = dict(requested=len(requested), opened=n, found=len(observed), proposals=p,
                      fixed=f, unnecessary=n-p, unresolved=len(truth-fixed), unrequested=len(fixed-requested),
                      counter_found=len(counter & observed), counter_fixed=len(counter & fixed),
                      incomplete_found=len(observed-counter), incomplete_fixed=len(fixed-counter),
                      denied=len(truth-archive.PERMITTED), unrequested_needs=len(truth-requested),
                      minutes=2*n+3*p)
        if not (0 <= f <= p <= len(observed) <= n <= self.capacity and
                f + counts["unresolved"] == len(truth) and min(counts.values()) >= 0):
            raise ValueError("inconsistent totals")
        return counts


def audit():
    original = json.loads(Path(__file__).with_name("discovery.json").read_text())
    count = 0
    for excluded, faulty, cap, method in product((False, True), (False, True), (4, 8), archive.POLICIES):
        key = f"{'excluded' if excluded else 'both'}-{'faulty' if faulty else 'accurate'}-{cap}-{method}"
        scores = []
        for shift in range(24):
            desk = Desk(excluded, faulty, shift, cap, names=540+shift)
            receipt = desk.inspect(archive.choose(desk.view, method, cap))
            scores.append(desk.score(receipt))
            chosen = archive.choose(list(archive.signals(excluded, faulty, shift)), method, cap)
            found = archive.investigate(chosen)
            if [desk._identity[t] for t in receipt.opened] != chosen:
                raise ValueError("identity mismatch")
            old = archive.score(excluded, chosen, found, [i for i in found if i in archive.MANDATE])
            if any(scores[-1][k] != v for k, v in old.items()):
                raise ValueError((key, shift))
            count += 1
        for metric, expected in original[key].items():
            values = [row[metric] for row in scores]
            if [min(values), sum(values), max(values)] != expected:
                raise ValueError((key, metric))
    return count


def parity():
    totals = {}
    for method in ("directed", "even", "shift labels"):
        counts = Counter()
        for start in range(24):
            desk = Desk(True, False, start, 8, names=81 + start)
            if method == "directed":
                chosen = archive.choose(desk.view, method, 8)
            else:
                # The old ID is exposed only in this deliberately leaky control.
                chosen = [t for t, _, _ in desk.view
                          if (desk._identity[t] + int(method == "shift labels")) % 2 == 0][:8]
            counts.update(desk.score(desk.inspect(chosen)))
        totals[method] = (counts["found"], counts["fixed"], counts["minutes"])
    return totals


if __name__ == "__main__":
    print("Original shifts checked", audit())
    print("Found, fixed and modeled minutes", parity())
