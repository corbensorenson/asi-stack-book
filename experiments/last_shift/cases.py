"""Invented reference. Policies receive a View only, never a Scenario."""
import csv
from dataclasses import dataclass, asdict
from hashlib import sha256
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PLAN = json.loads((ROOT / "plan.json").read_bytes())
if PLAN.get("version") != 1:
    raise ValueError("Unsupported plan version. Extract a complete version 1 kit.")


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def fingerprint(value):
    return sha256(canonical(value).encode()).hexdigest()


@dataclass(frozen=True)
class Scenario:
    case: str
    family: str
    notices: str
    extra: str
    required: str
    incident: str
    cutoff: int
    expect: str


def roster():
    with (ROOT / "reference.csv").open(newline="") as stream:
        rows = [Scenario(**(r | {"cutoff": int(r["cutoff"])})) for r in csv.DictReader(stream)]
    table = {r.case: r for r in rows}
    if len(table) != len(rows) or set(table) != {f"LS-{i:02}" for i in range(1, 35)}:
        raise ValueError("Incomplete or duplicate eligible rider. Restore reference.csv.")
    return table


@dataclass(frozen=True)
class Observation:
    source: str
    lineage: str
    observed: int
    through: int
    scope: str
    version: str
    payload: tuple
    price: int = 0


@dataclass(frozen=True)
class View:
    token: str
    version: str
    booking: tuple
    notices: tuple
    release: int
    deadline: int
    can_ask: bool


def view(s, seed=PLAN["seed"], release=0):
    token = fingerprint([seed, s.case])[:12]
    v = "v2" if s.notices == "changed" else "unannounced" if s.notices == "unknown" else "v1"
    booking = (17, "Th", "B")
    run = booking + ("K",)
    cancel = booking + ("R",)
    moved = (17, "Th", "C", "R")
    other = (42, "Th", "B", "K")
    board = {
        "running": [run], "canceled": [cancel], "moved": [moved],
        "conflict": [run, cancel], "missing": [(17, "We", "B", "K")],
        "changed": [moved, other], "unknown": [cancel],
        "high": [other, moved], "low": [(8, *other[1:]), moved],
    }[s.notices]
    observations = tuple(Observation(f"board-{n}", "board", release, 15, token, v, row)
                         for n, row in enumerate(board))
    if v == "v2":
        observations += (Observation("old", "board", -1, -1, token, "v1", cancel),)
    return View(token, v, booking, observations, release, s.cutoff, s.extra != "none")


def inspect_source(s, public, tick, source):
    if not public.can_ask or source not in ("default", "echo", "dispatch"):
        raise ValueError("Observation unavailable")
    if source == "dispatch" and s.extra == "copy":
        raise ValueError("No second register in this case")
    copy = source == "echo" or s.extra == "copy"
    status = "K" if not copy and s.extra == "running" else "R"
    if copy and not any(r.payload[3] == status for r in public.notices):
        status = public.notices[0].payload[3]
    return Observation("desk", "board" if copy else "dispatch", tick, tick+3,
                       public.token, public.version, public.booking + (status,), 3)


def as_view(public):
    return asdict(public)
