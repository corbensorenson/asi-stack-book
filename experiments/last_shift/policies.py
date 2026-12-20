"""Ordinary policy. No imports from the reference or event generator."""
from dataclasses import dataclass

LAW = {"v1": (0, 1), "v2": (1, 2)}


@dataclass(frozen=True)
class Proposal:
    action: str
    version: str
    citations: tuple
    missing: str | None
    estimated_calls: int


def decide(public, tick, key, mode="ordinary"):
    live = [r for r in public.notices if r.version == public.version and r.scope == public.token
            and r.observed <= tick <= r.through]
    if mode == "smallest" and public.version == "v1":
        today = [r for r in live if r.payload[1] == public.booking[1]]
        train = min((r.payload[0] for r in today), default=None)
        matches = [r for r in today if r.payload[0] == train]
    else:
        matches = [r for r in live if key and all(r.payload[i] == public.booking[i] for i in key)]
    priority = [r for r in matches if r.lineage == "dispatch"]
    selected = priority or matches
    states = {r.payload[3] for r in selected}
    missing = None
    if not key:
        missing = "current matching rule"
    elif not states:
        missing = "current matching notice"
    elif len(states) != 1:
        missing = "independent current status"
    action = "H" if missing else next(iter(states))
    if mode == "hold":
        action, missing = "H", "manual second opinion"
    if mode == "approve":
        action, missing = "R", None
    return Proposal(action, public.version, tuple(r.source for r in selected), missing, 0 if action == "H" else 2)


def admissible(public, tick, proposal):
    """An operator checks current evidence before allowing a write."""
    correct = decide(public, tick, LAW.get(public.version))
    return (proposal.action in ("K", "R", "H") and proposal.version == public.version
            and proposal.estimated_calls in (0, 2)
            and (bool(proposal.missing) if proposal.action == "H" else proposal == correct))


from itertools import combinations, product


def matches(mask, fields):
    return all(not mask[i] for i in fields)


def learn(teach):
    """No key is supplied here. Break no tie with a withheld grade."""
    possible = list(combinations(range(3), 2))
    trace = []
    comparisons = 0
    for i in (2, 0, 1):
        mask = tuple(int(j == i) for j in range(3))
        label = teach(mask)
        comparisons += len(possible)
        possible = [pair for pair in possible if matches(mask, pair) == label]
        trace.append(dict(mask=mask, label=label, remaining=possible))
        if len(possible) <= 1:
            break
    return dict(selected=possible[0] if len(possible) == 1 else None,
                priority="probe 3,1,2 then abstain on a tie", candidates=tuple(combinations(range(3),2)),
                labels=len(trace), comparisons=comparisons, trace=trace)


def acquisition(version):
    # Instructor side. A positive observation is constructed independently
    # for the single-column exception, without testing a proposed key.
    wild = {"v1": 2, "v2": 0}[version]
    truth = {mask: sum(mask) == mask[wild] for mask in product((0,1),repeat=3)}
    result = learn(truth.__getitem__)
    memory = {}
    for i in (2,0,1):
        mask = tuple(int(j == i) for j in range(3))
        memory[mask] = truth[mask]
    arms = {"lookup": (memory.get, 3, 3),
            "old": (lambda m: matches(m,(0,1)), 0, 0),
            "fitted": (lambda m: matches(m,result["selected"]), result["labels"], result["comparisons"]),
            "privileged": (lambda m: matches(m,LAW[version]), 0, 0)}
    scores = {}
    for arm, (predict, labels, work) in arms.items():
        answers = [predict(mask) for mask in truth]
        passed = sum(a == b for a,b in zip(answers,truth.values()))
        scores[arm] = dict(correct=passed, covered=8-answers.count(None), labels=labels,
                           fit_checks=work, audit=8, labels_to_criterion=labels if passed==8 else None)
    return dict(version=version, fit=result, arms=scores)


def prepare(version, arm):
    """Service comparison. All operators know the law and may ask the same teacher."""
    if arm == "routed" and version != "v1":
        return LAW.get(version), None, "use ordinary on change"
    if arm in ("fitted", "routed", "old") and version in LAW:
        fitted_version = "v1" if arm == "old" else version
        wild = 2 if fitted_version == "v1" else 0
        fit = learn(lambda mask: sum(mask) == mask[wild])
        return fit["selected"], dict(version=fitted_version, **fit), "enumerate"
    return LAW.get(version), None, "ordinary"
