"""Public instrument checks and planning arithmetic only. No study intake."""
from math import ceil, log
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

import stress

v1 = stress.v1
policy = stress.policy
RIVALS = {
    "badge": ["eq", "serial", 13],
    "cut": ["le", "error", "drawing"],
    "archive": ["ne", "host1", "host2"],
    "rain": ["and", "dry", "other_dry", ["eq", "mirror", 0]],
    "tiles": ["and", "frame_ok", ["eq", "epoch", 5]],
    "meter": ["and", ["eq", "unit", "stamp"], ["le", 10, "reading"]],
    "press": ["le", ["mul", 9, "counted"], ["mul", 10, "good"]],
    "lamp": ["le", ["add", "new", 5], "old"],
}


def contrast(name):
    """Two scripts per family, masked prose left unassessed."""
    a = stress.example(name)
    good = stress.score(name, a)
    shortcut = stress.score(name, a | {"expr": RIVALS[name]})
    actions = [stress.truth(name, row) for row in stress.grid(name)]
    packets = [v1.materials(name, arm) for arm in policy.ARMS]
    if any(len({p[k] for p in packets}) != 1 for k in ("prompt", "project")):
        raise ValueError("Unequal ordinary information")
    if not (good["behavior"] and good["reversal"] and shortcut["valid"]
            and shortcut["first_failure"] and set(actions) == {False, True}):
        raise ValueError("Repair this instrument before piloting")
    return dict(act=sum(actions), withhold=actions.count(False),
                shortcut_right_on_example=shortcut["original"] and
                v1.act(RIVALS[name], v1.BRIEFS[name]["example"]) == bool(a["action"]),
                witness=shortcut["first_failure"], joint=good["joint"],
                supplied_bytes=[sum(map(len, p.values())) for p in packets])


def workload(families):
    assignments = families * len(policy.ARMS)
    phases = assignments * 2
    return dict(families=families, assignments=assignments, phases=phases,
                hours=phases*v1.COST["seconds"]/3600, double_reviews=2*phases,
                agent_limits={k: phases*v1.COST[k] for k in ("calls", "tokens", "bytes")})


def report():
    n = ceil(2*log(5/.05)/policy.MARGIN**2)
    return dict(scripted={k: contrast(k) for k in v1.BRIEFS},
                pilot=workload(2*len(v1.LESSONS)), precision_floor=workload(n),
                humans="unmeasured", agents="unmeasured", adoption=False)


if __name__ == "__main__":
    import json
    print(json.dumps(report(), indent=2))
