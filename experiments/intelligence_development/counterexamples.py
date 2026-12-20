"""Two finite teaching examples. All data invented. Run offline with Python 3.12."""
from itertools import product

# A pair is a saved outcome from the ordinary and specialist paths.
# None means absent. A format check sees "malformed" but never sees the grades.
MENU = (("absent", "wrong", None), ("missed", "wrong", "pass"),
        ("format", "malformed", "pass"), ("expensive", "pass", "wrong"))


def menu():
    totals = {}
    for policy in ("ordinary", "specialist", "format fallback", "both with grades"):
        wins = extra = 0
        for _, ordinary, specialist in MENU:
            escalate = (policy == "both with grades" or
                        policy == "format fallback" and ordinary == "malformed")
            extra += 2 * int(escalate or policy == "specialist")
            if policy == "both with grades":
                wins += "pass" in (ordinary, specialist)
            else:
                answer = specialist if escalate or policy == "specialist" else ordinary
                wins += answer == "pass"
        totals[policy] = wins, extra
    return totals


WORLDS = tuple(product((0, 1), repeat=2))


def promises(needs, seats=1, repair="none"):
    """Each accepted promise is either confirmed now or, if agreed, assigned a remedy."""
    if repair not in ("none", "reserve", "wait"):
        raise ValueError(repair)
    admitted = needs
    if repair == "reserve" and sum(needs) > seats:
        admitted = (1, 0)  # A receives the only reservation before any promise.
    for assignments in WORLDS:
        if sum(assignments) > seats or any(a > n for a, n in zip(assignments, admitted)):
            continue
        if assignments == admitted:
            yield assignments, ("B declined before promise" if admitted != needs else "confirmed")
        elif repair == "wait" and needs == (1, 1) and assignments == (1, 0):
            yield assignments, "B waiting, Lee must offer a refund at 18:05"


def joint():
    for needs in WORLDS:
        local = tuple(int(n) for n in needs)
        yield needs, local, {mode: list(promises(needs, seats, mode))
                             for seats, mode in [(1, "none"), (1, "reserve"), (1, "wait")]} | {
                                 "two seats": list(promises(needs, 2))}


if __name__ == "__main__":
    print("Passes, specialist charges", menu())
    for needs, local, outcomes in joint():
        print("Demand", needs, "local witnesses", local, "joint choices", outcomes)
