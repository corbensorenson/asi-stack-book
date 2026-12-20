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
