"""Public v1 correspondence. The assignment comes from the runner, never a proposal."""
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from cases import PLAN, fingerprint, roster
from packet import assignments, build


@dataclass(frozen=True)
class Trial:
    name: str
    rider: str
    arm: str
    source: str = "default"
    formatted: bool = False
    withdraw: str | None = None
    seed: int = PLAN["seed"]

    @property
    def token(self):
        return fingerprint([self.seed, self.rider])[:12]

    @property
    def identity(self):
        return fingerprint(vars(self))


@lru_cache
def schedule():
    return {name: Trial(name, rider, arm, **flags)
            for name, rider, arm, flags in assignments(roster())}


def assigned(name, source_lost=False):
    """Only the evaluator schedules removal. Preserve historic assignment bytes."""
    trial = schedule()[name]
    if not source_lost:
        return trial
    if name not in ("LS-06/ordinary", "LS-10/ordinary", "LS-23/ordinary"):
        raise ValueError("Unknown removal assignment")
    from dataclasses import replace
    return replace(trial, source="removed")


def correspondence():
    """Include even the riders who never reach the queue. Never feed a grade back."""
    traces, grades, _ = build()
    for name, trial in schedule().items():
        rows = traces[name]
        initial = next((r["data"]["visible"] for r in rows if r["event"] == "prepare"), None)
        sources = [r["data"]["lineage"] for r in rows if r["event"] == "observation"]
        result = grades[name]
        yield {**vars(trial), "token": trial.token, "initial": initial, "read": sources,
               "evidence": ["receiver commit", "timely passenger receipt"],
               "control": {k: result[k] for k in ("confirmed", "possible", "open", "cost")}}


if __name__ == "__main__":
    from cases import canonical
    table = list(correspondence())
    if fingerprint(table) != "3dd00b6afd517db9a762a695231c904eadfb468465777981bbc0178bcd0cdd7f":
        raise SystemExit("Archive correspondence changed")
    if sys.argv[1:] == ["--rows"]:
        for row in table:
            print(canonical(row))
    print(len(table), fingerprint(table), file=sys.stderr)
