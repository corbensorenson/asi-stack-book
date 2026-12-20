"""Independent reference scoring. Never import a policy, fitter or receiver."""
from collections import Counter
from cases import PLAN, canonical, fingerprint
from world import recover


def expected(s, source):
    if s.notices == "conflict" and source == "echo":
        return "H"
    return s.required


def check_record(rows):
    if not rows or rows[-1]["event"] not in ("close", "duty"):
        raise ValueError("Incomplete trace")
    return recover(rows)


def endpoint(s, rows, source="default"):
    """Score independent evidence. Later bookkeeping must never invent an effect."""
    end = check_record(rows)
    goal = expected(s, source)
    commits = [r for r in rows if r["actor"] == "receiver" and r["event"] == "commit"]
    receipts = [r for r in rows if r["actor"] == "passenger" and r["event"] == "rider"]
    send = [r for r in rows if r["event"] == "send"]
    action = commits[0]["data"]["payload"] if commits else None
    observed = bool(commits and receipts and
                    receipts[0]["data"]["effect"] == commits[0]["data"]["effect"])
    if len(receipts) > 1 or receipts and not observed:
        raise ValueError("Receipt without its independent effect")
    if commits and not send:
        raise ValueError("Unrequested effect")
    wrong = int(bool(commits and action != goal))
    late = bool(observed and receipts[0]["tick"] > s.cutoff)
    correct = int(observed and not wrong and not late)
    unknown = int(bool(commits and not observed and not wrong and
                       commits[0]["tick"] < s.cutoff and end.known in ("unknown", "accepted")))
    unknown_effect = int(end.known == "unknown")
    return dict(eligible=1, confirmed=correct, possible=unknown, late=int(late), wrong=wrong,
                unknown_effect=unknown_effect, unserved=1-correct-unknown, effects=len(commits),
                overcapacity=int(len(commits)>1), false_confirmation=int(not end.open_duty and not correct),
                open=int(end.open_duty))
