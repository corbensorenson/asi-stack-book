"""One queue per policy. Policy decisions have no access to oracle labels."""
from collections import deque
from itertools import product
from random import Random
from typing import NamedTuple

SHIFTS = 32
SEEDS = 64
METHODS = ("limit", "transaction", "handoff", "routed", "record")
PRICES = (4, 40)


class Setting(NamedTuple):
    correct: int
    convincing: int
    rate: int
    slots: int
    shared: bool
    reversible: bool

    def label(self):
        return "-".join(map(str, (self.correct, self.convincing, self.rate, self.slots,
                                  "shared" if self.shared else "direct", "repair" if self.reversible else "final")))


def settings():
    for x in product((70, 90), (10, 80), (2, 4), (4, 8), (False, True), (False, True)):
        yield Setting(*x)


def arrivals(config, seed, burst, blind=False):
    rng = Random((29012000 if burst else 19012000) + seed)
    for t in range(SHIFTS):
        count = config.rate * (2 * (1 - t % 2) if burst else 1)
        for _ in range(count):
            u, v, p, s = (rng.random() for _ in range(4))
            good = u < config.correct / 100
            convincing = not good and v < config.convincing / 100
            primary = p < (0.98 if good else 0.80 if convincing else 0.05)
            other = primary if blind else s < (0.99 if good else 0.10)
            yield t, good, primary, other


def next_step(policy, shared, primary, secondary, returning):
    if returning:
        return "release" if secondary else "reject"
    if not primary:
        return "reject"
    if policy == "limit":
        return "release"
    if not shared:
        return "release" if secondary else "reject"
    if policy in ("routed", "handoff"):
        return "lookup"
    return "release"  # a copy of a passing primary always agrees


def require(test, reason):
    if not test:
        raise ValueError(reason)


def simulate(config, work, policy, trace=None):
    require(policy in METHODS, "Unknown policy")
    waiting = deque()
    repairs = deque()
    useful = harmful = rejected = false_reject = dropped = correct = 0
    verdict_wait = initiated = extra = repair_slots = restored = cursor = 0
    partial = False
    for t in range(SHIFTS):
        available = config.slots
        while available and repairs:
            used = min(available, repairs[0])
            repair_slots += used
            repairs[0] -= used
            available -= used
            if repairs[0] == 0:
                restored += 1
                repairs.popleft()
        while cursor < len(work) and work[cursor][0] == t:
            correct += work[cursor][1]
            if policy == "limit" and len(waiting) >= available:
                dropped += 1
            else:
                waiting.append(cursor)
            cursor += 1
        while available and waiting:
            idx = waiting[0]
            arrival, good, primary, other = work[idx]
            action = next_step(policy, config.shared, primary, other, partial)
            available -= 1
            extra += int(partial)
            initiated += int(not partial)
            if trace is not None:
                trace.append([t, idx, "alternate" if partial else "primary", action,
                              "correct" if good else "incorrect"])
            partial = action == "lookup"
            if partial:
                continue
            waiting.popleft()
            verdict_wait += t - arrival
            if action == "reject":
                rejected += 1
                false_reject += good
            elif good:
                useful += 1
            else:
                harmful += 1
                if config.reversible:
                    repairs.append(2)
    pending = len(waiting)
    slots = initiated + extra + repair_slots
    verdicts = useful + harmful + rejected
    queued = verdict_wait + sum(SHIFTS - work[i][0] for i in waiting)
    require(cursor == len(work) == config.rate * SHIFTS, "Arrival count")
    require(verdicts + dropped + pending == cursor, "Lost proposal")
    require(initiated == verdicts + int(partial) and extra <= initiated, "Check accounting")
    require(0 <= slots <= SHIFTS * config.slots, "Slot budget")
    require(correct >= useful + false_reject and harmful <= cursor - correct, "Impossible effects")
    require((harmful if config.reversible else 0) == restored + len(repairs), "Lost repair")
    require(repair_slots + sum(repairs) == 2 * (restored + len(repairs)), "Repair slot balance")
    return dict(offered=cursor, correct=correct, useful=useful, harmful=harmful, rejected=rejected,
                false_reject=false_reject, dropped=dropped, pending=pending, verdicts=verdicts,
                verdict_wait=verdict_wait, queued=queued, initiated=initiated, extra=extra,
                restored=restored, outstanding=len(repairs), repair_slots=repair_slots, slots=slots,
                transactions=initiated if policy != "limit" else 0,
                records=initiated if policy in ("handoff", "record") else 0)


def operating(row, record_price=0.1):
    return (row["offered"] + row["transactions"]) / 10 + row["slots"] + row["records"] * record_price


def exposure(row):
    return row["harmful"] - 0.75 * row["restored"]


def cost(row, price, record_price=0.1):
    return operating(row, record_price) + price * exposure(row)


def loss(row, price, record_price=0.1):
    return cost(row, price, record_price) + 5 * (row["correct"] - row["useful"])
